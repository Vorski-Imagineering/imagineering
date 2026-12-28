#!/usr/bin/env python3
"""Keep sensitive information out of the repository.

Looks for contact details (email addresses, phone numbers), bank and card numbers, credentials
and keys, and files that hold them. Used three ways:

    guard.py scan-staged         the pre-commit hook: only lines being added; refuses the commit
    guard.py scan-all [PATH...]  report on files already in the repo (exit 0 unless --strict)
    guard.py scan-text           read stdin; skills run this before writing what someone typed

Something that only looks sensitive can be allowed with a pattern (one regular expression per
line) in .imagineering/guard-allow.txt; a pattern matches the finding or the file's path.
"""

import argparse
import io
import os
import re
import subprocess
import sys
import tempfile
from collections import Counter, namedtuple
from pathlib import Path, PurePosixPath

Finding = namedtuple("Finding", "path line kind masked")

ALLOW_FILE = Path(".imagineering") / "guard-allow.txt"

EMAIL = re.compile(r"(?<![\w.+-])([A-Za-z0-9._%+-]+)@([A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,})\b")
SAFE_DOMAINS = ("example.com", "example.org", "example.net")
SAFE_TLDS = (".test", ".invalid", ".example", ".localhost")
PHONE = re.compile(r"(?:(?<![\w+])\+|\b(?:tel|phone|mobile|telefone|telemovel|telemóvel)\b\s*[:.]?\s*\+?)"
                   r"(\(?\d[\d\s().-]{6,}\d)")
IBAN = re.compile(r"\b([A-Z]{2}\d{2}(?: ?[A-Z0-9]{4}){2,7}(?: ?[A-Z0-9]{1,3})?)\b")
CARD = re.compile(r"(?<![\d-])(\d{4}(?:[ -]?\d{2,6}){2,4})(?![\d-])")
CARD_GROUPS = ([16], [15], [4, 4, 4, 4], [4, 6, 5], [4, 6, 4], [4, 4, 4, 4, 3])
SIMPLE = [
    ("private key", re.compile(r"-----BEGIN (?:[A-Z]+ )*PRIVATE KEY-----")),
    ("aws key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("github token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{22,})\b")),
    ("api key", re.compile(r"\bsk-(?:ant-)?[A-Za-z0-9_-]{20,}")),
    ("slack token", re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}")),
    ("google key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}")),
]
ASSIGNMENT = re.compile(r"(?i)\b(password|passwd|secret|api[_-]?key|token)\b[\"']?\s*[:=]\s*[\"']?([^\s\"',;]*)")
CODE_REFERENCE = re.compile(r"^(?:[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)+|[A-Z][A-Z_]*)[)}\]]*$")
PLACEHOLDER = re.compile(r"^(?:[<${%\[(*]|x{3,}$|\.\.\.|null$|none$|true$|false$|changeme$|example)", re.I)

NAME_RULES = [
    re.compile(r"(^|/)\.env(\.[^/]+)?$"),
    re.compile(r"\.(pem|key|p12|pfx|keystore|jks)$", re.I),
    re.compile(r"(^|/)id_(rsa|dsa|ecdsa|ed25519)[^/]*$"),
    re.compile(r"(^|/)credentials[^/]*\.json$", re.I),
    re.compile(r"^(?:settings/|\.imagineering/settings/)(?!README\.md$)"),
]
NAME_EXCEPTIONS = [re.compile(r"(^|/)\.env\.(example|sample|template)$")]

# Only for the refusal's hint; what is refused does not depend on these.
MINIFIED_NAME = re.compile(r"\.min\.(?:js|mjs|css)$")
VENDOR_FOLDERS = ("vendor", "vendored", "third_party", "third-party", "node_modules")
LONG_LINE = 1000


def mask(text):
    text = str(text)
    if len(text) <= 6:
        return text[:1] + "…"
    return text[:3] + "…" + text[-2:]


def _luhn(digits):
    total = 0
    for i, ch in enumerate(reversed(digits)):
        n = int(ch)
        if i % 2:
            n = n * 2 - 9 if n > 4 else n * 2
        total += n
    return total % 10 == 0


def _iban_ok(text):
    compact = text.replace(" ", "")
    if not 15 <= len(compact) <= 34:
        return False
    moved = compact[4:] + compact[:4]
    number = "".join(str(int(c, 36)) for c in moved)
    return int(number) % 97 == 1


def _card(text):
    groups = [len(g) for g in re.split(r"[ -]", text)]
    digits = re.sub(r"\D", "", text)
    if groups not in CARD_GROUPS:
        return False
    if len(digits) == 16 and digits[0] in "2456":
        return _luhn(digits)
    if len(digits) == 15 and digits[:2] in ("34", "37"):
        return _luhn(digits)
    return False


def _email_ok(local, domain):
    domain = domain.lower()
    if domain in SAFE_DOMAINS or domain.endswith(tuple("." + d for d in SAFE_DOMAINS)):
        return True
    if domain.endswith(SAFE_TLDS):
        return True
    return local.lower() in ("git",) or local.lower().startswith(("noreply", "no-reply"))


def _line_findings(line):
    found = []
    for match in EMAIL.finditer(line):
        if not _email_ok(match.group(1), match.group(2)):
            found.append(("email", match.group(0)))
    for match in PHONE.finditer(line):
        if 9 <= len(re.sub(r"\D", "", match.group(1))) <= 15:
            found.append(("phone", match.group(0).strip()))
    for match in IBAN.finditer(line):
        if _iban_ok(match.group(1)):
            found.append(("iban", match.group(1)))
    for match in CARD.finditer(line):
        if _card(match.group(1)):
            found.append(("card", match.group(1)))
    for kind, pattern in SIMPLE:
        for match in pattern.finditer(line):
            found.append((kind, match.group(0)))
    for match in ASSIGNMENT.finditer(line):
        value = match.group(2)
        if len(value) >= 6 and not PLACEHOLDER.match(value) and not CODE_REFERENCE.match(value) and "(" not in value:
            found.append(("secret", value))
    return found


def _allowed(text, path, allow):
    return any(re.search(p, text) or re.search(p, path) for p in allow)


def scan_text(text, path="-", allow=(), first_line=1, only_lines=None):
    """Findings in text. only_lines limits the scan to those 1-based line numbers."""
    findings = []
    for number, line in enumerate(str(text).splitlines(), start=first_line):
        if only_lines is not None and number not in only_lines:
            continue
        for kind, value in _line_findings(line):
            if not _allowed(value, path, allow):
                findings.append(Finding(path, number, kind, mask(value)))
    return findings


def sensitive_name(path):
    path = str(PurePosixPath(path))
    if any(rule.search(path) for rule in NAME_EXCEPTIONS):
        return False
    return any(rule.search(path) for rule in NAME_RULES)


def looks_vendored(path):
    """True when the path looks like a vendored or minified library (by its name or a folder in it)."""
    path = PurePosixPath(path)
    if MINIFIED_NAME.search(str(path)):
        return True
    return any(part in VENDOR_FOLDERS or part.endswith("_assets") for part in path.parts[:-1])


def allow_hint(path):
    """The guard-allow.txt line that lets this one file through, and no other."""
    return "^" + re.escape(path) + "$"


def load_allow(root):
    try:
        lines = (Path(root) / ALLOW_FILE).read_text(encoding="utf-8").splitlines()
    except FileNotFoundError:
        return []
    return [l.strip() for l in lines if l.strip() and not l.strip().startswith("#")]


def _git(root, *args, keep_newlines=False, errors="strict"):
    # quotePath off: Git would otherwise quote names with accents, and the diff parser would miss them.
    out = subprocess.run(["git", "-C", str(root), "-c", "core.quotePath=false", *args], capture_output=True,
                         text=not keep_newlines, errors=None if keep_newlines else errors, check=True).stdout
    # Same encoding as text mode, without turning a lone carriage return into a newline.
    return io.TextIOWrapper(io.BytesIO(out), errors=errors, newline="").read() if keep_newlines else out


C_ESCAPES = {"a": 7, "b": 8, "t": 9, "n": 10, "v": 11, "f": 12, "r": 13, '"': 34, "\\": 92}


def _unquote(inner):
    """Git's C-style quoting undone: escapes and octal bytes, the rest as UTF-8."""
    out, i = bytearray(), 0
    while i < len(inner):
        ch = inner[i]
        if ch == "\\" and i + 1 < len(inner):
            octal = re.match(r"[0-7]{1,3}", inner[i + 1:i + 4])
            if octal:
                out.append(int(octal.group(0), 8) & 0xFF)
                i += 1 + len(octal.group(0))
                continue
            nxt = inner[i + 1]
            out += bytes([C_ESCAPES[nxt]]) if nxt in C_ESCAPES else nxt.encode("utf-8")
            i += 2
            continue
        out += ch.encode("utf-8")
        i += 1
    return out.decode("utf-8", "replace")


def _diff_path(target):
    """The file name in a '+++ b/<name>' header. Git ends it with a tab when the name has a space, and quotes
    names with a quote, a backslash or a control character."""
    if target.endswith("\t"):
        target = target[:-1]
    if len(target) >= 2 and target.startswith('"') and target.endswith('"'):
        target = _unquote(target[1:-1])
    return target[2:] if target.startswith("b/") else target


STAGED = ("diff", "--cached", "-M", "--diff-filter=ACMR")
# The prefixes are fixed whatever the person's diff.mnemonicPrefix or diff.noprefix say.
STAGED_LINES = (*STAGED, "--unified=0", "--no-color", "--src-prefix=a/", "--dst-prefix=b/")
# What is committed, not what the person's external diff program or a converter in .gitattributes shows of it.
RAW = ("--no-ext-diff", "--no-textconv")


def _scan_diff(diff, allow, headers_anywhere=False, name=None):
    """(findings, long_line_paths) for the added lines of a diff. A '+++ ' line names a file only before a file's
    first hunk: in a hunk it is an added line that starts with '++ '. headers_anywhere is for the output of an
    external diff program, which need not start each file with 'diff --git'. name is the file's, for
    _marked_lines, whose headers hold no name."""
    findings, long_line_paths = [], set()
    path, line_no, in_header = name, 0, True
    # Only a newline ends a diff line: text after a form feed or a lone carriage return is still part of it.
    for line in diff.split("\n"):
        if line.startswith("diff --git "):
            path, in_header = name, True
            continue
        if line.startswith("+++ ") and (in_header or headers_anywhere):
            target = line[4:]
            path = None if target == "/dev/null" else name or _diff_path(target)
            continue
        if line.startswith("@@"):
            in_header = False
            match = re.search(r"\+(\d+)", line)
            line_no = int(match.group(1)) if match else 0
            continue
        if path and line.startswith("+"):
            text = line[1:-1] if line.endswith("\r") else line[1:]
            # Every part of the line is scanned, and every finding is reported at the line's own number.
            found = [f._replace(line=line_no) for f in scan_text(text, path, allow, first_line=line_no)]
            if found and len(text) > LONG_LINE:
                long_line_paths.add(path)
            findings += found
            line_no += 1
    return findings, long_line_paths


def _holds_text(root, blob):
    """False for a real binary file: one with a NUL byte, or a PDF, which may have none."""
    with subprocess.Popen(["git", "-C", str(root), "cat-file", "blob", blob], stdout=subprocess.PIPE) as process:
        chunk = process.stdout.read(65536)
        # Some exports put a byte-order mark or a blank line before the PDF's own first line.
        text = not chunk.lstrip(b"\xef\xbb\xbf \t\r\n").startswith(b"%PDF-")
        while text and chunk:
            text = b"\0" not in chunk
            chunk = process.stdout.read(65536)
        process.kill()
    return text


def _marked_binary(root, base=()):
    """(path, old id or None, new id) of each staged text file Git shows as 'Binary files differ', because
    .gitattributes marks it or because the file it replaces was binary. Ids, since a name handed back to Git can
    match nothing (accents, on a Mac) or a whole folder."""
    fields = iter(_git(root, *STAGED, *RAW, "--raw", "--no-abbrev", "--numstat", "-z", *base, keep_newlines=True,
                       errors="surrogateescape").split("\0"))
    ids, marked = {}, []
    for entry in fields:
        if entry.startswith(":"):
            _, _, old, new, status = entry.split(" ")
            path = next(fields)
            if status[0] in "RC":  # the old name comes first
                path = next(fields)
            ids[path] = (old if old.strip("0") else None, new)
        elif entry:
            added, _, path = entry.split("\t", 2)
            if not path:  # a renamed file: its old and new names follow
                next(fields)
                path = next(fields)
            if added == "-" and _holds_text(root, ids[path][1]):
                marked.append((path, *ids[path]))
    return marked


def _marked_lines(root, old, new):
    """The diff between two versions of a file, as text whatever .gitattributes says; all of it when it is new.
    Undecodable bytes are replaced: the file may be a binary one with no NUL byte."""
    if old:
        return _git(root, "diff", "--unified=0", "--no-color", *RAW, "--text", old, new, keep_newlines=True,
                    errors="replace")
    text = _git(root, "cat-file", "blob", new, keep_newlines=True, errors="replace")
    return "@@ -0,0 +1 @@\n" + "\n".join("+" + line for line in text.split("\n"))


# The changes of type (Git's T, which STAGED leaves out) that are read as a new file is, as the first three digits
# of the old and the new mode: 100 is an ordinary file, 120 a symbolic link, 160 a submodule. A change to a
# submodule leaves nothing to read. A submodule replaced by a link is not read.
READ_AS_NEW = ((b"120", b"100"), (b"100", b"120"), (b"160", b"100"))


def _tree_without_replacements(root):
    """The tree of what is staged, less the files and links of a change in READ_AS_NEW; None when there are none.
    Against this tree each is a new file or link instead, and nothing else is in the diff."""
    def git(*args, **kwargs):
        return subprocess.run(["git", "-C", str(root), *args], stdout=subprocess.PIPE, check=True, **kwargs).stdout

    changes = git("diff", "--cached", "--diff-filter=T", "--raw", "--no-abbrev", "-z").split(b"\0")
    removals = b""
    for change, path in zip(changes[::2], changes[1::2]):
        old_mode, mode, _, blob, _ = change.split(b" ")
        if (old_mode[1:4], mode[:3]) in READ_AS_NEW:
            removals += b"0 " + b"0" * len(blob) + b"\t" + path + b"\0"
    if not removals:
        return None
    with tempfile.TemporaryDirectory() as folder:  # an index of our own: the person's is never written
        env = dict(os.environ, GIT_INDEX_FILE=str(Path(folder) / "index"))
        git("update-index", "-z", "--index-info", input=git("ls-files", "-s", "-z") + removals, env=env)
        return git("write-tree", "--missing-ok", env=env).decode().strip()


def scan_staged(root):
    """(findings, long_line_paths): the paths where an added line over LONG_LINE characters held a finding."""
    allow = load_allow(root)
    findings, long_line_paths = _scan_index(root, allow)
    tree = _tree_without_replacements(root)
    if tree:
        found, long_lines = _scan_index(root, allow, (tree,), errors="replace")
        findings += found
        long_line_paths |= long_lines
    return findings, long_line_paths


def _scan_index(root, allow, base=(), errors="strict"):
    """What scan_staged returns, for what is staged against base (the last commit when empty). errors is for text
    that is not UTF-8."""
    findings = []
    names = _git(root, "diff", "--cached", "--name-only", "--diff-filter=ACR", "-z", *base, errors=errors)
    for name in names.split("\0"):
        if name and sensitive_name(name) and not _allowed("", name, allow):
            findings.append(Finding(name, None, "file that holds secrets or personal settings", name))
    shown = _git(root, *STAGED_LINES, *base, keep_newlines=True, errors=errors)
    # Undecodable bytes are replaced here, or a binary file with no NUL byte would stop the commit.
    raw = _git(root, *STAGED_LINES, *RAW, *base, keep_newlines=True, errors="replace")
    found, long_line_paths = _scan_diff(raw, allow)
    findings += found
    for path, old, new in _marked_binary(root, base):
        found, long_lines = _scan_diff(_marked_lines(root, old, new), allow, name=path)
        findings += found
        long_line_paths |= long_lines
    if shown != raw:
        # Never less than Git shows the person: a converter can turn a real binary file into text.
        known = {(f.path, f.kind, f.masked) for f in findings}
        found, long_lines = _scan_diff(shown, allow, headers_anywhere=True)
        findings += [f for f in found if (f.path, f.kind, f.masked) not in known]
        long_line_paths |= long_lines
    return findings, long_line_paths


def _is_text(path):
    try:
        with open(path, "rb") as handle:
            return b"\0" not in handle.read(8192)
    except OSError:
        return False


def scan_all(root, paths=None):
    root = Path(root)
    allow = load_allow(root)
    if paths:
        files = []
        for p in paths:
            p = Path(p)
            files += [f for f in p.rglob("*") if f.is_file()] if p.is_dir() else [p]
        names = [str(f.relative_to(root)) if f.is_absolute() else str(f) for f in files]
    else:
        names = [n for n in _git(root, "ls-files", "-z").split("\0") if n]
    findings = []
    for name in names:
        if ".git/" in name or name.startswith(".git"):
            continue
        if sensitive_name(name) and not _allowed("", name, allow):
            findings.append(Finding(name, None, "file that holds secrets or personal settings", name))
        full = root / name
        if full.is_file() and _is_text(full):
            findings += scan_text(full.read_text(encoding="utf-8", errors="replace"), name, allow)
    return findings


def describe(finding):
    where = finding.path + (f":{finding.line}" if finding.line else "")
    return f"  {where}  {finding.kind}: {finding.masked}"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("scan-staged")
    every = sub.add_parser("scan-all")
    every.add_argument("paths", nargs="*")
    every.add_argument("--strict", action="store_true")
    sub.add_parser("scan-text")
    args = parser.parse_args(argv)

    if args.command == "scan-text":
        findings = scan_text(sys.stdin.read(), "-", load_allow("."))
        for finding in findings:
            print(f"{finding.kind}: {finding.masked}")
        return 1 if findings else 0

    try:
        root = _git(".", "rev-parse", "--show-toplevel").strip()
    except (subprocess.CalledProcessError, OSError):
        root = "."
    if args.command == "scan-staged":
        findings, long_line_paths = scan_staged(root)
        if findings:
            print(f"Commit refused: {len(findings)} possible sensitive item(s).", file=sys.stderr)
            for finding in findings:
                print(describe(finding), file=sys.stderr)
            print("Remove it, or if it isn't sensitive add a pattern to .imagineering/guard-allow.txt.",
                  file=sys.stderr)
            if any(f.path.lower().endswith((".html", ".htm")) for f in findings):
                print("A saved web page? Keep a text copy with the contact details taken out, and the original in "
                      "a folder Git ignores (the do-research skill says how).", file=sys.stderr)
            # Never offered for a file whose name marks it as holding secrets or settings.
            vendored = {f.path for f in findings
                        if not sensitive_name(f.path) and (looks_vendored(f.path) or f.path in long_line_paths)}
            for path in sorted(vendored):
                print(f"{path} looks like a vendored or minified library. If it is third-party code, skip only "
                      "this file (everything else is still scanned) by adding this line to "
                      ".imagineering/guard-allow.txt:", file=sys.stderr)
                print("  " + allow_hint(path), file=sys.stderr)
            return 1
        return 0

    findings = scan_all(root, args.paths)
    for finding in findings:
        print(describe(finding))
    counts = Counter(f.kind for f in findings)
    summary = ", ".join(f"{n} {k}" for k, n in sorted(counts.items())) or "nothing found"
    print(f"{len(findings)} possible sensitive item(s): {summary}.")
    return 1 if findings and args.strict else 0


if __name__ == "__main__":
    sys.exit(main())

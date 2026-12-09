"""The project's dashboard as a website: what `holon.py site build` and `holon.py site gate` do.

`site build` writes a folder (site/ by default) that Cloudflare Pages serves behind the password gate that
`site gate` writes into functions/_middleware.js. What is published is every committed file except the private
list below, plus the two files each computer makes (the project's own pages and the documents' text). Markdown
opens as a page in the project's theme at the same address, with its text beside it as <name>.md.txt.
See docs/proposals/2026-12-09-publish-dashboard.md.
"""

import html
import json
import re
import shutil
import subprocess
from pathlib import Path

from . import datafile, docpage, doctext, layout, sync

OUT = "site"
MAX_FILES = 20000                # Cloudflare Pages, free plan
MAX_FILE_BYTES = 25 * 1024 * 1024  # Cloudflare Pages, any plan
# Written into the output so the own-pages scan never lists a local build's copies (sync.own_pages).
MARKER = sync.SITE_MARKER

# Never published. One home for the list: anything here stays out of every project's site.
PRIVATE_NAMES = {"CLAUDE.md", "AGENTS.md", ".gitignore", ".gitattributes", ".DS_Store", "__pycache__"}
PRIVATE_FOLDERS = (".claude/", ".agents/", ".codex/", ".github/", ".githooks/", "tools/", "functions/",
                   ".imagineering/settings/", ".imagineering/holonlib/", ".imagineering/hooks/")
PRIVATE_FILES = {".imagineering/holon", ".imagineering/guard-allow.txt"}

GATE = Path("functions") / "_middleware.js"
GATE_TEMPLATE = Path(__file__).resolve().parent / "site_gate.js"
GATE_MARK = re.compile(r"^// imagineering site gate v(\d+)")
LOGOS = ("logo.svg", "logo.png", "logo.webp", "logo.jpg", "logo.jpeg")

FRONT_MATTER = re.compile(r"\A---\s*\n.*?\n---\s*\n", re.S)
HEADING = re.compile(r"^#\s+(.+?)\s*#*\s*$", re.M)


class SiteError(Exception):
    pass


def is_private(rel, out=OUT):
    """True for a path (from the project root, with /) that is never published."""
    rel = rel.strip("/")
    parts = rel.split("/")
    if PRIVATE_NAMES & set(parts) or rel in PRIVATE_FILES:
        return True
    return any((rel + "/").startswith(folder) for folder in (*PRIVATE_FOLDERS, out.strip("/") + "/"))


def committed(root):
    result = subprocess.run(["git", "-C", str(root), "ls-files", "-z"], capture_output=True)
    if result.returncode:
        raise SiteError("site build needs the project to be a Git repository: only committed files are published")
    return [p for p in result.stdout.decode("utf-8", "replace").split("\0") if p]


def _name(root):
    try:
        _, holon = datafile.read(Path(root) / layout.holon(root))
        return holon[0].get("name") or Path(root).name
    except Exception:  # noqa: BLE001 - a name is only for titles
        return Path(root).name


def _viewer(root):
    return "/" + layout.viewer(root).as_posix()


def _page(title, viewer, body):
    return ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            '<meta name="robots" content="noindex, nofollow">\n'
            f'<title>{title}</title>\n<link rel="stylesheet" href="{viewer}/theme.css">\n'
            f'<script src="{viewer}/holon-pages.js"></script>\n</head>\n<body data-masthead>\n'
            f'<main class="page" id="main">\n{body}\n</main>\n</body>\n</html>\n')


def _listings(out, name, viewer):
    """A plain listing index.html in every folder without one: Cloudflare doesn't list folders, and many
    documents are folders. Returns how many it wrote."""
    count = 0
    for folder in sorted(p for p in out.rglob("*") if p.is_dir()):
        if (folder / "index.html").exists():
            continue
        entries = sorted(folder.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower()))
        rel = folder.relative_to(out).as_posix() + "/"
        items = "\n".join(
            f'<li><a href="{html.escape(_quote(e.name), quote=True)}{"/" if e.is_dir() else ""}">'
            f'{html.escape(e.name)}{"/" if e.is_dir() else ""}</a></li>' for e in entries if e.name != MARKER)
        body = (f'<p class="muted"><a href="../">Up one folder</a></p>\n<h1>{html.escape(rel)}</h1>\n'
                f'<ul>\n{items}\n</ul>')
        (folder / "index.html").write_text(_page(f"{html.escape(rel)} · {html.escape(name)}", viewer, body),
                                           encoding="utf-8")
        count += 1
    return count


def _quote(name):
    from urllib.parse import quote
    return quote(name)


def _render_markdown(out, viewer):
    """Each .md becomes a page in the theme at the same address; its text stays beside it as .md.txt."""
    count = 0
    for md in sorted(out.rglob("*.md")):
        text = md.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")
        body = FRONT_MATTER.sub("", text)
        first = HEADING.search(body)
        title = first.group(1) if first else md.name
        raw = md.name + ".txt"
        md.with_name(raw).write_text(text, encoding="utf-8")
        head = (f'<p class="muted"><a href="./">This folder</a> · <a href="{html.escape(_quote(raw), quote=True)}">'
                f'Plain text</a> · <code>{html.escape(md.relative_to(out).as_posix())}</code></p>')
        md.write_text(_page(html.escape(title), viewer,
                            f'{head}\n<article class="prose">\n{docpage.markdown(body)}\n</article>'),
                      encoding="utf-8")
        count += 1
    return count


def _own_files(out, name, viewer):
    home = f"{viewer}/index.html"
    title = html.escape(name)
    (out / "index.html").write_text(
        '<!doctype html><meta charset="utf-8"><meta name="robots" content="noindex, nofollow">'
        f'<meta http-equiv="refresh" content="0; url={home}"><title>{title}</title>'
        f'<a href="{home}">{title}: dashboard</a>\n', encoding="utf-8")
    # A real 404 page, or Pages answers missing paths with index.html (its single-page-app fallback).
    (out / "404.html").write_text(
        '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="robots" content="noindex, nofollow">'
        f'<title>Not found · {title}</title><link rel="stylesheet" href="{viewer}/theme.css"></head>'
        '<body><main class="page"><p>This file is not part of the published dashboard. '
        f'<a href="{home}">Back to the dashboard</a></p></main></body></html>\n', encoding="utf-8")
    (out / "robots.txt").write_text("User-agent: *\nDisallow: /\n", encoding="utf-8")
    (out / "_headers").write_text("\n".join([
        "/*", "  X-Robots-Tag: noindex, nofollow", "",
        "/*.md", "  Content-Type: text/html; charset=utf-8", "",
        "/*.md.txt", "  Content-Type: text/plain; charset=utf-8", ""]), encoding="utf-8")
    (out / MARKER).write_text("", encoding="utf-8")


def gate_problem(root):
    """(blocking, text): what is wrong with the project's gate, or (False, None) when it is the current one.
    A missing or foreign gate blocks a build; an older one only gets a note."""
    path = Path(root) / GATE
    if not path.is_file():
        return True, (f"there is no password gate ({GATE.as_posix()}), so the site would be public; "
                      "write it with holon.py site gate")
    mine = GATE_MARK.match(path.read_text(encoding="utf-8", errors="replace"))
    theirs = GATE_MARK.match(GATE_TEMPLATE.read_text(encoding="utf-8"))
    if not mine:
        return True, f"{GATE.as_posix()} isn't the Imagineering gate, so the build can't vouch for it"
    if int(mine.group(1)) < int(theirs.group(1)):
        return False, (f"{GATE.as_posix()} is gate v{mine.group(1)}, older than the plugin's v{theirs.group(1)}; "
                       "holon.py site gate --force takes the new one")
    return False, None


def build(root, out=OUT, gate=True, max_files=MAX_FILES, max_bytes=MAX_FILE_BYTES):
    """Write the site into root/out. Returns a summary dict; raises SiteError when it must not be published."""
    root = Path(root).resolve()
    out_rel = Path(out).as_posix().strip("/")
    if not out_rel or out_rel.startswith("..") or "/" in out_rel or out_rel.startswith("."):
        raise SiteError("the output folder must be a plain folder name at the project root, such as site")
    notes = []
    blocking, problem = gate_problem(root)
    if problem and blocking and gate:
        raise SiteError(problem[0].upper() + problem[1:] + ". (--no-gate builds it for a look on this computer only.)")
    if problem:
        notes.append(problem[0].upper() + problem[1:] + ".")
    target = root / out_rel
    if target.exists():  # first, or the own-pages scan below would see the last build
        shutil.rmtree(target)

    sync.write_own_pages(root)
    texts = doctext.write(root)
    made = [".imagineering/pages.js"] + ([Path(texts).relative_to(root).as_posix()] if texts else [])

    files = [p for p in dict.fromkeys(committed(root) + made) if not is_private(p, out_rel)]
    too_big, copied = [], 0
    for rel in files:
        source = root / rel
        if not source.is_file():
            continue  # committed but deleted here, or a submodule
        if source.stat().st_size > max_bytes:
            too_big.append(rel)
            continue
        (target / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target / rel)
        copied += 1
    if too_big:
        raise SiteError(f"files over {max_bytes // (1024 * 1024)} MiB, which Cloudflare Pages refuses:\n  "
                        + "\n  ".join(too_big))
    target.mkdir(exist_ok=True)

    name, viewer = _name(root), _viewer(root)
    pages = _render_markdown(target, viewer)
    listings = _listings(target, name, viewer)
    _own_files(target, name, viewer)

    total = sum(1 for p in target.rglob("*") if p.is_file())
    if total > max_files:
        raise SiteError(f"{total} files, over Cloudflare Pages' {max_files} on the free plan")
    leaked = sorted(p.relative_to(target).as_posix() for p in target.rglob("*")
                    if is_private(p.relative_to(target).as_posix(), out_rel))
    if leaked:
        raise SiteError("private paths in the site: " + ", ".join(leaked))
    return {"out": target, "copied": copied, "markdown": pages, "listings": listings, "total": total,
            "notes": notes}


def _logo(root):
    theme = Path(root) / layout.viewer(root) / "theme"
    found = next((n for n in LOGOS if (theme / n).is_file()), None)
    return f"{_viewer(root)}/theme/{found}" if found else ""


def gate_text(root):
    """The plugin's gate, filled in for this project."""
    root = Path(root)
    name = _name(root)
    try:
        _, holon = datafile.read(root / layout.holon(root))
        short, ident = holon[0].get("short") or "site", holon[0].get("id") or root.name
    except Exception:  # noqa: BLE001
        short, ident = "site", root.name
    cookie = re.sub(r"[^a-z0-9]+", "_", short.lower()).strip("_") + "_gate"
    values = {"__SITE_NAME__": name, "__COOKIE__": cookie, "__SIGNED__": f"imagineering-site-gate-v1:{ident}",
              "__VIEWER__": _viewer(root), "__LOGO__": _logo(root)}
    text = GATE_TEMPLATE.read_text(encoding="utf-8")
    for key, value in values.items():
        text = text.replace(json.dumps(key), json.dumps(value, ensure_ascii=False))
    return text


def write_gate(root, force=False):
    """Write functions/_middleware.js. Returns 'written', 'same' or raises SiteError when one is there."""
    path = Path(root) / GATE
    text = gate_text(root)
    if path.exists():
        if path.read_text(encoding="utf-8", errors="replace") == text:
            return "same"
        if not force:
            raise SiteError(f"{GATE.as_posix()} is already there and differs from the plugin's gate; nothing was "
                            "written. Compare them, then run holon.py site gate --force to replace it.")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return "written"

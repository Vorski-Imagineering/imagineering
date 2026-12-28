"""Guard tests. Every sensitive-looking value is assembled at run time, so this file itself never
contains one and the guard never trips on the plugin's own source."""

import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests.support import TOOLS
import guard

AT = "@"
EMAIL = "christine.m" + AT + "coherence-co.org"
PHONE = "+351 " + "912 345 678"
IBAN = "GB82" + " WEST 1234 5698 7654 32"
CARD = "4111 1111" + " 1111 1111"
PEM = "-----BEGIN " + "RSA PRIVATE KEY-----"
AWS = "AKIA" + "IOSFODNN7EXAMPLE"
GITHUB = "ghp_" + "a" * 36
ANTHROPIC = "sk-ant-" + "api03-" + "x" * 30
SLACK = "xoxb-" + "1234567890-abcdefghij"
GOOGLE = "AIza" + "S" * 35
ASSIGNED = "pass" + "word: hunter2024"
VENDORED_SECRET = 'var a={tok' + 'en:"Zq8vB3xK9mPwL2"}'


def kinds(text):
    return [f.kind for f in guard.scan_text(text)]


class DetectorTest(unittest.TestCase):
    def test_each_detector_fires(self):
        cases = {"email": EMAIL, "phone": "call " + PHONE, "iban": IBAN, "card": CARD, "private key": PEM,
                 "aws key": AWS, "github token": GITHUB, "api key": ANTHROPIC, "slack token": SLACK,
                 "google key": GOOGLE, "secret": ASSIGNED}
        for kind, text in cases.items():
            self.assertIn(kind, kinds(text), text)

    def test_phone_after_a_word(self):
        self.assertIn("phone", kinds("tel: " + "212 555 0199 4"))

    def test_no_false_positives(self):
        quiet = ["2026-12-02", "v1.0.3", "coherence:run/chapter-3", "2026-12-03T10:15:00+00:00",
                 "we added +1 to the plan", "4111 1111 1111 1112", "pass" + "word: <your password>",
                 "token = args.token", "a" + AT + "example.com", "noreply" + AT + "anthropic.com",
                 "git" + AT + "github.com:TheCoherenceCompany/x.git", "ana" + AT + "acme.test",
                 "1234567890123", "Order 20261202 1234", "secret: ${SECRET}", "release 12.04.2026",
                 "+00:00", "id 3575951..747df00", '{"sec' + 'ret": ASSIGNED}', '"github tok' + 'en": GITHUB,']
        for text in quiet:
            self.assertEqual(kinds(text), [], text)

    def test_line_numbers_and_masking(self):
        findings = guard.scan_text("hello\nwrite to " + EMAIL + "\n", "notes.md")
        self.assertEqual((findings[0].path, findings[0].line, findings[0].kind), ("notes.md", 2, "email"))
        self.assertNotIn(EMAIL, findings[0].masked)
        self.assertTrue(findings[0].masked.startswith("chr"))

    def test_allowlist(self):
        self.assertEqual(guard.scan_text(EMAIL, allow=[r"coherence-co\.org$"]), [])
        self.assertEqual(guard.scan_text(EMAIL, "tests/x.md", allow=[r"^tests/"]), [])

    def test_sensitive_file_names(self):
        for name in (".env", ".env.local", "keys/server.pem", "id_rsa", "credentials.json", "settings/contacts.md",
                     "a.p12"):
            self.assertTrue(guard.sensitive_name(name), name)
        for name in ("settings/README.md", ".env.example", "docs/settings.md", "src/environment.py"):
            self.assertFalse(guard.sensitive_name(name), name)

    def test_diff_path_rules(self):
        # #123: Git ends a name with a space with a tab, and quotes names with a quote or backslash.
        cases = {"b/my file.md\t": "my file.md", '"b/v \\"é\\" x.md"\t': 'v "é" x.md', '"b/a\\\\b.md"': "a\\b.md",
                 '"b/Reuni\\303\\243o.md"': "Reunião.md", "b/docs/x.md": "docs/x.md"}
        for header, name in cases.items():
            self.assertEqual(guard._diff_path(header), name, header)

    def test_allow_hint_has_no_tab(self):
        self.assertEqual(guard.allow_hint("vendor/a b.js"), "^" + re.escape("vendor/a b.js") + "$")

    def test_looks_vendored_paths(self):
        for path in ("a/b.min.js", "x.min.css", "vendor/ol.js", "third-party/x.js", "maps_assets/ol.js",
                     "node_modules/a/b.js"):
            self.assertTrue(guard.looks_vendored(path), path)
        for path in ("notes.md", "src/app.js", "vendors.md", "min.js"):
            self.assertFalse(guard.looks_vendored(path), path)


def git(cwd, *args):
    env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
    return subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, env=env)


class StagedTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name)
        git(self.repo, "init", "-q", "-b", "main")
        git(self.repo, "config", "user.name", "T")
        git(self.repo, "config", "user.email", "t" + AT + "example.com")
        (self.repo / "old.md").write_text("contact " + EMAIL + "\n", encoding="utf-8")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "before the guard")

    def tearDown(self):
        self.tmp.cleanup()

    def scan(self):
        return subprocess.run([sys.executable, str(TOOLS / "guard.py"), "scan-staged"], cwd=self.repo,
                              capture_output=True, text=True)

    def test_added_email_refused(self):
        (self.repo / "notes.md").write_text("plain line\nmail " + EMAIL + "\n", encoding="utf-8")
        git(self.repo, "add", "notes.md")
        result = self.scan()
        self.assertEqual(result.returncode, 1)
        self.assertIn("Commit refused", result.stderr)
        self.assertIn("notes.md:2", result.stderr)
        self.assertNotIn(EMAIL, result.stderr)
        self.assertIn("guard-allow.txt", result.stderr)

    def test_file_with_accented_name_is_scanned(self):
        (self.repo / "Reunião.md").write_text("mail " + EMAIL + "\n", encoding="utf-8")
        git(self.repo, "add", "Reunião.md")
        result = self.scan()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn("Reunião.md:1", result.stderr)

    def test_clean_change_passes(self):
        (self.repo / "notes.md").write_text("nothing to see\n", encoding="utf-8")
        git(self.repo, "add", "notes.md")
        self.assertEqual(self.scan().returncode, 0)

    def test_pure_move_passes(self):
        (self.repo / "archive").mkdir()
        git(self.repo, "mv", "old.md", "archive/old.md")
        result = self.scan()
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_settings_file_refused(self):
        (self.repo / "settings").mkdir()
        (self.repo / "settings" / "contacts.md").write_text("- ana: x\n", encoding="utf-8")
        git(self.repo, "add", "-f", "settings/contacts.md")
        result = self.scan()
        self.assertEqual(result.returncode, 1)
        self.assertIn("settings/contacts.md", result.stderr)

    def test_allowlist_file_respected(self):
        (self.repo / ".imagineering").mkdir()
        (self.repo / ".imagineering" / "guard-allow.txt").write_text("# ours\ncoherence-co\\.org$\n", encoding="utf-8")
        (self.repo / "notes.md").write_text(EMAIL + "\n", encoding="utf-8")
        git(self.repo, "add", "notes.md")
        self.assertEqual(self.scan().returncode, 0)

    def stage(self, name, text):
        target = self.repo / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        git(self.repo, "add", "-f", name)

    def test_vendored_file_refusal_gives_the_allow_line(self):
        self.stage("vendor/ol.min.js", VENDORED_SECRET + "\n")
        result = self.scan()
        self.assertEqual(result.returncode, 1)
        self.assertIn("Commit refused", result.stderr)
        self.assertIn("vendor/ol.min.js looks like a vendored or minified library", result.stderr)
        self.assertIn("\n  ^vendor/ol\\.min\\.js$", result.stderr)

    def test_the_suggested_line_lets_only_that_file_through(self):
        self.stage("vendor/ol.min.js", VENDORED_SECRET + "\n")
        result = self.scan()
        self.assertEqual(result.returncode, 1)
        hints = [line[2:] for line in result.stderr.splitlines() if line.startswith("  ^")]
        self.assertEqual(len(hints), 1, result.stderr)
        self.stage(".imagineering/guard-allow.txt", hints[0] + "\n")
        self.assertEqual(self.scan().returncode, 0, self.scan().stderr)
        self.stage("vendor/other.min.js", VENDORED_SECRET + "\n")
        result = self.scan()
        self.assertEqual(result.returncode, 1)
        self.assertIn("vendor/other.min.js", result.stderr)

    def test_long_single_line_gets_the_hint(self):
        self.stage("maps/ol.js", "a" * 700 + ";" + VENDORED_SECRET + ";" + "b" * (1500 - 702 - len(VENDORED_SECRET))
                   + "\n")
        result = self.scan()
        self.assertEqual(result.returncode, 1)
        self.assertIn("maps/ol.js looks like a vendored or minified library", result.stderr)
        self.assertIn("\n  ^maps/ol\\.js$", result.stderr)

    def test_ordinary_file_gets_no_hint(self):
        self.stage("notes.md", "plain line\nmail " + EMAIL + "\n")
        result = self.scan()
        self.assertEqual(result.returncode, 1)
        self.assertNotIn("looks like a vendored", result.stderr)

    def test_settings_file_never_gets_the_hint(self):
        self.stage("vendor/.env", "A=1\n" + VENDORED_SECRET + "\n")
        result = self.scan()
        self.assertEqual(result.returncode, 1)
        self.assertIn("vendor/.env", result.stderr)
        self.assertNotIn("looks like a vendored", result.stderr)
        self.assertNotIn("  ^", result.stderr)

    def test_hint_for_a_path_with_a_space_and_an_accent_works_when_pasted(self):
        # Git ends a '+++ b/<name>' header with a tab when the name has a space.
        self.stage("vendor/mapa ação.min.js", VENDORED_SECRET + "\n")
        result = self.scan()
        self.assertEqual(result.returncode, 1)
        self.assertIn("vendor/mapa ação.min.js looks like a vendored or minified library", result.stderr)
        hints = [line[2:] for line in result.stderr.splitlines() if line.startswith("  ^")]
        self.assertEqual(len(hints), 1, result.stderr)
        self.assertNotIn("\t", hints[0])
        self.stage(".imagineering/guard-allow.txt", hints[0] + "\n")
        result = self.scan()
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_quoted_vendored_name_still_gets_a_working_hint(self):
        self.stage('vendor/my "lib".min.js', VENDORED_SECRET + "\n")
        result = self.scan()
        self.assertEqual(result.returncode, 1)
        hints = [line[2:] for line in result.stderr.splitlines() if line.startswith("  ^")]
        self.assertEqual(len(hints), 1, result.stderr)
        self.stage(".imagineering/guard-allow.txt", hints[0] + "\n")
        result = self.scan()
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_key_file_with_a_space_never_gets_the_hint(self):
        for name in ("vendor/certs/server key.pem", 'vendor/my "x".pem', 'vendor/my "x" é.pem', 'vendor/a"b"é.pem'):
            self.stage(name, PEM + "\n")
            result = self.scan()
            self.assertEqual(result.returncode, 1)
            self.assertNotIn("looks like a vendored", result.stderr, name)
            git(self.repo, "rm", "-q", "--cached", name)

    def test_a_saved_web_page_gets_the_text_copy_line(self):
        # #65: saved research pages were refused with only the allow-list hint.
        self.stage("research/source.html", "<p>Call " + PHONE + "</p>\n")
        result = self.scan()
        self.assertEqual(result.returncode, 1)
        self.assertIn("A saved web page?", result.stderr)
        self.assertIn("guard-allow.txt", result.stderr)
        self.stage("notes.md", "mail " + EMAIL + "\n")
        git(self.repo, "rm", "-q", "--cached", "research/source.html")
        result = self.scan()
        self.assertEqual(result.returncode, 1)
        self.assertNotIn("A saved web page?", result.stderr)

    def allow(self, *patterns):
        (self.repo / ".imagineering").mkdir(exist_ok=True)
        (self.repo / ".imagineering" / "guard-allow.txt").write_text("".join(p + "\n" for p in patterns),
                                                                     encoding="utf-8")

    def test_text_after_a_control_character_is_scanned(self):
        # #123: the diff was split on these too, so what came after one lost its '+' and was never scanned.
        for sep in ("\x0b", "\x0c", "\x1c", "\x1d", "\x1e", "\x85", "\u2028", "\u2029", "\r"):
            target = self.repo / "a.md"
            target.write_bytes(("ok\nx" + sep + ASSIGNED + "\n").encode("utf-8"))
            git(self.repo, "add", "a.md")
            result = self.scan()
            self.assertEqual(result.returncode, 1, repr(sep))
            self.assertIn("a.md:2", result.stderr, repr(sep))
            self.assertIn("secret", result.stderr, repr(sep))
            git(self.repo, "rm", "-q", "--cached", "a.md")

    def test_text_before_a_control_character_still_scanned(self):
        (self.repo / "a.md").write_bytes((ASSIGNED + "\x0cx\n").encode("utf-8"))
        git(self.repo, "add", "a.md")
        result = self.scan()
        self.assertEqual(result.returncode, 1)
        self.assertIn("a.md:1", result.stderr)

    def test_windows_line_endings_scan_as_before(self):
        (self.repo / "a.md").write_bytes(("plain\r\nmail " + EMAIL + "\r\n").encode("utf-8"))
        git(self.repo, "add", "a.md")
        result = self.scan()
        self.assertEqual(result.returncode, 1)
        self.assertIn("a.md:2", result.stderr)
        (self.repo / "a.md").write_bytes(b"nothing\r\nto see\r\n")
        git(self.repo, "add", "a.md")
        self.assertEqual(self.scan().returncode, 0, self.scan().stderr)

    def test_allow_line_for_a_name_with_a_space_matches(self):
        self.stage("my notes.md", ASSIGNED + "\n")
        result = self.scan()
        self.assertEqual(result.returncode, 1)
        self.assertIn("my notes.md:1", result.stderr)
        self.assertNotIn("\t", result.stderr)
        self.allow(r"^my notes\.md$")
        self.assertEqual(self.scan().returncode, 0, self.scan().stderr)

    def test_allow_line_for_a_quoted_accented_name_matches(self):
        for name in ('ata "ação".md', 'x "€".md', "a\\b c.md"):
            self.allow()
            self.stage(name, ASSIGNED + "\n")
            result = self.scan()
            self.assertEqual(result.returncode, 1, name)
            self.assertIn("  " + name + ":1", result.stderr, name)
            self.allow("^" + re.escape(name) + "$")
            self.assertEqual(self.scan().returncode, 0, name)
            git(self.repo, "rm", "-q", "--cached", name)

    def test_mnemonic_prefix_does_not_change_paths(self):
        git(self.repo, "config", "diff.mnemonicPrefix", "true")
        self.stage("docs/n.md", ASSIGNED + "\n")
        result = self.scan()
        self.assertEqual(result.returncode, 1)
        self.assertIn("  docs/n.md:1", result.stderr)
        self.assertNotIn("i/docs", result.stderr)
        self.allow("^docs/")
        self.assertEqual(self.scan().returncode, 0, self.scan().stderr)

    def test_no_prefix_does_not_change_paths(self):
        git(self.repo, "config", "diff.noprefix", "true")
        self.stage("b/n.md", ASSIGNED + "\n")
        result = self.scan()
        self.assertEqual(result.returncode, 1)
        self.assertIn("  b/n.md:1", result.stderr)
        self.allow(r"^b/n\.md$")
        self.assertEqual(self.scan().returncode, 0, self.scan().stderr)

    def test_an_old_hint_line_with_a_tab_still_matches(self):
        self.stage("vendor/mapa ação.min.js", VENDORED_SECRET + "\n")
        self.allow(r"^vendor/mapa\ ação\.min\.js\t?$")
        self.assertEqual(self.scan().returncode, 0, self.scan().stderr)

    def stage_bytes(self, name, data):
        (self.repo / name).write_bytes(data)
        git(self.repo, "add", "-f", "--", ":(literal)" + name)

    def converter(self, command, files="*.md"):
        git(self.repo, "config", "diff.conv.textconv", command)
        self.stage(".gitattributes", files + " diff=conv\n")

    def test_an_added_line_starting_with_plus_plus_is_not_a_file_header(self):
        # #144: in the diff it reads '+++ tests/x', so what followed was judged as that file's.
        self.allow("^tests/")
        self.stage("a.md", "++ tests/x\n" + ASSIGNED + "\n")
        result = self.scan()
        self.assertEqual(result.returncode, 1)
        self.assertIn("  a.md:2  secret", result.stderr)

    def test_a_secret_on_a_plus_plus_line_is_scanned(self):
        self.stage("a.md", "++ " + ASSIGNED + "\n")
        result = self.scan()
        self.assertEqual(result.returncode, 1)
        self.assertIn("  a.md:1  secret", result.stderr)

    def test_an_external_diff_program_does_not_hide_lines(self):
        git(self.repo, "config", "diff.external", "true")
        self.stage("a.md", ASSIGNED + "\n")
        result = self.scan()
        self.assertEqual(result.returncode, 1)
        self.assertIn("  a.md:1  secret", result.stderr)

    def test_a_text_file_marked_binary_is_scanned(self):
        for mark in ("-diff", "binary"):
            self.stage(".gitattributes", "* " + mark + "\n")
            for name in ("notes.md", "my notes.md", 'ata "ação".md', "a[1].md", "1:x.md"):
                with self.subTest(mark=mark, name=name):
                    self.allow()
                    self.stage_bytes(name, (ASSIGNED + "\n").encode("utf-8"))
                    result = self.scan()
                    self.assertEqual(result.returncode, 1)
                    self.assertIn("  " + name + ":1  secret", result.stderr)
                    self.allow("^" + re.escape(name) + "$")
                    self.assertEqual(self.scan().returncode, 0, self.scan().stderr)
                    git(self.repo, "rm", "-q", "--cached", "--", ":(literal)" + name)

    def test_a_marked_file_is_scanned_for_added_lines_only(self):
        body = ASSIGNED + "\n" + "".join("line %d\n" % n for n in range(20))
        self.stage(".gitattributes", "*.md -diff\n")
        self.stage("a.md", body)
        git(self.repo, "commit", "-qm", "already there")
        self.stage("a.md", body + "clean\n")
        self.assertEqual(self.scan().returncode, 0, self.scan().stderr)
        git(self.repo, "mv", "a.md", 'b "é" x.md')
        self.stage('b "é" x.md', body + "clean\nclean too\n")
        self.assertEqual(self.scan().returncode, 0, self.scan().stderr)
        self.stage('b "é" x.md', body + "mail " + EMAIL + "\n")
        result = self.scan()
        self.assertEqual(result.returncode, 1)
        self.assertIn('  b "é" x.md:22  email', result.stderr)
        self.assertNotIn("secret", result.stderr)
        git(self.repo, "rm", "-qf", 'b "é" x.md')
        self.assertEqual(self.scan().returncode, 0, self.scan().stderr)

    def test_a_binary_file_replaced_by_text_is_scanned(self):
        self.stage_bytes("a.md", b"x\0\xff\n")
        git(self.repo, "commit", "-qm", "binary")
        self.stage("a.md", ASSIGNED + "\n")
        result = self.scan()
        self.assertEqual(result.returncode, 1)
        self.assertIn("  a.md:1  secret", result.stderr)

    def test_a_converter_does_not_hide_lines(self):
        self.converter("sed -e /hunter/d")
        self.stage("a.md", "plain\n" + ASSIGNED + "\n")
        result = self.scan()
        self.assertEqual(result.returncode, 1)
        self.assertIn("  a.md:2  secret", result.stderr)

    def test_what_a_converter_shows_is_still_scanned(self):
        # Reading only the raw file would let this through: Git shows a file with a NUL byte as binary.
        self.converter("tr -d '\\000' <", "*.doc")
        self.stage_bytes("a.doc", b"x\0y\n" + ASSIGNED.encode() + b"\n")
        result = self.scan()
        self.assertEqual(result.returncode, 1)
        self.assertIn("  a.doc:2  secret", result.stderr)

    def test_real_binary_files_still_commit(self):
        self.stage_bytes("a.png", b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR\xff\xfe\n")
        self.assertEqual(self.scan().returncode, 0, self.scan().stderr)
        self.stage(".gitattributes", "*.png binary\n*.pdf binary\n")
        self.stage_bytes("b.pdf", b"%PDF-1.4\n\xe2\xe3\xcf\xd3\n")
        self.assertEqual(self.scan().returncode, 0, self.scan().stderr)
        self.converter("true", "*.pdf")
        self.assertEqual(self.scan().returncode, 0, self.scan().stderr)

    def test_a_real_pdf_commits_whatever_it_holds(self):
        # Many PDFs have no NUL byte early on, or none at all, and hold contact links in plain text.
        link = b"%PDF-1.4\n\xe2\xe3\xcf\xd3\n/URI(mailto:" + EMAIL.encode() + b")\n"
        self.stage(".gitattributes", "* binary\n")
        self.stage_bytes("none.pdf", link)
        self.stage_bytes("mark first.pdf", b"\xef\xbb\xbf\r\n" + link)
        self.stage_bytes("late.bin", link[5:] + b"x" * 9000 + b"\0\n")
        self.assertEqual(self.scan().returncode, 0, self.scan().stderr)

    def test_a_marked_file_that_becomes_a_folder_leaves_its_binaries_unread(self):
        body = "".join("line %d\n" % n for n in range(20))
        self.stage(".gitattributes", "data* -diff\n")
        self.stage("data", body)
        git(self.repo, "commit", "-qm", "a file")
        git(self.repo, "rm", "-q", "data")
        self.stage("data/data.txt", body + "clean\n")
        self.stage_bytes("data/p.png", b"\0\n" + ASSIGNED.encode() + b"\n")
        self.assertEqual(self.scan().returncode, 0, self.scan().stderr)

    def test_a_marked_file_with_a_decomposed_accent_is_scanned(self):
        # Git on a Mac recomposes names it is given, so such a name handed back to it matches nothing.
        name = "ac\u0327a\u0303o.md"
        self.stage("a.md", ASSIGNED + "\n")
        blob = subprocess.run(["git", "-C", str(self.repo), "rev-parse", ":a.md"], capture_output=True, text=True,
                              check=True).stdout.strip()
        git(self.repo, "rm", "-q", "--cached", "a.md")
        git(self.repo, "-c", "core.precomposeunicode=false", "update-index", "--add", "--cacheinfo",
            "100644," + blob + "," + name)
        git(self.repo, "config", "core.precomposeunicode", "true")
        self.stage(".gitattributes", "*.md -diff\n")
        result = self.scan()
        self.assertEqual(result.returncode, 1)
        self.assertIn("  " + name + ":1  secret", result.stderr)

    def test_a_marked_accented_file_is_scanned_when_python_does_not_read_utf_8(self):
        self.stage(".gitattributes", "*.md -diff\n")
        self.stage("notação.md", ASSIGNED + "\n")
        env = dict(os.environ, PYTHONUTF8="0", LC_ALL="en_US.ISO8859-1")
        result = subprocess.run([sys.executable, str(TOOLS / "guard.py"), "scan-staged"], cwd=self.repo, env=env,
                                capture_output=True)
        self.assertEqual(result.returncode, 1)
        self.assertIn(b"Commit refused: 1 possible", result.stderr)

    def test_a_finding_is_reported_once_with_a_converter(self):
        self.converter("awk 'BEGIN { print \"title\" } 1'")
        self.stage("a.md", "plain\n" + ASSIGNED + "\n")
        result = self.scan()
        self.assertEqual(result.returncode, 1)
        self.assertIn("1 possible sensitive item(s)", result.stderr)
        self.assertIn("  a.md:2  secret", result.stderr)

    def commit_link(self, name, target):
        (self.repo / name).symlink_to(target)
        git(self.repo, "add", "-f", name)
        git(self.repo, "commit", "-qm", "a link")

    def replace(self, name, data):
        (self.repo / name).unlink()
        self.stage_bytes(name, data)
        changed = git(self.repo, "diff", "--cached", "--name-status", "--", name).stdout
        self.assertEqual(changed, "T\t" + name + "\n")

    def test_a_file_that_replaces_a_link_is_scanned(self):
        # #153: Git calls this a change of type, which the guard never asked for.
        self.commit_link("notes.md", "old.md")
        self.replace("notes.md", ("plain\nmail " + EMAIL + "\n").encode())
        result = self.scan()
        self.assertEqual(result.returncode, 1)
        self.assertIn("  notes.md:2  email", result.stderr)
        self.assertIn("1 possible sensitive item(s)", result.stderr)

    def test_a_marked_file_that_replaces_a_link_is_scanned(self):
        # Compared with the link's target, this file would have no added line.
        self.stage(".gitattributes", "*.md -diff\n")
        self.commit_link("notes.md", EMAIL)
        self.replace("notes.md", EMAIL.encode())
        result = self.scan()
        self.assertEqual(result.returncode, 1)
        self.assertIn("  notes.md:1  email", result.stderr)

    def test_a_settings_file_that_replaces_a_link_is_refused_by_name(self):
        self.commit_link(".env", "old.md")
        self.replace(".env", b"A=1\n")
        result = self.scan()
        self.assertEqual(result.returncode, 1)
        self.assertIn("  .env  file that holds secrets", result.stderr)

    def test_what_a_converter_shows_of_a_file_that_replaces_a_link_is_scanned(self):
        self.converter("tr -d '\\000' <", "*.doc")
        self.commit_link("a.doc", "old.md")
        self.replace("a.doc", b"x\0y\n" + ASSIGNED.encode() + b"\n")
        result = self.scan()
        self.assertEqual(result.returncode, 1)
        self.assertIn("  a.doc:2  secret", result.stderr)

    def test_a_file_that_replaces_a_link_is_read_no_less_than_a_new_file(self):
        # Each of these is refused in a new file; the review of #153 found each could pass in a replaced link.
        late = b"x" * 9000 + b"\0\n"
        cases = {"a real binary the converter hides a line of": ("sed -e /hunter/d", ASSIGNED.encode() + b"\n" + late),
                 "a converted line that looks like a file header": ("tr -d '\\000' <",
                                                                    b"x\0\n++ added\n" + ASSIGNED.encode() + b"\n")}
        for case, (command, data) in cases.items():
            with self.subTest(case):
                self.converter(command, "*.doc")
                self.stage_bytes("new.doc", data)
                self.assertEqual(self.scan().returncode, 1)
                git(self.repo, "rm", "-qf", "new.doc")
                self.commit_link("a.doc", "old.md")
                self.replace("a.doc", data)
                self.assertEqual(self.scan().returncode, 1)
                (self.repo / ".gitattributes").unlink()  # still staged, so Git still uses it
                self.assertEqual(self.scan().returncode, 1)
                git(self.repo, "rm", "-qf", "a.doc")
                git(self.repo, "commit", "-qm", "gone")

    def test_a_diff_program_that_names_the_file_its_own_way_hides_nothing_in_a_replaced_link(self):
        script = self.repo / "show.sh"
        script.write_text("#!/bin/sh\necho '--- /dev/fd/1'\necho '+++ /dev/fd/2'\necho '@@ -0,0 +1 @@'\n"
                          "tr -d '\\000' < \"$5\" | sed 's/^/+/'\n", encoding="utf-8")
        script.chmod(0o755)
        git(self.repo, "config", "diff.own.command", "./show.sh")
        self.stage(".gitattributes", "*.doc diff=own\n")
        self.commit_link("a.doc", "old.md")
        self.replace("a.doc", b"\0" + ASSIGNED.encode() + b"\n")
        result = self.scan()
        self.assertEqual(result.returncode, 1)
        self.assertIn("secret", result.stderr)

    def test_a_replaced_link_does_not_bring_in_other_changes_of_type(self):
        # The converter fails on the file that became a link, which commits when it is alone.
        self.converter("false", "*.doc")
        self.stage(".gitattributes", "")
        self.stage("a.doc", "plain\n")
        self.commit_link("notes.md", "old.md")
        self.stage(".gitattributes", "*.doc diff=conv\n")
        (self.repo / "a.doc").unlink()
        (self.repo / "a.doc").symlink_to("old.md")
        git(self.repo, "add", "a.doc")
        self.assertEqual(self.scan().returncode, 0, self.scan().stderr)
        self.replace("notes.md", b"clean\n")
        self.assertEqual(self.scan().returncode, 0, self.scan().stderr)

    def test_a_clean_file_that_replaces_a_link_commits(self):
        self.commit_link("notes.md", "old.md")
        for data in (b"nothing to see\n", b"caf\xe9 in Latin-1\n", b"x\0\xff\n" + ASSIGNED.encode()):
            self.replace("notes.md", data)
            self.assertEqual(self.scan().returncode, 0, self.scan().stderr)
            self.stage(".gitattributes", "* -diff\n")
            self.assertEqual(self.scan().returncode, 0, self.scan().stderr)
            git(self.repo, "rm", "-qf", ".gitattributes")

    def test_other_changes_of_type_still_commit(self):
        (self.repo / "plain.md").write_text("plain\n", encoding="utf-8")
        (self.repo / "a.bin").write_bytes(b"x\0\xff\n")
        (self.repo / "notes.md").symlink_to("old.md")
        commit = "1" * 40  # a submodule's commit is not in this repository
        git(self.repo, "add", "plain.md", "a.bin", "notes.md")
        git(self.repo, "update-index", "--add", "--cacheinfo", "160000," + commit + ",sub")
        git(self.repo, "commit", "-qm", "one of each")
        (self.repo / "plain.md").unlink()
        (self.repo / "plain.md").symlink_to("old.md")
        git(self.repo, "add", "plain.md")
        git(self.repo, "update-index", "--cacheinfo", "160000," + commit + ",a.bin")
        git(self.repo, "update-index", "--force-remove", "sub")
        self.stage("sub", "clean\n")
        self.assertEqual(git(self.repo, "diff", "--cached", "--name-status").stdout, "T\ta.bin\nT\tplain.md\nT\tsub\n")
        for with_a_replaced_link in (False, True):
            if with_a_replaced_link:
                self.replace("notes.md", b"clean\n")
            self.assertEqual(self.scan().returncode, 0, self.scan().stderr)
            self.stage(".gitattributes", "* -diff\n")
            self.assertEqual(self.scan().returncode, 0, self.scan().stderr)
            git(self.repo, "rm", "-qf", ".gitattributes")

    def commit_submodule(self, name):
        # A submodule's commit is not in this repository.
        git(self.repo, "update-index", "--add", "--cacheinfo", "160000," + "1" * 40 + "," + name)
        git(self.repo, "commit", "-qm", "a submodule")

    def replace_with_link(self, name, target):
        (self.repo / name).unlink()
        (self.repo / name).symlink_to(target)
        git(self.repo, "add", "-f", name)
        self.assert_type_changed(name)

    def replace_submodule(self, name, data):
        git(self.repo, "update-index", "--force-remove", name)
        self.stage_bytes(name, data)
        self.assert_type_changed(name)

    def assert_type_changed(self, name):
        changed = git(self.repo, "diff", "--cached", "--name-status", "--", name).stdout
        self.assertEqual(changed, "T\t" + name + "\n")

    def assert_refused_once_at(self, where):
        result = self.scan()
        self.assertEqual(result.returncode, 1)
        self.assertIn("  " + where + "  email", result.stderr)
        self.assertIn("1 possible sensitive item(s)", result.stderr)

    def test_a_link_that_replaces_a_file_is_scanned(self):
        # #157: a new link with this target was refused, and one that replaced a file was not read.
        for name, before in (("a.md", "plain\n"), ("b.md", EMAIL)):  # the second holds the very text of the target
            with self.subTest(name):
                (self.repo / name).write_text(before, encoding="utf-8")
                git(self.repo, "add", name)
                git(self.repo, "commit", "-qm", "a file")
                self.replace_with_link(name, EMAIL)
                self.assert_refused_once_at(name + ":1")
                self.stage(".gitattributes", "* -diff\n")
                self.assert_refused_once_at(name + ":1")
                git(self.repo, "rm", "-qf", ".gitattributes")
                git(self.repo, "commit", "-qm", "a link")

    def test_a_file_that_replaces_a_submodule_is_scanned(self):
        self.commit_submodule("sub")
        self.replace_submodule("sub", ("plain\nmail " + EMAIL + "\n").encode())
        self.assert_refused_once_at("sub:2")
        self.stage(".gitattributes", "* -diff\n")
        self.assert_refused_once_at("sub:2")

    def test_a_settings_name_that_replaces_another_type_is_refused(self):
        (self.repo / ".env").write_text("A=1\n", encoding="utf-8")
        git(self.repo, "add", "-f", ".env")
        git(self.repo, "commit", "-qm", "a file")
        self.commit_submodule("sub/.env")
        self.replace_with_link(".env", "old.md")
        result = self.scan()
        self.assertEqual(result.returncode, 1)
        self.assertIn("  .env  file that holds secrets", result.stderr)
        git(self.repo, "commit", "-qm", "a link")
        (self.repo / "sub").mkdir()
        self.replace_submodule("sub/.env", b"A=1\n")
        result = self.scan()
        self.assertEqual(result.returncode, 1)
        self.assertIn("  sub/.env  file that holds secrets", result.stderr)

    def test_a_clean_link_that_replaces_a_file_commits(self):
        self.replace_with_link("old.md", "new.md")  # the file held an email address, which is only taken away
        self.assertEqual(self.scan().returncode, 0, self.scan().stderr)
        self.stage(".gitattributes", "* -diff\n")
        self.assertEqual(self.scan().returncode, 0, self.scan().stderr)

    def test_a_clean_file_that_replaces_a_submodule_commits(self):
        self.commit_submodule("sub")
        for data in (b"nothing to see\n", b"caf\xe9 in Latin-1\n", b"x\0\xff\n" + ASSIGNED.encode()):
            with self.subTest(data[:4]):
                self.replace_submodule("sub", data)
                self.assertEqual(self.scan().returncode, 0, self.scan().stderr)
                self.stage(".gitattributes", "* -diff\n")
                self.assertEqual(self.scan().returncode, 0, self.scan().stderr)
                git(self.repo, "rm", "-qf", ".gitattributes")

    def test_scan_all_reports_but_passes(self):
        result = subprocess.run([sys.executable, str(TOOLS / "guard.py"), "scan-all"], cwd=self.repo,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0)
        self.assertIn("old.md:1", result.stdout)
        self.assertIn("email", result.stdout)


class TextCommandTest(unittest.TestCase):
    def test_scan_text_exit_codes(self):
        run = lambda text: subprocess.run([sys.executable, str(TOOLS / "guard.py"), "scan-text"], input=text,
                                          capture_output=True, text=True).returncode
        self.assertEqual(run("all fine"), 0)
        self.assertEqual(run("mail " + EMAIL), 1)


if __name__ == "__main__":
    unittest.main()

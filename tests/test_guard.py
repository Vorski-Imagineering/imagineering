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

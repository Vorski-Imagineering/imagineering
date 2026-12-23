"""holon.py site build and site gate: the dashboard as a website behind a shared password."""

import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests.support import PLUGIN, cli
from holonlib import site, sync

ENV = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", IMAGINEERING_PLUGIN=str(PLUGIN))


def git(cwd, *args):
    return subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, env=ENV, check=True)


class SiteTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        git(self.root, "init", "-q", "-b", "main")
        code, _, err = cli(self.root, "init", "--name", "Demo & Co", "--short", "demo", "--kind", "project",
                           "--plugin", str(PLUGIN), "--why", "start")
        self.assertEqual(code, 0, err)
        self.write("Documents/notes.md", "# Notes <b>\n\nSee [the plan](plan.md).\n")
        self.write("Documents/plan.md", "---\ntitle: x\n---\nNo heading here.\n")
        self.write("Documents/Folder doc/part.txt", "a part\n")
        self.write("Research/index.html", "<!doctype html><title>Research</title>\n")
        for private in ("CLAUDE.md", "AGENTS.md", ".claude/settings.json", ".agents/x.md", ".codex/c.toml",
                        ".github/workflows/x.yml", ".githooks/pre-commit", "tools/build.py",
                        "Documents/sub/CLAUDE.md", "Documents/__pycache__/x.pyc", ".imagineering/guard-allow.txt"):
            self.write(private, "private\n")
        self.assertEqual(cli(self.root, "site", "gate", "--why", "test")[0], 0)
        git(self.root, "add", "-A", "-f")
        self.write("Documents/uncommitted.md", "# Not committed\n")

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, rel, text):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def build(self, *args):
        return cli(self.root, "site", "build", *args)

    def published(self):
        out = self.root / "site"
        return {p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file()}

    def test_nothing_private_or_uncommitted_is_published(self):
        code, out, err = self.build()
        self.assertEqual(code, 0, err)
        files = self.published()
        self.assertIn("Documents/notes.md", files)
        self.assertIn(".imagineering/data/holon.js", files)
        self.assertIn(".imagineering/pages.js", files)
        for rel in files:
            self.assertFalse(site.is_private(rel), rel)
        for gone in ("CLAUDE.md", "AGENTS.md", ".gitignore", "tools/build.py", "functions/_middleware.js",
                     "Documents/sub/CLAUDE.md", ".imagineering/holon", ".imagineering/guard-allow.txt",
                     "Documents/uncommitted.md"):
            self.assertNotIn(gone, files)
        self.assertFalse([f for f in files if f.startswith((".claude/", ".agents/", ".codex/", ".github/",
                                                            ".githooks/", ".imagineering/hooks/",
                                                            ".imagineering/settings/"))], files)
        self.assertFalse([f for f in files if "__pycache__" in f], files)

    def test_private_list(self):
        for rel in ("CLAUDE.md", "a/b/AGENTS.md", ".imagineering/settings/me.md", ".imagineering/holon",
                    "tools/x", "functions/_middleware.js", "site/index.html", "x/__pycache__/y.pyc"):
            self.assertTrue(site.is_private(rel), rel)
        for rel in ("Documents/a.md", ".imagineering/data/holon.js", ".imagineering/viewer/index.html",
                    "toolsets/a.md", "Dashboard.html", ".imagineering/holonish.md"):
            self.assertFalse(site.is_private(rel), rel)
        self.assertTrue(site.is_private("public/a.html", out="public"))

    def test_folders_get_listings_and_keep_their_own_index(self):
        self.assertEqual(self.build()[0], 0)
        out = self.root / "site"
        listing = (out / "Documents" / "Folder doc" / "index.html").read_text(encoding="utf-8")
        self.assertIn('href="part.txt"', listing)
        self.assertIn("data-masthead", listing)
        self.assertIn("Demo &amp; Co", listing)
        self.assertIn('href="Folder%20doc/"', (out / "Documents" / "index.html").read_text(encoding="utf-8"))
        self.assertEqual((out / "Research" / "index.html").read_text(encoding="utf-8"),
                         "<!doctype html><title>Research</title>\n")

    def test_markdown_becomes_a_page_with_its_text_beside_it(self):
        self.assertEqual(self.build()[0], 0)
        out = self.root / "site" / "Documents"
        page = (out / "notes.md").read_text(encoding="utf-8")
        self.assertIn("<body data-masthead>", page)
        self.assertIn("<title>Notes &lt;b&gt;</title>", page)
        self.assertNotIn("<b>", page)
        self.assertIn('href="plan.md"', page)
        self.assertIn('href="notes.md.txt"', page)
        self.assertIn("/.imagineering/viewer/holon-pages.js", page)
        self.assertEqual((out / "notes.md.txt").read_text(encoding="utf-8"),
                         "# Notes <b>\n\nSee [the plan](plan.md).\n")
        self.assertIn("<title>plan.md</title>", (out / "plan.md").read_text(encoding="utf-8"))

    def test_the_site_files(self):
        self.assertEqual(self.build()[0], 0)
        out = self.root / "site"
        self.assertIn("url=/.imagineering/viewer/index.html", (out / "index.html").read_text(encoding="utf-8"))
        self.assertIn("not part of the published dashboard", (out / "404.html").read_text(encoding="utf-8"))
        self.assertEqual((out / "robots.txt").read_text(encoding="utf-8"), "User-agent: *\nDisallow: /\n")
        headers = (out / "_headers").read_text(encoding="utf-8")
        self.assertIn("X-Robots-Tag: noindex, nofollow", headers)
        self.assertIn("/*.md\n  Content-Type: text/html", headers)
        self.assertIn("/*.md.txt\n  Content-Type: text/plain", headers)

    def test_limits_fail_the_build(self):
        with self.assertRaisesRegex(site.SiteError, "Documents/notes.md"):
            site.build(self.root, max_bytes=10)
        with self.assertRaisesRegex(site.SiteError, "over Cloudflare Pages' 5"):
            site.build(self.root, max_files=5)
        code, _, err = cli(self.root, "site", "build", "--out", "../elsewhere")
        self.assertNotEqual(code, 0)

    def test_no_gate_no_build(self):
        (self.root / "functions" / "_middleware.js").unlink()
        code, _, err = self.build()
        self.assertNotEqual(code, 0)
        self.assertIn("would be public", err)
        self.assertFalse((self.root / "site").exists())
        self.assertEqual(self.build("--no-gate")[0], 0)

    def test_an_older_gate_only_gets_a_note(self):
        gate = self.root / "functions" / "_middleware.js"
        gate.write_text(gate.read_text(encoding="utf-8").replace("site gate v1", "site gate v0", 1), encoding="utf-8")
        code, out, err = self.build()
        self.assertEqual(code, 0, err)
        self.assertIn("older than the plugin's", out)

    def test_a_local_build_is_not_listed_as_the_projects_own_pages(self):
        self.write("Documents/own.html", "<!doctype html><title>Own</title><body data-masthead></body>\n")
        git(self.root, "add", "Documents/own.html")
        self.assertEqual(self.build()[0], 0)
        self.assertEqual(self.build()[0], 0)  # the second build scans with the first one's site/ there
        paths = [p["path"] for p in sync.own_pages(self.root)]
        self.assertIn("Documents/own.html", paths)
        self.assertFalse([p for p in paths if p.startswith("site/")], paths)
        own = (self.root / "site" / ".imagineering" / "pages.js").read_text(encoding="utf-8")
        self.assertNotIn("site/", own)

    def assert_filled_in(self, text):
        """No placeholder is left, by its shape: the gate carries the folder's name, which may have __ in it."""
        self.assertNotRegex(text, r"__[A-Z][A-Z0-9_]*__")

    def test_a_folder_name_is_not_taken_for_a_placeholder(self):
        folder = self.root / "tmpa__b__c"
        folder.mkdir()
        text = site.gate_text(folder)
        self.assertIn("tmpa__b__c", text)
        self.assert_filled_in(text)
        placeholders = re.findall(r'"(__\w+__)"', site.GATE_TEMPLATE.read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(placeholders), 5)
        for left in placeholders:
            with self.subTest(left), self.assertRaises(AssertionError):
                self.assert_filled_in(text.replace("tmpa__b__c", left))

    def test_the_gate_is_filled_in_and_kept(self):
        text = (self.root / "functions" / "_middleware.js").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("// imagineering site gate v1"))
        self.assert_filled_in(text)
        self.assertIn('const SITE_NAME = "Demo & Co";', text)
        self.assertIn('const COOKIE = "demo_gate";', text)
        self.assertIn('const SIGNED = "imagineering-site-gate-v1:', text)
        self.assertIn('const LOGO = "";', text)
        self.assertEqual(cli(self.root, "site", "gate")[0], 0)  # the same gate again changes nothing
        (self.root / "functions" / "_middleware.js").write_text("// mine\n", encoding="utf-8")
        code, _, err = cli(self.root, "site", "gate")
        self.assertNotEqual(code, 0)
        self.assertIn("already there", err)
        self.assertEqual(cli(self.root, "site", "gate", "--force")[0], 0)

    def test_the_gate_shows_the_themes_logo(self):
        self.write(".imagineering/viewer/theme/logo.png", "png")
        self.assertIn('const LOGO = "/.imagineering/viewer/theme/logo.png";', site.gate_text(self.root))

    def test_the_guard_passes_the_gate(self):
        result = subprocess.run([sys.executable, str(PLUGIN / "tools" / "guard.py"), "scan-all", "--strict",
                                 "functions/_middleware.js"],
                                capture_output=True, text=True, cwd=self.root, env=ENV)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


class ShimFetchTest(unittest.TestCase):
    """On a build machine with no plugin installed, the shim fetches the release the project pins."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "project"
        (self.root / ".imagineering").mkdir(parents=True)
        (self.root / ".imagineering" / "holon").write_bytes((PLUGIN / "project" / "holon").read_bytes())
        self.home = Path(self.tmp.name) / "home"
        self.home.mkdir()
        self.env = dict(ENV, CLAUDE_CONFIG_DIR=str(self.home), CODEX_HOME=str(self.home))
        self.env.pop("IMAGINEERING_PLUGIN")
        self.env.pop("CF_PAGES", None)
        self.env.pop("IMAGINEERING_FETCH", None)

    def tearDown(self):
        self.tmp.cleanup()

    def pin(self, sha):
        (self.root / ".imagineering" / "release.json").write_text(json.dumps({"sha": sha}), encoding="utf-8")

    def where(self, **extra):
        return subprocess.run([sys.executable, str(self.root / ".imagineering" / "holon"), "where"],
                              capture_output=True, text=True, cwd=self.root, env=dict(self.env, **extra))

    def test_not_on_a_persons_computer(self):
        self.pin("0" * 40)
        result = self.where()
        self.assertEqual(result.returncode, 3)
        self.assertIn("isn't installed", result.stderr)

    def test_on_cloudflare_it_fetches_the_pinned_release(self):
        sha = git(PLUGIN, "rev-parse", "HEAD").stdout.strip()
        self.pin(sha)
        result = self.where(CF_PAGES="1", IMAGINEERING_REPOSITORY=PLUGIN.as_uri())
        self.assertEqual(result.returncode, 0, result.stderr)
        fetched = Path(result.stdout.strip())
        try:
            self.assertIn(sha[:7], result.stderr)
            self.assertTrue((fetched / "tools" / "holon.py").is_file())
            self.assertEqual(git(fetched, "rev-parse", "HEAD").stdout.strip(), sha)
        finally:
            import shutil
            shutil.rmtree(fetched, ignore_errors=True)

    def test_a_missing_pin_is_said(self):
        result = self.where(IMAGINEERING_FETCH="1")
        self.assertEqual(result.returncode, 3)
        self.assertIn("names no commit", result.stderr)


if __name__ == "__main__":
    unittest.main()

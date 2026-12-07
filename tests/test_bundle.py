"""The single-file dashboard: every page, the theme and the data in one file that needs nothing beside it."""

import re
import tempfile
import unittest
from pathlib import Path

from tests.support import PLUGIN, cli
from tests.test_sync import git
from holonlib import bundle


class BundleTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        git(self.root, "init", "-q", "-b", "main")
        code, _, err = cli(self.root, "init", "--name", "Demo <Village>", "--short", "demo", "--kind", "project",
                           "--plugin", str(PLUGIN), "--why", "start")
        self.assertEqual(code, 0, err)
        self.file = self.root / bundle.NAME

    def tearDown(self):
        self.tmp.cleanup()

    def html(self):
        return self.file.read_text(encoding="utf-8")

    def test_built_with_the_pages_and_kept_out_of_git(self):
        self.assertTrue(self.file.is_file())
        self.assertIn(bundle.IGNORE_LINE, (self.root / ".gitignore").read_text(encoding="utf-8").splitlines())
        status = git(self.root, "status", "--porcelain", "--untracked-files=all").stdout
        self.assertNotIn("single file", status)

    def test_needs_nothing_beside_it(self):
        html = self.html()
        # Nothing loaded from beside the file: no script src, no stylesheet link, no relative url() in the theme.
        outer = re.sub(r"<script>.*?</script>", "", html, flags=re.S)
        self.assertNotRegex(outer, r"<script[^>]+src=")
        self.assertNotRegex(outer, r"<link[^>]+stylesheet")
        # The packed pages' own tags are swapped for inline copies when shown; the swap must find them.
        self.assertIn('<script src=\\"holon-pages.js\\"', html)
        self.assertNotRegex(html, r'url\(\\?"?theme/')
        for page in ("index.html", "documents.html", "about.html", "run.html", "decisions.html"):
            self.assertIn(f'"{page}":', html, page)
        self.assertNotIn('"registry.html":', html)
        self.assertIn('HOLON.data(\\"holon\\"', html)
        self.assertIn("HOLON_APP", html)

    def test_text_from_data_cannot_close_the_script(self):
        code, _, err = cli(self.root, "add", "person", "--name", "Ana </script><b>", "--organisation", "Acme", "--role", "Tester", "--why", "test")
        self.assertEqual(code, 0, err)
        html = self.html()
        self.assertEqual(html.count("</script>"), 1)  # only the file's own closing tag
        self.assertIn("<title>Demo &lt;Village&gt;: dashboard</title>", html)  # the title is escaped

    def test_rewritten_after_every_change(self):
        self.assertNotIn("Ana Lima", self.html())
        code, _, err = cli(self.root, "add", "person", "--name", "Ana Lima", "--organisation", "Acme", "--role", "Tester", "--why", "test")
        self.assertEqual(code, 0, err)
        self.assertIn("Ana Lima", self.html())

    def test_not_written_where_git_would_pick_it_up(self):
        self.file.unlink()
        ignore = self.root / ".gitignore"
        ignore.write_text(ignore.read_text(encoding="utf-8").replace(bundle.IGNORE_LINE + "\n", ""),
                          encoding="utf-8")
        self.assertIsNone(bundle.write(self.root))
        self.assertFalse(self.file.exists())

    def test_pages_take_their_address_from_the_pack(self):
        js = (PLUGIN / "pages" / "holon-pages.js").read_text(encoding="utf-8")
        self.assertIn("window.HOLON_BUNDLE", js)
        for page in sorted((PLUGIN / "pages").glob("*.html")):
            text = page.read_text(encoding="utf-8")
            if page.name == "registry.html":
                continue  # a redirect stub the pack leaves out
            self.assertIsNone(re.search(r"window\.location\.(search|hash)\b", text), page.name)

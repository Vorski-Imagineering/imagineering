"""The single-file dashboard: every page, the theme and the data in one file that needs nothing beside it."""

import re
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tests.support import PLUGIN, cli
from tests.test_sync import git
from holonlib import bundle, datafile, doctext, layout


class _Project(unittest.TestCase):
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


class BundleTest(_Project):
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


class FitTest(_Project):
    """The app's preview opens a file only up to bundle.LIMIT: longest documents' text goes first, then pictures."""

    def setUp(self):
        super().setUp()
        self.viewer = self.root / layout.viewer(self.root)
        texts = [{"id": f"demo:document/{n}", "path": f"{n}.md", "html": "<p>" + n[0] * size + "</p>"}
                 for n, size in (("short", 100), ("middle", 3000), ("long", 40000))]
        texts.append({"id": "demo:document/gone", "path": "gone.md", "missing": True})
        datafile.write(self.viewer / doctext.NAME, "doc-texts", texts, order=bundle.TEXT_ORDER)
        self.texts = texts

    def size_without(self, **kept):
        with mock.patch.object(bundle, "LIMIT", 10 ** 9):
            return bundle._size(bundle._assemble(bundle._parts(self.root.resolve()), kept.get("texts")))

    def test_everything_goes_in_when_it_fits(self):
        bundle.write(self.root)
        self.assertLessEqual(self.file.stat().st_size, bundle.LIMIT)
        self.assertIn("l" * 40000, self.html())
        self.assertNotIn("leaves out", self.html())
        self.assertEqual(bundle.last_left_out, {})

    def test_longest_documents_text_is_left_out_first(self):
        stubs = [bundle._stub(t) if t.get("html") else t for t in self.texts]
        middle = [t if t["id"].endswith("middle") or t["id"].endswith("short") or not t.get("html")
                  else bundle._stub(t) for t in self.texts]
        limit = self.size_without(texts=middle) + 2048  # room for short and middle, not long
        self.assertGreater(self.size_without(texts=self.texts), limit)
        with mock.patch.object(bundle, "LIMIT", limit):
            bundle.write(self.root)
        html = self.html()
        self.assertLessEqual(len(html.encode("utf-8")), limit)
        self.assertIn("s" * 100, html)
        self.assertIn("m" * 3000, html)
        self.assertNotIn("l" * 1000, html)
        self.assertIn('\\"left_out\\": true', html)
        self.assertIn('\\"missing\\": true', html)  # a missing file stays as it was
        self.assertIn("leaves out the text of its 1 longest document;", html)
        self.assertEqual(bundle.last_left_out, {"documents": 1, "pictures": 0})
        self.assertGreater(limit, self.size_without(texts=stubs))

    def test_pictures_go_when_documents_are_not_enough(self):
        (self.viewer / "theme").mkdir(exist_ok=True)
        (self.viewer / "theme" / "big.png").write_bytes(b"\x89PNG" + b"\0" * 30000)
        (self.viewer / "theme" / "small.png").write_bytes(b"\x89PNG" + b"\0" * 100)
        (self.viewer / "theme.css").write_text('.a { background: url("theme/big.png"); }\n'
                                               '.b { background: url("theme/small.png"); }\n', encoding="utf-8")
        stubs = [bundle._stub(t) if t.get("html") else t for t in self.texts]
        limit = self.size_without(texts=stubs) - 20000  # the big picture must go, the small one can stay
        with mock.patch.object(bundle, "LIMIT", limit):
            bundle.write(self.root)
        html = self.html()
        self.assertLessEqual(len(html.encode("utf-8")), limit)
        self.assertEqual(html.count("data:image/png;base64"), 1)
        self.assertEqual(bundle.last_left_out, {"documents": 3, "pictures": 1})
        self.assertIn("the text of its 3 longest documents and the theme's pictures;", html)

    def test_written_whole_when_nothing_makes_it_fit(self):
        with mock.patch.object(bundle, "LIMIT", 1000):
            bundle.write(self.root)
        self.assertTrue(self.file.is_file())
        self.assertIn("HOLON_APP", self.html())
        self.assertEqual(bundle.last_left_out["documents"], 3)

    def test_document_page_says_when_its_text_is_left_out(self):
        page = (PLUGIN / "pages" / "document.html").read_text(encoding="utf-8")
        self.assertIn("entry.left_out", page)

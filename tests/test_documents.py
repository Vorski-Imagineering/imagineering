"""Documents in the dashboard: Markdown documents open formatted, presentation pages open as themselves."""

import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests.support import PLUGIN, cli
from tests.test_sync import git
from holonlib import bundle, datafile, docpage, doctext, layout

PAGES = PLUGIN / "pages"
TEXT = """---
author: someone
---
# Concept — Pop-Up Village

Twenty people live and work together — **Decided**.

## Where

![The square](media/square.svg)

See [the plan](../Plans/plan.md) and [the web](https://example.org).

```mermaid
graph LR; A-->B
```
"""


def run_hp(expression, setup=""):
    script = ("const vm=require('vm'),fs=require('fs');const ctx={window:{},document:{}};"
              f"vm.runInNewContext(fs.readFileSync({json.dumps(str(PAGES / 'holon-pages.js'))},'utf8'),ctx);"
              "const HP=ctx.window.HP;" + setup + "console.log(JSON.stringify(" + expression + "))")
    return json.loads(subprocess.run(["node", "-e", script], capture_output=True, text=True, check=True).stdout)


@unittest.skipUnless(shutil.which("node"), "needs node")
class WhereDocumentsOpenTest(unittest.TestCase):
    def test_markdown_opens_formatted_never_raw(self):
        self.assertEqual(run_hp("HP.docHref({id:'demo:doc/a',files:['Concept/concept.md']})"),
                         "document.html?id=demo%3Adoc%2Fa")

    def test_a_page_opens_as_itself_wherever_it_is_listed(self):
        self.assertEqual(run_hp("HP.docHref({id:'x',files:['Concept/concept.md',{path:'Concept/concept.html'}]})"),
                         "../../Concept/concept.html")

    def test_other_files_and_web_addresses_open_as_they_are(self):
        self.assertEqual(run_hp("HP.docHref({id:'x',files:['https://example.org/a.md']})"), "https://example.org/a.md")
        self.assertEqual(run_hp("HP.docHref({id:'x',files:['Budget/budget.xlsx']})"), "../../Budget/budget.xlsx")
        self.assertIsNone(run_hp("HP.docHref({id:'x'})"))

    def test_paths_are_worked_out_from_the_root(self):
        self.assertEqual(run_hp("HP.cleanPath('Concept/../Plans/./plan.md')"), "Plans/plan.md")


class DocumentTextTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        git(self.root, "init", "-q", "-b", "main")
        code, _, err = cli(self.root, "init", "--name", "Demo", "--short", "demo", "--kind", "project",
                           "--plugin", str(PLUGIN), "--why", "start")
        self.assertEqual(code, 0, err)
        (self.root / "Concept").mkdir()
        (self.root / "Concept" / "concept.md").write_text(TEXT, encoding="utf-8")
        (self.root / "Concept" / "flyer.html").write_text("<p>flyer</p>", encoding="utf-8")
        self.concept = self.add("Concept", ["Concept/concept.md"])
        self.flyer = self.add("Flyer", ["Concept/concept.md", "Concept/flyer.html"])
        self.gone = self.add("Gone", ["Concept/gone.md"])

    def tearDown(self):
        self.tmp.cleanup()

    def add(self, title, files):
        code, out, err = cli(self.root, "add", "artifact", "--type", "document", "--title", title,
                             "--set", "files=" + json.dumps(files), "--why", "test")
        self.assertEqual(code, 0, err)
        return next(r["id"] for r in doctext.records(self.root) if r.get("title") == title)

    def texts(self):
        return {e["id"]: e for e in datafile.read(self.root / layout.viewer(self.root) / doctext.NAME)[1]}

    def test_written_formatted_beside_the_pages_and_kept_out_of_git(self):
        texts = self.texts()
        html = texts[self.concept]["html"]
        self.assertIn("<h1>Concept — Pop-Up Village</h1>", html)
        self.assertIn("together — <strong>Decided</strong>", html)
        self.assertNotIn("author:", html)
        self.assertIn('<img src="media/square.svg" alt="The square">', html)
        self.assertIn('<a href="../Plans/plan.md">the plan</a>', html)
        self.assertIn('<pre data-lang="mermaid"><code>graph LR; A--&gt;B</code></pre>', html)
        status = git(self.root, "status", "--porcelain", "--untracked-files=all").stdout
        self.assertNotIn(doctext.NAME, status)

    def test_a_document_with_a_page_is_shown_as_the_page_not_written_here(self):
        self.assertNotIn(self.flyer, self.texts())

    def test_a_missing_file_is_said_not_guessed(self):
        self.assertEqual(self.texts()[self.gone].get("missing"), True)

    def test_kept_current_after_the_file_changes(self):
        (self.root / "Concept" / "concept.md").write_text("# Concept\n\nNew words.\n", encoding="utf-8")
        cli(self.root, "build-pages")
        self.assertIn("New words.", self.texts()[self.concept]["html"])

    def test_packed_into_the_single_file_dashboard(self):
        packed = bundle.unpack((self.root / bundle.NAME).read_text(encoding="utf-8"))
        self.assertIn("doc-texts", packed)
        self.assertIn('"document.html"', packed)

    def test_text_cannot_break_out_of_the_page(self):
        (self.root / "Concept" / "concept.md").write_text("<script>alert(1)</script> [x](javascript:alert(1))\n",
                                                          encoding="utf-8")
        cli(self.root, "build-pages")
        html = self.texts()[self.concept]["html"]
        self.assertNotIn("<script>", html)
        self.assertIn("&lt;script&gt;", html)


class PresentationPageTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.source = Path(self.tmp.name) / "brief.md"
        self.source.write_text("# Brief\n\n## Why\n\nBecause.\n", encoding="utf-8")
        self.page = self.source.with_suffix(".html")

    def tearDown(self):
        self.tmp.cleanup()

    def test_rebuilds_until_edited_then_the_page_is_the_source(self):
        docpage.build(self.source)
        docpage.build(self.source)  # not edited: fine
        self.page.write_text(self.page.read_text(encoding="utf-8").replace("Because.", "Because, edited."),
                             encoding="utf-8")
        with self.assertRaises(docpage.PageEdited):
            docpage.build(self.source)
        self.assertIn("Because, edited.", self.page.read_text(encoding="utf-8"))
        docpage.build(self.source, force=True)
        self.assertNotIn("Because, edited.", self.page.read_text(encoding="utf-8"))

    def test_a_page_made_before_stamping_counts_as_edited(self):
        self.page.write_text("<p>an older page</p>\n", encoding="utf-8")
        with self.assertRaises(docpage.PageEdited):
            docpage.build(self.source)


if __name__ == "__main__":
    unittest.main()

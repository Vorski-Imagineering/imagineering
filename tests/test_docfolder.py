"""Documents go in the project's documents folder, never in .imagineering/: documents-folder, the template's
viewer links, the doctor check and move-documents."""

import json
import os
import shutil
import subprocess
import unittest
from pathlib import Path

from tests.support import PLUGIN, ProjectCase, cli
from holonlib import docfolder, sync

ENV = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", IMAGINEERING_PLUGIN=str(PLUGIN))
RUN = "demo:run/state-of-the-nation-2026"
HIDDEN = ".imagineering/data/artifacts/document/state-of-the-nation-2026"
HIDDEN_PAGE = ".imagineering/data/artifacts/workshop/sotn-editorial/workshop.html"


def git(cwd, *args):
    return subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, env=ENV, check=True)


class Case(ProjectCase):
    def setUp(self):
        self.make_project(git=True)

    def tearDown(self):
        self.drop_project()

    def ok(self, *args, who="victor"):
        code, out, err = cli(self.root, *args, who=who)
        self.assertEqual(code, 0, out + err)
        return out.strip()

    def holon(self):
        from holonlib.project import Project
        return Project(self.root).holon


class DocumentsFolderTest(Case, unittest.TestCase):
    def test_a_new_project_uses_documents(self):
        self.assertEqual(docfolder.documents_folder(self.root), ("Documents", "found"))
        self.assertEqual(self.ok("documents-folder"), "Documents")

    def test_a_flow_folder_is_inside_the_documents_folder(self):
        shutil.copy(PLUGIN / "catalogue.js", self.root / ".imagineering" / "catalogue.js")
        self.ok("start-run", "state-of-the-nation", "--title", "State of the Nation 2026", "--participants", "ana",
                "--why", "our year")
        out = json.loads(self.ok("documents-folder", "--run", RUN, "--make", "--json"))
        self.assertEqual(out["folder"], "Documents/state-of-the-nation-2026")
        self.assertEqual(out["viewer"], "../../.imagineering/viewer/")
        self.assertTrue((self.root / "Documents" / "state-of-the-nation-2026").is_dir())
        self.assertEqual(self.ok("documents-folder", "Board Pack"), "Documents/board-pack")

    def test_an_existing_docs_folder_is_used(self):
        shutil.rmtree(self.root / "Documents")
        (self.root / "docs").mkdir()
        self.assertEqual(self.ok("documents-folder"), "docs")

    def test_with_none_it_asks_and_never_guesses(self):
        shutil.rmtree(self.root / "Documents")
        code, out, err = cli(self.root, "documents-folder")
        self.assertNotEqual(code, 0)
        self.assertIn("Ask the person once", err)
        self.assertIn("documents-folder --set", err)

    def test_set_records_it_first_in_document_folders(self):
        out = self.ok("documents-folder", "--set", "Documents/NorthStarAlignment", "--why", "where we keep them")
        self.assertIn("Documents/NorthStarAlignment/", out)
        self.assertEqual(self.holon()["document_folders"][0], "Documents/NorthStarAlignment")
        self.assertIn("Transcripts", self.holon()["document_folders"])
        self.assertEqual(self.ok("documents-folder", "sotn"), "Documents/NorthStarAlignment/sotn")
        again = self.ok("documents-folder", "--set", "Documents/NorthStarAlignment/", "--why", "again")
        self.assertIn("already", again)

    def test_set_refuses_hidden_and_outside_folders(self):
        for bad in (".imagineering/data", "../elsewhere", "/tmp/x"):
            code, _, err = cli(self.root, "documents-folder", "--set", bad, "--why", "x")
            self.assertNotEqual(code, 0, bad)
        self.assertNotIn("document_folders", self.holon())

    def test_set_needs_a_why(self):
        code, _, err = cli(self.root, "documents-folder", "--set", "docs")
        self.assertNotEqual(code, 0)
        self.assertIn("--why", err)


class ViewerLinksTest(Case, unittest.TestCase):
    def test_the_workshop_template_links_the_viewer_from_wherever_it_lands(self):
        for where, href in (("Documents/sotn/editorial.html", "../../.imagineering/viewer/"),
                            ("Documents/NorthStar/sotn/editorial.html", "../../../.imagineering/viewer/"),
                            ("editorial.html", ".imagineering/viewer/")):
            self.ok("template", "workshop/workshop.html", str(self.root / where))
            page = (self.root / where).read_text(encoding="utf-8")
            self.assertIn(f'href="{href}theme.css"', page, where)
            self.assertIn(f'src="{href}holon-pages.js"', page, where)
            self.assertEqual(((self.root / where).parent / href).resolve(),
                             (self.root / ".imagineering" / "viewer").resolve())

    def test_relink_rewrites_any_depth(self):
        text = '<link rel="stylesheet" href="../../../../viewer/theme.css"><script src=\'.imagineering/viewer/x.js\'>'
        out = docfolder.relink(text, self.root, Path("Documents/a"))
        self.assertIn('href="../../.imagineering/viewer/theme.css"', out)
        self.assertIn("src='../../.imagineering/viewer/x.js'", out)
        self.assertEqual(docfolder.relink('<a href="viewerless/x.html">', self.root, Path("Documents")),
                         '<a href="viewerless/x.html">')


class HiddenDocumentsTest(Case, unittest.TestCase):
    """The State of the Nation as the plugin used to place it: report in .imagineering/data/artifacts/."""

    def setUp(self):
        super().setUp()
        shutil.copy(PLUGIN / "catalogue.js", self.root / ".imagineering" / "catalogue.js")
        self.ok("start-run", "state-of-the-nation", "--title", "State of the Nation 2026", "--participants", "ana",
                "--why", "our year")
        folder = self.root / HIDDEN
        folder.mkdir(parents=True)
        (folder / "report.html").write_text("<p>{{SECTION}}</p>", encoding="utf-8")
        (folder / "report-print.css").write_text("@page{}", encoding="utf-8")
        (folder / "stray.txt").write_text("notes", encoding="utf-8")
        page = self.root / HIDDEN_PAGE
        page.parent.mkdir(parents=True)
        page.write_text('<link rel="stylesheet" href="../../../../viewer/theme.css">'
                        '<script src="../../../../viewer/holon-pages.js"></script>', encoding="utf-8")
        self.ok("add", "artifact", "--type", "document", "--title", "State of the Nation 2026", "--run", RUN,
                "--step", "draft-report", "--set",
                f'files=["{HIDDEN}/report.html", {{"path": "{HIDDEN}/report-print.css", "title": "print"}}]',
                "--why", "v1")
        self.ok("add", "artifact", "--type", "workshop", "--title", "SotN editorial", "--slug", "sotn-editorial",
                "--run", RUN, "--step", "workshop", "--set", f'files=["{HIDDEN_PAGE}"]', "--why", "planned")
        self.ok("add", "artifact", "--type", "document", "--title", "Elsewhere", "--set",
                'files=["Documents/elsewhere.md"]', "--why", "fine where it is")
        (self.root / "Documents" / "elsewhere.md").write_text("ok", encoding="utf-8")
        git(self.root, "add", "-A")
        git(self.root, "-c", "user.name=V", "-c", "user.email=v@example.com", "commit", "-q", "--no-verify", "-m", "x")

    def files(self, record_id):
        from holonlib.project import Project
        return Project(self.root).get(record_id)["files"]

    def test_doctor_warns_and_says_how_to_move_them(self):
        problems = docfolder.problems(self.root)
        self.assertEqual(len(problems), 1, problems)
        self.assertIn("2 document records", problems[0])
        self.assertIn("demo:document/state-of-the-nation-2026", problems[0])
        self.assertIn("demo:workshop/sotn-editorial", problems[0])
        self.assertNotIn("elsewhere", problems[0])
        self.assertIn("move-documents --dry-run", problems[0])
        self.assertIn("on their yes", problems[0])
        doctor, _ = sync.doctor(self.root)
        self.assertTrue(any(".imagineering/data/" in p and "move-documents" in p for p in doctor), doctor)

    def test_dry_run_moves_nothing(self):
        out = self.ok("move-documents", "--dry-run")
        self.assertIn(f"{HIDDEN}/report.html -> Documents/state-of-the-nation-2026/report.html", out)
        self.assertIn(f"{HIDDEN_PAGE} -> Documents/state-of-the-nation-2026/workshop.html", out)
        self.assertTrue((self.root / HIDDEN / "report.html").is_file())
        self.assertEqual(self.files("demo:document/state-of-the-nation-2026")[0], f"{HIDDEN}/report.html")

    def test_move_needs_a_why(self):
        code, _, err = cli(self.root, "move-documents")
        self.assertNotEqual(code, 0)
        self.assertTrue((self.root / HIDDEN / "report.html").is_file())

    def test_move_uses_git_mv_updates_the_records_and_relinks_the_page(self):
        out = self.ok("move-documents", "--why", "Victor said yes")
        self.assertIn("stray.txt", out)  # in no record: said, not moved
        new = self.root / "Documents" / "state-of-the-nation-2026"
        self.assertTrue((new / "report.html").is_file())
        self.assertTrue((new / "report-print.css").is_file())
        self.assertFalse((self.root / HIDDEN / "report.html").exists())
        self.assertEqual(self.files("demo:document/state-of-the-nation-2026"),
                         ["Documents/state-of-the-nation-2026/report.html",
                          {"path": "Documents/state-of-the-nation-2026/report-print.css", "title": "print"}])
        self.assertEqual(self.files("demo:workshop/sotn-editorial"),
                         ["Documents/state-of-the-nation-2026/workshop.html"])
        page = (new / "workshop.html").read_text(encoding="utf-8")
        self.assertIn('href="../../.imagineering/viewer/theme.css"', page)
        self.assertIn('src="../../.imagineering/viewer/holon-pages.js"', page)
        staged = git(self.root, "status", "--porcelain").stdout
        self.assertIn("R  .imagineering/data/artifacts/document/state-of-the-nation-2026/report.html -> "
                      "Documents/state-of-the-nation-2026/report.html", staged)
        self.assertEqual(docfolder.problems(self.root), [])
        log = (self.root / ".imagineering" / "data" / "actions.js").read_text(encoding="utf-8")
        self.assertIn("Victor said yes", log)

    def test_move_one_record_and_into_the_recorded_folder(self):
        self.ok("documents-folder", "--set", "Documents/NorthStarAlignment", "--why", "ours")
        self.ok("move-documents", "demo:workshop/sotn-editorial", "--why", "yes")
        self.assertEqual(self.files("demo:workshop/sotn-editorial"),
                         ["Documents/NorthStarAlignment/state-of-the-nation-2026/workshop.html"])
        page = (self.root / "Documents/NorthStarAlignment/state-of-the-nation-2026/workshop.html").read_text()
        self.assertIn('href="../../../.imagineering/viewer/theme.css"', page)
        self.assertTrue((self.root / HIDDEN / "report.html").is_file())  # the other record stays until asked

    def test_move_refuses_to_overwrite(self):
        target = self.root / "Documents" / "state-of-the-nation-2026"
        target.mkdir(parents=True)
        (target / "report.html").write_text("someone else's", encoding="utf-8")
        code, _, err = cli(self.root, "move-documents", "--why", "yes")
        self.assertNotEqual(code, 0)
        self.assertIn("would be overwritten", err)
        self.assertEqual((target / "report.html").read_text(encoding="utf-8"), "someone else's")
        self.assertTrue((self.root / HIDDEN / "report.html").is_file())

    def test_sotn_ready_finds_the_flow_where_its_report_is_recorded(self):
        self.ok("documents-folder", "--set", "Documents/NorthStarAlignment", "--why", "ours")
        self.ok("move-documents", "--why", "yes")
        code, out, err = cli(self.root, "sotn-ready", RUN)
        self.assertNotIn("no Documents/NorthStarAlignment/state-of-the-nation-2026/report.html", out)
        self.assertIn("0 of 0 sections written", out)


if __name__ == "__main__":
    unittest.main()

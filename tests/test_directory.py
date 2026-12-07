"""Documents/INDEX.md: the project's documents, written from the records."""

import unittest

from tests.support import ProjectCase, cli
from holonlib import datafile, directory, layout


class DirectoryCase(ProjectCase):
    def setUp(self):
        self.make_project()

    def tearDown(self):
        self.drop_project()

    def add_document(self, title="Fund structure", files=("Documents/fund-structure.md",), **fields):
        args = ["add", "artifact", "--type", "document", "--title", title, "--why", "x",
                "--set", "files=" + __import__("json").dumps(list(files))]
        for key, value in fields.items():
            args += ["--set", f"{key}={value}"]
        code, out, err = cli(self.root, *args)
        self.assertEqual(code, 0, err)
        return out.strip()

    def text(self):
        path = self.root / "Documents" / "INDEX.md"
        return path.read_text(encoding="utf-8") if path.exists() else ""


class WriteTest(DirectoryCase, unittest.TestCase):
    def test_written_when_a_document_is_added(self):
        self.add_document(purpose="Lay out the options for advisors", readers='["advisors"]', owner="victor")
        text = self.text()
        self.assertIn("generated", text.splitlines()[0].lower())
        self.assertIn("[Fund structure](<../Documents/fund-structure.md>)", text)
        self.assertIn("Lay out the options for advisors", text)
        self.assertIn("advisors", text)
        self.assertIn("Victor", text)

    def test_reader_ids_show_as_names(self):
        self.add_document(readers='["ana", "investors"]')
        self.assertIn("Ana, investors", self.text())

    def test_missing_purpose_is_a_question_mark(self):
        self.add_document()
        row = next(l for l in self.text().splitlines() if "Fund structure" in l)
        self.assertIn("| ? |", row)

    def test_no_documents_no_file(self):
        self.assertFalse(directory.write(self.root))
        self.assertFalse((self.root / "Documents" / "INDEX.md").exists())

    def test_to_dos_are_not_listed(self):
        self.add_document()
        cli(self.root, "add", "artifact", "--type", "to-do", "--title", "Call Neil", "--why", "x")
        self.assertNotIn("Call Neil", self.text())


class StableTest(DirectoryCase, unittest.TestCase):
    def setUp(self):
        super().setUp()
        self.people = [{"id": "victor", "name": "Victor"}]
        self.records = [
            {"id": "demo:document/b", "type": "document", "title": "Beta", "state": "drafted", "files": ["Research/b.md"]},
            {"id": "demo:document/a", "type": "document", "title": "alpha", "state": "agreed", "files": ["Documents/a.md"]},
            {"id": "demo:document/c", "type": "document", "title": "Gamma", "state": "drafted", "files": ["Documents/c.md"]},
        ]

    def test_same_records_same_bytes(self):
        first = directory.markdown(self.records, self.people)
        self.assertEqual(first, directory.markdown(list(reversed(self.records)), self.people))
        self.assertNotRegex(first, r"\d{4}-\d{2}-\d{2}T")

    def test_sorted_by_folder_then_title(self):
        text = directory.markdown(self.records, self.people)
        self.assertLess(text.index("alpha"), text.index("Gamma"))
        self.assertLess(text.index("Gamma"), text.index("Beta"))

    def test_table_survives_pipes_breaks_and_accents(self):
        record = dict(self.records[0], purpose="Vladimír's | notes\nsecond line")
        self.assertIn("Vladimír's \\| notes second line", directory.markdown([record], self.people))


class FileCheckTest(DirectoryCase, unittest.TestCase):
    def file(self, rel, text="x"):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def test_unrecorded_file_is_named(self):
        self.file("Documents/story.md")
        self.assertTrue(any("Documents/story.md" in p and "no record" in p for p in directory.file_problems(self.root)))

    def test_an_unrecorded_transcript_is_pointed_to_log_meeting(self):
        for rel in ("Transcripts/fathom/call.md", "Documents/2026-12-01 transcript.md", "Documents/call.vtt"):
            self.file(rel)
        problems = directory.file_problems(self.root)
        for rel in ("Transcripts/fathom/call.md", "Documents/2026-12-01 transcript.md", "Documents/call.vtt"):
            found = [p for p in problems if rel in p]
            self.assertEqual(len(found), 1, rel)
            self.assertIn("log-meeting", found[0])
            self.assertNotIn("add it as a document", found[0])

    def test_recorded_file_is_fine(self):
        self.add_document(files=["Documents/a.md"])
        self.file("Documents/a.md")
        self.assertEqual(directory.file_problems(self.root), [])

    def test_file_on_a_non_document_record_is_still_tracked(self):
        self.file("Transcripts/call.md")
        path = self.root / layout.artifact(self.root, "meeting-notes")
        datafile.write(path, "artifacts/meeting-notes", [{"id": "demo:meeting-notes/call",
                                                           "type": "meeting-notes", "title": "Call",
                                                           "files": ["Transcripts/call.md"]}])
        self.assertFalse(any("Transcripts/call.md" in p for p in directory.file_problems(self.root)))

    def test_a_record_for_a_folder_covers_everything_in_it(self):
        self.add_document(files=["Transcripts/fathom/"])
        self.file("Transcripts/fathom/2026-01-04_call.md")
        self.file("Transcripts/fathom/raw/2026-01-04_call.json")
        self.file("Transcripts/other.md")
        problems = directory.file_problems(self.root)
        self.assertFalse(any("fathom" in p for p in problems), problems)
        self.assertTrue(any("Transcripts/other.md" in p for p in problems), problems)

    def test_a_recorded_folder_that_is_gone_is_named(self):
        self.add_document(files=["Research/review/"])
        self.assertTrue(any("Research/review/" in p and "isn't there" in p for p in directory.file_problems(self.root)))

    def test_moved_file_names_both_sides_and_the_fix(self):
        self.add_document(files=["Documents/a.md"])
        self.file("Documents/b.md")
        problems = " ".join(directory.file_problems(self.root))
        self.assertIn("Documents/a.md", problems)
        self.assertIn("Documents/b.md", problems)
        self.assertIn("holon.py set", problems)

    def test_readme_dotfiles_and_missing_folders_are_fine(self):
        self.file("Documents/README.md")
        self.file("Research/.DS_Store")
        self.assertEqual(directory.file_problems(self.root), [])

    def test_web_links_in_files_are_not_missing_files(self):
        self.add_document(files=["https://docs.google.com/document/d/abc"])
        self.assertEqual(directory.file_problems(self.root), [])

    def test_folders_can_be_set_per_project(self):
        from holonlib.project import Project
        project = Project(self.root)
        project.holon["document_folders"] = ["notes"]
        project.save()
        self.file("Documents/ignored.md")
        self.file("notes/kept.md")
        problems = " ".join(directory.file_problems(self.root))
        self.assertIn("notes/kept.md", problems)
        self.assertNotIn("Documents/ignored.md", problems)

    def test_doctor_reports_and_fix_rewrites_a_damaged_directory(self):
        from holonlib import sync
        import subprocess
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        self.add_document(files=["Documents/a.md"])
        self.file("Documents/a.md")
        self.file("Documents/stray.md")
        (self.root / "Documents" / "INDEX.md").write_text("<<<<<<< ours\n", encoding="utf-8")
        problems, fixed = sync.doctor(self.root, fix=True)  # this clone only: the shared index is left alone
        self.assertIn("<<<<<<<", self.text())
        problems, fixed = sync.doctor(self.root, fix=True, tidy=True)
        self.assertTrue(any("Documents/stray.md" in p for p in problems))
        self.assertTrue(any("document index" in f.lower() for f in fixed))
        self.assertNotIn("<<<<<<<", self.text())


class ReviewFixesTest(DirectoryCase, unittest.TestCase):
    """Findings from the final review, each pinned by a test."""

    def file(self, rel, text="x"):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def test_files_given_as_objects_are_read(self):
        doc = self.add_document(files=[])
        code, _, err = cli(self.root, "set", doc, 'files=[{"path": "Documents/b.md", "title": "B"}]', "--why", "x")
        self.assertEqual(code, 0, err)
        self.assertIn("[Fund structure](<../Documents/b.md>)", self.text())
        self.file("Documents/b.md")
        self.assertEqual(directory.file_problems(self.root), [])

    def test_readers_given_as_text_are_one_reader(self):
        doc = self.add_document()
        cli(self.root, "set", doc, "readers=advisors", "--why", "x")
        row = next(l for l in self.text().splitlines() if "Fund structure" in l)
        self.assertIn("| advisors |", row)

    def test_check_warns_when_readers_is_not_a_list(self):
        from holonlib import check
        doc = self.add_document()
        cli(self.root, "set", doc, "readers=advisors", "--why", "x")
        self.assertTrue(any("readers" in p.message for p in check.check(self.root)))

    def test_paths_with_spaces_and_brackets_stay_links(self):
        record = {"id": "demo:document/p", "type": "document", "title": "Plan [draft]", "state": "drafted",
                  "files": ["Documents/my plan (v2).md"]}
        text = directory.markdown([record], [])
        self.assertIn("[Plan \\[draft\\]](<../Documents/my plan (v2).md>)", text)

    def test_footer_points_to_the_pages_of_other_records(self):
        self.add_document()
        self.assertIn("[To-dos](../.imagineering/viewer/todos.html)", self.text())

    def test_doctor_without_fix_reports_a_stale_directory(self):
        from holonlib import sync
        import subprocess
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        self.add_document()
        (self.root / "Documents" / "INDEX.md").write_text("<<<<<<< ours\n", encoding="utf-8")
        problems, _ = sync.doctor(self.root, fix=False)
        self.assertTrue(any("document index" in p.lower() for p in problems))

    def test_directory_merges_without_stopping(self):
        from holonlib import merge
        self.assertIn("Documents/INDEX.md merge=union", merge.GITATTRIBUTES)


if __name__ == "__main__":
    unittest.main()

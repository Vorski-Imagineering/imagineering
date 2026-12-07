import tempfile
import unittest
from pathlib import Path

from tests.support import ProjectCase, cli
from holonlib import datafile, layout
from holonlib.project import NotAProject, Project


def actions(root):
    return datafile.read(Path(root) / layout.actions(root))[1]


class InitTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def init(self, *extra):
        return cli(self.root, "init", "--name", "Demo", "--short", "demo", "--kind", "project",
                   "--why", "testing", *extra)

    def test_init_creates_the_project_layout(self):
        code, _, err = self.init()
        self.assertEqual(code, 0, err)
        for path in (".imagineering/data/holon.js", ".imagineering/data/runs.js",
                     ".imagineering/data/people.js", ".imagineering/data/actions.js"):
            self.assertTrue((self.root / path).is_file(), path)
        for folder in (".imagineering/data/checkins", ".imagineering/data/artifacts",
                       ".imagineering/project/processes", ".imagineering/project/types",
                       ".imagineering/project/prompts"):
            self.assertTrue((self.root / folder).is_dir(), folder)
        name, records = datafile.read(self.root / layout.HOLON)
        self.assertEqual(name, "holon")
        self.assertEqual(records[0]["short"], "demo")
        self.assertEqual(records[0]["kind"], "project")
        self.assertEqual(records[0]["children"], [])

    def test_second_init_changes_nothing(self):
        self.init()
        before = {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        code, _, _ = self.init()
        self.assertEqual(code, 0)
        after = {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        self.assertEqual(before, after)

    def test_init_refuses_a_different_short_name(self):
        self.init()
        code, _, err = cli(self.root, "init", "--name", "Other", "--short", "other", "--kind", "project",
                           "--why", "x")
        self.assertEqual(code, 1)
        self.assertIn("demo", err)

    def test_init_refuses_unknown_kind(self):
        code, _, _ = cli(self.root, "init", "--name", "D", "--short", "d", "--kind", "club", "--why", "x")
        self.assertEqual(code, 2)

    def test_find_walks_up(self):
        self.init()
        (self.root / "a" / "b").mkdir(parents=True)
        self.assertEqual(Project.find(self.root / "a" / "b").root, self.root.resolve())
        with self.assertRaises(NotAProject):
            Project.find(Path(tempfile.gettempdir()) / "surely-not-a-project-here")


class RecordsTest(ProjectCase, unittest.TestCase):
    def setUp(self):
        self.make_project()

    def tearDown(self):
        self.drop_project()

    def test_people_are_added_with_bare_ids(self):
        project = Project(self.root)
        self.assertEqual([p["id"] for p in project.people], ["victor", "ana", "ben"])
        self.assertEqual(project.get("ana")["organisation"], "Acme")
        self.assertIsNone(project.get("ana")["bio"])

    def test_add_artifact_defaults(self):
        code, out, err = cli(self.root, "add", "artifact", "--type", "decision", "--title", "Go ahead",
                             "--why", "agreed")
        self.assertEqual(code, 0, err)
        self.assertIn("demo:decision/go-ahead", out)
        record = Project(self.root).get("demo:decision/go-ahead")
        self.assertEqual((record["state"], record["band"]), ("proposed", "active"))  # a decision starts proposed
        self.assertEqual(record["runs"], [])
        self.assertIn("decision", Project(self.root).holon["types"])
        cli(self.root, "add", "artifact", "--type", "to-do", "--title", "Ring", "--why", "x")
        record = Project(self.root).get("demo:to-do/ring")
        self.assertEqual((record["state"], record["band"]), ("drafted", "active"))

    def test_add_artifact_with_fields(self):
        cli(self.root, "add", "artifact", "--type", "to-do", "--title", "Send deck", "--set", "owner=ana",
            "--set", 'due="2026-12-10"', "--why", "agreed")
        record = Project(self.root).get("demo:to-do/send-deck")
        self.assertEqual((record["owner"], record["due"]), ("ana", "2026-12-10"))

    def test_slug_collision_gets_a_number(self):
        for _ in range(2):
            cli(self.root, "add", "artifact", "--type", "decision", "--title", "Go", "--why", "x")
        self.assertIsNotNone(Project(self.root).get("demo:decision/go-2"))

    def test_set_logs_old_and_new(self):
        cli(self.root, "add", "artifact", "--type", "decision", "--title", "Go", "--why", "x")
        code, _, err = cli(self.root, "set", "demo:decision/go", "state=agreed", "band=finished",
                           "--why", "meeting agreed")
        self.assertEqual(code, 0, err)
        record = Project(self.root).get("demo:decision/go")
        self.assertEqual(record["state"], "agreed")
        last = actions(self.root)[-1]
        self.assertEqual(last["change"]["state"], ["proposed", "agreed"])
        self.assertEqual(last["change"]["band"], ["active", "finished"])  # the band goes with the state
        self.assertEqual(last["why"], "meeting agreed")

    def test_remove_takes_a_record_out_and_logs_it(self):
        cli(self.root, "add", "artifact", "--type", "decision", "--title", "Detail", "--why", "x")
        code, out, err = cli(self.root, "remove", "demo:decision/detail", "--why", "only a detail")
        self.assertEqual(code, 0, err)
        self.assertIn("Removed demo:decision/detail", out)
        self.assertIsNone(Project(self.root).get("demo:decision/detail"))
        last = actions(self.root)[-1]
        self.assertEqual((last["did"], last["on"], last["why"]), ("removed decision", ["demo:decision/detail"],
                                                                  "only a detail"))
        self.assertEqual(last["change"]["record"][0]["title"], "Detail")
        code, _, err = cli(self.root, "check")
        self.assertEqual(code, 0, err)

    def test_remove_refuses_a_record_something_refers_to(self):
        cli(self.root, "add", "artifact", "--type", "decision", "--title", "Old", "--why", "x")
        cli(self.root, "add", "artifact", "--type", "decision", "--title", "New", "--set",
            'replaces="demo:decision/old"', "--why", "x")
        code, _, err = cli(self.root, "remove", "demo:decision/old", "--why", "tidy")
        self.assertNotEqual(code, 0)
        self.assertIn("demo:decision/new", err)
        self.assertIsNotNone(Project(self.root).get("demo:decision/old"))
        code, _, err = cli(self.root, "remove", "ana", "--why", "tidy")
        self.assertEqual(code, 0, err)  # nobody refers to Ana yet
        code, _, err = cli(self.root, "remove", "demo:nothing/here", "--why", "tidy")
        self.assertNotEqual(code, 0)
        code, _, err = cli(self.root, "remove", "demo:decision/new")
        self.assertNotEqual(code, 0)  # every change needs a reason

    def test_set_parses_json_values(self):
        cli(self.root, "add", "artifact", "--type", "decision", "--title", "Go", "--why", "x")
        cli(self.root, "set", "demo:decision/go", "approved=null", 'by=["ana","ben"]', "--why", "x")
        record = Project(self.root).get("demo:decision/go")
        self.assertIsNone(record["approved"])
        self.assertEqual(record["by"], ["ana", "ben"])

    def test_value_from_stdin(self):
        import io
        import sys
        answers = '[{"question": "q1", "text": "We\'d say \\"grow\\"."}]'
        old = sys.stdin
        sys.stdin = io.StringIO(answers)
        try:
            code, _, err = cli(self.root, "add", "artifact", "--type", "response", "--title", "Ana's answers",
                               "--set", "answers=-", "--why", "x")
        finally:
            sys.stdin = old
        self.assertEqual(code, 0, err)
        record = Project(self.root).get("demo:response/ana-s-answers")
        self.assertEqual(record["answers"][0]["text"], 'We\'d say "grow".')

    def test_show_prints_the_record(self):
        import json
        cli(self.root, "add", "artifact", "--type", "decision", "--title", "Go", "--set", "body=Yes", "--why", "x")
        code, out, _ = cli(self.root, "show", "demo:decision/go", "--json")
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["body"], "Yes")
        self.assertEqual(cli(self.root, "show", "demo:decision/nope")[0], 1)

    def test_set_refuses_fixed_fields(self):
        cli(self.root, "add", "artifact", "--type", "decision", "--title", "Go", "--why", "x")
        for field in ("id=demo:decision/x", "created=2020-01-01", "type=summary"):
            code, _, _ = cli(self.root, "set", "demo:decision/go", field, "--why", "x")
            self.assertEqual(code, 1, field)

    def test_set_unknown_id_refused(self):
        code, _, err = cli(self.root, "set", "demo:decision/nope", "state=x", "--why", "x")
        self.assertEqual(code, 1)
        self.assertIn("demo:decision/nope", err)

    def test_writes_without_why_are_usage_errors(self):
        self.assertEqual(cli(self.root, "add", "person", "--name", "Cy", "--organisation", "O",
                             "--role", "r")[0], 2)
        self.assertEqual(cli(self.root, "set", "ana", "role=x")[0], 2)

    def test_each_write_logs_exactly_one_action(self):
        before = len(actions(self.root))
        cli(self.root, "add", "artifact", "--type", "decision", "--title", "Go", "--why", "x")
        self.assertEqual(len(actions(self.root)), before + 1)
        last = actions(self.root)[-1]
        self.assertEqual((last["who"], last["on"]), ("victor", ["demo:decision/go"]))

    def test_whoami_sets_and_shows(self):
        self.assertEqual(cli(self.root, "whoami", "ana", who=None)[0], 0)
        code, out, _ = cli(self.root, "whoami", who=None)
        self.assertEqual((code, out.strip()), (0, "ana"))

    def test_checkin_writes_file_and_log(self):
        code, _, err = cli(self.root, "checkin", "--did", "drafted questions", "--next", "send them",
                           "--need", "Ana's answers")
        self.assertEqual(code, 0, err)
        files = list((self.root / layout.checkins(self.root)).glob("*-victor.md"))
        self.assertEqual(len(files), 1)
        self.assertIn("drafted questions", files[0].read_text(encoding="utf-8"))
        last = actions(self.root)[-1]
        self.assertEqual(last["did"], "checked in")
        self.assertEqual(last["checkin"]["need"], "Ana's answers")


if __name__ == "__main__":
    unittest.main()

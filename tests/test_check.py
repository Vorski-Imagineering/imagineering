import unittest

from tests.support import cli
from tests.test_runs import RunCase
from holonlib import check, datafile, layout
from holonlib.project import Project

RUN = "demo:run/goals-questionnaire"


class CheckCase(RunCase):
    def setUp(self):
        super().setUp()
        self.ok("start-run", "questionnaire", "--title", "Goals questionnaire", "--participants", "ana,ben",
                "--why", "plan goals")
        self.ok("add", "artifact", "--type", "questionnaire", "--title", "Goals questions", "--run", RUN,
                "--step", "draft", "--why", "drafted")

    def problems(self):
        return check.check(self.root)

    def messages(self):
        return [f"{p.file}:{p.line}:{p.id}: {p.message}" for p in self.problems()]

    def edit(self, change):
        """Change records directly (bypassing holon.py) and write them back in canonical layout."""
        project = Project(self.root)
        change(project)
        project.save()


class CleanTest(CheckCase, unittest.TestCase):
    def test_clean_project_passes(self):
        self.assertEqual(self.messages(), [])
        self.assertEqual(cli(self.root, "check")[0], 0)


class FormatTest(CheckCase, unittest.TestCase):
    def test_broken_json_names_file_and_line(self):
        path = self.root / layout.runs(self.root)
        lines = path.read_text(encoding="utf-8").splitlines()
        lines[3] = lines[3].rstrip(",")
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        problems = self.problems()
        self.assertEqual(len(problems), 1, self.messages())
        self.assertEqual((problems[0].file, problems[0].line), (str(layout.RUNS), 5))
        code, out, _ = cli(self.root, "check")
        self.assertEqual(code, 1)
        self.assertIn(f"{layout.RUNS}:5", out)

    def test_hand_layout_reported_and_fixed(self):
        path = self.root / layout.people(self.root)
        _, people = datafile.read(path)
        path.write_text('HOLON.data("people", [\n' + ",\n".join(
            '{"name": "%s", "id": "%s", "organisation": "%s", "role": "r", "bio": null}'
            % (p["name"], p["id"], p["organisation"]) for p in people) + "\n]);\n", encoding="utf-8")
        self.assertIn("holon.py layout", " ".join(self.messages()))
        code, _, err = cli(self.root, "check", "--fix", "--why", "tidy")
        self.assertEqual(code, 0, err)
        self.assertEqual(self.messages(), [])


class RuleTest(CheckCase, unittest.TestCase):
    def assertProblem(self, fragment):
        joined = "\n".join(self.messages())
        self.assertIn(fragment, joined)

    def test_dangling_artifact_reference(self):
        self.edit(lambda p: p.get(RUN)["artifacts"].append("demo:summary/nope"))
        self.assertProblem("demo:summary/nope")

    def test_unknown_person_in_part(self):
        self.edit(lambda p: p.get(RUN)["steps"][1]["people"].append(
            {"person": "zoe", "asked": "answers", "due": None, "done": False, "given": None, "artifact": None,
             "note": None}))
        self.assertProblem("zoe")

    def test_bad_band(self):
        self.edit(lambda p: p.get(RUN).update(band="sleeping"))
        self.assertProblem("band")

    def test_missing_state(self):
        self.edit(lambda p: p.get("demo:questionnaire/goals-questions").update(state=""))
        self.assertProblem("state")

    def test_waiting_on_no_one(self):
        def change(project):
            step = project.get(RUN)["steps"][0]
            step["people"][0]["done"] = True
        self.edit(change)
        self.assertProblem("waiting")

    def test_bad_evidence(self):
        self.edit(lambda p: p.get("demo:questionnaire/goals-questions").update(evidence="rumoured"))
        self.assertProblem("evidence")

    def test_foreign_or_duplicate_id(self):
        def change(project):
            record = dict(project.get("demo:questionnaire/goals-questions"))
            project.artifacts["questionnaire"].append(record)
            other = dict(record, id="elsewhere:questionnaire/x")
            project.artifacts["questionnaire"].append(other)
        self.edit(change)
        self.assertProblem("used twice")
        self.assertProblem("elsewhere")

    def test_bad_process_definition(self):
        path = self.root / ".imagineering" / "catalogue.js"
        name, entries = datafile.read(path)
        entries[0]["steps"][1]["who"]["kind"] = "crowd"
        entries[0]["steps"][2]["complete"] = {"when": "most"}
        entries[0]["steps"][2]["id"] = "answer"
        datafile.write(path, name, entries)
        self.assertProblem("crowd")
        self.assertProblem("most")
        self.assertProblem("twice")


if __name__ == "__main__":
    unittest.main()

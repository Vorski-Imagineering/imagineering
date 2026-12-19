import json
import unittest

from tests.support import cli
from tests.test_runs import RunCase, at
from holonlib import queries
from holonlib.project import Project

RUN = "demo:run/goals-questionnaire"


class QueryCase(RunCase):
    def setUp(self):
        super().setUp()
        with at("2026-12-03T09:00:00+00:00"):
            self.ok("start-run", "questionnaire", "--title", "Goals questionnaire", "--participants", "ana,ben",
                    "--deadline", "2026-12-10", "--why", "plan goals")
            self.ok("add", "artifact", "--type", "questionnaire", "--title", "Goals questions", "--run", RUN,
                    "--step", "draft", "--set", 'body="What are our goals for the next chapter?"',
                    "--why", "drafted")
            self.ok("give", RUN, "draft", "--artifact", "demo:questionnaire/goals-questions", "--why", "drafted")

    def project(self):
        return Project(self.root)


class WaitingTest(QueryCase, unittest.TestCase):
    def test_lists_only_that_persons_owed_parts(self):
        with at("2026-12-04T09:00:00+00:00"):
            items = queries.waiting(self.project(), person="ben")
        self.assertEqual(len(items), 1)
        item = items[0]
        self.assertEqual((item["run"], item["step"], item["asked"], item["due"]), (RUN, "answer", "answers", "2026-12-10"))
        self.assertEqual(item["run_title"], "Goals questionnaire")
        self.assertFalse(item["overdue"])

    def test_steps_not_started_are_not_waiting(self):
        self.assertEqual(queries.waiting(self.project(), person="victor"), [])

    def test_overdue_flag_and_order(self):
        with at("2026-12-12T09:00:00+00:00"):
            items = queries.waiting(self.project())
        self.assertEqual([i["person"] for i in items], ["ana", "ben"])
        self.assertTrue(all(i["overdue"] for i in items))

    def test_owed_from_run_records_matches_waiting(self):
        with at("2026-12-12T09:00:00+00:00"):
            project = self.project()
            for person in ("ben", None):
                self.assertEqual(queries.owed(project.runs, person), queries.waiting(project, person))
            self.assertTrue(queries.owed(project.runs))

    def test_open_to_dos_owned_by_the_person_are_waiting_too(self):
        self.ok("add", "artifact", "--type", "to-do", "--title", "Book the venue", "--set", "owner=ana",
                "--set", "due=2026-12-20", "--why", "agreed at the call")
        self.ok("add", "artifact", "--type", "to-do", "--title", "Ben's task", "--set", "owner=ben", "--why", "agreed")
        todos = queries.todos(self.project(), person="ana")
        self.assertEqual([(t["kind"], t["title"], t["due"]) for t in todos], [("to-do", "Book the venue", "2026-12-20")])
        code, out, _ = cli(self.root, "waiting", "--person", "ana", "--json")
        self.assertEqual(code, 0)
        kinds = [i["kind"] for i in json.loads(out)]
        self.assertEqual(kinds, ["step", "to-do"])
        code, out, _ = cli(self.root, "waiting", "--person", "ana")
        self.assertIn("To-do: Book the venue", out)
        self.assertNotIn("Ben's task", out)

    def test_cli_json(self):
        code, out, _ = cli(self.root, "waiting", "--person", "ana", "--json")
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)[0]["step_name"], "Everyone answers")

    def test_cli_text_names_the_run(self):
        code, out, _ = cli(self.root, "waiting", "--person", "ana")
        self.assertIn("Goals questionnaire", out)
        self.assertIn("answers", out)


class StatusTest(QueryCase, unittest.TestCase):
    def test_owed_and_given(self):
        self.ok("give", RUN, "answer", "--why", "mine", who="ana")
        status = queries.status(self.project(), RUN)
        answer = next(s for s in status["steps"] if s["id"] == "answer")
        self.assertEqual(answer["given_by"], ["ana"])
        self.assertEqual(answer["owed_by"], ["ben"])
        self.assertEqual(status["artifacts"][0]["id"], "demo:questionnaire/goals-questions")
        self.assertEqual(status["run"]["title"], "Goals questionnaire")

    def test_overdue_named_at_read_time(self):
        with at("2026-12-12T09:00:00+00:00"):
            status = queries.status(self.project(), RUN)
        answer = next(s for s in status["steps"] if s["id"] == "answer")
        self.assertEqual(answer["overdue_by"], ["ana", "ben"])
        self.assertEqual(answer["state"], "deadline passed, still owed by Ana and Ben")

    def test_unknown_run(self):
        code, _, err = cli(self.root, "status", "demo:run/nope")
        self.assertEqual(code, 1)


class FindTest(QueryCase, unittest.TestCase):
    def test_text_finds_body(self):
        ids = [r["id"] for r in queries.find(self.project(), text="next chapter")]
        self.assertEqual(ids, ["demo:questionnaire/goals-questions"])

    def test_type_filter(self):
        ids = [r["id"] for r in queries.find(self.project(), type="run")]
        self.assertEqual(ids, [RUN])

    def test_person_filter(self):
        ids = [r["id"] for r in queries.find(self.project(), person="ben")]
        self.assertIn(RUN, ids)
        self.assertIn("ben", ids)

    def test_band_filter(self):
        ids = [r["id"] for r in queries.find(self.project(), band="waiting")]
        self.assertEqual(ids, [RUN])


class ChangesTest(QueryCase, unittest.TestCase):
    def test_since(self):
        with at("2026-12-05T09:00:00+00:00"):
            self.ok("give", RUN, "answer", "--why", "mine", who="ana")
        changes = queries.changes(self.project(), "2026-12-04")
        self.assertEqual([c["who"] for c in changes], ["ana"])


class SuggestTest(QueryCase, unittest.TestCase):
    def test_suggests_trigger_without_starting_it(self):
        for who in ("ana", "ben"):
            self.ok("give", RUN, "answer", "--why", "mine", who=who)
        self.ok("give", RUN, "bring-together", "--why", "summary")
        before = len(self.project().runs)
        kinds = [s["kind"] for s in queries.suggest(self.project())]
        self.assertIn("trigger", kinds)
        text = next(s["text"] for s in queries.suggest(self.project()) if s["kind"] == "trigger")
        self.assertIn("meeting", text)
        self.assertEqual(len(self.project().runs), before)

    def test_suggests_overdue(self):
        with at("2026-12-12T09:00:00+00:00"):
            kinds = [s["kind"] for s in queries.suggest(self.project())]
        self.assertIn("overdue", kinds)

    def test_suggests_quiet_runs(self):
        with at("2026-12-30T09:00:00+00:00"):
            kinds = [s["kind"] for s in queries.suggest(self.project())]
        self.assertIn("quiet", kinds)


if __name__ == "__main__":
    unittest.main()

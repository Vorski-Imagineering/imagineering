import json
import unittest
from datetime import datetime, timedelta, timezone

from tests.support import cli
from tests.test_runs import RunCase, at
from holonlib import datafile, queries
from holonlib.log import ACTIONS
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

    def give_answer(self, when, who):
        with at(when):
            self.ok("give", RUN, "answer", "--why", "mine", who=who)

    def test_a_time_since_compares_moments_across_offsets(self):
        self.give_answer("2026-12-08T22:00:00+02:00", "ana")  # 20:00 UTC
        self.assertNotIn("ana", [c["who"] for c in queries.changes(self.project(), "2026-12-08T21:00:00+00:00")])
        self.assertIn("ana", [c["who"] for c in queries.changes(self.project(), "2026-12-08T19:00:00+00:00")])

    def test_a_later_offset_is_not_lost(self):
        self.give_answer("2026-12-08T20:30:00+00:00", "ben")
        self.assertIn("ben", [c["who"] for c in queries.changes(self.project(), "2026-12-08T22:00:00+02:00")])

    def test_a_plain_date_since_keeps_the_day_as_written(self):
        self.give_answer("2026-12-08T00:30:00+02:00", "ana")  # 7 December, 22:30 UTC
        self.assertIn("ana", [c["who"] for c in queries.changes(self.project(), "2026-12-08")])

    def test_a_time_without_offset_is_read_in_this_computers_zone(self):
        local = datetime(2026, 12, 8, 21, 0).astimezone()
        far = timezone(timedelta(hours=-11))  # written with an offset far from this computer's, so text and time disagree
        self.give_answer((local - timedelta(hours=1)).astimezone(far).isoformat(), "ana")
        self.give_answer((local + timedelta(hours=1)).astimezone(far).isoformat(), "ben")
        self.assertEqual([c["who"] for c in queries.changes(self.project(), "2026-12-08T21:00:00")], ["ben"])

    def test_an_empty_since_returns_every_action(self):
        self.give_answer("2026-12-08T22:00:00+02:00", "ana")
        _, actions = datafile.read(self.root / ACTIONS)
        self.assertGreater(len(actions), 0)
        self.assertEqual(len(queries.changes(self.project(), "")), len(actions))

    def test_an_action_time_without_offset_falls_back_to_text(self):
        self.assertTrue(queries._on_or_after("2026-12-08T22:00:00", "2026-12-08T21:00:00+00:00"))
        self.assertTrue(queries._on_or_after("not a time", "2026-12-08T21:00:00+00:00"))
        self.assertFalse(queries._on_or_after("0001-01-01T00:30:00+01:00", "2026-12-08T21:00:00+00:00"))

    def test_find_since_a_time_keeps_records_updated_that_day(self):
        with at("2026-12-08T10:00:00+00:00"):
            self.ok("add", "artifact", "--type", "to-do", "--title", "Book the venue", "--why", "agreed")
        ids = [r["id"] for r in queries.find(self.project(), since="2026-12-08T21:00:00+00:00")]
        self.assertIn("demo:to-do/book-the-venue", ids)

    def test_the_command_compares_moments_too(self):
        self.give_answer("2026-12-08T22:00:00+02:00", "ana")
        code, out, err = cli(self.root, "changes", "--since", "2026-12-08T21:00:00+00:00", "--json")
        self.assertEqual(code, 0, err)
        self.assertNotIn("ana", [c["who"] for c in json.loads(out)])
        code, out, err = cli(self.root, "changes", "--since", "2026-12-08T19:00:00+00:00", "--json")
        self.assertEqual(code, 0, err)
        self.assertIn("ana", [c["who"] for c in json.loads(out)])
        code, out, _ = cli(self.root, "changes", "--help")
        self.assertIn("offset", out)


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

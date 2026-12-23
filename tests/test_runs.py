import os
import shutil
import unittest
from pathlib import Path
from unittest import mock

from tests.support import PLUGIN, ProjectCase, cli
from holonlib import datafile, layout, runs
from holonlib.project import Project

FIXTURE = PLUGIN / "tests" / "fixtures" / "catalogue.js"


def at(when):
    return mock.patch.dict(os.environ, {"HOLON_NOW": when})


class RunCase(ProjectCase):
    def setUp(self):
        # Made at a fixed time, before every time the tests pin, so "changes since" never sees it.
        with at("2026-12-03T08:00:00+00:00"):
            self.make_project()
        shutil.copy(FIXTURE, self.root / ".imagineering" / "catalogue.js")

    def tearDown(self):
        self.drop_project()

    def ok(self, *args, who="victor"):
        code, out, err = cli(self.root, *args, who=who)
        self.assertEqual(code, 0, err)
        return out.strip()

    def start(self, *extra):
        with at("2026-12-03T09:00:00+00:00"):
            return self.ok("start-run", "questionnaire", "--title", "Goals questionnaire",
                           "--participants", "ana,ben", "--why", "plan goals", *extra)

    def run_record(self, run_id="demo:run/goals-questionnaire"):
        return Project(self.root).get(run_id)

    def step(self, name, run_id="demo:run/goals-questionnaire"):
        return next(s for s in self.run_record(run_id)["steps"] if s["id"] == name)

    def actions(self):
        return datafile.read(self.root / layout.actions(self.root))[1]


class StartRunTest(RunCase, unittest.TestCase):
    def test_start_makes_steps_and_parts(self):
        run_id = self.start()
        self.assertEqual(run_id, "demo:run/goals-questionnaire")
        run = self.run_record()
        self.assertEqual([s["id"] for s in run["steps"]], ["draft", "answer", "bring-together"])
        self.assertEqual(run["step"], "draft")
        self.assertEqual(run["started_by"], "victor")
        self.assertEqual(run["started"], "2026-12-03")
        self.assertEqual(run["participants"], ["ana", "ben"])
        self.assertEqual(self.step("draft")["band"], "waiting")
        self.assertEqual([p["person"] for p in self.step("draft")["people"]], ["victor"])
        self.assertEqual([p["person"] for p in self.step("answer")["people"]], ["ana", "ben"])
        self.assertEqual(self.step("answer")["people"][0]["asked"], "answers")
        self.assertEqual(self.step("answer")["band"], "not started")
        self.assertEqual(self.step("bring-together")["people"], [])
        self.assertEqual(run["state"], "waiting on Victor for the questions")

    def test_unknown_participant_refused(self):
        code, _, err = cli(self.root, "start-run", "questionnaire", "--title", "Q", "--participants", "zoe",
                           "--why", "x")
        self.assertEqual(code, 1)
        self.assertIn("Add them first", err)

    def test_unknown_process_refused(self):
        code, _, err = cli(self.root, "start-run", "nope", "--title", "Q", "--participants", "ana", "--why", "x")
        self.assertEqual(code, 1)
        self.assertIn("questionnaire", err)

    def test_outline_defaults_from_process(self):
        self.ok("start-run", "plan-a-chapter", "--title", "Chapter 3", "--participants", "ana", "--why", "x")
        run = self.run_record("demo:run/chapter-3")
        self.assertEqual(run["outline"][0]["id"], "goals")
        self.assertEqual(run["step"], "look-back")
        self.assertEqual(run["band"], "active")

    def test_child_run_links_both_ways(self):
        self.ok("start-run", "plan-a-chapter", "--title", "Chapter 3", "--participants", "ana", "--why", "x")
        child = self.start("--parent", "demo:run/chapter-3")
        self.assertEqual(self.run_record(child)["parent"], "demo:run/chapter-3")
        self.assertEqual(self.run_record("demo:run/chapter-3")["children"], [child])

    def test_start_names_one_lead(self):
        self.start()
        self.assertEqual(self.run_record()["responsible"], "victor")

    def test_start_with_another_lead(self):
        self.start("--lead", "ana")
        self.assertEqual(self.run_record()["responsible"], "ana")

    def test_start_with_unknown_lead_refused(self):
        with at("2026-12-03T09:00:00+00:00"):
            code, _, err = cli(self.root, "start-run", "questionnaire", "--title", "Goals questionnaire",
                               "--participants", "ana,ben", "--lead", "nobody", "--why", "plan goals", who="victor")
        self.assertNotEqual(code, 0)

    def test_start_logs_once(self):
        before = len(self.actions())
        self.start()
        self.assertEqual(len(self.actions()), before + 1)
        self.assertEqual(self.actions()[-1]["did"], "started run")


class GiveTest(RunCase, unittest.TestCase):
    def draft_done(self):
        self.start("--deadline", "2099-12-10")
        self.ok("add", "artifact", "--type", "questionnaire", "--title", "Goals questions",
                "--run", "demo:run/goals-questionnaire", "--step", "draft", "--why", "drafted")
        self.ok("give", "demo:run/goals-questionnaire", "draft", "--artifact", "demo:questionnaire/goals-questions",
                "--why", "drafted")

    def test_finishing_draft_opens_answer(self):
        self.draft_done()
        self.assertEqual(self.step("draft")["band"], "finished")
        self.assertEqual(self.run_record()["step"], "answer")
        self.assertEqual(self.step("answer")["band"], "waiting")
        self.assertEqual(self.run_record()["state"], "waiting on Ana and Ben for answers")

    def test_both_answers_finish_the_step(self):
        self.draft_done()
        self.ok("give", "demo:run/goals-questionnaire", "answer", "--why", "my answers", who="ana")
        self.assertEqual(self.step("answer")["band"], "waiting")
        self.assertEqual(self.run_record()["state"], "waiting on Ben for answers")
        self.ok("give", "demo:run/goals-questionnaire", "answer", "--why", "my answers", who="ben")
        self.assertEqual(self.step("answer")["band"], "finished")
        self.assertEqual(self.run_record()["step"], "bring-together")
        self.assertEqual(self.step("bring-together")["band"], "active")
        part = self.step("answer")["people"][1]
        self.assertTrue(part["done"])
        self.assertTrue(part["given"])

    def test_number_rule(self):
        self.draft_done()
        project = Project(self.root)
        run = project.get("demo:run/goals-questionnaire")
        next(s for s in run["steps"] if s["id"] == "answer")["complete"] = {"when": 1}
        project.save()
        self.ok("give", "demo:run/goals-questionnaire", "answer", "--why", "mine", who="ana")
        self.assertEqual(self.step("answer")["band"], "finished")

    def test_deadline_passing_never_completes(self):
        self.draft_done()
        with at("2100-01-01T09:00:00+00:00"):
            self.ok("give", "demo:run/goals-questionnaire", "answer", "--why", "late", who="ana")
        self.assertEqual(self.step("answer")["band"], "waiting")
        self.assertEqual(self.step("answer")["state"], "deadline passed, still owed by Ben")

    def test_unknown_person_refused(self):
        self.draft_done()
        code, _, err = cli(self.root, "give", "demo:run/goals-questionnaire", "answer", "--why", "x", who="zoe")
        self.assertEqual(code, 1)
        self.assertIn("Add them first", err)

    def test_someone_elses_person_step_refused(self):
        self.start()
        code, _, err = cli(self.root, "give", "demo:run/goals-questionnaire", "draft", "--why", "x", who="ana")
        self.assertEqual(code, 1)
        self.assertIn("Victor", err)

    def test_step_not_started_refused(self):
        self.start()
        code, _, err = cli(self.root, "give", "demo:run/goals-questionnaire", "answer", "--why", "x", who="ana")
        self.assertEqual(code, 1)
        self.assertIn("hasn't started", err)

    def test_last_step_finishes_all(self):
        self.draft_done()
        for who in ("ana", "ben"):
            self.ok("give", "demo:run/goals-questionnaire", "answer", "--why", "mine", who=who)
        self.ok("give", "demo:run/goals-questionnaire", "bring-together", "--why", "summary")
        run = self.run_record()
        self.assertEqual(run["state"], "all steps done")
        self.assertEqual(run["band"], "active")

    def test_give_leaving_the_step_open_says_who_is_owed(self):
        self.draft_done()
        out = self.ok("give", "demo:run/goals-questionnaire", "answer", "--why", "mine", who="ana")
        self.assertEqual(out, "demo:run/goals-questionnaire: waiting on Ben for answers")
        self.assertNotIn("finished", out)

    def test_give_finishing_the_step_says_where_the_flow_moved(self):
        self.draft_done()
        self.ok("give", "demo:run/goals-questionnaire", "answer", "--why", "mine", who="ana")
        out = self.ok("give", "demo:run/goals-questionnaire", "answer", "--why", "mine", who="ben")
        self.assertEqual(out, 'demo:run/goals-questionnaire: step "Everyone answers" finished; '
                              'the flow moved to "Bring the answers together" (open: anyone can do this)')

    def test_give_finishing_the_last_step_says_none_is_left(self):
        self.draft_done()
        for who in ("ana", "ben"):
            self.ok("give", "demo:run/goals-questionnaire", "answer", "--why", "mine", who=who)
        out = self.ok("give", "demo:run/goals-questionnaire", "bring-together", "--why", "summary")
        self.assertEqual(out, 'demo:run/goals-questionnaire: step "Bring the answers together" finished; '
                              'no step is left (all steps done)')

    def test_give_on_a_finished_step_prints_no_finished_line(self):
        self.draft_done()
        out = self.ok("give", "demo:run/goals-questionnaire", "draft", "--why", "again")
        self.assertNotIn("finished;", out)

    def test_artifact_given_is_linked(self):
        self.draft_done()
        art = Project(self.root).get("demo:questionnaire/goals-questions")
        self.assertEqual(art["runs"], [{"run": "demo:run/goals-questionnaire", "step": "draft", "role": "made"}])
        self.assertEqual(self.step("draft")["people"][0]["artifact"], "demo:questionnaire/goals-questions")


class FinishedRunTest(RunCase, unittest.TestCase):
    """A finished run (parked, dropped, grown, decided) stays finished; only step --band active|waiting reopens it."""

    RUN = "demo:run/goals-questionnaire"

    def park(self):
        self.start()
        self.ok("give", self.RUN, "draft", "--why", "drafted")
        self.ok("set", self.RUN, "band=finished", "state=parked: later", "--why", "park")

    def assert_parked(self):
        run = self.run_record()
        self.assertEqual((run["band"], run["state"]), ("finished", "parked: later"))

    def test_give_keeps_a_finished_run(self):
        self.park()
        self.ok("give", self.RUN, "answer", "--why", "mine", who="ana")
        self.assert_parked()

    def test_give_finishing_a_step_of_a_finished_run_does_not_say_it_moved(self):
        self.park()
        self.ok("give", self.RUN, "answer", "--why", "mine", who="ana")
        out = self.ok("give", self.RUN, "answer", "--why", "mine", who="ben")
        self.assertEqual(out, f'{self.RUN}: step "Everyone answers" finished; the flow stays finished (parked: later)')
        self.assert_parked()

    def test_step_without_band_keeps_a_finished_run(self):
        self.park()
        self.ok("step", self.RUN, "answer", "--state", "nudged", "--why", "nudge")
        self.assert_parked()

    def test_step_finishing_keeps_a_finished_run(self):
        self.park()
        # finishing the last steps too, as grow --apply finishes Grow: closing steps is not a reopen
        self.ok("step", self.RUN, "answer", "--band", "finished", "--state", "skipped", "--why", "skip")
        self.ok("step", self.RUN, "bring-together", "--band", "finished", "--state", "skipped", "--why", "skip")
        self.assert_parked()

    def test_step_band_active_reopens(self):
        self.park()
        self.ok("step", self.RUN, "answer", "--band", "active", "--state", "back", "--why", "reopen")
        run = self.run_record()
        self.assertEqual((run["band"], run["state"], run["step"]), ("active", "back", "answer"))

    def test_never_finished_run_still_ends_all_steps_done(self):
        self.start()
        self.ok("give", self.RUN, "draft", "--why", "drafted")
        for who in ("ana", "ben"):
            self.ok("give", self.RUN, "answer", "--why", "mine", who=who)
        self.ok("give", self.RUN, "bring-together", "--why", "summary")
        run = self.run_record()
        self.assertEqual((run["state"], run["band"]), ("all steps done", "active"))


class OpenStepTest(RunCase, unittest.TestCase):
    def test_open_step_with_people(self):
        self.ok("start-run", "plan-a-chapter", "--title", "Chapter 3", "--participants", "ana", "--why", "x")
        self.ok("step", "demo:run/chapter-3", "goals", "--ask", "ana,ben", "--asked", "their goals",
                "--due", "2099-12-10", "--why", "start goals")
        run = Project(self.root).get("demo:run/chapter-3")
        goals = next(s for s in run["steps"] if s["id"] == "goals")
        self.assertEqual(run["step"], "goals")
        self.assertEqual([p["person"] for p in goals["people"]], ["ana", "ben"])
        self.assertEqual(goals["people"][1]["due"], "2099-12-10")
        self.assertEqual(goals["band"], "waiting")
        self.assertEqual(goals["state"], "waiting on Ana and Ben for their goals")

    RUN = "demo:run/goals-questionnaire"

    def answers_given(self):
        self.start()
        self.ok("give", self.RUN, "draft", "--why", "drafted")
        for who in ("ana", "ben"):
            self.ok("give", self.RUN, "answer", "--why", "mine", who=who)
        self.assertEqual(self.step("answer")["state"], "done")

    def test_reopened_step_works_its_state_out_again(self):
        self.answers_given()
        self.ok("step", self.RUN, "answer", "--band", "waiting", "--ask", "ana", "--why", "look again")
        project = Project(self.root)
        answer = next(s for s in project.get(self.RUN)["steps"] if s["id"] == "answer")
        self.assertNotEqual(answer["state"], "done")
        self.assertEqual(answer["state"], runs.derived_state(project, answer))
        self.assertEqual(answer["state"], "waiting on Ana for answers")

    def test_reopened_active_step_works_its_state_out_again(self):
        self.answers_given()
        self.ok("step", self.RUN, "answer", "--band", "active", "--why", "look again")
        self.assertEqual(self.step("answer")["state"], "open: anyone can do this")

    def test_finished_band_without_state_reads_done(self):
        self.answers_given()
        self.ok("step", self.RUN, "answer", "--band", "waiting", "--state", "a second look", "--why", "again")
        self.ok("step", self.RUN, "answer", "--band", "finished", "--why", "looked")
        self.assertEqual(self.step("answer")["state"], "done")

    def test_given_state_wins(self):
        self.answers_given()
        self.ok("step", self.RUN, "answer", "--band", "finished", "--state", "not needed", "--why", "skip")
        self.assertEqual(self.step("answer")["state"], "not needed")
        self.ok("step", self.RUN, "answer", "--band", "waiting", "--state", "a second look", "--why", "again")
        self.assertEqual(self.step("answer")["state"], "a second look")


class AskAgainTest(RunCase, unittest.TestCase):
    """#148: naming someone in --ask who already gave owes their part again; what they gave is kept."""

    RUN = "demo:run/goals-questionnaire"

    def answers_given(self, *extra, note="first"):
        self.start(*extra)
        self.ok("give", self.RUN, "draft", "--note", "the draft", "--why", "drafted")
        for who in ("ana", "ben"):
            self.ok("give", self.RUN, "answer", "--note", note, "--why", "mine", who=who)

    def part(self, person, step="answer"):
        return next(p for p in self.step(step)["people"] if p["person"] == person)

    def test_reopened_step_waits_for_everyone_asked_again(self):
        self.answers_given()
        out = self.ok("step", self.RUN, "answer", "--band", "active", "--ask", "ana,ben",
                      "--asked", "a second look", "--why", "the report changed")
        self.assertEqual(out, f"{self.RUN}: waiting on Ana and Ben for a second look")
        self.ok("give", self.RUN, "answer", "--why", "looked", who="ben")
        self.assertEqual(self.step("answer")["band"], "waiting")
        self.assertEqual(self.step("answer")["state"], "waiting on Ana for a second look")
        self.assertIn("a second look", self.ok("waiting", "--person", "ana"))
        out = self.ok("give", self.RUN, "answer", "--why", "looked", who="ana")
        self.assertIn('step "Everyone answers" finished; the flow moved to "Bring the answers together"', out)

    def test_ask_again_without_band_reopens_a_finished_step(self):
        self.answers_given()
        self.ok("step", self.RUN, "answer", "--ask", "ana", "--why", "look again")
        self.assertEqual(self.step("answer")["band"], "waiting")
        self.assertEqual(self.step("answer")["state"], "waiting on Ana for answers")
        self.assertEqual(self.run_record()["step"], "answer")

    def test_ask_again_on_a_step_still_open(self):
        self.start()
        self.ok("give", self.RUN, "draft", "--why", "drafted")
        self.ok("give", self.RUN, "answer", "--why", "mine", who="ana")
        self.ok("step", self.RUN, "answer", "--ask", "ana", "--why", "look again")
        self.assertEqual(self.step("answer")["state"], "waiting on Ana and Ben for answers")

    def test_what_was_given_stays_in_the_record_and_the_history(self):
        self.start()
        self.ok("give", self.RUN, "draft", "--why", "drafted")
        self.ok("add", "artifact", "--type", "questionnaire", "--title", "Ana answers", "--why", "x")
        self.ok("give", self.RUN, "answer", "--note", "first", "--artifact", "demo:questionnaire/ana-answers",
                "--why", "mine", who="ana")
        before = self.part("ana")
        self.ok("step", self.RUN, "answer", "--ask", "ana", "--why", "look again")
        after = self.part("ana")
        self.assertFalse(after["done"])
        for field in ("given", "artifact", "note"):
            self.assertTrue(before[field])
            self.assertEqual(after[field], before[field])
        logged = self.actions()[-1]
        self.assertEqual(logged["did"], "opened step answer")
        self.assertEqual(logged["change"], {"answer.ana": [before, after]})
        self.ok("give", self.RUN, "answer", "--note", "second", "--why", "looked", who="ana")
        self.assertEqual(self.part("ana")["note"], "second")
        self.assertEqual(self.part("ana")["artifact"], "demo:questionnaire/ana-answers")
        self.assertIn(logged, self.actions())

    def test_old_due_date_is_not_carried_over(self):
        self.answers_given("--deadline", "2026-12-05")
        self.assertEqual(self.part("ana")["due"], "2026-12-05")
        with at("2026-12-10T09:00:00+00:00"):
            self.ok("step", self.RUN, "answer", "--ask", "ana", "--why", "look again")
            self.assertIsNone(self.part("ana")["due"])
            self.assertEqual(self.step("answer")["state"], "waiting on Ana for answers")
            self.ok("step", self.RUN, "answer", "--ask", "ben", "--due", "2026-12-20", "--why", "look again")
            self.assertEqual(self.part("ben")["due"], "2026-12-20")

    def test_someone_elses_old_answer_does_not_close_the_step(self):
        for when in ("any", 1):
            with self.subTest(when=when):
                self.drop_project()
                self.setUp()
                self.answers_given()
                project = Project(self.root)
                next(s for s in project.get(self.RUN)["steps"] if s["id"] == "answer")["complete"] = {"when": when}
                project.save()
                self.ok("step", self.RUN, "answer", "--band", "active", "--ask", "ana", "--why", "look again")
                self.ok("step", self.RUN, "answer", "--why", "a refresh")
                self.assertEqual(self.step("answer")["band"], "waiting")
                self.ok("give", self.RUN, "answer", "--why", "looked", who="ana")
                self.assertEqual(self.step("answer")["band"], "finished")

    def test_an_old_endorsement_does_not_speak_for_the_new_part(self):
        self.answers_given(note="endorsed")
        self.ok("step", self.RUN, "answer", "--ask", "ana", "--why", "the report changed")
        self.ok("give", self.RUN, "answer", "--why", "looked", who="ana")
        self.assertIsNone(self.part("ana")["note"])
        self.ok("give", self.RUN, "answer", "--why", "again, not asked", who="ben")
        self.assertEqual(self.part("ben")["note"], "endorsed")

    def test_hand_over_leaves_a_part_asked_again_with_its_person(self):
        self.answers_given()
        self.ok("step", self.RUN, "draft", "--band", "active", "--ask", "victor", "--why", "look again")
        out = self.ok("set", self.RUN, "responsible=ana", "--why", "hand over")
        self.assertEqual([(p["person"], p["note"]) for p in self.step("draft")["people"]], [("victor", "the draft")])
        self.assertIn("Still owed by Victor: Draft the questions", out)

    def test_after_a_hand_over_the_advice_says_asking_again_is_asking_again(self):
        self.answers_given()
        self.ok("step", self.RUN, "answer", "--ask", "victor", "--why", "join in")
        out = self.ok("set", self.RUN, "responsible=ana", "--why", "hand over")
        self.assertIn("if Ana already gave their part, this asks for it again", out)

    def test_ask_again_on_a_finished_flow_needs_a_band(self):
        self.answers_given()
        self.ok("set", self.RUN, "band=finished", "state=published", "--why", "done")
        before = self.run_record()
        code, _, err = cli(self.root, "step", self.RUN, "answer", "--ask", "ana", "--why", "look again")
        self.assertEqual(code, 1)
        self.assertIn("--band active", err)
        self.assertEqual(self.run_record(), before)
        self.ok("step", self.RUN, "answer", "--band", "active", "--ask", "ana", "--why", "look again")
        self.assertEqual(self.run_record()["state"], "waiting on Ana for answers")
        self.assertIn("answers", self.ok("waiting", "--person", "ana"))
        self.ok("set", self.RUN, "band=finished", "state=published", "--why", "went on")
        code, _, _ = cli(self.root, "step", self.RUN, "answer", "--ask", "ana", "--why", "once more")
        self.assertEqual(code, 1)  # asked again before and never gave: refused the same way

    def test_a_step_closed_without_someone_asked_again_stays_closed(self):
        self.answers_given()
        self.ok("step", self.RUN, "answer", "--band", "active", "--ask", "ana", "--why", "look again")
        self.ok("step", self.RUN, "answer", "--band", "finished", "--state", "went on without Ana", "--why", "time")
        self.ok("give", self.RUN, "answer", "--why", "one more thing", who="ben")
        self.assertEqual(self.step("answer")["band"], "finished")
        self.assertEqual(self.step("answer")["state"], "went on without Ana")

    def test_an_unreadable_log_leaves_the_part_as_it_was(self):
        self.answers_given()
        path = self.root / layout.actions(self.root)
        text = path.read_text(encoding="utf-8")
        path.write_text("<<<<<<< ours\n" + text, encoding="utf-8")
        code, _, _ = cli(self.root, "step", self.RUN, "answer", "--ask", "ana", "--why", "look again")
        self.assertEqual(code, 1)
        path.write_text(text, encoding="utf-8")
        self.assertTrue(self.part("ana")["done"])
        self.ok("step", self.RUN, "answer", "--ask", "ana", "--why", "look again")
        self.assertEqual(self.actions()[-1]["change"]["answer.ana"][0]["note"], "first")

    def test_closing_a_step_asks_nobody_again(self):
        self.answers_given()
        self.ok("step", self.RUN, "answer", "--band", "finished", "--ask", "ana", "--why", "closed")
        self.assertTrue(self.part("ana")["done"])
        self.assertNotIn("change", self.actions()[-1])


class HandOverTest(RunCase, unittest.TestCase):
    RUN = "demo:run/goals-questionnaire"

    def hand_over(self, to="ana"):
        return self.ok("set", self.RUN, f"responsible={to}", "--why", "hand over")

    def test_lead_steps_move_to_the_new_lead(self):
        self.start()
        out = self.hand_over()
        run = Project(self.root).get(self.RUN)
        draft = next(s for s in run["steps"] if s["id"] == "draft")
        self.assertEqual([p["person"] for p in draft["people"]], ["ana"])
        self.assertEqual(draft["state"], "waiting on Ana for the questions")
        self.assertEqual(run["state"], "waiting on Ana for the questions")
        self.assertEqual(run["responsible"], "ana")
        self.assertEqual(run["started_by"], "victor")
        self.assertIn("Moved to Ana: Draft the questions", out)

    def test_new_lead_already_asked_gets_one_part(self):
        self.start()
        self.ok("step", self.RUN, "draft", "--ask", "ana", "--why", "help")
        self.hand_over()
        self.assertEqual([p["person"] for p in self.step("draft")["people"]], ["ana"])

    def test_given_part_stays_as_it_was(self):
        self.start()
        self.ok("give", self.RUN, "draft", "--why", "drafted")
        out = self.hand_over()
        part = self.step("draft")["people"][0]
        self.assertEqual((part["person"], part["done"]), ("victor", True))
        self.assertNotIn("Moved to", out)

    def test_named_request_is_listed_not_moved(self):
        self.start()
        self.ok("give", self.RUN, "draft", "--why", "drafted")
        self.ok("step", self.RUN, "answer", "--ask", "victor", "--why", "join in")
        out = self.hand_over()
        parts = {p["person"]: p for p in self.step("answer")["people"]}
        self.assertEqual(set(parts), {"ana", "ben", "victor"})
        self.assertFalse(parts["victor"]["done"])
        self.assertIn("Still owed by Victor: Everyone answers", out)

    def test_hand_over_is_one_action(self):
        self.start()
        before = len(self.actions())
        self.hand_over()
        self.assertEqual(len(self.actions()), before + 1)

    def test_lead_can_still_be_cleared(self):
        self.start()
        self.ok("set", self.RUN, "responsible=null", "--why", "wrongly recorded")
        self.assertIsNone(self.run_record()["responsible"])
        self.assertEqual([p["person"] for p in self.step("draft")["people"]], ["victor"])

    def test_new_lead_who_already_gave_finishes_the_step_and_the_flow_moves_on(self):
        self.start()
        self.ok("step", self.RUN, "draft", "--ask", "ana", "--why", "help")
        self.ok("give", self.RUN, "draft", "--why", "drafted", who="ana")
        self.hand_over()
        run = self.run_record()
        self.assertEqual(self.step("draft")["band"], "finished")
        self.assertEqual(run["step"], "answer")
        self.assertEqual(run["state"], "waiting on Ana and Ben for answers")

    def test_unknown_new_lead_refused(self):
        self.start()
        for value in ("nobody", ""):
            code, _, _ = cli(self.root, "set", self.RUN, f"responsible={value}", "--why", "x", who="victor")
            self.assertEqual(code, 1, value)
        run = self.run_record()
        self.assertEqual(run["responsible"], "victor")
        self.assertEqual([p["person"] for p in self.step("draft")["people"]], ["victor"])


class ResearchBringTogetherTest(RunCase, unittest.TestCase):
    """#72: do-research's "Bring it together" must open the step before giving it; give refuses a step not started."""

    RUN = "demo:run/comparables"

    def setUp(self):
        super().setUp()
        shutil.copy(PLUGIN / "catalogue.js", self.root / ".imagineering" / "catalogue.js")
        self.ok("start-run", "research", "--title", "Comparables", "--participants", "victor", "--why", "x")
        self.ok("give", self.RUN, "plan", "--why", "planned")
        self.ok("give", self.RUN, "approve", "--why", "approved")
        self.assertEqual(self.step("research", self.RUN)["band"], "active")
        self.ok("step", self.RUN, "research", "--band", "finished", "--state", "phases done", "--why", "done")
        self.summary = "demo:summary/what-the-comparables-show"

    def test_research_bring_together_in_the_skill_order_is_accepted(self):
        # without opening the step first, the give is refused: closing research does not open the next step
        code, _, err = cli(self.root, "give", self.RUN, "bring-together", "--artifact", self.summary, "--why", "x",
                           who="victor")
        self.assertEqual(code, 1)
        self.assertIn("hasn't started", err)
        self.ok("step", self.RUN, "bring-together", "--why", "x")
        self.ok("add", "artifact", "--type", "summary", "--title", "What the comparables show",
                "--run", self.RUN, "--step", "bring-together", "--why", "summary")
        self.ok("give", self.RUN, "bring-together", "--artifact", self.summary, "--why", "summary")
        self.assertEqual(self.step("bring-together", self.RUN)["band"], "finished")


if __name__ == "__main__":
    unittest.main()

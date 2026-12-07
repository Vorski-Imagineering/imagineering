"""Decisions: their status (state), what a new one replaces, where it came from, and the meeting date."""

import unittest

from tests.support import ProjectCase, cli
from holonlib import check
from holonlib.project import Project

OLD, NEW, NOTES = "demo:decision/meet-monthly", "demo:decision/meet-weekly", "demo:meeting-notes/kick-off-notes"


class DecisionCase(ProjectCase):
    def setUp(self):
        self.make_project()
        self.ok("add", "artifact", "--type", "meeting-notes", "--title", "Kick-off notes", "--set", "held_on=2026-11-29",
                "--set", 'attended=["ana","ben"]', "--why", "logged the call")
        self.ok("add", "artifact", "--type", "decision", "--title", "Meet monthly", "--state", "agreed",
                "--set", "decided_on=2026-11-29", "--set", 'by=["ana","ben"]', "--set", f"source={NOTES}",
                "--why", "decided at the kick-off")

    def tearDown(self):
        self.drop_project()

    def ok(self, *args):
        code, out, err = cli(self.root, *args)
        self.assertEqual(code, 0, err)
        return out

    def refused(self, *args):
        code, _, err = cli(self.root, *args)
        self.assertNotEqual(code, 0)
        return err

    def get(self, record_id):
        return Project(self.root).get(record_id)

    def messages(self):
        return "\n".join(f"{p.id}: {p.message}" for p in check.check(self.root))


class StatusTest(DecisionCase, unittest.TestCase):
    def test_an_agreed_decision_is_finished_and_checks_clean(self):
        record = self.get(OLD)
        self.assertEqual((record["state"], record["band"], record["source"]), ("agreed", "finished", NOTES))
        self.assertEqual(self.messages(), "")

    def test_a_proposed_decision_stays_active_until_agreed(self):
        self.ok("add", "artifact", "--type", "decision", "--title", "Buy the tent", "--state", "proposed",
                "--set", "decided_on=2026-12-01", "--set", "source=Documents/proposal.md", "--why", "awaits the board")
        record = self.get("demo:decision/buy-the-tent")
        self.assertEqual((record["state"], record["band"]), ("proposed", "active"))
        self.ok("set", "demo:decision/buy-the-tent", "state=agreed", "--why", "the board agreed")
        self.assertEqual(self.get("demo:decision/buy-the-tent")["band"], "finished")
        self.assertEqual(self.messages(), "")

    def test_an_unknown_status_is_refused(self):
        self.assertIn("agreed, proposed, superseded",
                      self.refused("add", "artifact", "--type", "decision", "--title", "X", "--state", "maybe",
                                   "--why", "x"))
        self.assertIn("agreed, proposed, superseded", self.refused("set", OLD, "state=drafted", "--why", "x"))

    def test_bad_dates_and_missing_sources_are_refused(self):
        self.assertIn("decided_on", self.refused("set", OLD, "decided_on=29 Nov", "--why", "x"))
        self.assertIn("held_on", self.refused("set", NOTES, "held_on=2026", "--why", "x"))
        self.assertIn("demo:meeting-notes/nope", self.refused("set", OLD, "source=demo:meeting-notes/nope", "--why", "x"))

    def test_an_older_decision_with_another_state_can_still_be_edited(self):
        project = Project(self.root)
        project.get(OLD)["state"] = "drafted"
        project.save()
        self.assertIn("should be one of agreed, proposed, superseded", self.messages())
        self.ok("set", OLD, "body=Still monthly", "--why", "x")
        self.ok("set", OLD, "state=agreed", "--why", "it was agreed")
        self.assertEqual(self.messages(), "")


class ReplacesTest(DecisionCase, unittest.TestCase):
    def test_an_agreed_replacement_supersedes_the_old_decision(self):
        out = self.ok("add", "artifact", "--type", "decision", "--title", "Meet weekly", "--state", "agreed",
                      "--set", f"replaces={OLD}", "--set", "decided_on=2026-12-06", "--set", 'by=["ana"]',
                      "--why", "decided on a call")
        self.assertIn(f"Marked {OLD} superseded", out)
        old = self.get(OLD)
        self.assertEqual((old["state"], old["band"]), ("superseded", "finished"))
        self.assertEqual(self.messages(), "")

    def test_a_proposed_replacement_supersedes_only_once_agreed(self):
        self.ok("add", "artifact", "--type", "decision", "--title", "Meet weekly", "--state", "proposed",
                "--set", f"replaces={OLD}", "--why", "put to the board")
        self.assertEqual(self.get(OLD)["state"], "agreed")
        self.ok("set", NEW, "state=agreed", "--why", "the board agreed")
        self.assertEqual(self.get(OLD)["state"], "superseded")

    def test_replacing_something_that_is_not_a_decision_is_refused(self):
        for target, words in ((NOTES, "not a decision"), ("demo:decision/nope", "isn't in this project")):
            self.assertIn(words, self.refused("add", "artifact", "--type", "decision", "--title", "Meet weekly",
                                              "--state", "agreed", "--set", f"replaces={target}", "--why", "x"))
        self.assertIn("itself", self.refused("set", OLD, f"replaces={OLD}", "--why", "x"))

    def test_check_names_a_replaced_decision_still_standing(self):
        self.ok("add", "artifact", "--type", "decision", "--title", "Meet weekly", "--state", "agreed",
                "--set", f"replaces={OLD}", "--why", "x")
        project = Project(self.root)
        project.get(OLD).update(state="agreed", band="finished")
        project.get(NEW)["by"] = ["zoe"]
        project.save()
        found = self.messages()
        self.assertIn(f"replaces {OLD}, but that one is still 'agreed'", found)
        self.assertIn("zoe", found)

    def test_check_names_a_band_that_does_not_go_with_the_state(self):
        project = Project(self.root)
        project.get(OLD)["band"] = "active"
        project.save()
        self.assertIn("should be finished", self.messages())


if __name__ == "__main__":
    unittest.main()

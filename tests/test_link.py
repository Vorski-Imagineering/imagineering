"""Linking a record to a process after the fact, with how the process worked on it."""

import unittest

from tests.support import cli
from tests.test_check import CheckCase, RUN
from holonlib.project import Project


class LinkTest(CheckCase, unittest.TestCase):
    def setUp(self):
        super().setUp()
        self.doc = self.ok("add", "artifact", "--type", "document", "--title", "Fund structure",
                           "--why", "a memo for advisors")

    def record(self, record_id):
        return Project(self.root).get(record_id)

    def test_link_adds_both_sides_and_logs(self):
        self.ok("link", self.doc, "--run", RUN, "--step", "answer", "--role", "reviews",
                "--why", "reviewed on the call")
        self.assertIn({"run": RUN, "step": "answer", "role": "reviews"}, self.record(self.doc)["runs"])
        self.assertIn(self.doc, self.record(RUN)["artifacts"])
        last = self.actions()[-1]
        self.assertEqual(last["did"], "linked")
        self.assertEqual(last["on"], [self.doc, RUN])

    def test_link_refuses_a_duplicate(self):
        self.ok("link", self.doc, "--run", RUN, "--step", "answer", "--role", "reviews", "--why", "x")
        code, _, err = cli(self.root, "link", self.doc, "--run", RUN, "--step", "answer", "--role", "reviews",
                           "--why", "x")
        self.assertEqual(code, 1)
        self.assertIn("already", err)

    def test_the_same_process_may_work_on_it_twice_in_different_ways(self):
        self.ok("link", self.doc, "--run", RUN, "--step", "draft", "--role", "drafts", "--why", "x")
        self.ok("link", self.doc, "--run", RUN, "--step", "answer", "--role", "reviews", "--why", "x")
        self.assertEqual(len(self.record(self.doc)["runs"]), 2)
        self.assertEqual(self.record(RUN)["artifacts"].count(self.doc), 1)

    def test_link_refuses_an_unknown_role(self):
        code, _, _ = cli(self.root, "link", self.doc, "--run", RUN, "--step", "answer", "--role", "edits",
                         "--why", "x")
        self.assertEqual(code, 2)

    def test_link_refuses_an_unknown_step(self):
        code, _, err = cli(self.root, "link", self.doc, "--run", RUN, "--step", "nope", "--role", "uses",
                           "--why", "x")
        self.assertEqual(code, 1)
        self.assertIn("nope", err)

    def test_link_refuses_a_person_or_a_run(self):
        for wrong in ("ana", RUN):
            code, _, err = cli(self.root, "link", wrong, "--run", RUN, "--step", "answer", "--role", "uses",
                               "--why", "x")
            self.assertEqual(code, 1, wrong)

    def test_add_artifact_takes_the_new_roles(self):
        new = self.ok("add", "artifact", "--type", "document", "--title", "Story", "--run", RUN,
                      "--step", "draft", "--role-in-run", "starts", "--why", "x")
        self.assertEqual(self.record(new)["runs"], [{"run": RUN, "step": "draft", "role": "starts"}])


class LinkCheckTest(CheckCase, unittest.TestCase):
    def test_unknown_role_is_a_problem(self):
        self.edit(lambda p: p.get("demo:questionnaire/goals-questions")["runs"].append({"run": RUN, "role": "edits"}))
        self.assertTrue(any("edits" in m for m in self.messages()))

    def test_old_roles_and_links_without_a_step_are_fine(self):
        def change(p):
            runs = p.get("demo:questionnaire/goals-questions")["runs"]
            runs.append({"run": RUN, "role": "used"})
            runs.append({"run": RUN, "step": "answer", "role": "made"})
        self.edit(change)
        self.assertEqual(self.messages(), [])


if __name__ == "__main__":
    unittest.main()

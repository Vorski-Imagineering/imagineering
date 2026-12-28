"""Flows inside flows, the lines between them, going back, and questions."""

import json
import tempfile
import unittest
from pathlib import Path

from tests.support import cli
from tests.test_runs import RunCase
from holonlib import datafile, tree
from holonlib.project import Project

JOURNEY = {"id": "life", "name": "A life", "purpose": "test", "length": "long", "steps": [
    {"id": s, "name": s.capitalize(), "who": {"kind": "any"}, "gives": s} for s in ("draft", "agree", "live")]}
WHOLE = {"id": "whole", "name": "A whole", "purpose": "test", "length": "long", "steps": [
    {"id": "parts", "name": "Parts", "who": {"kind": "any"}, "gives": "the parts",
     "complete": {"when": "flows", "reach": "agree"}},
    {"id": "after", "name": "After", "who": {"kind": "any"}, "gives": "the rest"}]}


class TreeCase(RunCase):
    def setUp(self):
        super().setUp()
        self.pack = tempfile.TemporaryDirectory()
        base = Path(self.pack.name)
        (base / "pack.json").write_text(json.dumps({"id": "test-pack", "name": "Test pack", "version": "1"}))
        for journey in (JOURNEY, WHOLE):
            folder = base / "processes" / journey["id"]
            folder.mkdir(parents=True)
            datafile.write(folder / "process.js", "process", [journey])
        (base / "types" / "charter").mkdir(parents=True)
        (base / "types" / "charter" / "TYPE.md").write_text("---\nname: Charter\npurpose: x\n---\n")
        self.ok("add-journeys", str(base), "--why", "test")

    def tearDown(self):
        self.pack.cleanup()
        super().tearDown()

    def flow(self, title, parent=None, journey="life", step=None):
        extra = (["--parent", parent] if parent else []) + (["--in-step", step] if step else [])
        return self.ok("start-run", journey, "--title", title, "--participants", "ana", "--why", "t", *extra)

    def refused(self, *args):
        code, _, err = cli(self.root, *args)
        self.assertEqual(code, 1, err)
        return err

    def clean(self):
        code, out, err = cli(self.root, "check")
        self.assertEqual(code, 0, out + err)


class PackTest(TreeCase, unittest.TestCase):
    def test_journeys_and_types_come_in_marked(self):
        _, entries = datafile.read(self.root / ".imagineering" / "catalogue.js")
        found = {(e["kind"], e["id"]): e.get("from") for e in entries}
        self.assertEqual(found[("process", "life")], "test-pack")
        self.assertEqual(found[("type", "charter")], "test-pack")
        self.assertIn(("process", "questionnaire"), found)

    def test_folder_without_pack_refused(self):
        with tempfile.TemporaryDirectory() as empty:
            self.assertIn("pack.json", self.refused("add-journeys", empty, "--why", "t"))


class MoveTest(TreeCase, unittest.TestCase):
    def test_move_keeps_both_lists_right(self):
        a, b = self.flow("A"), self.flow("B")
        c = self.flow("C", parent=a)
        self.ok("move", c, "--into", b, "--why", "belongs there")
        self.assertEqual(self.run_record(a)["children"], [])
        self.assertEqual(self.run_record(b)["children"], [c])
        self.assertEqual(self.run_record(c)["parent"], b)
        self.ok("move", c, "--top", "--why", "alone")
        self.assertEqual(self.run_record(b)["children"], [])
        self.clean()

    def test_no_circles(self):
        a = self.flow("A")
        b = self.flow("B", parent=a)
        c = self.flow("C", parent=b)
        self.assertIn("inside", self.refused("move", a, "--into", c, "--why", "t"))
        self.assertIn("inside", self.refused("move", a, "--into", a, "--why", "t"))

    def test_set_cannot_break_the_tree(self):
        a, b = self.flow("A"), self.flow("B")
        self.assertIn("holon.py move", self.refused("set", a, "parent=" + b, "--why", "t"))

    def test_check_finds_a_tree_broken_by_hand(self):
        a = self.flow("A")
        b = self.flow("B", parent=a)
        project = Project(self.root)
        project.get(a)["children"] = []
        project.save()
        code, out, err = cli(self.root, "check")
        self.assertEqual(code, 1)
        self.assertIn("doesn't list it", out + err)
        project.get(a).update(parent=b, children=[b])
        project.get(b).update(parent=a, children=[a])
        project.save()
        self.assertIn("is inside itself", "".join(cli(self.root, "check")[1:]))

    def test_tree_in_words(self):
        a = self.flow("A")
        self.flow("B", parent=a)
        self.assertEqual([l.split(":")[0] for l in self.ok("tree").splitlines()], ["A", "  B"])

    def test_a_stage_named_for_what_is_reached_is_not_claimed_early(self):
        journey = dict(JOURNEY, names="reached", steps=[dict(s, stays=s["id"] == "live") for s in JOURNEY["steps"]])
        run = {"band": "waiting", "step": "agree", "steps": [
            {"id": "draft", "name": "Draft", "band": "finished"}, {"id": "agree", "name": "Agree", "band": "waiting"},
            {"id": "live", "name": "Live", "band": "not started"}]}
        self.assertEqual(tree.where(run, journey), "Draft, next: agree")
        self.assertEqual(tree.where(dict(run, step="live"), journey), "Live")


class StepOfFlowsTest(TreeCase, unittest.TestCase):
    def test_step_waits_for_the_flows_inside_it(self):
        whole = self.flow("Whole", journey="whole")
        self.assertIn("none yet", self.refused("give", whole, "parts", "--why", "t"))
        one, two = (self.flow(t, parent=whole, step="parts") for t in ("One", "Two"))
        for run in (one, two):
            self.ok("give", run, "draft", "--why", "t")
        self.ok("give", one, "agree", "--why", "t")
        self.assertIn("waits for Two", self.refused("give", whole, "parts", "--why", "t"))
        self.ok("give", two, "agree", "--why", "t")
        self.ok("give", whole, "parts", "--why", "t")
        self.assertEqual(self.run_record(whole)["step"], "after")
        self.clean()

    def test_unknown_step_refused_and_nothing_started(self):
        whole = self.flow("Whole", journey="whole")
        self.refused("start-run", "life", "--title", "X", "--participants", "ana", "--parent", whole,
                     "--in-step", "nope", "--why", "t")
        self.assertEqual(len(Project(self.root).runs), 1)


class LinesTest(TreeCase, unittest.TestCase):
    def test_lines_and_what_holds_work_back(self):
        a, b = self.flow("A"), self.flow("B")
        self.ok("connect", a, "waits-for", b, "--step", "agree", "--why", "t")
        self.ok("connect", a, "hands-to", b, "--what", "a need", "--why", "t")
        project = Project(self.root)
        self.assertEqual([r["id"] for r in tree.held_by(project, project.get(a))], [b])
        for step in ("draft", "agree"):
            self.ok("give", b, step, "--why", "t")
        project = Project(self.root)
        self.assertEqual(tree.held_by(project, project.get(a)), [])
        self.clean()
        self.ok("connect", a, "waits-for", b, "--remove", "--why", "t")
        self.assertEqual([l["kind"] for l in self.run_record(a)["links"]], ["hands-to"])

    def test_two_flows_cannot_wait_for_each_other(self):
        a, b, c = self.flow("A"), self.flow("B"), self.flow("C")
        self.ok("connect", a, "waits-for", b, "--why", "t")
        self.ok("connect", b, "waits-for", c, "--why", "t")
        self.assertIn("already waits", self.refused("connect", c, "waits-for", a, "--why", "t"))
        self.ok("connect", c, "hands-to", a, "--why", "giving in a circle is fine")


class GoBackTest(TreeCase, unittest.TestCase):
    def test_later_steps_are_done_again(self):
        run = self.flow("A")
        for step in ("draft", "agree", "live"):
            self.ok("give", run, step, "--note", "first " + step, "--why", "t")
        self.ok("step", run, "agree", "--again", "--why", "the review changed it")
        record = self.run_record(run)
        self.assertEqual([s["band"] for s in record["steps"]], ["finished", "waiting", "not started"])
        self.assertEqual((record["step"], record["band"], len(record["rounds"])), ("agree", "waiting", 1))
        self.ok("give", run, "agree", "--why", "t")
        self.assertEqual(self.run_record(run)["step"], "live")  # not "all steps done"
        logged = next(a for a in self.actions() if a["did"].startswith("went back"))
        self.assertEqual(logged["change"]["live"][0]["people"][0]["note"], "first live")
        self.clean()

    def test_nothing_to_go_back_over(self):
        self.assertIn("nothing to go back", self.refused("step", self.flow("A"), "agree", "--again", "--why", "t"))


class QuestionTest(TreeCase, unittest.TestCase):
    def test_ask_and_answer(self):
        run = self.flow("A")
        q = self.ok("ask", run, "Who is it for?", "--of", "ana", "--holds", "--option", "Us", "--option", "Them",
                    "--why", "t")
        self.assertIn("Who is it for?", self.ok("waiting", "--person", "ana"))
        self.assertEqual(self.ok("waiting", "--person", "ben"), "Nothing.")
        self.refused("answer", q, "--why", "t")
        self.ok("answer", q, "For us, first.", "--why", "said it")
        record = Project(self.root).get(q)
        self.assertEqual((record["state"], record["answer"], record["answered_by"]), ("answered", "For us, first.", "ana"))
        self.assertEqual(record["runs"][0]["step"], "draft")
        self.assertEqual(self.ok("waiting", "--person", "ana"), "Nothing.")
        self.clean()

    def test_a_question_does_not_move_the_flow(self):
        run = self.flow("A")
        before = self.run_record(run)["step"], self.run_record(run)["band"]
        self.ok("ask", run, "Why?", "--why", "t")
        self.assertEqual((self.run_record(run)["step"], self.run_record(run)["band"]), before)


class StandTest(TreeCase, unittest.TestCase):
    def test_what_is_said_and_taken_back(self):
        run = self.flow("A")
        (self.root / "a.md").write_text("one")
        self.ok("stand", run, "--talked", "done", "--written", "a.md", "--blocked", "A name.", "--hours", "1.5",
                "--more", "8:a week with a check", "--why", "t")
        stand = self.run_record(run)["stand"]
        self.assertEqual((stand["talked"]["state"], stand["written"]["file"], stand["hours"]), ("done", "a.md", 1.5))
        self.assertEqual(stand["more"], [{"hours": 8, "when": "a week with a check"}])
        self.ok("stand", run, "--blocked", "", "--hours", "unknown", "--talked", "no", "--why", "t")
        stand = self.run_record(run)["stand"]
        self.assertNotIn("blocked", stand)
        self.assertNotIn("talked", stand)
        self.assertIsNone(stand["hours"])
        self.assertIn("hours", stand)  # unknown is not the same as never asked
        self.clean()

    def test_a_page_that_changed_since_is_named(self):
        run = self.flow("A")
        (self.root / "a.md").write_text("one")
        self.ok("stand", run, "--written", "a.md", "--why", "t")
        self.assertIn("Every page", self.ok("stand"))
        (self.root / "a.md").write_text("two")
        self.assertIn("a.md has changed", self.ok("stand"))
        self.ok("stand", run, "--why", "read it: nothing to change here")
        self.assertIn("Every page", self.ok("stand"))

    def test_replaced_is_marked_and_kept(self):
        a, b = self.flow("A"), self.flow("B")
        self.ok("stand", a, "--replaced", "B does this now", "--replaced-by", b, "--why", "t")
        record = self.run_record(a)
        self.assertEqual((record["band"], record["state"], record["stand"]["replaced_by"]), ("finished", "replaced", [b]))
        self.clean()

    def test_nonsense_refused(self):
        run = self.flow("A")
        self.assertIn("no file", self.refused("stand", run, "--written", "none.md", "--why", "t"))
        self.assertIn("not a number", self.refused("stand", run, "--hours", "some", "--why", "t"))
        self.assertIn("look like", self.refused("stand", run, "--more", "8", "--why", "t"))


class BorderTest(TreeCase, unittest.TestCase):
    def test_found_then_settled(self):
        a, b = self.flow("A"), self.flow("B")
        self.ok("border", "Old contacts", a, b, "--state", "nobody", "--note", "both leave it out", "--why", "t")
        self.ok("border", "Old contacts", b, a, "--state", "both", "--why", "agreed")
        found = Project(self.root).artifacts["border"]
        self.assertEqual([(r["state"], r["band"], r["body"]) for r in found], [("both", "finished", "both leave it out")])
        self.assertIn(found[0]["id"], self.run_record(b)["artifacts"])
        self.assertIn("two flows", self.refused("border", "X", a, a, "--state", "both", "--why", "t"))
        self.clean()


if __name__ == "__main__":
    unittest.main()

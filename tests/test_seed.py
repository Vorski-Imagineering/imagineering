import os
import shutil
import unittest
from unittest import mock

from tests.support import PLUGIN, ProjectCase, cli
from holonlib.project import Project
from holonlib import catalogue, datafile


class SeedProcessTest(unittest.TestCase):
    def test_seed_is_in_the_catalogue(self):
        found = {p["id"]: p for p in datafile.read(PLUGIN / "catalogue.js")[1] if p.get("kind") == "process"}
        self.assertIn("seed", found)
        seed = found["seed"]
        self.assertEqual([s["id"] for s in seed["steps"]],
                         ["capture", "develop", "share", "decide", "grow"])
        self.assertEqual(seed["may_trigger"], ["research", "meeting", "questionnaire", "workshop"])
        self.assertEqual(seed["name"], "Seed an idea")
        self.assertEqual(seed["length"], "long")
        self.assertEqual(seed["skills"], ["capture-seed", "develop-seed", "grow-seed"])
        for step in seed["steps"]:
            self.assertEqual(step["who"], {"kind": "person", "ref": "starter"})

    def test_capture_records_what_kind_each_source_is(self):
        """grow carries each source with "captured … from <purpose>", so capture-seed sets the purpose."""
        text = (PLUGIN / "processes" / "seed" / "skills" / "capture-seed" / "SKILL.md").read_text()
        self.assertIn('--set purpose="a ChatGPT thread"', text)

    def test_brief_template_has_the_fields(self):
        keys = set(catalogue.front_matter(PLUGIN / "processes" / "seed" / "templates" / "seed-brief.md"))
        self.assertEqual(keys, {"name", "holon", "look", "public", "sentence", "why"})


TITLE = "Neighbourhood repair cafe"
SKILL = PLUGIN / "processes" / "seed" / "skills" / "develop-seed" / "SKILL.md"
RUN = "demo:run/neighbourhood-repair-cafe"


class SeedJourneyCase(ProjectCase, unittest.TestCase):
    """Park and bring back use the data as it is: a parked seed is a finished run with a state."""

    def setUp(self):
        self.make_project()
        shutil.copy(PLUGIN / "catalogue.js", self.root / ".imagineering" / "catalogue.js")

    def tearDown(self):
        self.drop_project()

    def ok(self, *args):
        code, out, err = cli(self.root, *args)
        self.assertEqual(code, 0, err)
        return out

    def start_and_park(self, when):
        with mock.patch.dict(os.environ, {"HOLON_NOW": when}):
            self.ok("start-run", "seed", "--title", TITLE, "--participants", "victor",
                    "--slug", "neighbourhood-repair-cafe", "--why", "new idea")
            self.ok("set", RUN, "band=finished", "state=parked: waiting for funding", "--why", "x")

    def test_parked_seed_is_not_waiting(self):
        self.start_and_park("2026-12-16T09:00:00+00:00")
        self.assertNotIn(TITLE, self.ok("waiting", "--person", "victor"))

    def test_parked_seed_gets_no_nudge(self):
        self.start_and_park("2026-11-10T09:00:00+00:00")
        self.assertNotIn(TITLE, self.ok("suggest"))

    def test_bring_back_reopens_decide(self):
        self.start_and_park("2026-12-16T09:00:00+00:00")
        self.ok("step", RUN, "decide", "--band", "active", "--state", "brought back: the grant came through",
                "--why", "x")
        run = Project(self.root).get(RUN)
        self.assertEqual(run["step"], "decide")
        self.assertNotEqual(run["band"], "finished")
        self.assertEqual(run["state"], "brought back: the grant came through")
        self.assertIn('decide --band active --state "brought back: <what brought it back>"', SKILL.read_text())

    def test_decide_after_share_is_skipped(self):
        """develop-seed's own commands: Share closed as not needed, then Decide opened, so the decision can be given."""
        self.ok("start-run", "seed", "--title", TITLE, "--participants", "victor",
                "--slug", "neighbourhood-repair-cafe", "--why", "new idea")
        self.ok("give", RUN, "capture", "--why", "x")
        self.ok("give", RUN, "develop", "--why", "x")
        self.ok("step", RUN, "share", "--band", "finished", "--state", "not needed", "--why", "x")
        code, _, err = cli(self.root, "give", RUN, "decide", "--why", "x")
        self.assertNotEqual(code, 0)  # without opening Decide, the give is refused
        self.assertIn("Open it first", err)
        self.ok("step", RUN, "decide", "--why", "x")
        self.ok("give", RUN, "decide", "--why", "decided")
        self.assertEqual(Project(self.root).get(RUN)["step"], "grow")
        text = SKILL.read_text()
        closed = text.index('share --band finished --state "not needed"')
        self.assertIn("holon step <run id> decide --why", text[closed:text.index("## Decide")])

    def test_decide_after_share_is_given(self):
        """Giving Share opens Decide by itself."""
        self.ok("start-run", "seed", "--title", TITLE, "--participants", "victor",
                "--slug", "neighbourhood-repair-cafe", "--why", "new idea")
        for step in ("capture", "develop", "share", "decide"):
            self.ok("give", RUN, step, "--why", "x")
        self.assertEqual(Project(self.root).get(RUN)["step"], "grow")


    def test_share_example_puts_each_share_on_its_own_line(self):
        lines = SKILL.read_text().splitlines()
        at = next(i for i, line in enumerate(lines) if 'body="<the body as it was>' in line)
        self.assertTrue(lines[at + 1].startswith("Shared as a PDF on"), lines[at:at + 2])
        self.ok("add", "artifact", "--type", "document", "--title", "Concept", "--set", "body=old", "--why", "x")
        concept = next(d for d in Project(self.root).artifacts["document"] if d["title"] == "Concept")["id"]
        self.ok("set", concept, "body=old\nShared as a PDF on 1 Jan 2027 with Ana.", "--why", "concept shared")
        body = Project(self.root).get(concept)["body"]
        self.assertEqual(body.splitlines(), ["old", "Shared as a PDF on 1 Jan 2027 with Ana."])


if __name__ == "__main__":
    unittest.main()

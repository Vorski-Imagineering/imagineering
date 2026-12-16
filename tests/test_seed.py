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

    def test_brief_template_has_the_fields(self):
        keys = set(catalogue.front_matter(PLUGIN / "processes" / "seed" / "templates" / "seed-brief.md"))
        self.assertEqual(keys, {"name", "holon", "look", "public", "sentence", "why"})


TITLE = "Neighbourhood repair cafe"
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
        self.ok("step", RUN, "decide", "--band", "active", "--why", "x")
        run = Project(self.root).get(RUN)
        self.assertEqual(run["step"], "decide")
        self.assertNotEqual(run["band"], "finished")


if __name__ == "__main__":
    unittest.main()

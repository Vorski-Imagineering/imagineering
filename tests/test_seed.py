import unittest

from tests.support import PLUGIN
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
        for step in seed["steps"]:
            self.assertEqual(step["who"], {"kind": "person", "ref": "starter"})

    def test_brief_template_has_the_fields(self):
        keys = set(catalogue.front_matter(PLUGIN / "processes" / "seed" / "templates" / "seed-brief.md"))
        self.assertEqual(keys, {"name", "holon", "look", "public", "sentence", "why"})


if __name__ == "__main__":
    unittest.main()

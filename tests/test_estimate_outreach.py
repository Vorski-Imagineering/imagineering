"""The outreach estimate: dated weeks, limits, the law and people's hours are checked, the arithmetic holds."""

import copy
import datetime as dt
import importlib.util
import json
import unittest

from tests.support import PLUGIN

FOLDER = PLUGIN / "skills" / "estimate-outreach"
spec = importlib.util.spec_from_file_location("estimate_outreach", FOLDER / "estimate.py")
estimate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(estimate)
EXAMPLE = json.loads((FOLDER / "example-plan.json").read_text(encoding="utf-8"))


def run(plan):
    e = estimate.Estimate(copy.deepcopy(plan))
    e.build()
    return e


class EstimateOutreachTest(unittest.TestCase):
    def test_example_renders_with_dates_and_decision(self):
        e = run(EXAMPLE)
        text = e.render(days=True)
        self.assertIn("Fri 12 Feb", text)
        self.assertIn("## Day by day", text)
        self.assertNotIn(dt.date(2027, 1, 6), e.workdays(0))          # the holiday is not a working day
        for section in ("## Week by week", "## Expected results", "## Checks", "## Calendar"):
            self.assertIn(section, text)

    def test_requests_add_up(self):
        e = run(EXAMPLE)
        self.assertAlmostEqual(sum(e.requests.values()), sum(s["requests"] for s in EXAMPLE["segments"]))

    def test_sender_over_linkedin_limit_is_flagged(self):
        plan = copy.deepcopy(EXAMPLE)
        plan["segments"][0]["requests"] = 600
        self.assertTrue(any("over the 100 a week" in f for f in run(plan).flags))
        self.assertFalse(any("over the 100 a week" in f for f in run(EXAMPLE).flags))

    def test_cold_email_in_spain_is_flagged(self):
        plan = copy.deepcopy(EXAMPLE)
        plan["segments"][1]["channels"] = ["linkedin", "email"]
        self.assertTrue(any("email in ES" in f and "LSSI" in f for f in run(plan).flags))

    def test_person_over_their_hours_is_flagged(self):
        plan = copy.deepcopy(EXAMPLE)
        plan["people"]["Ben"]["hours_per_week"] = 2
        self.assertTrue(any("Ben has" in f for f in run(plan).flags))

    def test_small_segment_is_flagged(self):
        plan = copy.deepcopy(EXAMPLE)
        plan["segments"][2]["requests"] = 60
        self.assertTrue(any("too few to compare" in f for f in run(plan).flags))

    def test_samples_wait_for_replies(self):
        e = run(EXAMPLE)
        first_send = e.setup
        for w in range(first_send + 1):
            self.assertFalse(any("free sample" in n for n in e.notes[w].get("Carla", [])), w)

    def test_by_hand_costs_more_than_with_ai(self):
        hand = copy.deepcopy(EXAMPLE)
        hand["ai"] = False
        total = lambda e: sum(m for w in e.work.values() for m in w.values())
        self.assertGreater(total(run(hand)), total(run(EXAMPLE)))

    def test_skill_points_at_its_files(self):
        skill = (FOLDER / "SKILL.md").read_text(encoding="utf-8")
        for name in ("reference.md", "estimate.py", "example-plan.json", "documents-folder"):
            self.assertIn(name, skill)

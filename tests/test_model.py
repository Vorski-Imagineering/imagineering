import os
import unittest
from unittest import mock

from tests import support  # noqa: F401
from holonlib import model


class SlugTest(unittest.TestCase):
    def test_plain(self):
        self.assertEqual(model.slugify("Chapter 3, Q1 2027"), "chapter-3-q1-2027")

    def test_accents_transliterate(self):
        self.assertEqual(model.slugify("Zdeněk Čapek"), "zdenek-capek")
        self.assertEqual(model.slugify("João Gonçalves"), "joao-goncalves")

    def test_nothing_left_raises(self):
        with self.assertRaises(ValueError):
            model.slugify("!!!")

    def test_length_capped_without_trailing_hyphen(self):
        slug = model.slugify("word " * 40)
        self.assertLessEqual(len(slug), 60)
        self.assertFalse(slug.endswith("-"))


class IdTest(unittest.TestCase):
    def test_make(self):
        self.assertEqual(model.make_id("coherence", "run", "chapter-3"), "coherence:run/chapter-3")

    def test_parse(self):
        self.assertEqual(model.parse_id("coherence:to-do/send-deck"), ("coherence", "to-do", "send-deck"))

    def test_parse_rejects_bad(self):
        for bad in ("bad id", "coherence:run", "Coherence:run/x", "coherence:run/x y"):
            with self.assertRaises(ValueError, msg=bad):
                model.parse_id(bad)

    def test_make_rejects_bad_parts(self):
        with self.assertRaises(ValueError):
            model.make_id("Coherence", "run", "x")


class ConstantsTest(unittest.TestCase):
    def test_bands_and_evidence(self):
        self.assertEqual(model.BANDS, ("not started", "active", "waiting", "finished"))
        self.assertEqual(
            model.EVIDENCE,
            ("assumed", "reported", "observed", "simulated", "validated", "contradicted"),
        )
        self.assertEqual(model.WHO_KINDS, ("person", "role", "everyone", "any"))

    def test_artifacts_may_sit_in_a_folder(self):
        self.assertIn("folder", model.ORDER["artifact"])

    def test_orders_start_with_spec_fields(self):
        self.assertEqual(model.ORDER["run"][:4], ["id", "process", "title", "state"])
        self.assertEqual(model.ORDER["action"][:5], ["when", "who", "did", "on", "why"])
        self.assertEqual(model.ORDER["person"], ["id", "name", "organisation", "role", "bio"])


class ClockTest(unittest.TestCase):
    def test_now_and_today_honour_override(self):
        with mock.patch.dict(os.environ, {"HOLON_NOW": "2026-12-03T10:15:00+00:00"}):
            self.assertEqual(model.now(), "2026-12-03T10:15:00+00:00")
            self.assertEqual(model.today(), "2026-12-03")

    def test_now_has_seconds_and_offset(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("HOLON_NOW", None)
            self.assertRegex(model.now(), r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d[+-]\d\d:\d\d$")


if __name__ == "__main__":
    unittest.main()

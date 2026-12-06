import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from tests import support  # noqa: F401
import settings
from holonlib import datafile


class SettingsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_missing_is_none(self):
        self.assertIsNone(settings.get("Me", self.root))

    def test_set_then_get(self):
        settings.set_value("Auto-send updates", "no", self.root)
        self.assertEqual(settings.get("Auto-send updates", self.root), "no")

    def test_names_match_loosely(self):
        settings.set_value("Plugin path", "/x", self.root)
        self.assertEqual(settings.get("plugin-PATH", self.root), "/x")

    def test_set_twice_leaves_one_line(self):
        settings.set_value("Plugin path", "/x", self.root)
        settings.set_value("plugin path", "/y", self.root)
        text = (self.root / "settings" / "my_preferences.md").read_text(encoding="utf-8")
        self.assertEqual(text.lower().count("plugin path:"), 1)
        self.assertEqual(settings.get("Plugin path", self.root), "/y")

    def test_me_writes_me_js(self):
        settings.set_value("Me", "victor", self.root)
        self.assertEqual(datafile.read(self.root / "settings" / "me.js"), ("me", [{"person": "victor"}]))

    def test_contacts_are_a_separate_file(self):
        settings.set_value("christine", "c" + "@" + "acme.test", self.root, file="contacts")
        self.assertIsNone(settings.get("christine", self.root))
        self.assertEqual(settings.get("christine", self.root, file="contacts"), "c@acme.test")
        self.assertTrue((self.root / "settings" / "contacts.md").exists())

    def test_empty_value_refused(self):
        with self.assertRaises(ValueError):
            settings.set_value("Me", "  ", self.root)

    def test_cli_get_exit_codes(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self._cli_codes()

    def _cli_codes(self):
        self.assertEqual(settings.main(["--root", str(self.root), "get", "Me"]), 1)
        self.assertEqual(settings.main(["--root", str(self.root), "set", "Me", "ana"]), 0)
        self.assertEqual(settings.main(["--root", str(self.root), "get", "Me"]), 0)


if __name__ == "__main__":
    unittest.main()

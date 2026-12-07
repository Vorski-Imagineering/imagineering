import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tests import support  # noqa: F401
import settings
from holonlib import datafile, layout, log

NO_GIT_CONFIG = {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}


class WhoAmITest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)

    def tearDown(self):
        self.tmp.cleanup()

    def test_explicit_wins(self):
        settings.set_value("Me", "victor", self.root)
        self.assertEqual(log.who_am_i(self.root, "christine"), "christine")

    def test_setting_next(self):
        settings.set_value("Me", "victor", self.root)
        self.assertEqual(log.who_am_i(self.root), "victor")

    def test_git_name_then(self):
        with mock.patch.dict(os.environ, NO_GIT_CONFIG):
            subprocess.run(["git", "-C", str(self.root), "config", "user.name", "Zdeněk Čapek"], check=True)
            self.assertEqual(log.who_am_i(self.root), "zdenek-capek")

    def test_unknown_raises_with_advice(self):
        with mock.patch.dict(os.environ, NO_GIT_CONFIG):
            with self.assertRaises(log.WhoError) as caught:
                log.who_am_i(self.root)
        self.assertIn(".imagineering/holon whoami", str(caught.exception))


class AppendActionTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_appends_in_order_one_line_each(self):
        with mock.patch.dict(os.environ, {"HOLON_NOW": "2026-12-03T10:00:00+00:00"}):
            log.append_action(self.root, "victor", "started run", ["demo:run/a"], "planning")
            log.append_action(self.root, "ana", "gave answers", ["demo:run/a"], "her part",
                              change={"state": ["a", "b"]})
        path = self.root / "log" / "actions.js"
        name, records = datafile.read(path)
        self.assertEqual(name, "actions")
        self.assertEqual([r["who"] for r in records], ["victor", "ana"])
        self.assertEqual(records[0]["when"], "2026-12-03T10:00:00+00:00")
        self.assertEqual(records[1]["change"], {"state": ["a", "b"]})
        self.assertNotIn("change", records[0])
        self.assertEqual(len(path.read_text(encoding="utf-8").splitlines()), 4)

    def test_empty_why_refused(self):
        with self.assertRaises(ValueError):
            log.append_action(self.root, "victor", "did", [], "  ")


if __name__ == "__main__":
    unittest.main()


class ViaTest(unittest.TestCase):
    """The log says how each change was made: by a person, an assistant or a script."""

    def test_via_is_guessed_from_the_environment(self):
        self.assertEqual(log.detect_via({"CLAUDECODE": "1"}), "assistant")
        self.assertEqual(log.detect_via({"CODEX_SANDBOX": "seatbelt"}), "assistant")
        self.assertEqual(log.detect_via({}), "person")

    def test_explicit_via_is_recorded(self):
        from tests.support import ProjectCase, cli

        class Case(ProjectCase):
            pass
        case = Case()
        root = case.make_project()
        try:
            code, _, err = cli(root, "add", "person", "--name", "Zoe", "--organisation", "Z", "--role", "r",
                               "--via", "script", "--why", "x")
            self.assertEqual(code, 0, err)
            self.assertEqual(datafile.read(root / layout.actions(root))[1][-1]["via"], "script")
            code, _, _ = cli(root, "add", "person", "--name", "Yan", "--organisation", "Y", "--role", "r",
                             "--why", "x")
            last = datafile.read(root / layout.actions(root))[1][-1]
            self.assertEqual(last["via"], log.detect_via())   # --via doesn't carry over to the next command
        finally:
            case.drop_project()

    def test_unknown_via_is_refused(self):
        from tests.support import ProjectCase, cli

        class Case(ProjectCase):
            pass
        case = Case()
        root = case.make_project()
        try:
            code, _, _ = cli(root, "add", "person", "--name", "Zoe", "--organisation", "Z", "--role", "r",
                             "--via", "robot", "--why", "x")
            self.assertEqual(code, 2)
        finally:
            case.drop_project()


if __name__ == "__main__":
    unittest.main()

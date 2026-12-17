"""On Windows, python3 is often the Microsoft Store's stand-in: what the plugin starts falls back to py, then python."""

import json
import subprocess
import unittest
from unittest import mock

from tests.support import PLUGIN
from holonlib import sync


class PythonCommandTest(unittest.TestCase):
    def test_python3_everywhere_but_windows(self):
        with mock.patch.object(sync, "_windows", return_value=False):
            self.assertEqual(sync.python_command(), "python3")
            self.assertEqual(sync.driver(PLUGIN / "nowhere"), sync.COPY_DRIVER)

    def test_windows_falls_back_to_py_then_python(self):
        def runs(working):
            def run(command, **_):
                return subprocess.CompletedProcess(command, 0 if command[0] in working else 9009)
            return run
        with mock.patch.object(sync, "_windows", return_value=True):
            with mock.patch.object(sync.subprocess, "run", side_effect=runs({"py"})):
                self.assertEqual(sync.python_command(), "py -3")
                self.assertTrue(sync.driver(PLUGIN / "nowhere").startswith("py -3 .imagineering/holon.py merge-driver"))
            with mock.patch.object(sync.subprocess, "run", side_effect=runs({"python"})):
                self.assertEqual(sync.python_command(), "python")
            with mock.patch.object(sync.subprocess, "run", side_effect=runs({"python3", "py"})):
                self.assertEqual(sync.python_command(), "python3")


class LaunchedCommandsTest(unittest.TestCase):
    def test_hooks_fall_back_to_py_and_python(self):
        config = json.loads((PLUGIN / "hooks" / "hooks.json").read_text(encoding="utf-8"))
        for event in config["hooks"].values():
            for group in event:
                for hook in group["hooks"]:
                    for needed in ("python3 ", "py -3 ", "python "):
                        self.assertIn(needed, hook["command"])

    def test_hook_command_runs_the_script_once(self):
        config = json.loads((PLUGIN / "hooks" / "hooks.json").read_text(encoding="utf-8"))
        command = config["hooks"]["SessionEnd"][0]["hooks"][0]["command"]
        command = command.replace("${CLAUDE_PLUGIN_ROOT}/hooks/session-end", str(PLUGIN / "tests" / "nothing"))
        result = subprocess.run(["sh", "-c", command.replace('"' + str(PLUGIN / "tests" / "nothing") + '"', "-c 'print(1)'")],
                                capture_output=True, text=True)
        self.assertEqual(result.stdout.strip(), "1")

    def test_pre_commit_falls_back_to_py_and_python(self):
        text = (PLUGIN / "tools" / "hooks" / "pre-commit").read_text(encoding="utf-8")
        self.assertIn('for python in python3 "py -3" python', text)
        self.assertEqual(subprocess.run(["sh", "-n", str(PLUGIN / "tools" / "hooks" / "pre-commit")]).returncode, 0)

    def test_instructions_say_py_on_windows(self):
        text = (PLUGIN / "project" / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("`py .imagineering/holon`", text)


class JoinSetsUpTheComputerTest(unittest.TestCase):
    def test_join_checks_and_installs_in_one_batch(self):
        text = (PLUGIN / "skills" / "join-project" / "SKILL.md").read_text(encoding="utf-8")
        for needed in ("winget install --id Git.Git -e --source winget",
                       "winget install --id Python.Python.3.12 -e --source winget",
                       "xcode-select --install", "macOS_universal.zip", "gh auth setup-git",
                       "Sign in with your browser", "/invitations", "never Homebrew", "one restart"):
            self.assertIn(needed, text)
        self.assertNotIn("brew install", text)

    def test_start_prompt_installs_the_plugin_before_joining(self):
        text = (PLUGIN / "prompts" / "start.md").read_text(encoding="utf-8").split("## Every time")[0]
        self.assertLess(text.index("Install the Imagineering plugin"), text.index("Join the project:"))
        self.assertIn("installs whatever this computer still needs", text)


if __name__ == "__main__":
    unittest.main()

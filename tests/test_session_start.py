import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests.support import PLUGIN, cli
from holonlib import layout
from tests.test_runs import RunCase, at

HOOKS = PLUGIN / "hooks"


def run_hook(name, project_dir, extra_env=None, source="startup"):
    """Run a hook; for session-start, stdout becomes the note for the assistant and .banner what the person sees."""
    env = dict(os.environ, CLAUDE_PROJECT_DIR=str(project_dir), CLAUDE_PLUGIN_ROOT=str(PLUGIN),
               GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", **(extra_env or {}))
    env.pop("HOLON_NOW", None)
    env.update(extra_env or {})
    result = subprocess.run([sys.executable, str(HOOKS / name)], cwd=project_dir, env=env, capture_output=True,
                            text=True, timeout=30, input=json.dumps({"source": source}))
    result.banner = None
    if name == "session-start" and result.stdout.strip():
        out = json.loads(result.stdout)
        result.banner = out.get("systemMessage")
        result.stdout = out.get("hookSpecificOutput", {}).get("additionalContext", "")
    return result


class OutsideAProjectTest(unittest.TestCase):
    def test_only_the_banner_outside_a_project(self):
        with tempfile.TemporaryDirectory() as folder:
            result = run_hook("session-start", folder)
        self.assertEqual((result.returncode, result.stdout), (0, ""))
        self.assertIn("by Vorski Imagineering", result.banner)
        self.assertIn("(_) _ __   __ _", result.banner)  # "imagineering" in ASCII letters
        self.assertIn("https://vorski-imagineering.github.io/imagineering/", result.banner)
        self.assertIn('Try saying: "', result.banner)
        self.assertTrue(result.banner.startswith(f"\n{Path(folder).name} with\n"))


class BannerTest(unittest.TestCase):
    def test_banner_on_start_resume_and_clear_but_not_after_compaction(self):
        with tempfile.TemporaryDirectory() as folder:
            for source in ("startup", "resume", "clear"):
                self.assertIn("by Vorski Imagineering", run_hook("session-start", folder, source=source).banner)
            compact = subprocess.run([sys.executable, str(HOOKS / "session-start")], cwd=folder,
                                     env=dict(os.environ, CLAUDE_PROJECT_DIR=folder), capture_output=True,
                                     text=True, timeout=30, input=json.dumps({"source": "compact"}))
        self.assertEqual((compact.returncode, compact.stdout), (0, ""))


class OneFolderTooHighTest(unittest.TestCase):
    def test_points_to_the_project_folder_below(self):
        with tempfile.TemporaryDirectory() as folder:
            project = Path(folder) / "Team" / "Pop-Up Village"
            (project / ".imagineering" / "data").mkdir(parents=True)
            (project / ".imagineering" / "data" / "holon.js").write_text("", encoding="utf-8")
            result = run_hook("session-start", folder)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("outside an Imagineering project", result.stdout)
        self.assertIn("Pop-Up Village", result.stdout)


class SessionStartTest(RunCase, unittest.TestCase):
    def setUp(self):
        super().setUp()
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        with at("2026-12-03T09:00:00+00:00"):
            self.ok("start-run", "questionnaire", "--title", "Goals questionnaire", "--participants", "ana,ben",
                    "--deadline", "2026-12-10", "--why", "plan goals")
            self.ok("give", "demo:run/goals-questionnaire", "draft", "--why", "drafted")

    def test_offers_to_set_up_a_project_not_yet_run_from_the_plugin(self):
        result = run_hook("session-start", self.root, {"HOLON_NOW": "2026-12-04T09:00:00+00:00"})
        self.assertIn("start-project", result.stdout)

    def test_offers_the_upgrade_to_a_project_that_still_has_a_copy(self):
        (self.root / ".imagineering" / "holon.py").write_text("# an old copy\n", encoding="utf-8")
        result = run_hook("session-start", self.root, {"HOLON_NOW": "2026-12-04T09:00:00+00:00"})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("still carries a copy", result.stdout)

    def test_asks_who_when_unknown(self):
        result = run_hook("session-start", self.root, {"HOLON_NOW": "2026-12-04T09:00:00+00:00"})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("don't know who", result.stdout)
        self.assertIn("Ana (ana)", result.stdout)

    def test_offers_the_dashboard_at_the_start_of_a_session(self):
        for known in (False, True):
            if known:
                cli(self.root, "whoami", "ana", who=None)
            result = run_hook("session-start", self.root, {"HOLON_NOW": "2026-12-04T09:00:00+00:00"})
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("In your first reply, offer to show it", result.stdout)
            self.assertIn("never publish it as an artifact", result.stdout)

    def test_does_not_offer_the_dashboard_again_on_resume_or_compact(self):
        for source in ("resume", "compact"):
            result = run_hook("session-start", self.root, {"HOLON_NOW": "2026-12-04T09:00:00+00:00"}, source=source)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertNotIn("In your first reply, offer to show it", result.stdout)

    def test_says_which_words_people_see(self):
        result = run_hook("session-start", self.root, {"HOLON_NOW": "2026-12-04T09:00:00+00:00"})
        self.assertIn('"journey" for a process, "flow" for a run, "members" for participants', result.stdout)

    def test_names_what_is_waiting(self):
        cli(self.root, "whoami", "ana", who=None)
        result = run_hook("session-start", self.root, {"HOLON_NOW": "2026-12-04T09:00:00+00:00"})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("You are Ana (ana)", result.stdout)
        self.assertIn("Goals questionnaire", result.stdout)
        self.assertIn("Everyone answers", result.stdout)
        self.assertIn("2026-12-10", result.stdout)

    def test_names_open_to_dos_owned_by_the_person(self):
        cli(self.root, "whoami", "victor", who=None)
        before = run_hook("session-start", self.root, {"HOLON_NOW": "2026-12-04T09:00:00+00:00"})
        self.assertIn("Nothing is waiting on you", before.stdout)
        self.ok("add", "artifact", "--type", "to-do", "--title", "Book the venue", "--set", "owner=victor",
                "--set", "due=2026-12-01", "--why", "agreed at the call")
        result = run_hook("session-start", self.root, {"HOLON_NOW": "2026-12-04T09:00:00+00:00"})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("- To-do: Book the venue (due 2026-12-01, overdue)", result.stdout)

    def test_offers_missed_check_in(self):
        cli(self.root, "whoami", "ana", who=None)
        run_hook("session-end", self.root, {"HOLON_NOW": "2026-12-04T18:00:00+00:00"})
        result = run_hook("session-start", self.root, {"HOLON_NOW": "2026-12-05T09:00:00+00:00"})
        self.assertIn("without a check-in", result.stdout)
        with at("2026-12-05T10:00:00+00:00"):
            cli(self.root, "checkin", "--did", "a", "--next", "b", "--need", "c", who="ana")
        result = run_hook("session-start", self.root, {"HOLON_NOW": "2026-12-05T11:00:00+00:00"})
        self.assertNotIn("without a check-in", result.stdout)

    def test_no_offer_after_a_session_that_checked_in(self):
        cli(self.root, "whoami", "ana", who=None)
        run_hook("session-start", self.root, {"HOLON_NOW": "2026-12-04T09:00:00+00:00"})
        with at("2026-12-04T17:00:00+00:00"):
            cli(self.root, "checkin", "--did", "a", "--next", "b", "--need", "c", who="ana")
        run_hook("session-end", self.root, {"HOLON_NOW": "2026-12-04T17:05:00+00:00"})
        result = run_hook("session-start", self.root, {"HOLON_NOW": "2026-12-05T09:00:00+00:00"})
        self.assertNotIn("without a check-in", result.stdout)
        run_hook("session-end", self.root, {"HOLON_NOW": "2026-12-05T18:00:00+00:00"})
        result = run_hook("session-start", self.root, {"HOLON_NOW": "2026-12-06T09:00:00+00:00"})
        self.assertIn("without a check-in", result.stdout)

    def test_broken_data_never_blocks(self):
        (self.root / layout.runs(self.root)).write_text("nonsense\n", encoding="utf-8")
        result = run_hook("session-start", self.root)
        self.assertEqual(result.returncode, 0)
        self.assertIn("check", result.stdout)

    def test_hooks_json_points_at_the_scripts(self):
        config = json.loads((HOOKS / "hooks.json").read_text(encoding="utf-8"))
        commands = [h["command"] for event in config["hooks"].values() for group in event for h in group["hooks"]]
        self.assertTrue(any("session-start" in c for c in commands))
        self.assertTrue(any("session-end" in c for c in commands))
        self.assertIn("SessionStart", config["hooks"])


if __name__ == "__main__":
    unittest.main()


class MissingSubProjectsTest(unittest.TestCase):
    """A project made of other repositories offers, at the start, to check out the ones not on this computer."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "Programme"
        self.root.mkdir()
        subprocess.run(["git", "init", "-q", "-b", "main", str(self.root)], check=True)
        code, _, err = cli(self.root, "init", "--name", "Programme", "--short", "prog", "--kind", "programme",
                           "--plugin", str(PLUGIN), "--why", "start")
        self.assertEqual(code, 0, err)
        (self.root / "Fund").mkdir()  # here
        for path, github in (("Fund", None), ("Institute", "Org/institute"), ("../Elsewhere/Village", "Org/village")):
            args = ["sub-projects", "add", "--path", path, "--why", "parts"] + (["--github", github] if github else [])
            code, _, err = cli(self.root, *args)
            self.assertEqual(code, 0, err)

    def tearDown(self):
        self.tmp.cleanup()

    def test_missing_lists_only_those_not_here(self):
        from holonlib import subprojects
        names = [m["name"] for m in subprojects.missing(self.root)]
        self.assertEqual(sorted(names), ["Institute", "Village"])

    def test_the_note_offers_them_once_at_startup(self):
        note = run_hook("session-start", self.root).stdout
        self.assertIn("2 of them aren't on this computer", note)
        self.assertIn("Institute (Institute)", note)
        self.assertIn("Never clone without the yes", note)
        self.assertNotIn("aren't on this computer", run_hook("session-start", self.root, source="resume").stdout)

    def test_no_note_when_all_are_here(self):
        (self.root / "Institute").mkdir()
        (Path(self.tmp.name) / "Elsewhere" / "Village").mkdir(parents=True)
        self.assertNotIn("sub-projects", run_hook("session-start", self.root).stdout)


class SubProjectWorkNoteTest(unittest.TestCase):
    def test_the_note_counts_what_waits_in_each_sub_project(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder) / "Programme"
            fund = root / "Fund"
            for path, name, short in ((root, "Programme", "prog"), (fund, "Fund", "fund")):
                path.mkdir(parents=True)
                subprocess.run(["git", "init", "-q", "-b", "main", str(path)], check=True)
                code, _, err = cli(path, "init", "--name", name, "--short", short, "--kind", "project",
                                   "--plugin", str(PLUGIN), "--why", "start")
                self.assertEqual(code, 0, err)
                code, out, err = cli(path, "add", "person", "--name", "Ana Lee", "--organisation", "Org",
                                     "--role", "lead", "--github", "ana-l", "--why", "x")
                self.assertEqual(code, 0, err)
            cli(fund, "add", "artifact", "--type", "to-do", "--title", "Call the bank", "--set", "owner=ana-lee",
                "--why", "x")
            cli(root, "sub-projects", "add", "--path", "Fund", "--why", "x")
            cli(root, "whoami", "ana-lee")
            note = run_hook("session-start", root).stdout
        self.assertIn("In its sub-projects on this computer: Fund: 1 to-do.", note)
        self.assertIn("--sub-projects", note)
        self.assertIn('holon <command> --root "<its path>"', note)

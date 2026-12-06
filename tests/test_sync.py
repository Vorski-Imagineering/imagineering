import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests.support import PLUGIN, cli
from holonlib import sync

ENV = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")


def git(cwd, *args, check=True):
    return subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, env=ENV, check=check)


def snapshot(root):
    return {str(p.relative_to(root)): p.read_bytes() for p in Path(root).rglob("*")
            if p.is_file() and ".git/" not in str(p.relative_to(root)) + "/"}


class SyncTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        git(self.root, "init", "-q", "-b", "main")
        git(self.root, "config", "user.name", "Victor")
        git(self.root, "config", "user.email", "v@example.com")

    def tearDown(self):
        self.tmp.cleanup()

    def init(self):
        code, _, err = cli(self.root, "init", "--name", "Demo", "--short", "demo", "--kind", "project",
                           "--plugin", str(PLUGIN), "--why", "start")
        self.assertEqual(code, 0, err)

    def test_sync_copies_tools_and_project_files(self):
        self.init()
        for path in (".imagineering/holon.py", ".imagineering/holonlib/runs.py", ".imagineering/guard.py",
                     ".imagineering/settings.py", ".imagineering/hooks/pre-commit", ".imagineering/catalogue.js",
                     ".imagineering/plugin-catalogue.js", ".imagineering/VERSION", ".imagineering/guard-allow.txt",
                     ".imagineering/migrations.json", ".imagineering/release.json", ".imagineering/CHANGELOG.md",
                     ".imagineering/viewer/theme.css",
                     ".imagineering/settings/README.md", "Dashboard.html", "AGENTS.md", ".gitignore", ".gitattributes"):
            self.assertTrue((self.root / path).is_file(), path)
        self.assertTrue(os.access(self.root / ".imagineering" / "hooks" / "pre-commit", os.X_OK))
        self.assertIn(".imagineering/settings/*", (self.root / ".gitignore").read_text(encoding="utf-8"))
        self.assertIn("merge=holon", (self.root / ".gitattributes").read_text(encoding="utf-8"))

    def test_sync_removes_the_retired_local_server(self):
        self.init()
        old = self.root / ".imagineering" / "serve.py"
        old.write_text("# the local server older releases shipped\n", encoding="utf-8")
        code, _, err = cli(self.root, "sync", "--plugin", str(PLUGIN), "--why", "update")
        self.assertEqual(code, 0, err)
        self.assertFalse(old.exists())

    def gitignore(self):
        return (self.root / ".gitignore").read_text(encoding="utf-8")

    def test_gitignore_keeps_the_plugins_rules_in_one_block_and_tidies_old_lines(self):
        self.init()
        (self.root / ".gitignore").write_text(
            ".DS_Store\n\n# Imagineering: personal settings stay on each person's computer\nsettings/*\n"
            "!settings/README.md\n__pycache__/\n# Files the computer makes by itself (macOS, Windows)\n._*\n"
            "Thumbs.db\nDesktop.ini\n\n.imagineering/settings/*\n!.imagineering/settings/README.md\n"
            "\n# Our own\n/build/\n.env\n", encoding="utf-8")
        cli(self.root, "sync", "--plugin", str(PLUGIN), who=None)
        text = self.gitignore()
        self.assertTrue(text.startswith("# Our own\n/build/\n.env\n\n# imagineering:start"), text)
        lines = text.splitlines()
        self.assertNotIn("settings/*", lines)
        for line in (".imagineering/settings/*", "!.imagineering/settings/README.md", "__pycache__/", ".DS_Store"):
            self.assertEqual(lines.count(line), 1, line)
        self.assertEqual(lines[-1], "# imagineering:end")
        cli(self.root, "sync", "--plugin", str(PLUGIN), who=None)
        self.assertEqual(self.gitignore(), text)

    def test_gitignore_block_goes_after_a_projects_allow_list(self):
        self.init()
        (self.root / ".gitignore").write_text("/*\n!/.gitignore\n!/.imagineering/\n!/.imagineering/**\n",
                                              encoding="utf-8")
        cli(self.root, "sync", "--plugin", str(PLUGIN), who=None)
        lines = self.gitignore().splitlines()
        self.assertEqual(lines[:4], ["/*", "!/.gitignore", "!/.imagineering/", "!/.imagineering/**"])
        self.assertGreater(lines.index(".imagineering/settings/*"), lines.index("!/.imagineering/**"))

    def test_ignores_system_clutter_in_old_and_new_projects(self):
        self.init()
        lines = (self.root / ".gitignore").read_text(encoding="utf-8").splitlines()
        for name in (".DS_Store", "._*", "Thumbs.db", "Desktop.ini"):
            self.assertIn(name, lines)
        old = [l for l in lines if l not in (".DS_Store", "._*", "Thumbs.db", "Desktop.ini")]
        (self.root / ".gitignore").write_text("\n".join(old) + "\n", encoding="utf-8")
        cli(self.root, "sync", "--plugin", str(PLUGIN), who=None)
        again = (self.root / ".gitignore").read_text(encoding="utf-8").splitlines()
        self.assertEqual(again.count(".DS_Store"), 1)
        self.assertIn("Thumbs.db", again)

    def own_pages(self):
        from holonlib import datafile
        return datafile.read(self.root / ".imagineering" / "pages.js")[1]

    def test_sync_brings_the_page_template(self):
        self.init()
        text = (self.root / ".imagineering" / "page-template.html").read_text(encoding="utf-8")
        self.assertIn("data-masthead", text)

    def test_sync_lists_the_projects_own_pages(self):
        self.init()
        (self.root / ".imagineering" / "viewer" / "team.html").write_text(
            "<html><head><title>Team</title></head><body data-masthead></body></html>", encoding="utf-8")
        (self.root / "notes").mkdir()
        (self.root / "notes" / "board.html").write_text(
            "<html><head><title>Board</title></head><body data-masthead></body></html>", encoding="utf-8")
        (self.root / "notes" / "raw.html").write_text("<html><title>Raw</title></html>", encoding="utf-8")
        cli(self.root, "sync", "--plugin", str(PLUGIN), who=None)
        self.assertEqual(self.own_pages(), [{"path": ".imagineering/viewer/team.html", "title": "Team"},
                                            {"path": "notes/board.html", "title": "Board"}])

    def test_pages_inside_another_repository_are_not_listed(self):
        self.init()
        child = self.root / "Projects" / "child"
        (child / ".git").mkdir(parents=True)
        (child / "board.html").write_text(
            "<html><head><title>Child board</title></head><body data-masthead></body></html>", encoding="utf-8")
        cli(self.root, "sync", "--plugin", str(PLUGIN), who=None)
        self.assertEqual(self.own_pages(), [])

    def test_a_page_that_only_redirects_is_not_listed(self):
        self.init()
        (self.root / ".imagineering" / "viewer" / "old.html").write_text(
            '<html><head><meta http-equiv="refresh" content="0; url=new.html"><title>Moved</title></head>'
            "<body data-masthead></body></html>", encoding="utf-8")
        cli(self.root, "sync", "--plugin", str(PLUGIN), who=None)
        self.assertEqual(self.own_pages(), [])

    def test_doctor_fix_refreshes_the_list_and_names_pages_without_theme_or_menu(self):
        self.init()
        (self.root / ".imagineering" / "viewer" / "bare.html").write_text("<html><title>Bare</title><body></body></html>",
                                                      encoding="utf-8")
        problems, _ = sync.doctor(self.root, fix=True)
        self.assertIn({"path": ".imagineering/viewer/bare.html", "title": "Bare"}, self.own_pages())
        self.assertTrue(any(".imagineering/viewer/bare.html" in p and "menu" in p for p in problems), problems)

    def test_doctor_fix_moves_a_theme_folder_left_at_the_root(self):
        self.init()
        (self.root / "theme").mkdir()
        (self.root / "theme" / "logo.png").write_bytes(b"png")
        problems, _ = sync.doctor(self.root, fix=False)
        self.assertTrue(any("theme/" in p for p in problems), problems)
        sync.doctor(self.root, fix=True)
        self.assertFalse((self.root / "theme").exists())
        self.assertEqual((self.root / ".imagineering" / "viewer" / "theme" / "logo.png").read_bytes(), b"png")

    def test_second_sync_changes_nothing(self):
        self.init()
        before = snapshot(self.root)
        changed = sync.sync(self.root, PLUGIN)
        self.assertEqual(changed, [])
        self.assertEqual(snapshot(self.root), before)

    def test_own_theme_and_agents_text_survive(self):
        self.init()
        theme = self.root / ".imagineering" / "viewer" / "theme.css"
        theme.write_text("body { color: teal }\n", encoding="utf-8")
        agents = self.root / "AGENTS.md"
        agents.write_text("# Our own notes\n\nKeep this.\n\n" + agents.read_text(encoding="utf-8"), encoding="utf-8")
        sync.sync(self.root, PLUGIN)
        self.assertEqual(theme.read_text(encoding="utf-8"), "body { color: teal }\n")
        text = agents.read_text(encoding="utf-8")
        self.assertIn("Keep this.", text)
        self.assertEqual(text.count(sync.AGENTS_START), 1)

    def test_skill_copies_keep_front_matter_first_and_are_marked(self):
        self.init()
        skills = list((self.root / ".agents" / "skills").glob("*/SKILL.md"))
        for path in skills:
            text = path.read_text(encoding="utf-8")
            self.assertTrue(text.startswith("---\n"), path)
            self.assertIn(sync.GENERATED, text)

    def test_process_templates_reach_the_project(self):
        self.init()
        copied = self.root / ".imagineering" / "templates" / "workshop" / "workshop.html"
        source = PLUGIN / "processes" / "workshop" / "templates" / "workshop.html"
        self.assertEqual(copied.read_bytes(), source.read_bytes())

    def test_doctor_fix_sets_git_config(self):
        self.init()
        self.assertEqual(git(self.root, "config", "core.hooksPath").stdout.strip(), ".imagineering/hooks")
        self.assertIn("merge-driver", git(self.root, "config", "merge.holon.driver").stdout)

    def test_doctor_reports_without_fix(self):
        cli(self.root, "init", "--name", "Demo", "--short", "demo", "--kind", "project", "--why", "start")
        code, out, _ = cli(self.root, "doctor")
        self.assertIn("hooks", out)
        self.assertEqual(git(self.root, "config", "core.hooksPath", check=False).stdout.strip(), "")

    def test_doctor_does_not_mistake_the_guard_for_an_old_hook(self):
        self.init()
        problems, _ = sync.doctor(self.root)
        self.assertFalse([p for p in problems if "pre-commit" in p], problems)

    def test_doctor_warns_about_an_existing_hook(self):
        self.init()
        hook = self.root / ".git" / "hooks" / "pre-commit"
        hook.write_text("#!/bin/sh\necho mine\n", encoding="utf-8")
        _, out, _ = cli(self.root, "doctor")
        self.assertIn("pre-commit", out)

    def local_hook(self, body, executable=True):
        hook = self.root / ".imagineering" / "hooks" / "pre-commit.local"
        hook.write_text("#!/bin/sh\n" + body, encoding="utf-8")
        if executable:
            hook.chmod(0o755)
        return hook

    def commit(self, name):
        (self.root / name).write_text("plain words\n", encoding="utf-8")
        git(self.root, "add", "-A")
        return git(self.root, "commit", "-qm", name, check=False)

    def test_pre_commit_runs_the_projects_own_check(self):
        self.init()
        self.assertEqual(self.commit("first.md").returncode, 0)
        self.local_hook("echo 'own check failed' >&2\nexit 3\n")
        refused = self.commit("second.md")
        self.assertNotEqual(refused.returncode, 0)
        self.assertIn("own check failed", refused.stderr)
        self.local_hook("exit 0\n")
        self.assertEqual(self.commit("third.md").returncode, 0)

    def test_pre_commit_refuses_a_local_check_that_is_not_executable(self):
        self.init()
        self.local_hook("exit 0\n", executable=False)
        refused = self.commit("first.md")
        self.assertNotEqual(refused.returncode, 0)
        self.assertIn("pre-commit.local", refused.stderr)
        problems, _ = sync.doctor(self.root)
        self.assertTrue([p for p in problems if "pre-commit.local" in p], problems)

    def test_sync_and_doctor_leave_the_local_check_alone(self):
        self.init()
        hook = self.local_hook("exit 0\n")
        sync.sync(self.root, PLUGIN)
        sync.doctor(self.root, fix=True)
        self.assertEqual(hook.read_text(encoding="utf-8"), "#!/bin/sh\nexit 0\n")
        self.assertTrue(os.access(hook, os.X_OK))
        problems, _ = sync.doctor(self.root)
        self.assertFalse([p for p in problems if "pre-commit" in p], problems)

    def test_doctor_names_classes_the_theme_does_not_style(self):
        self.init()
        problems, _ = sync.doctor(self.root)
        self.assertFalse([p for p in problems if "theme" in p], problems)
        (self.root / ".imagineering" / "viewer" / "theme.css").write_text(
            "body { color: teal }\n.card { padding: 1rem }\n", encoding="utf-8")
        problems, _ = sync.doctor(self.root)
        found = [p for p in problems if "theme" in p]
        self.assertEqual(len(found), 1, problems)
        self.assertIn(".band-waiting", found[0])
        self.assertNotIn(".card,", found[0])

    def test_doctor_names_theme_rules_for_classes_no_page_uses(self):
        self.init()
        theme = self.root / ".imagineering" / "viewer" / "theme.css"
        problems, _ = sync.doctor(self.root)
        self.assertFalse([p for p in problems if "no page uses" in p], problems)
        theme.write_text(theme.read_text(encoding="utf-8") +
                         "/* .commented-out { } */\n@media (max-width: 40rem) { .nav-hamburger, .nav { display: block } }\n"
                         ".dashboard-stat { padding: 1rem }\n.made-here { color: teal }\n", encoding="utf-8")
        (self.root / ".imagineering" / "viewer" / "mine.html").write_text(
            '<html><link rel="stylesheet" href="theme.css"><body data-masthead><p class="made-here"></p></body></html>',
            encoding="utf-8")
        problems, _ = sync.doctor(self.root, fix=True)
        found = [p for p in problems if "no page uses" in p]
        self.assertEqual(len(found), 1, problems)
        self.assertIn(".nav-hamburger", found[0])
        self.assertIn(".dashboard-stat", found[0])
        for kept in (".made-here", ".commented-out", ".nav,"):
            self.assertNotIn(kept, found[0])

    def test_dashboard_opens_the_standard_home_even_beside_a_page_of_the_projects_own(self):
        self.init()
        (self.root / ".imagineering" / "viewer" / "dashboard.html").write_text(
            '<html><title>Dashboard</title><link rel="stylesheet" href="theme.css"><body data-masthead></body></html>',
            encoding="utf-8")
        code, _, err = cli(self.root, "sync", "--plugin", str(PLUGIN), "--why", "update")
        self.assertEqual(code, 0, err)
        launcher = (self.root / "Dashboard.html").read_text(encoding="utf-8")
        self.assertIn(".imagineering/viewer/index.html", launcher)
        self.assertNotIn("dashboard.html", launcher)

    def test_commit_with_contact_details_is_refused(self):
        self.init()
        git(self.root, "add", "-A")
        result = git(self.root, "commit", "-qm", "start", check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        (self.root / "notes.md").write_text("write to ana.lima" + "@" + "acme-partners.com\n", encoding="utf-8")
        git(self.root, "add", "notes.md")
        result = git(self.root, "commit", "-qm", "notes", check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Commit refused", result.stderr)

    def test_settings_stay_out_of_git(self):
        self.init()
        cli(self.root, "whoami", "victor")
        status = git(self.root, "status", "--porcelain", "--untracked-files=all").stdout
        self.assertIn(".imagineering/settings/README.md", status)
        self.assertNotIn("my_preferences.md", status)
        self.assertNotIn("me.js", status)


if __name__ == "__main__":
    unittest.main()

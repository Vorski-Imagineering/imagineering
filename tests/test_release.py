import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests.support import PLUGIN, cli
from holonlib import release, sync


def git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, check=True).stdout.strip()


def commit(repo, name):
    (Path(repo) / name).write_text(name, encoding="utf-8")
    git(repo, "add", name)
    git(repo, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "-m", f"Add {name}")
    return git(repo, "rev-parse", "HEAD")


PROFILE = "+++\nprofile = 1\n\n[release]\nmajor = 1\n+++\n"


class NamingTest(unittest.TestCase):
    def test_claude_code_tracks_the_plugin_by_commit(self):
        manifest = json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        self.assertNotIn("version", manifest)
        self.assertFalse((PLUGIN / "plugin.json").exists())

    def test_major_comes_from_the_profile(self):
        self.assertEqual(release.major(PLUGIN), 1)

    def test_a_checkout_is_named_by_its_build(self):
        info = release.identify(PLUGIN)
        build = int(git(PLUGIN, "rev-list", "--count", "HEAD"))
        self.assertEqual(info["build"], build)
        self.assertEqual(info["version"], f"1.0.{build}")
        self.assertEqual(release.label(info), f"1.0.{build} ({build} · {info['sha'][:7]})")


class HistoryTest(unittest.TestCase):
    """A small plugin history: a, b, c on main and d on a side branch from a."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name) / "plugin"
        self.repo.mkdir()
        git(self.repo, "init", "-q", "-b", "main")
        (self.repo / ".agents").mkdir()
        (self.repo / ".agents" / "dev-process.md").write_text(PROFILE, encoding="utf-8")
        git(self.repo, "add", ".agents")
        self.a = commit(self.repo, "a")
        self.b = commit(self.repo, "b")
        self.c = commit(self.repo, "c")
        git(self.repo, "checkout", "-q", "-b", "side", self.a)
        self.d = commit(self.repo, "d")
        git(self.repo, "checkout", "-q", "main")

    def tearDown(self):
        self.tmp.cleanup()

    def at(self, sha):
        return {"sha": sha, "build": int(git(self.repo, "rev-list", "--count", sha)), "repo": self.repo,
                "version": None}

    def test_relation_follows_the_history(self):
        self.assertEqual(release.relation(self.at(self.a), self.at(self.c)), "newer")
        self.assertEqual(release.relation(self.at(self.c), self.at(self.a)), "older")
        self.assertEqual(release.relation(self.at(self.d), self.at(self.c)), "diverged")
        self.assertEqual(release.relation(self.at(self.c), self.at(self.c)), "same")

    def test_without_history_builds_decide(self):
        self.assertEqual(release.relation({"build": 3, "sha": None}, {"build": 5, "sha": None}), "newer")
        self.assertEqual(release.relation({"build": 5, "sha": None}, {"build": 3, "sha": None}), "older")
        self.assertEqual(release.relation({"build": None, "sha": None}, {"build": 3, "sha": None}), "unknown")

    def test_a_shallow_clone_orders_releases_by_date(self):
        old = {"build": None, "sha": "a" * 40, "date": "2026-12-02T10:00:00+00:00"}
        new = {"build": None, "sha": "b" * 40, "date": "2026-12-06T09:00:00+01:00"}
        self.assertEqual(release.relation(old, new), "newer")
        self.assertEqual(release.relation(new, old), "older")
        self.assertEqual(release.label(old), "commit aaaaaaa of 2026-12-02")

    def shallow(self):
        clone = Path(self.tmp.name) / "shallow"
        git(self.tmp.name, "clone", "-q", "--depth", "1", "--branch", "main", "file://" + str(self.repo), str(clone))
        self.assertEqual(git(clone, "rev-parse", "--is-shallow-repository"), "true")
        return clone

    def test_a_shallow_clone_counts_on_from_the_projects_previous_release(self):
        # Claude Code's marketplace clone holds one commit. Upgrading a project from b (build 2) to c, which
        # sits right on b, is still named: 1.0.3, not null (EMET-docs, 2026-12-07).
        clone = self.shallow()
        self.assertIsNone(release._count(clone, self.c))
        previous = {"version": "1.0.2", "build": 2, "sha": self.b, "date": None}
        self.assertEqual(release._counted_on(clone, self.c, previous), 3)
        self.assertEqual(release._counted_on(clone, self.c, dict(previous, sha=self.b[:7])), 3)

    def test_a_shallow_clone_names_no_build_it_cannot_reach(self):
        clone = self.shallow()
        self.assertIsNone(release._counted_on(clone, self.c, {"build": 1, "sha": self.a}))  # two steps back
        self.assertIsNone(release._counted_on(clone, self.c, {"build": None, "sha": self.b}))
        self.assertIsNone(release._counted_on(clone, self.c, None))

    def project(self, *releases):
        """A project whose history records these release.json values, one commit each, the last one current."""
        root = Path(self.tmp.name) / "project"
        (root / ".imagineering").mkdir(parents=True)
        git(root, "init", "-q", "-b", "main")
        for value in releases:
            (root / ".imagineering" / "release.json").write_text(json.dumps(value), encoding="utf-8")
            git(root, "add", ".imagineering")
            git(root, "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "-m", "Upgrade")
        return root

    def test_a_null_release_heals_from_the_last_named_one_in_the_projects_history(self):
        # CyberFans 2027 and GEF Pop-Up Village, 2026-12-07: an upgrade from the shallow copy wrote null, and the
        # next upgrade counted on from that null release, so it wrote null again.
        clone = self.shallow()
        named = {"version": "1.0.2", "build": 2, "sha": self.b, "date": None}
        root = self.project(named, {"version": None, "build": None, "sha": self.c, "date": None})
        self.assertIsNone(release.record(clone, release.project_release(root))["build"])
        self.assertEqual(release.previous_release(root), named)
        self.assertEqual(release.record(clone, release.previous_release(root))["version"], "1.0.3")

    def test_a_named_release_is_counted_on_as_it_is(self):
        current = {"version": "1.0.2", "build": 2, "sha": self.b, "date": None}
        root = self.project({"version": "1.0.1", "build": 1, "sha": self.a, "date": None}, current)
        self.assertEqual(release.previous_release(root), current)

    def test_a_history_without_a_named_release_gives_the_current_one(self):
        null = {"version": None, "build": None, "sha": self.c, "date": None}
        self.assertEqual(release.previous_release(self.project(null)), null)
        self.assertEqual(release.previous_release(self.tmp.name), release.project_release(self.tmp.name))

    def test_changes_lists_what_the_newer_release_brings(self):
        self.assertEqual(release.changes(self.at(self.a), self.at(self.c)), ["Add c", "Add b"])

    def test_a_claude_code_install_is_counted_in_its_marketplace_clone(self):
        home = Path(self.tmp.name) / "claude"
        clone = home / "plugins" / "marketplaces" / "market"
        clone.parent.mkdir(parents=True)
        git(self.tmp.name, "clone", "-q", str(self.repo), str(clone))
        install = home / "plugins" / "cache" / "market" / "imagineering" / "abc"
        (install / ".agents").mkdir(parents=True)
        (install / ".agents" / "dev-process.md").write_text(PROFILE, encoding="utf-8")
        (install / "tools").mkdir()
        (install / "tools" / "holon.py").write_text("", encoding="utf-8")
        (home / "plugins" / "installed_plugins.json").write_text(json.dumps({"version": 2, "plugins": {
            "imagineering@market": [{"scope": "user", "installPath": str(install), "gitCommitSha": self.b}]}}),
            encoding="utf-8")
        before = os.environ["CLAUDE_CONFIG_DIR"]
        os.environ["CLAUDE_CONFIG_DIR"] = str(home)
        try:
            project = Path(self.tmp.name) / "project"
            project.mkdir()
            self.assertEqual(release.installed(project), install)
            info = release.identify(install)
        finally:
            os.environ["CLAUDE_CONFIG_DIR"] = before
        self.assertEqual((info["build"], info["sha"], info["version"]), (2, self.b, "1.0.2"))

    def test_a_replaced_history_takes_a_later_plugin_without_force(self):
        plugin = dict(self.at(self.c), date=git(self.repo, "show", "-s", "--format=%cI", self.c))
        earlier = {"sha": "f" * 40, "build": 500, "date": "2020-01-01T00:00:00+00:00"}
        later = {"sha": "f" * 40, "build": 500, "date": "2999-01-01T00:00:00+00:00"}
        self.assertTrue(release.foreign(earlier, plugin))
        self.assertEqual(release.relation(earlier, plugin), "newer")
        self.assertEqual(release.relation(later, plugin), "older")
        self.assertIn("history may have been replaced", release._replaced_note(later, plugin))
        self.assertEqual(release._replaced_note(self.at(self.a), plugin), "")

    def install(self, home, name, sha):
        folder = home / "plugins" / "cache" / "market" / "imagineering" / name
        (folder / ".agents").mkdir(parents=True)
        (folder / ".agents" / "dev-process.md").write_text(PROFILE, encoding="utf-8")
        (folder / "tools").mkdir()
        (folder / "tools" / "holon.py").write_text("", encoding="utf-8")
        return folder

    def test_the_install_updated_last_is_used_and_an_old_project_install_is_reported(self):
        home = Path(self.tmp.name) / "claude"
        clone = home / "plugins" / "marketplaces" / "market"
        clone.parent.mkdir(parents=True)
        git(self.tmp.name, "clone", "-q", str(self.repo), str(clone))
        project = Path(self.tmp.name) / "project"
        project.mkdir()
        old, new = self.install(home, "old", self.a), self.install(home, "new", self.c)
        entries = [{"scope": "project", "projectPath": str(project), "installPath": str(old), "gitCommitSha": self.a,
                    "lastUpdated": "2026-12-01T00:00:00.000Z"},
                   {"scope": "user", "installPath": str(new), "gitCommitSha": self.c,
                    "lastUpdated": "2026-12-05T00:00:00.000Z"}]
        (home / "plugins" / "installed_plugins.json").write_text(json.dumps({"version": 2, "plugins": {
            "imagineering@market": entries}}), encoding="utf-8")
        before = {name: os.environ.get(name) for name in ("CLAUDE_CONFIG_DIR", "IMAGINEERING_PLUGIN", "CODEX_HOME")}
        os.environ["CLAUDE_CONFIG_DIR"] = str(home)
        os.environ["CODEX_HOME"] = str(home)
        os.environ.pop("IMAGINEERING_PLUGIN", None)
        try:
            self.assertEqual(release.installed(project), new)
            stale = release.stale_installs(project, new)
            self.assertEqual(len(stale), 1)
            self.assertIn("claude plugin update imagineering@market --scope project", stale[0])
            self.assertIn("--scope project", release.update_steps(project))
            self.assertEqual(release.stale_installs(project, old), [])
        finally:
            for name, value in before.items():
                if value is None:
                    os.environ.pop(name, None)
                else:
                    os.environ[name] = value

    def test_installed_finds_a_codex_marketplace_install(self):
        codex_home = Path(self.tmp.name) / "codex"
        install = codex_home / "plugins" / "cache" / "vorski-imagineering" / "imagineering" / "1.0.5"
        (install / "tools").mkdir(parents=True)
        (install / "tools" / "holon.py").write_text("", encoding="utf-8")
        project = Path(self.tmp.name) / "project"
        project.mkdir()
        before = {name: os.environ.get(name) for name in ("CODEX_HOME", "CLAUDE_CONFIG_DIR", "IMAGINEERING_PLUGIN")}
        os.environ["CODEX_HOME"] = str(codex_home)
        os.environ["CLAUDE_CONFIG_DIR"] = str(Path(self.tmp.name) / "no-claude")
        os.environ.pop("IMAGINEERING_PLUGIN", None)
        try:
            self.assertEqual(release.installed(project), install)
        finally:
            for name, value in before.items():
                if value is None:
                    os.environ.pop(name, None)
                else:
                    os.environ[name] = value


class ProjectReleaseTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        code, _, err = cli(self.root, "init", "--name", "Demo", "--short", "demo", "--kind", "project",
                           "--plugin", str(PLUGIN), "--why", "testing")
        self.assertEqual(code, 0, err)
        self.release_file = self.root / ".imagineering" / "release.json"

    def tearDown(self):
        self.tmp.cleanup()

    def pretend(self, **value):
        self.release_file.write_text(json.dumps(value), encoding="utf-8")

    def test_sync_records_the_release(self):
        here = release.identify(PLUGIN)
        self.assertEqual(json.loads(self.release_file.read_text(encoding="utf-8")),
                         {"version": here["version"], "build": here["build"], "sha": here["sha"],
                          "date": here["date"]})
        self.assertEqual(release.problems(self.root, PLUGIN), [])

    def test_doctor_asks_about_an_update_and_changes_nothing(self):
        older = git(PLUGIN, "rev-parse", "HEAD~1")
        self.pretend(version=None, build=None, sha=older)
        problems, _ = sync.doctor(self.root, fix=True, plugin=PLUGIN)
        update = [p for p in problems if "update is available" in p]
        self.assertEqual(len(update), 1, problems)
        self.assertIn("Ask the person", update[0])
        self.assertIn("upgrade", update[0])
        self.assertIn(git(PLUGIN, "log", "-1", "--format=%s"), update[0])
        self.assertEqual(json.loads(self.release_file.read_text(encoding="utf-8"))["sha"], older)

    def test_a_project_from_before_release_json_is_still_compared(self):
        self.release_file.unlink()
        (self.root / ".imagineering" / "VERSION").write_text(git(PLUGIN, "rev-parse", "HEAD~1") + "\n",
                                                            encoding="utf-8")
        self.assertIn("update is available", release.problems(self.root, PLUGIN)[0])

    def test_sync_and_upgrade_refuse_an_older_plugin(self):
        self.pretend(version="1.0.1000000", build=1000000, sha="f" * 40)
        self.assertIn("newer than the plugin installed here", release.problems(self.root, PLUGIN)[0])
        for command in ("sync", "upgrade"):
            code, _, err = cli(self.root, command, "--plugin", str(PLUGIN), "--why", "testing")
            self.assertNotEqual(code, 0, command)
            self.assertIn("older than this project", err)
        self.assertEqual(json.loads(self.release_file.read_text(encoding="utf-8"))["build"], 1000000)
        code, _, err = cli(self.root, "sync", "--plugin", str(PLUGIN), "--force", "--why", "go back on purpose")
        self.assertEqual(code, 0, err)
        self.assertEqual(json.loads(self.release_file.read_text(encoding="utf-8"))["sha"],
                         release.identify(PLUGIN)["sha"])

    def test_the_tools_refuse_to_change_a_project_that_needs_a_newer_plugin(self):
        self.pretend(version="1.0.1000000", build=1000000, sha="f" * 40)
        code, _, err = cli(self.root, "add", "person", "--name", "Ana", "--organisation", "Acme", "--role", "r",
                           "--why", "testing")
        self.assertNotEqual(code, 0)
        self.assertIn("Update the plugin first", err)
        code, out, err = cli(self.root, "version")
        self.assertEqual(code, 0, err)

    def test_version_compares_with_the_installed_plugin(self):
        code, out, err = cli(self.root, "version", "--plugin", str(PLUGIN))
        self.assertEqual(code, 0, err)
        self.assertIn("Up to date.", out)


if __name__ == "__main__":
    unittest.main()

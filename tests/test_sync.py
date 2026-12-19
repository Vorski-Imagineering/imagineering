import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests.support import PLUGIN, cli
from holonlib import sync

# The Git hooks run the project's .imagineering/holon, which needs to find a plugin: this checkout.
ENV = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", IMAGINEERING_PLUGIN=str(PLUGIN))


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

    def test_sync_sets_the_project_up_to_run_from_the_plugin(self):
        self.init()
        for path in (".imagineering/holon", ".imagineering/hooks/pre-commit", ".imagineering/release.json",
                     ".imagineering/guard-allow.txt", ".imagineering/viewer/theme.css",
                     ".imagineering/settings/README.md", "Dashboard.html", "AGENTS.md", ".gitignore", ".gitattributes",
                     ".claude/settings.json", ".agents/plugins/marketplace.json", ".codex/config.toml"):
            self.assertTrue((self.root / path).is_file(), path)
        for path in (".imagineering/holon", ".imagineering/hooks/pre-commit"):
            self.assertTrue(os.access(self.root / path, os.X_OK), path)
        self.assertEqual((self.root / ".imagineering" / "holon").read_bytes(), (PLUGIN / "project" / "holon").read_bytes())
        for path in (".imagineering/holon.py", ".imagineering/holonlib", ".imagineering/guard.py", ".imagineering/settings.py",
                     ".imagineering/VERSION", ".imagineering/migrations.json", ".imagineering/CHANGELOG.md",
                     ".imagineering/plugin-catalogue.js", ".imagineering/page-template.html", ".imagineering/templates",
                     ".agents/skills"):
            self.assertFalse((self.root / path).exists(), path)
        self.assertIn(".imagineering/settings/*", (self.root / ".gitignore").read_text(encoding="utf-8"))
        self.assertIn("merge=holon", (self.root / ".gitattributes").read_text(encoding="utf-8"))
        declared = json.loads((self.root / ".claude" / "settings.json").read_text(encoding="utf-8"))
        self.assertTrue(declared["enabledPlugins"]["imagineering@vorski-imagineering"])
        self.assertEqual(declared["extraKnownMarketplaces"]["vorski-imagineering"]["source"]["repo"],
                         "Vorski-Imagineering/imagineering")
        self.assertTrue(declared["extraKnownMarketplaces"]["vorski-imagineering"]["autoUpdate"])
        marketplace = json.loads((self.root / ".agents" / "plugins" / "marketplace.json").read_text(encoding="utf-8"))
        self.assertEqual(marketplace["name"], "vorski-imagineering")
        imagineering = next(plugin for plugin in marketplace["plugins"] if plugin["name"] == "imagineering")
        self.assertEqual(imagineering["source"], {
            "source": "url", "url": "https://github.com/Vorski-Imagineering/imagineering.git"})
        self.assertEqual(imagineering["policy"]["installation"], "INSTALLED_BY_DEFAULT")
        codex = (self.root / ".codex" / "config.toml").read_text(encoding="utf-8")
        self.assertIn('[plugins."imagineering@vorski-imagineering"]\nenabled = true', codex)

    def test_the_standard_pages_are_committed_and_what_each_computer_makes_is_not(self):
        self.init()
        viewer = self.root / ".imagineering" / "viewer"
        for name in ("index.html", "holon-pages.js", "CLASSES.md", "built.js", ".gitignore", "doc-texts.js"):
            self.assertTrue((viewer / name).is_file(), name)
        for name in ("catalogue.js", "pages.js"):
            self.assertTrue((self.root / ".imagineering" / name).is_file(), name)
        self.assertNotIn(str(PLUGIN), (viewer / "built.js").read_text(encoding="utf-8"))  # no one's own paths
        (viewer / "team.html").write_text("<html><body data-masthead></body></html>", encoding="utf-8")
        status = git(self.root, "status", "--porcelain", "--untracked-files=all").stdout
        for made_here in ("doc-texts.js", ".imagineering/pages.js", "single file"):
            self.assertNotIn(made_here, status)
        for kept in ("viewer/index.html", "viewer/holon-pages.js", "viewer/document.html", "viewer/built.js",
                     "viewer/.gitignore", ".imagineering/catalogue.js", "viewer/theme.css", "viewer/team.html",
                     ".imagineering/holon", "Dashboard.html"):
            self.assertIn(kept, status)

    def test_each_computer_leaves_the_committed_pages_alone(self):
        self.init()
        git(self.root, "add", "-A")
        git(self.root, "commit", "-qm", "start", "--no-verify")
        viewer = self.root / ".imagineering" / "viewer"
        (viewer / "index.html").write_text(
            (viewer / "index.html").read_text(encoding="utf-8") + "<!-- the project's release -->\n", encoding="utf-8")
        git(self.root, "commit", "-qam", "as committed by the last upgrade", "--no-verify")
        self.assertEqual(sync.build_pages(self.root, PLUGIN), [])
        sync.doctor(self.root, fix=True, plugin=PLUGIN)
        self.assertIn("the project's release", (viewer / "index.html").read_text(encoding="utf-8"))
        self.assertEqual(git(self.root, "status", "--porcelain").stdout.strip(), "")

    def test_a_fresh_clone_opens_its_dashboard_with_nothing_built(self):
        self.init()
        git(self.root, "add", "-A")
        git(self.root, "commit", "-qm", "start", "--no-verify")
        with tempfile.TemporaryDirectory() as other:
            clone = Path(other) / "clone"
            git(Path(other), "clone", "-q", str(self.root), str(clone))
            for needed in ("Dashboard.html", ".imagineering/viewer/built.js", ".imagineering/viewer/index.html",
                           ".imagineering/viewer/holon-pages.js", ".imagineering/catalogue.js"):
                self.assertTrue((clone / needed).is_file(), needed)

    def test_codex_declarations_are_not_hidden_by_a_top_level_ignore(self):
        (self.root / ".gitignore").write_text("/*\n", encoding="utf-8")
        self.init()
        for declared in (".agents/plugins/marketplace.json", ".codex/config.toml"):
            result = git(self.root, "check-ignore", "-q", declared, check=False)
            self.assertNotEqual(result.returncode, 0, declared)

    def test_a_page_the_plugin_stops_shipping_is_removed_on_the_next_build(self):
        self.init()
        viewer = self.root / ".imagineering" / "viewer"
        (viewer / "retired.html").write_text("old", encoding="utf-8")
        mark = viewer / "built.js"
        mark.write_text(mark.read_text(encoding="utf-8").replace('"files": [', '"files": ["retired.html", '),
                        encoding="utf-8")
        sync.build_pages(self.root, PLUGIN, commit=True)
        self.assertFalse((viewer / "retired.html").exists())
        self.assertTrue((viewer / "index.html").exists())

    def test_a_projects_own_page_with_a_standard_name_is_never_overwritten(self):
        self.init()
        viewer = self.root / ".imagineering" / "viewer"
        (viewer / "decisions.html").unlink()
        (viewer / "built.js").unlink()
        (viewer / ".gitignore").write_text("/index.html\n", encoding="utf-8")  # as before Decisions was standard
        own = "<html><title>Our decisions</title><link href=\"theme.css\"><body data-masthead></body></html>"
        (viewer / "decisions.html").write_text(own, encoding="utf-8")
        built = sync.build_pages(self.root, PLUGIN)
        self.assertEqual((viewer / "decisions.html").read_text(encoding="utf-8"), own)
        self.assertNotIn("decisions.html", built)
        self.assertNotIn("/decisions.html", (viewer / ".gitignore").read_text(encoding="utf-8"))
        problems, _ = sync.doctor(self.root)
        self.assertTrue(any("decisions.html" in p and "same name as a standard page" in p for p in problems), problems)

    def test_claude_settings_keep_what_the_project_chose(self):
        settings = self.root / ".claude" / "settings.json"
        settings.parent.mkdir()
        settings.write_text(json.dumps({"permissions": {"allow": ["Bash(ls)"]}, "extraKnownMarketplaces": {
            "vorski-imagineering": {"source": {"source": "github", "repo": "Vorski-Imagineering/imagineering"},
                                    "autoUpdate": True}}}), encoding="utf-8")
        self.init()
        value = json.loads(settings.read_text(encoding="utf-8"))
        self.assertEqual(value["permissions"], {"allow": ["Bash(ls)"]})
        self.assertTrue(value["extraKnownMarketplaces"]["vorski-imagineering"]["autoUpdate"])
        self.assertTrue(value["enabledPlugins"]["imagineering@vorski-imagineering"])

    def test_codex_declaration_keeps_other_plugins_settings_and_its_marketplace_name(self):
        marketplace = self.root / ".agents" / "plugins" / "marketplace.json"
        marketplace.parent.mkdir(parents=True)
        marketplace.write_text(json.dumps({
            "name": "team-tools", "interface": {"displayName": "Team tools"},
            "plugins": [{"name": "other", "source": {"source": "url", "url": "https://example.invalid/other"},
                         "policy": {"installation": "AVAILABLE", "authentication": "ON_USE"},
                         "category": "Productivity"}]}), encoding="utf-8")
        config = self.root / ".codex" / "config.toml"
        config.parent.mkdir()
        config.write_text('model = "keep-me"\n\n[plugins."imagineering@team-tools"]\n'
                          'enabled = false\nnote = "keep-me-too"\n\n[plugins."other@team-tools"]\nenabled = true\n',
                          encoding="utf-8")
        self.init()
        value = json.loads(marketplace.read_text(encoding="utf-8"))
        self.assertEqual(value["name"], "team-tools")
        self.assertEqual(value["interface"], {"displayName": "Team tools"})
        self.assertEqual([plugin["name"] for plugin in value["plugins"]], ["other", "imagineering"])
        text = config.read_text(encoding="utf-8")
        self.assertIn('model = "keep-me"', text)
        self.assertIn('[plugins."imagineering@team-tools"]\nenabled = true\nnote = "keep-me-too"', text)
        self.assertIn('[plugins."other@team-tools"]\nenabled = true', text)

    def shim(self, *args, env=None):
        return subprocess.run([sys.executable, str(self.root / ".imagineering" / "holon"), *args], cwd=self.root,
                              capture_output=True, text=True, env=env or ENV)

    def test_the_shim_runs_the_installed_plugin(self):
        self.init()
        result = self.shim("where")
        self.assertEqual(Path(result.stdout.strip()), PLUGIN)
        result = self.shim("find", "--type", "person")
        self.assertEqual(result.returncode, 0, result.stderr)
        result = self.shim("settings", "path")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("my_preferences.md", result.stdout)

    def test_the_shim_finds_the_plugin_from_the_setting_and_from_claude_code(self):
        self.init()
        bare = dict(ENV)
        bare.pop("IMAGINEERING_PLUGIN")
        with tempfile.TemporaryDirectory() as home:
            bare.update(CLAUDE_CONFIG_DIR=home, CODEX_HOME=home)
            missing = self.shim("where", env=bare)
            self.assertEqual(missing.returncode, 3)
            self.assertIn("isn't installed", missing.stderr)
            (Path(home) / "plugins").mkdir()
            (Path(home) / "plugins" / "installed_plugins.json").write_text(json.dumps({"version": 2, "plugins": {
                "imagineering@vorski-imagineering": [{"scope": "user", "installPath": str(PLUGIN)}]}}),
                encoding="utf-8")
            self.assertEqual(Path(self.shim("where", env=bare).stdout.strip()), PLUGIN)
            stale = Path(home) / "stale"
            (stale / "tools").mkdir(parents=True)
            (stale / "tools" / "holon.py").write_text("", encoding="utf-8")
            (Path(home) / "plugins" / "installed_plugins.json").write_text(json.dumps({"version": 2, "plugins": {
                "imagineering@vorski-imagineering": [
                    {"scope": "project", "projectPath": str(self.root), "installPath": str(stale),
                     "lastUpdated": "2026-12-01T00:00:00.000Z"},
                    {"scope": "user", "installPath": str(PLUGIN), "lastUpdated": "2026-12-05T00:00:00.000Z"}]}}),
                encoding="utf-8")
            self.assertEqual(Path(self.shim("where", env=bare).stdout.strip()), PLUGIN)
            (Path(home) / "plugins" / "installed_plugins.json").unlink()
            prefs = self.root / ".imagineering" / "settings" / "my_preferences.md"
            prefs.write_text(f"- Plugin path: {PLUGIN}\n", encoding="utf-8")
            self.assertEqual(Path(self.shim("where", env=bare).stdout.strip()), PLUGIN)

    def test_the_shim_finds_a_codex_marketplace_install(self):
        self.init()
        bare = dict(ENV)
        bare.pop("IMAGINEERING_PLUGIN")
        with tempfile.TemporaryDirectory() as home:
            bare.update(CLAUDE_CONFIG_DIR=str(Path(home) / "claude"), CODEX_HOME=home)
            install = Path(home) / "plugins" / "cache" / "vorski-imagineering" / "imagineering" / "1.0.5"
            (install / "tools").mkdir(parents=True)
            (install / "tools" / "holon.py").write_text("", encoding="utf-8")
            self.assertEqual(Path(self.shim("where", env=bare).stdout.strip()).resolve(), install.resolve())

    def test_a_commit_without_the_plugin_is_refused(self):
        self.init()
        bare = dict(ENV, CLAUDE_CONFIG_DIR=self.tmp.name, CODEX_HOME=self.tmp.name)
        bare.pop("IMAGINEERING_PLUGIN")
        (self.root / "notes.md").write_text("plain words\n", encoding="utf-8")
        git(self.root, "add", "-A")
        result = subprocess.run(["git", "-C", str(self.root), "commit", "-qm", "notes"], capture_output=True,
                                text=True, env=bare)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("isn't installed", result.stderr)

    def test_doctor_names_a_shim_that_was_changed(self):
        self.init()
        problems, _ = sync.doctor(self.root)
        self.assertFalse([p for p in problems if ".imagineering/holon" in p], problems)
        shim = self.root / ".imagineering" / "holon"
        shim.write_text(shim.read_text(encoding="utf-8") + "\nprint('hello')\n", encoding="utf-8")
        problems, _ = sync.doctor(self.root, fix=True)
        self.assertTrue([p for p in problems if ".imagineering/holon" in p and "git log -p" in p], problems)

    def earlier_version(self, commit, path):
        return subprocess.run(["git", "-C", str(PLUGIN), "show", f"{commit}:{path}"], capture_output=True,
                              env=ENV, check=True).stdout

    def assert_called_earlier(self, name, commit, path):
        self.init()
        (self.root / name).write_bytes(self.earlier_version(commit, path))
        problems, _ = sync.doctor(self.root)
        mine = [p for p in problems if name in p]
        self.assertTrue([p for p in mine if "earlier Imagineering release" in p], problems)
        self.assertFalse([p for p in mine if "git log -p" in p], problems)

    def test_doctor_calls_an_earlier_release_launcher_earlier(self):
        self.assert_called_earlier(".imagineering/holon", "306db41", "project/holon")

    def test_doctor_calls_an_earlier_release_hook_earlier(self):
        self.assert_called_earlier(".imagineering/hooks/pre-commit", "d4da834", "tools/hooks/pre-commit")

    def test_every_earlier_launcher_and_hook_is_listed(self):
        for name, path in ((".imagineering/holon", "project/holon"),
                           (".imagineering/hooks/pre-commit", "tools/hooks/pre-commit")):
            commits = git(PLUGIN, "log", "--format=%H", "--", path).stdout.split()
            self.assertGreaterEqual(len(commits), 2, f"only {len(commits)} version(s) of {path} in the history: "
                                    "the clone is shallow, so the list of earlier releases can't be checked")
            current = hashlib.sha256((PLUGIN / path).read_bytes()).hexdigest()
            earlier = sync.EARLIER_RELEASES[name]
            self.assertNotIn(current, earlier, path)
            for commit in commits:
                digest = hashlib.sha256(self.earlier_version(commit, path)).hexdigest()
                if digest != current:
                    self.assertIn(digest, earlier, f"{path} as of {commit[:7]} is missing from EARLIER_RELEASES")

    def make_old_copy(self):
        """Turn the project into one from before plugin-only-install: copies of the plugin, committed."""
        target = self.root / ".imagineering"
        for name in ("holon.py", "guard.py", "settings.py"):
            (target / name).write_bytes((PLUGIN / "tools" / name).read_bytes())
        (target / "holonlib").mkdir()
        (target / "holonlib" / "sync.py").write_bytes((PLUGIN / "tools" / "holonlib" / "sync.py").read_bytes())
        (target / "holonlib" / "__pycache__").mkdir()
        (target / "holonlib" / "__pycache__" / "sync.pyc").write_bytes(b"compiled")
        (target / "VERSION").write_text("0" * 40 + "\n", encoding="utf-8")
        (target / "templates" / "workshop").mkdir(parents=True)
        (target / "templates" / "workshop" / "workshop.html").write_text("old", encoding="utf-8")
        skill = self.root / ".agents" / "skills" / "find"
        skill.mkdir(parents=True)
        (skill / "SKILL.md").write_text("---\nname: find\n---\n\n" + sync.GENERATED + "\nold\n", encoding="utf-8")
        own = self.root / ".agents" / "skills" / "ours"
        own.mkdir()
        (own / "SKILL.md").write_text("---\nname: ours\n---\nthe project's own skill\n", encoding="utf-8")
        (self.root / ".imagineering" / "viewer" / ".gitignore").unlink()
        (self.root / ".imagineering" / "viewer" / "built.js").unlink()
        (self.root / ".gitignore").write_text("", encoding="utf-8")
        from holonlib.project import Project
        project = Project(self.root)
        project.holon["schema_version"] = 2
        project.holon["migrations"] = ["2026-12-06-compact-layout"]
        project.save()
        git(self.root, "add", "-A")
        git(self.root, "commit", "-qm", "an old project", "--no-verify")

    def test_upgrade_removes_the_copies_and_keeps_the_projects_own(self):
        self.init()
        self.make_old_copy()
        code, _, err = cli(self.root, "sync", "--plugin", str(PLUGIN))
        self.assertNotEqual(code, 0)
        self.assertIn("upgrade", err)
        problems, _ = sync.doctor(self.root)
        self.assertTrue([p for p in problems if "still carries a copy" in p], problems)
        code, out, err = cli(self.root, "upgrade", "--plugin", str(PLUGIN), "--why", "run from the plugin")
        self.assertEqual(code, 0, err)
        self.assertIn("2026-12-07-plugin-only-install", out)
        self.assertIn("Removed", out)
        for path in (".imagineering/holon.py", ".imagineering/guard.py", ".imagineering/holonlib",
                     ".imagineering/VERSION", ".imagineering/templates", ".agents/skills/find"):
            self.assertFalse((self.root / path).exists(), path)
        self.assertTrue((self.root / ".agents" / "skills" / "ours" / "SKILL.md").exists())
        self.assertTrue((self.root / ".imagineering" / "viewer" / "index.html").exists())
        self.assertEqual(git(self.root, "config", "merge.holon.driver").stdout.strip(), sync.DRIVER)
        git(self.root, "add", "-A")
        tracked = git(self.root, "ls-files").stdout.splitlines()
        for gone in (".imagineering/holon.py", ".imagineering/pages.js", ".imagineering/viewer/doc-texts.js",
                     "Dashboard (single file).html", ".agents/skills/find/SKILL.md"):
            self.assertNotIn(gone, tracked)
        for kept in (".imagineering/holon", ".imagineering/viewer/theme.css", ".agents/skills/ours/SKILL.md",
                     ".imagineering/viewer/index.html", ".imagineering/catalogue.js"):
            self.assertIn(kept, tracked)
        result = git(self.root, "commit", "-qm", "run from the plugin", check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        code, out, err = cli(self.root, "upgrade", "--plugin", str(PLUGIN), "--why", "again")
        self.assertEqual(code, 0, err)
        self.assertNotIn("Applied migrations", out)

    def test_upgrade_stops_before_losing_changes_to_a_copy(self):
        self.init()
        self.make_old_copy()
        (self.root / ".imagineering" / "holon.py").write_text("# someone's fix\n", encoding="utf-8")
        (self.root / ".imagineering" / "viewer" / "index.html").write_text("edited\n", encoding="utf-8")
        code, _, err = cli(self.root, "upgrade", "--plugin", str(PLUGIN), "--why", "run from the plugin")
        self.assertNotEqual(code, 0)
        self.assertIn(".imagineering/holon.py", err)
        self.assertIn(".imagineering/viewer/index.html", err)
        self.assertEqual((self.root / ".imagineering" / "holon.py").read_text(encoding="utf-8"), "# someone's fix\n")
        from holonlib.project import Project
        self.assertEqual(Project(self.root).holon["schema_version"], 2)

    def test_template_prints_or_copies_the_plugins_or_the_projects_own(self):
        self.init()
        code, out, err = cli(self.root, "template", "page", who=None)
        self.assertEqual(code, 0, err)
        self.assertIn("data-masthead", out)
        code, _, err = cli(self.root, "template", "workshop/workshop.html", str(self.root / "w"), who=None)
        self.assertEqual(code, 0, err)
        source = PLUGIN / "processes" / "workshop" / "templates" / "workshop.html"
        self.assertEqual((self.root / "w").read_bytes(), source.read_bytes())
        code, _, err = cli(self.root, "template", "workshop/workshop.html", str(self.root / "w"), who=None)
        self.assertNotEqual(code, 0)
        self.assertIn("already exists", err)
        own = self.root / ".imagineering" / "project" / "processes" / "workshop" / "templates"
        own.mkdir(parents=True)
        (own / "workshop.html").write_text("ours", encoding="utf-8")
        code, out, _ = cli(self.root, "template", "workshop/workshop.html", who=None)
        self.assertEqual(out, "ours")
        code, _, err = cli(self.root, "template", "../secret", who=None)
        self.assertNotEqual(code, 0)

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
        self.assertTrue(text.startswith(".DS_Store\n\n# Our own\n/build/\n.env\n\n# imagineering:start"), text)
        lines = text.splitlines()
        self.assertNotIn("settings/*", lines)
        for line in (".imagineering/settings/*", "!.imagineering/settings/README.md", "__pycache__/", ".DS_Store"):
            self.assertEqual(lines.count(line), 1, line)
        self.assertEqual(lines[-1], "# imagineering:end")
        cli(self.root, "sync", "--plugin", str(PLUGIN), who=None)
        self.assertEqual(self.gitignore(), text)

    def test_gitignore_never_moves_the_projects_own_lines(self):
        self.init()
        (self.root / ".gitignore").write_text("# Our own\n.DS_Store\nnode_modules/\n", encoding="utf-8")
        cli(self.root, "sync", "--plugin", str(PLUGIN), who=None)
        text = self.gitignore()
        self.assertTrue(text.startswith("# Our own\n.DS_Store\nnode_modules/\n\n# imagineering:start"), text)
        self.assertEqual(text.splitlines().count(".DS_Store"), 1)
        self.assertIn("Thumbs.db", text.splitlines())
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

    def test_agents_text_says_how_to_write_time_reports(self):
        text = (PLUGIN / "project" / "AGENTS.md").read_text(encoding="utf-8")
        for phrase in ("**Time and activities:**", "holon time current", "holon time totals", "holon time export",
                       "--by-what", "--asked-by", "--writer-version", "Never add up `hours`"):
            self.assertIn(phrase, text)
        committing = next(line for line in text.splitlines() if line.startswith("**Committing:**"))
        self.assertIn("time report is the exception", committing)
        self.assertEqual([line for line in text.splitlines() if "EMET" in line], [])

    def test_sync_carries_the_time_reports_paragraph_into_the_project(self):
        self.init()
        text = (self.root / "AGENTS.md").read_text(encoding="utf-8")
        block = text.split(sync.AGENTS_START, 1)[1].split(sync.AGENTS_END, 1)[0]
        self.assertIn("**Time and activities:**", block)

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


class HostHooksTest(unittest.TestCase):
    """A team agent keeps its own hooks folder; doctor accepts it only when it hands to the guard."""

    setUp, tearDown, init = SyncTest.setUp, SyncTest.tearDown, SyncTest.init

    def host_hooks(self, pre_commit, executable=True):
        folder = Path(self.tmp.name + "-host-hooks")
        folder.mkdir(exist_ok=True)
        self.addCleanup(lambda: __import__("shutil").rmtree(folder, ignore_errors=True))
        (folder / "commit-msg").write_text('#!/bin/sh\nprintf "\\nAgent: emet\\n" >> "$1"\n', encoding="utf-8")
        (folder / "commit-msg").chmod(0o755)
        hook = folder / "pre-commit"
        hook.write_text("#!/bin/sh\n" + pre_commit, encoding="utf-8")
        hook.chmod(0o755 if executable else 0o644)
        git(self.root, "config", "core.hooksPath", str(folder))
        return folder

    HANDS = ('root=$(git rev-parse --show-toplevel) || exit 1\n'
             'guard="$root/.imagineering/hooks/pre-commit"\n'
             '[ -x "$guard" ] || exit 0\nexec "$guard" "$@"\n')

    def test_a_folder_that_hands_to_the_guard_is_kept(self):
        self.init()
        folder = self.host_hooks(self.HANDS)
        problems, fixed = sync.doctor(self.root, fix=True)
        self.assertEqual(git(self.root, "config", "core.hooksPath").stdout.strip(), str(folder))
        self.assertFalse([p for p in problems if "hooks" in p], problems)
        self.assertFalse([f for f in fixed if "hooks" in f or "Kept your own" in f], fixed)

    def test_through_it_the_guard_still_refuses_and_the_hosts_hooks_still_run(self):
        self.init()
        self.host_hooks(self.HANDS)
        (self.root / "notes.md").write_text("mail christine.m" + "@" + "coherence-co.org\n", encoding="utf-8")
        git(self.root, "add", "notes.md")
        refused = git(self.root, "commit", "-qm", "notes", check=False)
        self.assertNotEqual(refused.returncode, 0)
        self.assertIn("Commit refused", refused.stderr)
        (self.root / "notes.md").write_text("plain words\n", encoding="utf-8")
        git(self.root, "add", "notes.md")
        self.assertEqual(git(self.root, "commit", "-qm", "notes", check=False).returncode, 0)
        self.assertIn("Agent: emet", git(self.root, "log", "-1", "--format=%B").stdout)

    def test_a_folder_that_skips_the_guard_is_still_reported_and_fixed(self):
        self.init()
        self.host_hooks("exit 0\n")
        problems, _ = sync.doctor(self.root)
        self.assertTrue([p for p in problems if "sensitive-information check" in p], problems)
        sync.doctor(self.root, fix=True)
        self.assertEqual(git(self.root, "config", "core.hooksPath").stdout.strip(), ".imagineering/hooks")

    def test_a_hand_off_that_is_not_executable_does_not_count(self):
        self.init()
        self.host_hooks(self.HANDS, executable=False)
        problems, _ = sync.doctor(self.root)
        self.assertTrue([p for p in problems if "sensitive-information check" in p], problems)

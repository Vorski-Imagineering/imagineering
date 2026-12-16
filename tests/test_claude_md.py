"""CLAUDE.md is a link to AGENTS.md, so Claude, Codex and Hermes read one file and nothing drifts apart."""

import os
import tempfile
import unittest
from pathlib import Path

from tests.support import PLUGIN, cli
from tests.test_sync import git
from holonlib import sync


class ClaudeMdTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        git(self.root, "init", "-q", "-b", "main")
        git(self.root, "config", "user.name", "Victor")
        git(self.root, "config", "user.email", "v@example.com")
        self.claude = self.root / "CLAUDE.md"

    def tearDown(self):
        self.tmp.cleanup()

    def init(self):
        code, _, err = cli(self.root, "init", "--name", "Demo", "--short", "demo", "--kind", "project",
                           "--plugin", str(PLUGIN), "--why", "start")
        self.assertEqual(code, 0, err)

    def assertLinked(self):
        self.assertTrue(self.claude.is_symlink())
        self.assertEqual(os.readlink(self.claude), "AGENTS.md")

    def claude_problems(self, **kw):
        problems, fixed = sync.doctor(self.root, plugin=PLUGIN, **kw)
        return [p for p in problems if "CLAUDE.md" in p], [f for f in fixed if "CLAUDE.md" in f]

    def test_sync_makes_claude_md_a_link_to_agents_md(self):
        self.init()
        self.assertLinked()
        self.assertIn(sync.AGENTS_START, self.claude.read_text(encoding="utf-8"))
        self.assertEqual(sync.sync(self.root, PLUGIN), [])
        self.assertEqual(self.claude_problems(), ([], []))

    def test_a_claude_md_that_only_imports_agents_md_becomes_the_link(self):
        for text in ("@AGENTS.md\n",
                     "@AGENTS.md\n\n<!-- Claude Code reads this file; Codex and others read AGENTS.md. -->\n",
                     "# CLAUDE.md\n\nThe rules for this repository are in AGENTS.md, shared with Codex.\n\n@AGENTS.md\n"):
            with self.subTest(text=text):
                if self.claude.is_symlink() or self.claude.exists():
                    self.claude.unlink()
                self.claude.write_text(text, encoding="utf-8")
                changed = sync.sync(self.root, PLUGIN)
                self.assertIn("CLAUDE.md", changed)
                self.assertLinked()

    def test_a_claude_md_with_its_own_rules_is_left_alone_and_named(self):
        text = "@AGENTS.md\n\n## Google Drive\n\nSave files into the shared folder.\n"
        self.claude.write_text(text, encoding="utf-8")
        self.init()
        self.assertFalse(self.claude.is_symlink())
        self.assertEqual(self.claude.read_text(encoding="utf-8"), text)
        problems, _ = self.claude_problems(fix=True, tidy=True)
        self.assertEqual(len(problems), 1)
        self.assertIn("Save files into the shared folder.", problems[0])
        self.assertIn("Codex", problems[0])
        self.assertEqual(self.claude.read_text(encoding="utf-8"), text)

    def test_a_claude_md_without_the_import_is_named_too(self):
        self.claude.write_text("# Our project\n\nUse British spelling.\n", encoding="utf-8")
        self.init()
        problems, _ = self.claude_problems()
        self.assertEqual(len(problems), 1)
        self.assertIn("Use British spelling.", problems[0])

    def test_doctor_names_a_missing_or_replaced_link_and_tidy_restores_it(self):
        self.init()
        self.claude.unlink()
        problems, _ = self.claude_problems(fix=True)
        self.assertEqual(len(problems), 1)
        self.assertFalse(self.claude.exists())  # fix repairs this clone only; the link is committed
        problems, fixed = self.claude_problems(tidy=True)
        self.assertEqual(problems, [])
        self.assertEqual(len(fixed), 1)
        self.assertLinked()

        # an editor that swaps the file for a copy replaces the link with an ordinary file
        text = self.claude.read_text(encoding="utf-8")
        self.claude.unlink()
        self.claude.write_text(text, encoding="utf-8")
        problems, fixed = self.claude_problems(tidy=True)
        self.assertEqual(problems, [])
        self.assertLinked()

    def test_a_copy_that_has_drifted_from_agents_md_is_named_not_replaced(self):
        self.init()
        text = self.claude.read_text(encoding="utf-8") + "\nA rule only Claude saw.\n"
        self.claude.unlink()
        self.claude.write_text(text, encoding="utf-8")
        problems, _ = self.claude_problems(tidy=True)
        self.assertEqual(len(problems), 1)
        self.assertIn("A rule only Claude saw.", problems[0])
        self.assertFalse(self.claude.is_symlink())

    def test_a_clone_without_symlinks_gets_the_import_and_no_change_to_commit(self):
        self.init()
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "-m", "start", "--no-verify")
        # what Git writes for a link when core.symlinks is false (Windows without Developer Mode)
        git(self.root, "config", "core.symlinks", "false")
        self.claude.unlink()
        git(self.root, "checkout", "--", "CLAUDE.md")
        self.assertFalse(self.claude.is_symlink())
        self.assertEqual(self.claude.read_text(encoding="utf-8"), "AGENTS.md")
        problems, fixed = self.claude_problems(fix=True)
        self.assertEqual(problems, [])
        self.assertEqual(len(fixed), 1)
        self.assertEqual(self.claude.read_text(encoding="utf-8").strip(), "@AGENTS.md")
        self.assertEqual(git(self.root, "status", "--porcelain", "--", "CLAUDE.md").stdout, "")
        self.assertEqual(self.claude_problems(fix=True), ([], []))


if __name__ == "__main__":
    unittest.main()

"""Bringing an existing repository in: its folders, hooks and .gitignore are used, not added beside."""

import os
import tempfile
import unittest
from pathlib import Path

from tests.support import PLUGIN, cli
from tests.test_sync import git, snapshot
from holonlib import datafile, directory, layout


class OnboardingTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        git(self.root, "init", "-q", "-b", "main")
        git(self.root, "config", "user.name", "Victor")
        git(self.root, "config", "user.email", "v@example.com")

    def tearDown(self):
        self.tmp.cleanup()

    def file(self, rel, text="x\n", executable=False):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        if executable:
            path.chmod(0o755)
        return path

    def init(self, *extra):
        return cli(self.root, "init", "--name", "Demo", "--short", "demo", "--kind", "project",
                   "--plugin", str(PLUGIN), "--why", "start", *extra)

    def holon(self):
        return datafile.read(self.root / layout.HOLON)[1][0]

    def test_the_repositorys_own_folders_are_used(self):
        self.file("research/notes.md")
        self.file("docs/plan.md")
        code, out, err = self.init()
        self.assertEqual(code, 0, err)
        names = {p.name for p in self.root.iterdir()}
        self.assertNotIn("Research", names)
        self.assertNotIn("Documents", names)
        self.assertIn("Transcripts", names)
        self.assertEqual(self.holon()["document_folders"], ["docs", "Transcripts", "research"])
        self.assertIn("Using your research/ for research.", out)
        self.assertIn("Using your docs/ for documents.", out)

    def test_a_new_repository_gets_the_standard_folders_and_no_setting(self):
        code, _, err = self.init()
        self.assertEqual(code, 0, err)
        self.assertNotIn("document_folders", self.holon())
        for name in ("Documents", "Transcripts", "Research"):
            self.assertTrue((self.root / name).is_dir(), name)

    def test_a_dry_run_says_what_it_would_write_and_writes_nothing(self):
        self.file("README.md", "# Ours\n")
        git(self.root, "add", "-A")
        git(self.root, "commit", "-q", "-m", "start")
        before = snapshot(self.root)
        config = git(self.root, "config", "--local", "--list").stdout
        code, out, err = self.init("--dry-run")
        self.assertEqual(code, 0, err)
        self.assertEqual(snapshot(self.root), before)
        self.assertEqual(git(self.root, "config", "--local", "--list").stdout, config)
        self.assertIn("nothing in this repository was changed", out)
        self.assertIn(".imagineering/data/holon.js", out)
        self.assertIn("core.hookspath=.imagineering/hooks", out)

    def test_the_repositorys_own_hooks_keep_running(self):
        self.file(".githooks/pre-commit", '#!/bin/sh\ntouch "$(git rev-parse --show-toplevel)/old-hook-ran"\n',
                  executable=True)
        self.file(".githooks/commit-msg", "#!/bin/sh\nexit 0\n", executable=True)
        git(self.root, "config", "core.hooksPath", ".githooks")
        code, out, err = self.init()
        self.assertEqual(code, 0, err)
        self.assertEqual(git(self.root, "config", "core.hooksPath").stdout.strip(), ".imagineering/hooks")
        local = self.root / ".imagineering" / "hooks" / "pre-commit.local"
        self.assertIn(".githooks/pre-commit", local.read_text(encoding="utf-8"))
        self.assertTrue(os.access(local, os.X_OK))
        self.assertTrue((self.root / ".imagineering" / "hooks" / "commit-msg").is_file())
        self.assertIn("Kept your own Git hooks running", out)
        git(self.root, "add", "-A")
        result = git(self.root, "commit", "-q", "-m", "set up", check=False)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.root / "old-hook-ran").exists())
        # A second run writes nothing over the chain, which the project may have edited.
        local.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        cli(self.root, "doctor", "--fix")
        self.assertEqual(local.read_text(encoding="utf-8"), "#!/bin/sh\nexit 0\n")

    def test_many_unrecorded_files_in_one_folder_are_one_line(self):
        self.init()
        for n in range(7):
            self.file(f"Research/sources/s{n}.md")
        self.file("Research/single.md")
        problems = directory.file_problems(self.root)
        grouped = [p for p in problems if p.startswith("Research/sources/: 7 files")]
        self.assertEqual(len(grouped), 1)
        self.assertIn('files: ["Research/sources/"]', grouped[0])
        self.assertFalse(any("s3.md" in p for p in problems))
        self.assertTrue(any("Research/single.md has no record" in p for p in problems))

    def test_doctor_tidy_drops_the_placeholder_once_a_folder_has_files(self):
        self.init()
        self.assertTrue((self.root / "Research" / ".gitkeep").exists())
        self.file("Research/notes.md")
        cli(self.root, "doctor", "--fix")  # this clone only: a newcomer's first run changes nothing shared
        self.assertTrue((self.root / "Research" / ".gitkeep").exists())
        code, out, err = cli(self.root, "doctor", "--tidy")
        self.assertFalse((self.root / "Research" / ".gitkeep").exists())
        self.assertTrue((self.root / "Documents" / ".gitkeep").exists())
        self.assertIn("Research/", out + err)

    def test_init_points_to_the_allow_list_when_the_guard_flags_something(self):
        self.file("notes.md", "Write to ana.lopez@acmecorp.io about the venue.\n")
        git(self.root, "add", "-A")
        code, out, err = self.init()
        self.assertEqual(code, 0, err)
        self.assertIn("guard-allow.txt", out)


if __name__ == "__main__":
    unittest.main()

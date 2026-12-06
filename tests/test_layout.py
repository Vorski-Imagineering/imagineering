import shutil
import tempfile
import unittest
from pathlib import Path

from tests.support import PLUGIN, cli
from holonlib import datafile, layout
from holonlib.project import Project


class CompactLayoutTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        code, _, err = cli(self.root, "init", "--name", "Demo", "--short", "demo", "--kind", "project",
                           "--plugin", str(PLUGIN), "--why", "testing")
        self.assertEqual(code, 0, err)
        cli(self.root, "add", "person", "--name", "Victor", "--organisation", "Imagineering", "--role", "test",
            "--why", "testing")

    def tearDown(self):
        self.tmp.cleanup()

    def make_legacy(self):
        """Reverse the known moves, leaving copied tools in .imagineering as an old project had."""
        for old, new in reversed(layout.MOVES):
            source, target = self.root / new, self.root / old
            if not source.exists():
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(source), str(target))
        self.assertTrue((self.root / "holon.js").exists())
        self.assertFalse((self.root / layout.HOLON).exists())

    def test_new_projects_keep_machinery_out_of_the_root(self):
        self.assertTrue(layout.compact(self.root))
        self.assertTrue((self.root / "Dashboard.html").is_file())
        for name in ("Documents", "Transcripts", "Research"):
            self.assertTrue((self.root / name).is_dir(), name)
        for name in ("holon.js", "runs", "people", "artifacts", "log", "processes", "types", "prompts",
                     "pages", "settings", "theme.css"):
            self.assertFalse((self.root / name).exists(), name)

    def test_legacy_projects_still_read(self):
        self.make_legacy()
        self.assertEqual(Project(self.root).get("victor")["name"], "Victor")

    def test_migration_moves_machinery_and_logs_it(self):
        self.make_legacy()
        code, out, err = cli(self.root, "migrate-layout", "--why", "clear the root")
        self.assertEqual(code, 0, err)
        self.assertIn("holon.js -> .imagineering/data/holon.js", out)
        self.assertTrue(layout.compact(self.root))
        self.assertEqual(Project(self.root).get("victor")["name"], "Victor")
        for name in ("holon.js", "runs", "people", "artifacts", "log", "processes", "types", "prompts",
                     "pages", "settings", "theme.css"):
            self.assertFalse((self.root / name).exists(), name)
        actions = datafile.read(self.root / layout.ACTIONS)[1]
        self.assertEqual(actions[-1]["did"], "migrated the project to the compact layout")
        code, out, err = cli(self.root, "migrate-layout", "--why", "again")
        self.assertEqual(code, 0, err)
        self.assertIn("Already using", out)


    def test_migration_moves_the_theme_pictures_with_the_theme(self):
        (self.root / layout.VIEWER / "theme").mkdir(parents=True)
        (self.root / layout.VIEWER / "theme" / "logo.png").write_bytes(b"png")
        self.make_legacy()
        self.assertTrue((self.root / "theme" / "logo.png").exists())
        code, out, err = cli(self.root, "migrate-layout", "--why", "clear the root")
        self.assertEqual(code, 0, err)
        self.assertFalse((self.root / "theme").exists())
        self.assertEqual((self.root / layout.VIEWER / "theme" / "logo.png").read_bytes(), b"png")

if __name__ == "__main__":
    unittest.main()

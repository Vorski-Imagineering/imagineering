import json
import shutil
import tempfile
import unittest
from pathlib import Path

from tests.support import PLUGIN, cli
from holonlib import datafile, layout, migrations, release
from holonlib.project import Project


CURRENT = release.identify(PLUGIN)["version"]  # 1.0.<build of this checkout>
ALL = ["2026-12-06-compact-layout", "2026-12-07-plugin-only-install"]


class MigrationTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        code, _, err = cli(self.root, "init", "--name", "Demo", "--short", "demo", "--kind", "project",
                           "--plugin", str(PLUGIN), "--why", "testing")
        self.assertEqual(code, 0, err)

    def tearDown(self):
        self.tmp.cleanup()

    def make_unversioned_legacy(self):
        project = Project(self.root)
        project.holon["plugin_version"] = None
        project.holon["schema_version"] = None
        project.holon["migrations"] = []
        project.save()
        for old, new in reversed(layout.MOVES):
            source, target = self.root / new, self.root / old
            if not source.exists():
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(source), str(target))

    def test_manifest_has_a_contiguous_migration_history(self):
        value = migrations.manifest(PLUGIN)
        self.assertNotIn("version", value)  # the release is the build, never written down by hand
        self.assertEqual(value["schema_version"], 3)
        self.assertEqual([m["id"] for m in value["migrations"]],
                         ["2026-12-06-compact-layout", "2026-12-07-plugin-only-install"])

    def test_new_project_records_release_schema_and_migration(self):
        project = Project(self.root)
        self.assertRegex(CURRENT, r"^1\.0\.\d+$")
        self.assertEqual(project.holon["plugin_version"], CURRENT)
        self.assertEqual(project.holon["schema_version"], 3)
        self.assertEqual(project.holon["migrations"], ALL)
        self.assertTrue((self.root / ".imagineering" / "release.json").is_file())
        self.assertFalse((self.root / ".imagineering" / "migrations.json").exists())
        self.assertFalse((self.root / ".imagineering" / "CHANGELOG.md").exists())

    def test_upgrade_moves_an_old_project_and_records_what_ran(self):
        self.make_unversioned_legacy()
        code, out, err = cli(self.root, "upgrade", "--plugin", str(PLUGIN), "--why", "stay current")
        self.assertEqual(code, 0, err)
        self.assertIn("2026-12-06-compact-layout", out)
        self.assertTrue(layout.compact(self.root))
        project = Project(self.root)
        self.assertEqual(project.holon["plugin_version"], CURRENT)
        self.assertEqual(project.holon["schema_version"], 3)
        self.assertEqual(project.holon["migrations"], ALL)
        actions = datafile.read(self.root / layout.ACTIONS)[1]
        self.assertEqual(actions[-1]["did"], f"upgraded Imagineering from unversioned to {CURRENT}")

    def test_upgrade_is_idempotent(self):
        code, out, err = cli(self.root, "upgrade", "--plugin", str(PLUGIN), "--why", "check current")
        self.assertEqual(code, 0, err)
        self.assertNotIn("Applied migrations:", out)
        self.assertIn(f"Imagineering {CURRENT} (", out)
        self.assertIn("schema 3.", out)

    def test_version_is_readable_without_the_plugin_checkout(self):
        code, out, err = cli(self.root, "version")
        self.assertEqual(code, 0, err)
        self.assertIn(f"This project: Imagineering {CURRENT} (", out)
        self.assertIn("data schema 3", out)
        self.assertIn("Installed plugin: not found", out)
        self.assertIn("2026-12-06-compact-layout", out)

    def test_refuses_a_downgrade(self):
        project = Project(self.root)
        project.holon["schema_version"] = 4
        project.save()
        with self.assertRaises(migrations.MigrationError):
            migrations.upgrade(self.root, PLUGIN, "victor", "test downgrade")

    def test_bad_manifest_is_refused(self):
        bad = self.root / "bad-plugin"
        bad.mkdir()
        (bad / "migrations.json").write_text(json.dumps({"schema_version": 3,
                                                      "migrations": []}), encoding="utf-8")
        with self.assertRaises(migrations.MigrationError):
            migrations.manifest(bad)


if __name__ == "__main__":
    unittest.main()

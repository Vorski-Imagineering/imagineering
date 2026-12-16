"""grow --plan: what a seed would grow into, read from its brief and its parent project."""

import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path

from tests.support import PLUGIN, cli
from tests.test_subprojects import checkout, git
from holonlib import grow
from holonlib.project import Project

SLUG = "riverside-commons"
THEMED = "/* a look of its own */\n"


def brief(root, **fields):
    values = {"name": "Riverside Commons", "holon": "", "look": "", "public": "no",
              "sentence": "A shared workshop by the river.", "why": "The town has no place to repair things."}
    values.update(fields)
    folder = root / "Seeds" / SLUG
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "brief.md").write_text("---\n" + "".join(f"{k}: {v}\n" for k, v in values.items()) + "---\n\n# Seed brief\n",
                                     encoding="utf-8")


class GrowCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def project(self, folder, short, themed=True):
        """An initialised Imagineering project in folder (made with its own checkout), optionally with a theme."""
        checkout(folder)
        code, _, err = cli(folder, "init", "--name", short.title(), "--short", short, "--kind", "project",
                           "--why", "start")
        self.assertEqual(code, 0, err)
        theme = folder / ".imagineering" / "viewer" / "theme.css"
        theme.parent.mkdir(parents=True, exist_ok=True)
        theme.write_text(THEMED if themed else (PLUGIN / "default-theme.css").read_text(encoding="utf-8"),
                         encoding="utf-8")
        return folder

    def holons(self, repositories=(), github=True):
        data = {"version": 1, "repositories": list(repositories)}
        (self.root / "portfolio.json").write_text(json.dumps(data), encoding="utf-8")
        holons = {"version": 1, "holons": {"The Coherence Company": "x", "Vorski Imagineering": "y"}}
        if github:
            holons["github"] = {"The Coherence Company": "TheCoherenceCompany", "*": "Vorski-Imagineering"}
        (self.root / "holons.json").write_text(json.dumps(holons), encoding="utf-8")

    def plan(self, root=None, **options):
        root = root or self.root
        return grow.plan(Project(root), f"{Project(root).short}:run/{SLUG}")


class HolonsTest(GrowCase):
    def setUp(self):
        super().setUp()
        self.holons()
        # the Holons root is itself a project, so a seed can be planned in it
        self.project(self.root, "holons", themed=False)

    def test_holons_owner_folder_and_parent_from_the_holon_project(self):
        self.project(self.root / "The Coherence Company", "coco")
        brief(self.root, holon="The Coherence Company")
        plan = self.plan()
        self.assertEqual(plan["owner"], "TheCoherenceCompany")
        self.assertEqual(plan["folder"], "The Coherence Company/Riverside Commons")
        self.assertEqual(plan["parent"], "coco")
        self.assertEqual(plan["look"]["how"], "copy")
        self.assertEqual(plan["listing"], "portfolio")
        self.assertEqual(plan["kind"], "project")
        self.assertEqual((plan["short"], plan["repo"]), ("riverside-commons", "riverside-commons"))
        self.assertTrue(plan["private"])
        self.assertEqual(plan["missing"], [])
        self.assertEqual(plan["blockers"], [])
        self.assertEqual(set(plan), {"run", "name", "short", "repo", "owner", "private", "folder", "kind", "parent",
                                     "sentence", "why", "look", "documents", "listing", "missing", "blockers"})

    def test_holons_look_from_newest_themed_sibling(self):
        old = self.project(self.root / "Vorski Imagineering" / "old", "old")
        new = self.project(self.root / "Vorski Imagineering" / "new", "new")
        plain = self.project(self.root / "Vorski Imagineering" / "plain", "plain", themed=False)
        os.utime(old / ".imagineering/viewer/theme.css", (1000, 1000))
        os.utime(new / ".imagineering/viewer/theme.css", (2000, 2000))
        os.utime(plain / ".imagineering/viewer/theme.css", (3000, 3000))
        repos = [{"id": n, "name": n, "holon": "Vorski Imagineering",
                  "checkouts": [{"path": f"Vorski Imagineering/{n}", "type": "primary"}]}
                 for n in ("old", "new", "plain")]
        self.holons(repos)
        brief(self.root, holon="Vorski Imagineering")
        plan = self.plan()
        self.assertEqual(plan["look"], {"how": "copy", "from": "Vorski Imagineering/new/.imagineering/viewer/theme.css"})
        self.assertIsNone(plan["parent"])
        self.assertEqual(plan["owner"], "Vorski-Imagineering")

    def test_holons_default_look_when_nothing_is_themed(self):
        brief(self.root, holon="Vorski Imagineering")
        plan = self.plan()
        self.assertEqual(plan["look"], {"how": "default", "from": None})

    def test_unknown_holon_is_missing_not_guessed(self):
        brief(self.root, holon="Nowhere")
        plan = self.plan()
        self.assertIsNone(plan["owner"])
        self.assertIsNone(plan["folder"])
        self.assertTrue(any("holon" in m for m in plan["missing"]))

    def test_blank_holon_is_missing(self):
        brief(self.root, holon="")
        plan = self.plan()
        self.assertIsNone(plan["owner"])
        self.assertTrue(any("holon" in m for m in plan["missing"]))

    def test_no_github_map_leaves_owner_missing(self):
        self.holons(github=False)
        brief(self.root, holon="Vorski Imagineering")
        plan = self.plan()
        self.assertIsNone(plan["owner"])
        self.assertTrue(any("owner" in m for m in plan["missing"]))
        self.assertEqual(plan["folder"], "Vorski Imagineering/Riverside Commons")

    def test_website_look_means_create_theme(self):
        brief(self.root, holon="Vorski Imagineering", look="https://riverside.example/")
        self.assertEqual(self.plan()["look"], {"how": "create-theme", "from": "https://riverside.example/"})
        (self.root / "Seeds" / SLUG / "sources").mkdir()
        (self.root / "Seeds" / SLUG / "sources" / "brand.pdf").write_text("x", encoding="utf-8")
        brief(self.root, holon="Vorski Imagineering", look="Seeds/riverside-commons/sources/brand.pdf")
        self.assertEqual(self.plan()["look"]["how"], "create-theme")

    def test_existing_folder_blocks(self):
        brief(self.root, holon="Vorski Imagineering")
        taken = self.root / "Vorski Imagineering" / "Riverside Commons"
        taken.mkdir(parents=True)
        self.assertEqual(self.plan()["blockers"], [])  # an empty folder is fine
        (taken / "notes.txt").write_text("x", encoding="utf-8")
        self.assertEqual(len(self.plan()["blockers"]), 1)

    def test_already_listed_blocks(self):
        self.holons([{"id": "r", "name": "Riverside Commons", "holon": "Vorski Imagineering",
                      "remote": "git@github.com:Vorski-Imagineering/riverside-commons.git",
                      "checkouts": [{"path": "Vorski Imagineering/Riverside Commons", "type": "primary"}]}])
        brief(self.root, holon="Vorski Imagineering")
        self.assertTrue(self.plan()["blockers"])

    def test_documents_are_relative_sorted_and_skip_dotfiles(self):
        brief(self.root, holon="Vorski Imagineering")
        folder = self.root / "Seeds" / SLUG
        (folder / "sources").mkdir()
        (folder / "sources" / "thread.md").write_text("x", encoding="utf-8")
        (folder / "concept.md").write_text("x", encoding="utf-8")
        (folder / ".DS_Store").write_text("x", encoding="utf-8")
        self.assertEqual(self.plan()["documents"],
                         ["Seeds/riverside-commons/brief.md", "Seeds/riverside-commons/concept.md",
                          "Seeds/riverside-commons/sources/thread.md"])

    def test_private_unless_public_yes(self):
        brief(self.root, holon="Vorski Imagineering")
        self.assertTrue(self.plan()["private"])
        brief(self.root, holon="Vorski Imagineering", public="yes")
        self.assertFalse(self.plan()["private"])
        self.assertIs(grow.read_brief(Project(self.root), f"holons:run/{SLUG}")["public"], True)

    def test_blanks_are_none_and_missing_names_them(self):
        brief(self.root, holon="Vorski Imagineering", sentence="", why="")
        plan = self.plan()
        self.assertIsNone(plan["sentence"])
        self.assertTrue(any("sentence" in m for m in plan["missing"]))
        self.assertTrue(any("why" in m for m in plan["missing"]))

    def test_no_brief_lists_what_is_missing(self):
        plan = self.plan()
        self.assertTrue(any("brief" in m and "doesn't exist" in m for m in plan["missing"]))
        self.assertIsNone(plan["name"])
        with self.assertRaises(Exception):
            grow.read_brief(Project(self.root), f"holons:run/{SLUG}")

    def test_unrecognised_look_is_said_not_dropped(self):
        brief(self.root, holon="Vorski Imagineering", look="the blue one from last year")
        plan = self.plan()
        self.assertTrue(any("the blue one from last year" in m for m in plan["missing"]))
        self.assertEqual(plan["look"]["how"], "default")


class RecordTest(GrowCase):
    def test_record_parent_uses_remote_owner_and_record_listing(self):
        self.project(self.root, "gaia")
        git(self.root, "remote", "add", "origin", "git@github.com:TheCoherenceCompany/gaia.git")
        brief(self.root)
        plan = self.plan()
        self.assertEqual(plan["owner"], "TheCoherenceCompany")
        self.assertEqual(plan["folder"], "Riverside Commons")
        self.assertEqual(plan["parent"], "gaia")
        self.assertEqual(plan["listing"], "record")
        self.assertEqual(plan["look"], {"how": "copy", "from": ".imagineering/viewer/theme.css"})

    def test_non_github_remote_means_missing_owner(self):
        self.project(self.root, "gaia")
        git(self.root, "remote", "add", "origin", "git@gitlab.com:Acme/gaia.git")
        brief(self.root)
        plan = self.plan()
        self.assertIsNone(plan["owner"])
        self.assertTrue(any("owner" in m for m in plan["missing"]))

    def test_no_remote_means_missing_owner_and_default_look_without_theme(self):
        self.project(self.root, "gaia")
        (self.root / ".imagineering/viewer/theme.css").unlink()
        brief(self.root)
        plan = self.plan()
        self.assertIsNone(plan["owner"])
        self.assertTrue(any("owner" in m for m in plan["missing"]))
        self.assertEqual(plan["look"]["how"], "default")

    def test_cli_prints_the_plan_and_writes_nothing(self):
        self.project(self.root, "gaia")
        shutil.copy(PLUGIN / "catalogue.js", self.root / ".imagineering" / "catalogue.js")
        code, _, err = cli(self.root, "add", "person", "--name", "Victor", "--organisation", "V", "--role", "t",
                           "--why", "x")
        self.assertEqual(code, 0, err)
        code, _, err = cli(self.root, "start-run", "seed", "--title", "Riverside Commons", "--participants", "victor",
                           "--slug", SLUG, "--why", "x")
        self.assertEqual(code, 0, err)
        brief(self.root)

        def seen():
            files = [p for p in self.root.rglob("*") if ".git" not in p.relative_to(self.root).parts]
            return {p.relative_to(self.root).as_posix(): p.read_bytes() for p in files if p.is_file()}

        before = seen()
        code, out, err = cli(self.root, "grow", f"gaia:run/{SLUG}", "--plan")
        self.assertEqual(code, 0, err)
        self.assertEqual(json.loads(out)["name"], "Riverside Commons")
        self.assertEqual(before, seen())
        code, _, err = cli(self.root, "grow", "gaia:run/nothing", "--plan")
        self.assertNotEqual(code, 0)


if __name__ == "__main__":
    unittest.main()

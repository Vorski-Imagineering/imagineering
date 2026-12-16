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
from holonlib.project import Project, Refused, document_folders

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

    def project(self, folder, short, themed=True, name=None):
        """An initialised Imagineering project in folder (made with its own checkout), optionally with a theme."""
        checkout(folder)
        code, _, err = cli(folder, "init", "--name", name or short.title(), "--short", short, "--kind", "project",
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


class ApplyTest(GrowCase):
    RUN = f"gaia:run/{SLUG}"

    def setUp(self):
        super().setUp()
        self.project(self.root, "gaia")
        git(self.root, "remote", "add", "origin", "git@github.com:TheCoherenceCompany/gaia.git")
        shutil.copy(PLUGIN / "catalogue.js", self.root / ".imagineering" / "catalogue.js")
        run = {"id": self.RUN, "process": "seed", "title": "Riverside Commons", "state": "", "band": "active",
               "step": "develop", "started": "2026-12-01", "participants": []}
        project = Project(self.root)
        project.runs.append(run)
        project.save()
        brief(self.root)
        seed = self.root / "Seeds" / SLUG
        (seed / "sources").mkdir()
        (seed / "sources" / "thread.md").write_text("A thread.\n", encoding="utf-8")
        (seed / "concept.md").write_text("A concept.\n", encoding="utf-8")
        (self.root / ".imagineering" / "viewer" / "theme").mkdir()
        (self.root / ".imagineering" / "viewer" / "theme" / "SOURCES.md").write_text("Parent sources.\n",
                                                                                     encoding="utf-8")
        self.new = self.project(self.root / "Riverside Commons", "riverside", themed=False, name="Riverside Commons")

    def apply(self, new=None, why="grow"):
        return grow.apply(Project(self.root), self.RUN, new or self.new, "victor", why)

    def records(self, folder):
        return (folder / ".imagineering" / "data" / "actions.js").read_text(encoding="utf-8").count('"when"')

    def test_apply_copies_look_documents_and_lists_in_record(self):
        lines = self.apply()
        theme = self.new / ".imagineering" / "viewer"
        self.assertEqual((theme / "theme.css").read_text(encoding="utf-8"), THEMED)
        self.assertIn("Copied from", (theme / "theme" / "SOURCES.md").read_text(encoding="utf-8"))
        docs = Project(self.new).artifacts["document"]
        self.assertEqual(len(docs), 3)
        folder = document_folders(self.new)[0][0]
        self.assertTrue((self.new / folder / SLUG / "sources" / "thread.md").is_file())
        self.assertTrue(all(d["folder"] == f"{folder}/{SLUG}" for d in docs))
        children = Project(self.root).holon["children"]
        self.assertEqual([(c["path"], c["github"]) for c in children],
                         [("Riverside Commons", "https://github.com/TheCoherenceCompany/riverside-commons")])
        run = Project(self.root).get(self.RUN)
        self.assertEqual((run["band"], run["state"]), ("finished", "grew into TheCoherenceCompany/riverside-commons"))
        self.assertTrue(lines)

    def test_apply_twice_changes_nothing_the_second_time(self):
        self.apply()
        actions, children = self.records(self.new), Project(self.root).holon["children"]
        parent_actions = self.records(self.root)
        files = sorted(p.relative_to(self.new).as_posix() for p in self.new.rglob("*") if p.is_file())
        sources = (self.new / ".imagineering/viewer/theme/SOURCES.md").read_text(encoding="utf-8")
        self.apply()
        self.assertEqual(self.records(self.new), actions)
        self.assertEqual(self.records(self.root), parent_actions)
        self.assertEqual(Project(self.root).holon["children"], children)
        self.assertEqual(len(Project(self.new).artifacts["document"]), 3)
        self.assertEqual(files, sorted(p.relative_to(self.new).as_posix() for p in self.new.rglob("*") if p.is_file()))
        self.assertEqual(sources, (self.new / ".imagineering/viewer/theme/SOURCES.md").read_text(encoding="utf-8"))

    def test_apply_resumes_after_the_documents_were_carried(self):
        self.apply()
        project = Project(self.root)
        project.holon["children"] = []
        run = project.get(self.RUN)
        run.update(band="active", state="")
        project.save()
        self.apply()
        self.assertEqual(len(Project(self.root).holon["children"]), 1)
        self.assertEqual(Project(self.root).get(self.RUN)["band"], "finished")
        self.assertEqual(len(Project(self.new).artifacts["document"]), 3)

    def test_apply_in_holons_returns_the_bin_holons_line_and_leaves_portfolio_alone(self):
        shutil.rmtree(self.root / "Riverside Commons")
        self.holons()
        (self.root / "Vorski Imagineering").mkdir()
        brief(self.root, holon="Vorski Imagineering", public="yes")
        new = self.project(self.root / "Vorski Imagineering" / "Riverside Commons", "riverside", themed=False,
                           name="Riverside Commons")
        before = (self.root / "portfolio.json").read_text(encoding="utf-8")
        lines = self.apply(new)
        self.assertIn('Run: bin/holons add Vorski-Imagineering/riverside-commons --holon "Vorski Imagineering" '
                      '--path "Vorski Imagineering/Riverside Commons" --public', lines)
        self.assertEqual(before, (self.root / "portfolio.json").read_text(encoding="utf-8"))
        self.assertEqual(Project(self.root).holon["children"], [])

    def test_apply_refuses_a_folder_that_is_not_a_project(self):
        plain = self.root / "Plain"
        plain.mkdir()
        with self.assertRaises(Refused) as caught:
            self.apply(plain)
        self.assertIn("new-repo", str(caught.exception))
        with self.assertRaises(Refused):
            self.apply(self.root / "nowhere")
        self.assertNotEqual(Project(self.root).get(self.RUN)["band"], "finished")

    def test_apply_refuses_unsafe_paths_and_other_processes(self):
        with self.assertRaises(Refused):
            self.apply(self.root / ".." / ".." / "elsewhere")
        with self.assertRaises(Refused):
            self.apply(Path("/etc"))
        project = Project(self.root)
        project.get(self.RUN)["process"] = "meeting"
        project.save()
        with self.assertRaises(Refused):
            self.apply()

    def test_apply_refuses_an_unrelated_project(self):
        other = self.project(self.root / "Other Thing", "other", themed=False)
        with self.assertRaises(Refused) as caught:
            self.apply(other)
        self.assertIn("isn't the project for this seed", str(caught.exception))
        self.assertNotEqual(Project(self.root).get(self.RUN)["band"], "finished")
        self.assertEqual(Project(other).artifacts.get("document", []), [])
        # a project whose origin is the planned repository is accepted whatever it is called
        git(other, "remote", "add", "origin", "git@github.com:TheCoherenceCompany/riverside-commons.git")
        self.assertTrue(self.apply(other))

    def test_apply_refuses_another_repository_listed_at_the_same_path(self):
        project = Project(self.root)
        project.holon["children"] = [{"name": "Riverside Commons", "path": "Riverside Commons",
                                      "github": "https://github.com/TheCoherenceCompany/something-else"}]
        project.save()
        with self.assertRaises(Refused):
            self.apply()

    def test_apply_refuses_when_something_is_in_the_way(self):
        project = Project(self.root)
        project.holon["children"] = [{"name": "Other", "path": "Elsewhere",
                                      "github": "https://github.com/TheCoherenceCompany/riverside-commons"}]
        project.save()
        with self.assertRaises(Refused):
            self.apply()

    def test_origin_line_in_body(self):
        self.apply()
        docs = Project(self.new).artifacts["document"]
        for doc in docs:
            self.assertRegex(doc["body"], r'^From the seed "Riverside Commons" in Gaia, captured \d{1,2} [A-Z][a-z]{2} '
                                          r'\d{4} from .+\.$')
        self.assertTrue(any("from the seed's files." in d["body"] for d in docs))

    def test_cli_apply_needs_into_and_why(self):
        code, _, err = cli(self.root, "grow", self.RUN, "--apply", "--why", "x")
        self.assertNotEqual(code, 0)
        code, out, err = cli(self.root, "grow", self.RUN, "--apply", "--into", "Riverside Commons", "--why", "grow it")
        self.assertEqual(code, 0, err)
        self.assertEqual(Project(self.root).get(self.RUN)["band"], "finished")
        code, out2, err = cli(self.root, "grow", self.RUN, "--apply", "--into", "Riverside Commons", "--why", "again")
        self.assertEqual(code, 0, err)


if __name__ == "__main__":
    unittest.main()

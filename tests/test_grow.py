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

    def test_unthemed_holon_project_falls_to_sibling_and_says_so(self):
        # sync always writes theme.css; a copy of the default is not a look of its own (item 4)
        self.project(self.root / "Vorski Imagineering", "vi", themed=False)
        sibling = self.project(self.root / "Vorski Imagineering" / "Sib", "sib")
        self.holons([{"id": "s", "name": "Sib", "holon": "Vorski Imagineering",
                      "checkouts": [{"path": "Vorski Imagineering/Sib", "type": "primary"}]}])
        brief(self.root, holon="Vorski Imagineering")
        plan = self.plan()
        self.assertEqual(plan["parent"], "vi")
        self.assertEqual(plan["look"]["how"], "copy")
        self.assertEqual(plan["look"]["from"], "Vorski Imagineering/Sib/.imagineering/viewer/theme.css")
        self.assertIn("no theme of its own", plan["look"]["note"])
        shutil.rmtree(sibling)
        plan = self.plan()
        self.assertEqual((plan["look"]["how"], plan["look"]["from"]), ("default", None))
        self.assertIn("no theme of its own", plan["look"]["note"])

    def test_holon_project_brief_uses_the_holons_owner(self):
        # a brief naming <holon>/<project> takes the owner of its holon, not "*" (item 6)
        self.project(self.root / "The Coherence Company" / "Coco Control", "coco")
        brief(self.root, holon="The Coherence Company/Coco Control")
        plan = self.plan()
        self.assertEqual(plan["owner"], "TheCoherenceCompany")
        self.assertEqual(plan["folder"], "The Coherence Company/Coco Control/Riverside Commons")
        self.assertEqual(plan["parent"], "coco")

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

    def test_unthemed_parent_keeps_the_default(self):
        self.project(self.root, "gaia", themed=False)  # theme.css equal to default-theme.css
        git(self.root, "remote", "add", "origin", "git@github.com:TheCoherenceCompany/gaia.git")
        brief(self.root)
        self.assertEqual(self.plan()["look"], {"how": "default", "from": None})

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
        self.ok("add", "person", "--name", "Victor", "--organisation", "V", "--role", "t", "--why", "x")
        self.ok("start-run", "seed", "--title", "Riverside Commons", "--participants", "victor", "--slug", SLUG,
                "--why", "new idea")
        brief(self.root)
        seed = self.root / "Seeds" / SLUG
        (seed / "sources").mkdir()
        (seed / "sources" / "thread.md").write_text("A thread.\n", encoding="utf-8")
        (seed / "concept.md").write_text("A concept.\n", encoding="utf-8")
        (self.root / ".imagineering" / "viewer" / "theme").mkdir()
        (self.root / ".imagineering" / "viewer" / "theme" / "SOURCES.md").write_text("Parent sources.\n",
                                                                                     encoding="utf-8")
        self.new = self.project(self.root / "Riverside Commons", "riverside", themed=False, name="Riverside Commons")
        self.walk_to_decide()
        self.decision = self.decide()

    def ok(self, *args, root=None):
        code, out, err = cli(root or self.root, *args)
        self.assertEqual(code, 0, err)
        return out

    def walk_to_decide(self):
        """Capture and develop given, Share closed as not needed and Decide opened, as develop-seed says."""
        self.ok("give", self.RUN, "capture", "--why", "captured")
        self.ok("give", self.RUN, "develop", "--why", "concept ready")
        self.ok("step", self.RUN, "share", "--band", "finished", "--state", "not needed", "--why", "no sharing")
        self.ok("step", self.RUN, "decide", "--why", "time to decide")

    def decide(self):
        """The grow decision, recorded at Decide (its part not yet given). Returns its id."""
        return self.ok("add", "artifact", "--type", "decision", "--title", "Riverside Commons: grow", "--run",
                       self.RUN, "--step", "decide", "--state", "agreed", "--set", "decided_on=2026-12-16",
                       "--set", 'by=["victor"]', "--set", "body=Grow it.", "--why", "seed decision").split()[-1]

    def step(self, step_id):
        return next(s for s in Project(self.root).get(self.RUN)["steps"] if s["id"] == step_id)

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

    def test_apply_closes_the_grow_step_and_decide(self):
        # item 1: the Grow step is given and finished with the outcome; Decide is closed with its decision
        self.apply()
        grow_step, decide = self.step("grow"), self.step("decide")
        state = "grew into TheCoherenceCompany/riverside-commons"
        self.assertEqual((grow_step["band"], grow_step["state"]), ("finished", state))
        self.assertTrue(all(p["done"] for p in grow_step["people"]))
        self.assertEqual(decide["band"], "finished")
        self.assertEqual(decide["people"][0]["artifact"], self.decision)
        run = Project(self.root).get(self.RUN)
        self.assertEqual((run["band"], run["state"]), ("finished", state))
        self.assertNotIn(self.RUN, self.ok("waiting", "--person", "victor"))
        # a later give or step doesn't rewrite the outcome
        self.ok("give", self.RUN, "decide", "--why", "again")
        self.ok("step", self.RUN, "share", "--band", "finished", "--state", "not needed", "--why", "again")
        run = Project(self.root).get(self.RUN)
        self.assertEqual((run["band"], run["state"]), ("finished", state))

    def test_apply_with_decide_already_given(self):
        self.ok("give", self.RUN, "decide", "--artifact", self.decision, "--why", "decided")
        self.apply()
        self.assertEqual(self.step("grow")["band"], "finished")
        self.assertEqual(Project(self.root).get(self.RUN)["band"], "finished")

    def test_apply_says_when_the_decision_was_never_recorded(self):
        project = Project(self.root)
        project.artifacts["decision"] = [d for d in project.artifacts["decision"] if d["id"] != self.decision]
        project.get(self.RUN)["artifacts"].remove(self.decision)
        project.save()
        lines = self.apply()
        self.assertTrue(any("decision" in line and "never recorded" in line for line in lines), lines)
        self.assertNotEqual(self.step("decide")["band"], "finished")
        self.assertEqual(self.step("grow")["band"], "finished")

    def test_grown_seed_keeps_its_outcome_when_decide_is_stepped_later(self):
        # #105 item 3: Decide left open at apply; a later step and give on it must not lose "grew into …"
        project = Project(self.root)
        project.artifacts["decision"] = [d for d in project.artifacts["decision"] if d["id"] != self.decision]
        project.get(self.RUN)["artifacts"].remove(self.decision)
        project.save()
        self.apply()
        self.ok("step", self.RUN, "decide", "--why", "x")
        self.ok("give", self.RUN, "decide", "--why", "x")
        run = Project(self.root).get(self.RUN)
        self.assertEqual((run["band"], run["state"]), ("finished", "grew into TheCoherenceCompany/riverside-commons"))

    def test_apply_refuses_a_parked_or_dropped_seed(self):
        # item 12
        for state in ("parked: waiting for funding", "dropped: someone else does it"):
            self.ok("set", self.RUN, "band=finished", f"state={state}", "--why", "x")
            with self.assertRaises(Refused) as caught:
                self.apply()
            self.assertIn("Bring it back", str(caught.exception))
            self.assertEqual(Project(self.new).artifacts.get("document", []), [])

    def test_origin_from_purpose_first_sentence_never_body(self):
        # item 3: purpose is the source; only its first sentence; a shared concept's body never leaks
        self.ok("add", "artifact", "--type", "document", "--title", "The thread", "--set", f"folder=Seeds/{SLUG}",
                "--set", f'files=["Seeds/{SLUG}/sources/thread.md"]', "--set",
                "purpose=a ChatGPT thread. Exported on a Tuesday.", "--set", "body=Shared as a PDF with Anna.",
                "--why", "seed source")
        self.ok("add", "artifact", "--type", "document", "--title", "Concept: Riverside Commons", "--set",
                f"folder=Seeds/{SLUG}", "--set", f'files=["Seeds/{SLUG}/concept.md"]', "--set",
                "body=Shared as a PDF on 16 Dec 2026 with Anna and Ben.", "--why", "concept")
        self.apply()
        bodies = {d["title"]: d["body"] for d in Project(self.new).artifacts["document"]}
        self.assertTrue(bodies["The thread"].endswith("from a ChatGPT thread."), bodies["The thread"])
        self.assertTrue(bodies["Concept: Riverside Commons"].endswith("from the seed's files."))
        self.assertFalse(any("Anna" in b for b in bodies.values()))

    def test_same_titled_sources_are_both_carried(self):
        # item 8: matched on the destination path, not the title
        (self.root / "Seeds" / SLUG / "sources" / "other.md").write_text("Other.\n", encoding="utf-8")
        for name in ("thread.md", "other.md"):
            self.ok("add", "artifact", "--type", "document", "--title", "Notes", "--set", f"folder=Seeds/{SLUG}",
                    "--set", f'files=["Seeds/{SLUG}/sources/{name}"]', "--why", "seed source")
        self.apply()
        docs = Project(self.new).artifacts["document"]
        self.assertEqual(len(docs), 4)
        self.assertEqual(sum(1 for d in docs if d["title"] == "Notes"), 2)

    def test_apply_keeps_the_clone_out_of_the_parents_git(self):
        # item 5
        lines = self.apply()
        exclude = Path(git(self.root, "rev-parse", "--git-path", "info/exclude").stdout.strip())
        exclude = exclude if exclude.is_absolute() else self.root / exclude
        self.assertIn("/Riverside Commons/", exclude.read_text(encoding="utf-8").splitlines())
        self.assertTrue(any("exclude" in line for line in lines), lines)
        status = git(self.root, "status", "--porcelain", "--untracked-files=all").stdout
        self.assertNotIn("Riverside Commons", status)
        self.apply()
        self.assertEqual(exclude.read_text(encoding="utf-8").count("/Riverside Commons/"), 1)

    def test_holons_add_line_carries_related_for_a_holon_project(self):
        # item 10
        shutil.rmtree(self.root / "Riverside Commons")
        self.holons([{"id": "vorski-imagineering-vi", "name": "vi", "holon": "Vorski Imagineering",
                      "checkouts": [{"path": "Vorski Imagineering", "type": "primary"}]}])
        self.project(self.root / "Vorski Imagineering", "vi")
        brief(self.root, holon="Vorski Imagineering")
        new = self.project(self.root / "Vorski Imagineering" / "Riverside Commons", "riverside", themed=False,
                           name="Riverside Commons")
        lines = self.apply(new)
        self.assertIn('Run: bin/holons add Vorski-Imagineering/riverside-commons --holon "Vorski Imagineering" '
                      '--path "Vorski Imagineering/Riverside Commons" --related vorski-imagineering-vi', lines)
        self.assertFalse(any("exclude" in line for line in lines))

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

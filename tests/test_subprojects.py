"""Sub-projects: the repositories a project is made of, listed in its record or in holon-control's portfolio,
and which of them are on this computer (the viewer's sub-projects.js, never committed)."""

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tests.support import PLUGIN, cli
from tests.test_sync import git
from holonlib import bundle, check, datafile, layout, subprojects


def checkout(folder, remote=None, commit=True):
    folder.mkdir(parents=True, exist_ok=True)
    git(folder, "init", "-q", "-b", "main")
    if remote:
        git(folder, "remote", "add", "origin", remote)
    if commit:
        (folder / "README.md").write_text("x\n", encoding="utf-8")
        git(folder, "add", "README.md")
        git(folder, "-c", "user.name=T", "-c", "user.email=t@example.invalid", "commit", "-q", "-m", "first")
    return folder


class _Parent(unittest.TestCase):
    """A parent project with its pages built, in a Git checkout."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        git(self.root, "init", "-q", "-b", "main")
        code, _, err = cli(self.root, "init", "--name", "Gaia", "--short", "gaia", "--kind", "organisation",
                           "--plugin", str(PLUGIN), "--why", "start")
        self.assertEqual(code, 0, err)
        self.viewer = self.root / layout.viewer(self.root)
        self.file = self.viewer / subprojects.NAME

    def tearDown(self):
        self.tmp.cleanup()

    def sub(self, *args):
        return cli(self.root, "sub-projects", *args)

    def seen(self):
        records = datafile.read(self.file)[1]
        return records[0], {r.get("path") or r["name"]: r for r in records[1:]}

    def holon(self):
        return datafile.read(self.root / layout.holon(self.root))[1][0]


class RecordTest(_Parent):
    def test_no_sub_projects_no_file_and_no_menu_link(self):
        code, out, _ = self.sub()
        self.assertEqual(code, 0)
        self.assertIn("No sub-projects are listed", out)
        self.assertFalse(self.file.exists())

    def test_add_reads_name_and_github_from_the_checkout(self):
        checkout(self.root / "Apps" / "salon-app", remote="git@github.com:Vorski-Imagineering/salon-app.git")
        code, out, err = self.sub("add", "--path", "Apps/salon-app/", "--why", "part of Gaia")
        self.assertEqual(code, 0, err)
        self.assertIn("checked out here", out)
        self.assertEqual(self.holon()["children"], [{"name": "salon-app", "path": "Apps/salon-app",
                                                     "github": "https://github.com/Vorski-Imagineering/salon-app"}])
        actions = datafile.read(self.root / layout.actions(self.root))[1]
        self.assertEqual(actions[-1]["did"], "added sub-project")
        self.assertEqual(check.check(self.root), [])

    def test_the_file_says_what_is_here_and_what_is_not(self):
        checkout(self.root / "Apps" / "salon-app")
        self.sub("add", "--path", "Apps/salon-app", "--why", "x")
        self.sub("add", "--path", "pop-up-village", "--name", "GEF Pop-Up Village",
                 "--github", "Vorski-Imagineering/GEF-Pop-Up-Village", "--description", "The village", "--why", "x")
        about, subs = self.seen()
        self.assertEqual(about["source"], "record")
        here, away = subs["Apps/salon-app"], subs["pop-up-village"]
        self.assertTrue(here["here"] and here["git"] and here["listed"])
        self.assertEqual(here["branch"], "main")
        self.assertRegex(here["last_commit"], r"^\d{4}-\d\d-\d\d")
        self.assertEqual(here["group"], "Apps")
        self.assertFalse(away["here"])
        self.assertEqual(away["github"], "https://github.com/Vorski-Imagineering/GEF-Pop-Up-Village")
        self.assertEqual(away["description"], "The village")

    def test_the_file_is_never_committed(self):
        self.sub("add", "--path", "elsewhere", "--name", "Elsewhere", "--why", "x")
        self.assertTrue(self.file.is_file())
        status = git(self.root, "status", "--porcelain", "--untracked-files=all").stdout
        self.assertNotIn(subprojects.NAME, status)
        self.assertIn("/" + subprojects.NAME, (self.viewer / ".gitignore").read_text(encoding="utf-8").splitlines())

    def test_an_older_ignore_file_gets_the_line_before_the_file_is_written(self):
        ignore = self.viewer / ".gitignore"
        ignore.write_text("\n".join(l for l in ignore.read_text(encoding="utf-8").splitlines()
                                    if subprojects.NAME not in l) + "\n", encoding="utf-8")
        self.sub("add", "--path", "elsewhere", "--name", "Elsewhere", "--why", "x")
        self.assertIn("/" + subprojects.NAME, ignore.read_text(encoding="utf-8").splitlines())

    def test_an_imagineering_child_shows_its_name_and_counts(self):
        child = checkout(self.root / "village")
        code, _, err = cli(child, "init", "--name", "Pop-Up Village", "--short", "village", "--kind", "project",
                           "--description", "Ten days in a field", "--why", "start")
        self.assertEqual(code, 0, err)
        code, _, err = cli(child, "add", "artifact", "--type", "to-do", "--title", "Book the field", "--why", "x")
        self.assertEqual(code, 0, err)
        (child / "Dashboard.html").write_text("<!doctype html>", encoding="utf-8")
        self.sub("add", "--path", "village", "--why", "x")
        _, subs = self.seen()
        info = subs["village"]["imagineering"]
        self.assertEqual((info["name"], info["short"], info["todos"], info["flows"]), ("Pop-Up Village", "village", 1, 0))
        self.assertEqual(subs["village"]["dashboard"], "village/Dashboard.html")
        self.assertEqual(subs["village"]["description"], "Ten days in a field")

    def test_unlisted_checkouts_are_found_but_not_hidden_ones(self):
        checkout(self.root / "listed")
        checkout(self.root / "Deep" / "er" / "stray", commit=False)
        checkout(self.root / ".hidden" / "x", commit=False)
        checkout(self.root / "node_modules" / "y", commit=False)
        self.sub("add", "--path", "listed", "--why", "x")
        _, subs = self.seen()
        self.assertFalse(subs["Deep/er/stray"]["listed"])
        self.assertEqual(set(subs), {"listed", "Deep/er/stray"})

    def test_a_folder_that_is_not_a_checkout(self):
        (self.root / "Notes").mkdir()
        self.sub("add", "--path", "Notes", "--why", "x")
        _, subs = self.seen()
        self.assertTrue(subs["Notes"]["here"])
        self.assertNotIn("git", subs["Notes"])

    def test_remove_takes_it_off_the_list_and_the_file_goes_with_the_last(self):
        self.sub("add", "--path", "a", "--why", "x")
        code, out, err = self.sub("remove", "a", "--why", "not ours")
        self.assertEqual(code, 0, err)
        self.assertEqual(self.holon()["children"], [])
        self.assertFalse(self.file.exists())
        self.assertEqual(self.sub("remove", "a", "--why", "x")[0], 1)

    def test_refusals(self):
        self.assertEqual(self.sub("add", "--path", "a")[0], 2)  # no --why
        self.assertIn("Nothing is checked out", self.sub("add", "--path", "../out", "--why", "x")[2])
        self.assertIn("Nothing is checked out", self.sub("add", "--path", "/abs", "--why", "x")[2])
        self.assertIn("should lead from this project", self.sub("add", "--path", "a/../b", "--why", "x")[2])
        self.assertIn("GitHub address", self.sub("add", "--path", "a", "--github", "not a repo", "--why", "x")[2])
        self.sub("add", "--path", "a", "--why", "x")
        self.assertIn("already listed", self.sub("add", "--path", "./a", "--why", "x")[2])

    def test_a_shared_sub_project_kept_elsewhere(self):
        elsewhere = Path(self.tmp.name + "-other")
        self.addCleanup(lambda: __import__("shutil").rmtree(elsewhere, ignore_errors=True))
        checkout(elsewhere / "Pop-Up Village", "git@github.com:Org/pop-up-village.git")
        rel = "../" + elsewhere.name + "/Pop-Up Village"
        code, out, err = self.sub("add", "--path", str(elsewhere / "Pop-Up Village"), "--why", "shared")
        self.assertEqual(code, 0, err)
        self.assertIn("checked out here", out)
        child = self.holon()["children"][0]
        self.assertEqual(child["path"], rel)
        self.assertEqual(child["github"], "https://github.com/Org/pop-up-village")
        about, subs = self.seen()
        self.assertTrue(subs[rel]["here"])
        self.assertTrue(subs[rel]["shared"])
        self.assertEqual(subs[rel]["group"], subprojects.SHARED_GROUP)
        code, out, _ = self.sub()
        self.assertIn("shared, kept in another project's folder", out)
        self.assertEqual(check.check(self.root), [])

    def test_a_shared_sub_project_that_moved_is_found_in_the_workspace_portfolio(self):
        workspace = Path(self.tmp.name)
        project = workspace / "Slavonice"
        checkout(workspace / "Gaia" / "Pop-Up Village", "https://github.com/Org/pop-up-village")
        portfolio = {"version": 1, "repositories": [{"name": "pop-up-village", "remote":
                     "https://github.com/Org/pop-up-village", "checkouts": [
                     {"path": "Gaia/Pop-Up Village", "type": "primary"}]}]}
        (workspace / subprojects.PORTFOLIO).write_text(json.dumps(portfolio), encoding="utf-8")
        project.mkdir()
        entry = {"name": "pop-up-village", "path": "../Old place/Pop-Up Village",
                 "github": "https://github.com/Org/pop-up-village"}
        seen = subprojects.describe(project, entry)
        self.assertTrue(seen["here"])
        self.assertTrue(seen["shared"])
        self.assertEqual(seen["path"], "../Gaia/Pop-Up Village")
        self.assertIsNone(subprojects.find_shared(project, "Org/other"))

    def test_paths_may_go_up_only_at_the_start(self):
        ok = {"name": "x", "path": "../a/b"}
        self.assertEqual(subprojects.problems(ok), [])
        for bad in ("a/../b", "..", "../..", "/abs/b"):
            self.assertTrue(subprojects.problems({"name": "x", "path": bad}), bad)
        code, _, err = self.sub("add", "--path", "../nowhere/x", "--why", "w")
        self.assertNotEqual(code, 0)
        self.assertIn("--github", err)

    def test_check_catches_a_hand_edited_list(self):
        path = self.root / layout.holon(self.root)
        holon = self.holon()
        holon["children"] = [{"name": "A", "path": "a"}, {"name": "B", "path": "a/"}, {"path": "a/../x"}]
        datafile.write(path, "holon", [holon])
        found = " ".join(p.message for p in check.check(self.root))
        self.assertIn("listed twice", found)
        self.assertIn("should lead from this project", found)
        self.assertIn("needs a name", found)

    def test_the_single_file_dashboard_carries_it(self):
        self.sub("add", "--path", "elsewhere", "--name", "Elsewhere", "--why", "x")
        html = bundle.unpack((self.root / bundle.NAME).read_text(encoding="utf-8"))
        self.assertIn("projects.html", html)
        self.assertIn('HOLON.data(\\"sub-projects\\"', html)

    def test_looking_again_the_same_day_does_not_rewrite_the_single_file(self):
        self.sub("add", "--path", "elsewhere", "--name", "Elsewhere", "--why", "x")

        def compressions(now):
            with mock.patch.dict(os.environ, HOLON_NOW=now), \
                    mock.patch.object(bundle, "_packed", wraps=bundle._packed) as packed:
                bundle.refresh(self.root)
            return packed.call_count

        self.assertEqual(compressions("2026-12-22T10:00:00+01:00"), 1)
        self.assertEqual(compressions("2026-12-22T10:07:00+01:00"), 0)
        self.assertEqual(compressions("2026-12-23T10:07:00+01:00"), 1)  # the page says which day it looked


class PortfolioTest(_Parent):
    def setUp(self):
        super().setUp()
        checkout(self.root / "Vorski Imagineering" / "AudaxOS")
        checkout(self.root / "Vorski Imagineering" / "AudaxOS-worktree")
        portfolio = {"version": 1, "repositories": [
            {"id": "a", "name": "AudaxOS", "remote": "https://github.com/Vorski-Imagineering/AudaxOS",
             "holon": "Vorski Imagineering", "checkouts": [
                 {"path": "Vorski Imagineering/AudaxOS", "type": "primary"},
                 {"path": "Vorski Imagineering/AudaxOS-worktree", "type": "secondary"}]},
            {"id": "b", "name": "share", "remote": "git@github.com:Vorski-Imagineering/share.git",
             "holon": "Vorski Imagineering", "checkouts": [{"path": "Vorski Imagineering/share", "type": "primary"}]},
            {"id": "c", "name": "loose", "remote": None, "holon": "(unassigned)", "checkouts": []}]}
        (self.root / subprojects.PORTFOLIO).write_text(json.dumps(portfolio), encoding="utf-8")

    def test_the_portfolio_is_the_list(self):
        code, out, err = self.sub()
        self.assertEqual(code, 0, err)
        self.assertIn("3 sub-projects (listed in portfolio.json); 1 on this computer", out)
        about, subs = self.seen()
        self.assertEqual(about["source"], "portfolio.json")
        self.assertTrue(subs["Vorski Imagineering/AudaxOS"]["here"])
        self.assertEqual(subs["Vorski Imagineering/AudaxOS"]["group"], "Vorski Imagineering")
        self.assertEqual(subs["Vorski Imagineering/share"]["github"], "https://github.com/Vorski-Imagineering/share")
        self.assertNotIn("Vorski Imagineering/AudaxOS-worktree", subs)  # a secondary checkout is listed too

    def test_adding_is_refused_so_there_is_one_list(self):
        code, _, err = self.sub("add", "--path", "x", "--why", "x")
        self.assertEqual(code, 1)
        self.assertIn("portfolio.json", err)
        self.assertEqual(self.holon()["children"], [])


class AddressTest(unittest.TestCase):
    def test_github_url(self):
        self.assertEqual(subprojects.github_url("o/n"), "https://github.com/o/n")
        self.assertEqual(subprojects.github_url("git@github.com:o/n.git"), "https://github.com/o/n")
        self.assertEqual(subprojects.github_url("https://github.com/o/n.git"), "https://github.com/o/n")
        self.assertIsNone(subprojects.github_url("javascript:alert(1)"))
        self.assertIsNone(subprojects.github_url(""))


if __name__ == "__main__":
    unittest.main()


class WorkInSubProjectsTest(_Parent):
    """From the parent's folder: what waits on someone in each sub-project, matched there by GitHub, id or name."""

    def child(self, folder, name, short, person_name, github=None, todo=None):
        child = checkout(self.root / folder)
        code, _, err = cli(child, "init", "--name", name, "--short", short, "--kind", "project",
                           "--plugin", str(PLUGIN), "--why", "start")
        self.assertEqual(code, 0, err)
        if person_name:
            args = ["add", "person", "--name", person_name, "--organisation", "Org", "--role", "lead", "--why", "x"]
            code, out, err = cli(child, *(args + (["--github", github] if github else [])))
            self.assertEqual(code, 0, err)
            if todo:
                code, _, err = cli(child, "add", "artifact", "--type", "to-do", "--title", todo,
                                   "--set", f"owner={out.strip()}", "--why", "x")
                self.assertEqual(code, 0, err)
        self.sub("add", "--path", folder, "--why", "x")
        return child

    def setUp(self):
        super().setUp()
        code, out, err = cli(self.root, "add", "person", "--name", "Vladimír Dolejš", "--organisation", "Aeternum",
                             "--role", "lead", "--github", "Vlad-A", "--why", "x")
        self.assertEqual(code, 0, err)
        self.me = out.strip()
        self.child("Fund", "Fund", "fund", "V. Dolejš", github="vlad-a", todo="Draft the one-pager")
        self.child("Institute", "Institute", "inst", "Vladimir Dolejs", todo="Read the plan")
        self.child("Village", "Village", "village", None)

    def test_same_person_by_github_then_id_then_name_without_accents(self):
        from holonlib import subprojects
        me = {"id": "vladimir-dolejs", "name": "Vladimír Dolejš", "github": "Vlad-A"}
        self.assertEqual(subprojects.same_person([{"id": "v", "name": "V", "github": "vlad-a"}], me)["id"], "v")
        self.assertEqual(subprojects.same_person([{"id": "x", "name": "Vladimir  Dolejs"}], me)["id"], "x")
        self.assertIsNone(subprojects.same_person([{"id": "x", "name": "Someone"}], me))

    def test_waiting_covers_the_sub_projects(self):
        code, out, err = self.sub()  # make sure they're listed
        code, out, err = cli(self.root, "waiting", "--person", self.me, "--sub-projects")
        self.assertEqual(code, 0, err)
        self.assertIn("Nothing in this project itself.", out)
        self.assertIn('In Fund (--root "Fund"):', out)
        self.assertIn("Draft the one-pager", out)
        self.assertIn("Read the plan", out)
        self.assertIn("isn't among its people", out)
        code, out, err = cli(self.root, "waiting", "--person", self.me, "--sub-projects", "--json")
        data = json.loads(out)
        self.assertEqual([s["name"] for s in data["sub_projects"]], ["Fund", "Institute", "Village"])
        self.assertFalse(data["sub_projects"][2]["member"])

    def test_the_page_file_carries_what_waits_in_a_sub_project(self):
        fund = self.root / "Fund"
        person = [r for r in datafile.read(fund / layout.people(fund))[1] if r.get("name") == "V. Dolejš"][0]["id"]
        code, _, err = cli(fund, "start-run", "questionnaire", "--title", "Lunch questionnaire",
                           "--participants", person, "--why", "x", who=person)
        self.assertEqual(code, 0, err)
        code, _, err = self.sub("list")
        self.assertEqual(code, 0, err)
        _, subs = self.seen()
        info = subs["Fund"]["imagineering"]
        self.assertEqual([(i["person"], i["run_title"]) for i in info["waiting"]], [(person, "Lunch questionnaire")])
        self.assertNotIn("overdue", info["waiting"][0])
        self.assertIn({"id": person, "name": "V. Dolejš", "github": "vlad-a"}, info["people"])

    def test_a_sub_project_with_nothing_owed_says_so(self):
        self.sub("list")
        _, subs = self.seen()
        self.assertEqual(subs["Village"]["imagineering"]["waiting"], [])

    def test_without_the_option_nothing_changes(self):
        out = cli(self.root, "waiting", "--person", self.me)[1]
        self.assertEqual(out.strip(), "Nothing.")

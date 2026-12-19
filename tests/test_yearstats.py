"""holon year-stats: the year in numbers and the activity chart for a State of the Nation report (issue 68)."""

import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests.support import PLUGIN, ProjectCase, cli
from holonlib import yearstats
from holonlib.project import Project

RUN_PROCESS = "state-of-the-nation"


def commit(repo, when, name="change"):
    """One commit in repo, authored (and committed) at `when` (YYYY-MM-DD)."""
    stamp = f"{when}T12:00:00+00:00"
    env = dict(os.environ, GIT_AUTHOR_DATE=stamp, GIT_COMMITTER_DATE=stamp, GIT_AUTHOR_NAME="T",
               GIT_AUTHOR_EMAIL="t@example.invalid", GIT_COMMITTER_NAME="T", GIT_COMMITTER_EMAIL="t@example.invalid")
    path = Path(repo) / f"{name}-{when}.txt"
    path.write_text(when, encoding="utf-8")
    subprocess.run(["git", "-C", str(repo), "add", path.name], check=True, env=env)
    subprocess.run(["git", "-C", str(repo), "-c", "commit.gpgsign=false", "commit", "-q", "-m", when],
                   check=True, env=env)


def git_repo(folder):
    Path(folder).mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "init", "-q", "-b", "main", str(folder)], check=True)
    return Path(folder)


class YearStatsCase(ProjectCase):
    def setUp(self):
        self.make_project(git=True)

    def tearDown(self):
        self.drop_project()

    def ok(self, *args):
        code, out, err = cli(self.root, *args)
        self.assertEqual(code, 0, err)
        return out


class StatsTest(YearStatsCase, unittest.TestCase):
    def test_commits_are_counted_by_iso_week_within_the_year(self):
        for when in ("2026-01-05", "2026-01-07", "2026-03-02", "2025-12-31"):
            commit(self.root, when)
        result = yearstats.stats(Project(self.root), 2026)
        source = result["sources"][0]
        self.assertEqual(source["name"], "demo")
        self.assertEqual(source["per_week"].get("2026-01-05"), 2)
        self.assertEqual(source["per_week"].get("2026-03-02"), 1)
        self.assertEqual(source["total"], 3)  # the 2025 commit stays out
        self.assertEqual(result["weeks"][0], "2025-12-29")  # the week holding 1 January starts on its Monday
        self.assertTrue(all(yearstats.date.fromisoformat(w).weekday() == 0 for w in result["weeks"]))
        self.assertEqual(sum(source["per_week"].values()), 3)

    def test_records_of_the_year(self):
        shutil.copy(PLUGIN / "catalogue.js", self.root / ".imagineering" / "catalogue.js")
        self.ok("add", "artifact", "--type", "document", "--title", "Plan", "--why", "t")
        self.ok("add", "artifact", "--type", "document", "--title", "Old plan", "--why", "t")
        self.ok("add", "artifact", "--type", "meeting-notes", "--title", "Kick-off", "--why", "t")
        self.ok("start-run", RUN_PROCESS, "--title", "SOTN A", "--participants", "ana", "--why", "t")
        self.ok("start-run", RUN_PROCESS, "--title", "SOTN B", "--participants", "ana", "--why", "t")
        project = Project(self.root)
        docs = {d["title"]: d for d in project.artifacts["document"]}
        docs["Plan"]["created"], docs["Old plan"]["created"] = "2026-02-01", "2025-11-01"
        project.artifacts["meeting-notes"][0]["held_on"] = "2026-04-01"
        for run, band in zip(project.runs, ("finished", "active")):
            run["started"], run["band"] = "2026-05-01", band
        records = yearstats.stats(project, 2026)["records"]
        self.assertEqual(records, {"documents": 1, "meeting notes": 1, "finished flows": 1})

    def test_a_sub_project_not_checked_out_is_named_and_an_empty_year_is_zero(self):
        commit(self.root, "2025-06-01")
        site = git_repo(self.root / "site")
        commit(site, "2026-02-02")
        project = Project(self.root)
        project.holon["children"] = [{"name": "Site", "path": "site"}, {"name": "Book", "path": "book"}]
        result = yearstats.stats(project, 2026)
        totals = {s["name"]: s["total"] for s in result["sources"]}
        self.assertEqual(totals, {"demo": 0, "Site": 1})
        self.assertEqual(result["not counted"], ["Book"])
        self.assertEqual([s["path"] for s in result["sources"]], [".", "site"])

    def test_a_folder_that_is_not_its_own_repository_is_not_counted_twice(self):
        commit(self.root, "2026-02-02")
        (self.root / "notes").mkdir()
        project = Project(self.root)
        project.holon["children"] = [{"name": "Notes", "path": "notes"}]
        result = yearstats.stats(project, 2026)
        self.assertEqual([s["name"] for s in result["sources"]], ["demo"])
        self.assertEqual(result["not counted"], ["Notes"])

    def test_a_project_kept_as_a_folder_of_a_larger_repository_counts_its_own_changes(self):
        # Review of issue 68: the project's folder need not be the top of its repository.
        outer = git_repo(Path(self._tmp.name) / "org")
        project_folder = outer / "proj"
        project_folder.mkdir()
        code, _, err = cli(project_folder, "init", "--name", "Inner", "--short", "inner", "--kind", "project",
                           "--why", "t")
        self.assertEqual(code, 0, err)
        commit(project_folder, "2026-02-02")
        commit(outer, "2026-02-03", name="elsewhere")
        result = yearstats.stats(Project(project_folder), 2026)
        self.assertEqual([(s["name"], s["total"]) for s in result["sources"]], [("inner", 1)])
        self.assertEqual(result["not counted"], [])

    def test_a_named_folder_inside_the_project_is_not_counted_twice(self):
        (self.root / "website").mkdir()
        commit(self.root / "website", "2026-02-02")
        result = yearstats.stats(Project(self.root), 2026, repos=[".", "website"])
        self.assertEqual([(s["name"], s["total"]) for s in result["sources"]], [("demo", 1)])
        self.assertEqual(result["not counted"], ["website"])

    def test_a_repository_named_in_another_case_is_counted_where_names_ignore_case(self):
        site = git_repo(self.root / "Website")
        commit(site, "2026-02-02")
        if not (self.root / "website").is_dir():
            self.skipTest("this file system tells names apart by case")
        result = yearstats.stats(Project(self.root), 2026, repos=["website"])
        self.assertEqual([s["total"] for s in result["sources"]], [1])

    def test_a_git_folder_or_bare_repository_is_not_a_source(self):
        commit(self.root, "2026-02-02")
        bare = Path(self._tmp.name).parent / (Path(self._tmp.name).name + "-mirror.git")
        subprocess.run(["git", "clone", "-q", "--bare", str(self.root), str(bare)], check=True)
        try:
            result = yearstats.stats(Project(self.root), 2026, repos=[".", ".git", str(bare)])
        finally:
            shutil.rmtree(bare)
        self.assertEqual([(s["name"], s["total"]) for s in result["sources"]], [("demo", 1)])


def two_sources():
    weeks = yearstats.weeks_of(2026)
    return {"year": 2026, "weeks": weeks,
            "sources": [{"name": "demo", "path": ".", "per_week": {"2026-01-05": 2, "2026-03-02": 1}, "total": 3},
                        {"name": "Site", "path": "site", "per_week": {"2026-01-05": 4}, "total": 4}],
            "records": {"documents": 0, "meeting notes": 0, "finished flows": 0}, "not counted": [],
            "milestones": [{"date": "2026-02-10", "label": "First client"}]}


class ChartTest(unittest.TestCase):
    def test_bars_titles_milestones_and_the_folded_table(self):
        html = yearstats.chart_html(two_sources())
        self.assertIn('<figure class="year-chart"', html)
        self.assertIn('role="img"', html)
        rects = re.findall(r"<rect\b[^>]*>\s*<title>([^<]*)</title>", html)
        self.assertEqual(len(rects), 3)  # one per non-zero (source, week)
        self.assertIn("demo, week of 5 Jan: 2 changes", rects)
        self.assertIn("Site, week of 5 Jan: 4 changes", rects)
        self.assertIn("demo, week of 2 Mar: 1 change", rects)
        self.assertIn("First client", html)
        self.assertIn("var(--r-accent)", html)
        self.assertIn("var(--r-ok)", html)
        self.assertRegex(html, r'<details class="web-only">\s*<summary>The numbers behind the chart</summary>')
        table = html[html.index("<table"):html.index("</table>")]
        body = table[table.index("<tbody"):]
        cells = [int(c) for c in re.findall(r"<td>(\d+)</td>", body)]
        self.assertEqual(sum(cells), 7)
        self.assertNotIn("{{", html)

    def test_more_than_four_sources_are_summed_as_other(self):
        result = two_sources()
        result["sources"] = [{"name": f"r{i}", "path": f"r{i}", "per_week": {"2026-01-05": 1}, "total": 1}
                             for i in range(6)]
        html = yearstats.chart_html(result)
        self.assertIn("r3, week of 5 Jan: 1 change", html)  # four sources keep their own colour
        self.assertIn("other, week of 5 Jan: 2 changes", html)  # the fifth and later, in the last colour
        self.assertNotIn("r4, week of", html)
        self.assertEqual(len(re.findall(r"<rect\b", html)), 5)
        self.assertEqual(html.count("fill:var(--r-muted)"), 2)

    def test_a_late_milestone_label_stays_inside_the_chart(self):
        result = two_sources()
        result["milestones"] = [{"date": "2026-12-10", "label": "Our State of the Nation workshop"}]
        html = yearstats.chart_html(result)
        self.assertRegex(html, r'<text [^>]*text-anchor="end"[^>]*>Our State of the Nation workshop</text>')

    def test_no_changes_says_so(self):
        result = two_sources()
        for source in result["sources"]:
            source["per_week"], source["total"] = {}, 0
        html = yearstats.chart_html(result)
        self.assertIn("No changes recorded in 2026", html)
        self.assertNotIn("<svg", html)


class CommandTest(YearStatsCase, unittest.TestCase):
    def data(self):
        return {p: p.read_bytes() for p in (self.root / ".imagineering").rglob("*") if p.is_file()}

    def test_the_command_prints_writes_the_chart_and_refuses(self):
        commit(self.root, "2026-01-05")
        commit(self.root, "2026-01-06")
        before = self.data()
        out = self.ok("year-stats", "--year", "2026", "--json")
        result = json.loads(out)
        self.assertEqual(result["sources"][0]["total"], 2)
        out = self.ok("year-stats", "--year", "2026")
        self.assertIn("2 changes", out)
        self.assertIn("git log", out)
        self.assertIn("holon find --type document", out)
        code, out, err = cli(self.root, "year-stats", "--year", "2026", "--chart", "Documents/chart.html",
                             "--milestone", "2026-01-06:Launch")
        self.assertEqual(code, 0, err)
        chart = (self.root / "Documents" / "chart.html").read_text(encoding="utf-8")
        self.assertIn('<figure class="year-chart"', chart)
        self.assertIn("Launch", chart)
        code, _, err = cli(self.root, "year-stats", "--year", "2026", "--chart", ".imagineering/x.html")
        self.assertNotEqual(code, 0)
        self.assertIn(".imagineering", err)
        self.assertFalse((self.root / ".imagineering" / "x.html").exists())
        code, _, err = cli(self.root, "year-stats", "--year", "2026", "--milestone", "2026-13-01:x")
        self.assertNotEqual(code, 0)
        self.assertIn("2026-13-01:x", err)
        self.assertEqual(before, self.data())  # reads only

    def test_a_chart_path_outside_the_project_works(self):
        commit(self.root, "2026-01-05")
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "chart.html"
            self.ok("year-stats", "--year", "2026", "--chart", str(target))
            self.assertTrue(target.is_file())


if __name__ == "__main__":
    unittest.main()

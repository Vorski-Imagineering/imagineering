import copy
import os
import shlex
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests.support import TOOLS, cli
from holonlib import check, datafile, merge
from holonlib.project import Project

RUN = {"id": "demo:run/q", "title": "Q", "state": "waiting on Ana and Ben for answers", "band": "waiting",
       "steps": [{"id": "answer", "name": "Answer", "state": "waiting", "band": "waiting",
                  "people": [{"person": "ana", "done": False}, {"person": "ben", "done": False}]}],
       "artifacts": []}


class RecordMergeTest(unittest.TestCase):
    def test_different_fields_merge(self):
        ours = copy.deepcopy(RUN)
        ours["title"] = "Goals"
        theirs = copy.deepcopy(RUN)
        theirs["steps"][0]["people"][1]["done"] = True
        merged, conflicts = merge.merge_records([RUN], [ours], [theirs])
        self.assertEqual(conflicts, [])
        self.assertEqual(merged[0]["title"], "Goals")
        self.assertTrue(merged[0]["steps"][0]["people"][1]["done"])

    def test_both_change_same_part_field_differently_is_a_conflict(self):
        ours, theirs = copy.deepcopy(RUN), copy.deepcopy(RUN)
        ours["title"], theirs["title"] = "Goals", "Aims"
        merged, conflicts = merge.merge_records([RUN], [ours], [theirs])
        self.assertEqual(merged[0]["title"], "Goals")
        self.assertEqual(len(conflicts), 1)
        self.assertIn("title", conflicts[0])

    def test_same_change_on_both_sides_is_fine(self):
        ours, theirs = copy.deepcopy(RUN), copy.deepcopy(RUN)
        ours["state"] = theirs["state"] = "done"
        self.assertEqual(merge.merge_records([RUN], [ours], [theirs])[1], [])

    def test_part_removed_on_both_sides_is_kept_not_nulled(self):
        part = lambda n: {"person": n}
        base = [{"id": "r", "steps": [{"id": "s", "people": [part("ana"), part("ben")]}]}]
        ours = [{"id": "r", "steps": [{"id": "s", "people": [part("ana"), part("cat")]}]}]
        theirs = [{"id": "r", "steps": [{"id": "s", "people": [part("ana"), part("dan")]}]}]
        merged, _ = merge.merge_records(base, ours, theirs)
        people = merged[0]["steps"][0]["people"]
        self.assertNotIn(None, people)
        self.assertEqual([p["person"] for p in people], ["ana", "ben", "cat", "dan"])

    def test_both_add_different_records(self):
        a = {"id": "demo:decision/a"}
        b = {"id": "demo:decision/b"}
        merged, conflicts = merge.merge_records([RUN], [RUN, a], [RUN, b])
        self.assertEqual([r["id"] for r in merged], ["demo:run/q", "demo:decision/a", "demo:decision/b"])
        self.assertEqual(conflicts, [])

    def test_both_append_to_a_list(self):
        ours, theirs = copy.deepcopy(RUN), copy.deepcopy(RUN)
        ours["artifacts"].append("demo:response/ana")
        theirs["artifacts"].append("demo:response/ben")
        merged, _ = merge.merge_records([RUN], [ours], [theirs])
        self.assertEqual(merged[0]["artifacts"], ["demo:response/ana", "demo:response/ben"])

    def test_actions_union_sorted(self):
        base = [{"when": "2026-12-01T09:00:00+00:00", "who": "victor"}]
        ours = base + [{"when": "2026-12-03T09:00:00+00:00", "who": "victor"}]
        theirs = base + [{"when": "2026-12-02T09:00:00+00:00", "who": "ana"}]
        merged, conflicts = merge.merge_records(base, ours, theirs)
        self.assertEqual([a["who"] for a in merged], ["victor", "ana", "victor"])
        self.assertEqual(conflicts, [])

    def test_actions_sorted_by_instant_across_offsets(self):
        ours = [{"when": "2026-12-08T22:00:00+02:00", "who": "victor"}]  # 20:00 UTC
        theirs = [{"when": "2026-12-08T21:30:00+00:00", "who": "emet"}]
        merged, conflicts = merge.merge_records([], ours, theirs)
        self.assertEqual([a["who"] for a in merged], ["victor", "emet"])
        self.assertEqual(conflicts, [])

    def test_same_instant_ties_break_on_text(self):
        a = [{"when": "2026-12-08T22:00:00+02:00", "who": "a"}]
        b = [{"when": "2026-12-08T20:00:00+00:00", "who": "b"}]  # the same instant
        for ours, theirs in ((a, b), (b, a)):
            merged, conflicts = merge.merge_records([], ours, theirs)
            self.assertEqual([r["who"] for r in merged], ["b", "a"])
            self.assertEqual(conflicts, [])

    def test_unparseable_when_does_not_raise(self):
        ours = [{"when": "yesterday", "who": "a"}]
        theirs = [{"when": "2026-12-08T20:00:00+00:00", "who": "b"}]
        merged, conflicts = merge.merge_records([], ours, theirs)
        self.assertEqual(sorted(r["who"] for r in merged), ["a", "b"])
        self.assertEqual(conflicts, [])

    def test_z_suffix_reads_as_utc(self):
        ours = [{"when": "2026-12-08T21:00:00Z", "who": "a"}]
        theirs = [{"when": "2026-12-08T22:30:00+02:00", "who": "b"}]  # 20:30 UTC
        merged, _ = merge.merge_records([], ours, theirs)
        self.assertEqual([r["who"] for r in merged], ["b", "a"])


def git(cwd, *args):
    env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
    return subprocess.run(["git", "-C", str(cwd), *args], check=True, capture_output=True, text=True, env=env)


class GitMergeTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        top = Path(self.tmp.name)
        self.origin = top / "origin.git"
        git(top, "init", "-q", "--bare", "-b", "main", str(self.origin))
        self.a, self.b = top / "a", top / "b"
        git(top, "clone", "-q", str(self.origin), str(self.a))
        self.configure(self.a, "Victor")
        cli(self.a, "init", "--name", "Demo", "--short", "demo", "--kind", "project", "--why", "t")
        for name in ("Victor", "Ana", "Ben"):
            cli(self.a, "add", "person", "--name", name, "--organisation", "O", "--role", "r", "--why", "t")
        (self.a / ".gitattributes").write_text(merge.GITATTRIBUTES, encoding="utf-8")
        git(self.a, "add", "-A")
        git(self.a, "commit", "-qm", "start")
        git(self.a, "push", "-q", "origin", "main")
        git(top, "clone", "-q", str(self.origin), str(self.b))
        self.configure(self.b, "Ana")

    def tearDown(self):
        self.tmp.cleanup()

    def configure(self, repo, name):
        git(repo, "config", "user.name", name)
        git(repo, "config", "user.email", "test@example.com")
        git(repo, "config", "merge.holon.driver", f"python3 {shlex.quote(str(TOOLS / 'holon.py'))} merge-driver %O %A %B %P")

    def test_two_people_change_data_and_pull_cleanly(self):
        cli(self.a, "set", "ana", "role=writer", "--why", "a")
        cli(self.a, "add", "artifact", "--type", "decision", "--title", "Go", "--why", "a")
        git(self.a, "commit", "-qam", "victor's change")
        git(self.a, "add", "-A")
        git(self.a, "commit", "-qm", "victor's artifact")
        git(self.a, "push", "-q", "origin", "main")

        cli(self.b, "set", "ben", "role=reader", "--why", "b", who="ana")
        cli(self.b, "add", "artifact", "--type", "decision", "--title", "Stop", "--why", "b", who="ana")
        git(self.b, "add", "-A")
        git(self.b, "commit", "-qm", "ana's change")
        git(self.b, "fetch", "-q")
        result = subprocess.run(["git", "-C", str(self.b), "merge", "-q", "--no-edit", "origin/main"],
                                capture_output=True, text=True,
                                env=dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1"))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        project = Project(self.b)
        self.assertEqual(project.get("ana")["role"], "writer")
        self.assertEqual(project.get("ben")["role"], "reader")
        self.assertIsNotNone(project.get("demo:decision/go"))
        self.assertIsNotNone(project.get("demo:decision/stop"))
        self.assertEqual(check.check(self.b), [])
        from holonlib import layout
        whos = [a["who"] for a in datafile.read(self.b / layout.actions(self.b))[1]]
        self.assertIn("ana", whos)
        self.assertIn("victor", whos)

    def test_driver_orders_actions_across_offsets(self):
        from unittest import mock
        from holonlib import layout
        laptop, server = "2026-12-08T22:00:00+02:00", "2026-12-08T21:30:00+00:00"  # 20:00 and 21:30 UTC
        with mock.patch.dict(os.environ, {"HOLON_NOW": laptop}):
            self.assertEqual(cli(self.a, "set", "ana", "role=writer", "--why", "laptop")[0], 0)
        git(self.a, "commit", "-qam", "victor's action")
        git(self.a, "push", "-q", "origin", "main")
        with mock.patch.dict(os.environ, {"HOLON_NOW": server}):
            self.assertEqual(cli(self.b, "set", "ben", "role=reader", "--why", "server", who="ana")[0], 0)
        git(self.b, "commit", "-qam", "ana's action")
        git(self.b, "fetch", "-q")
        result = subprocess.run(["git", "-C", str(self.b), "merge", "-q", "--no-edit", "origin/main"],
                                capture_output=True, text=True,
                                env=dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1"))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        whens = [a["when"] for a in datafile.read(self.b / layout.actions(self.b))[1]]
        self.assertIn(laptop, whens)
        self.assertIn(server, whens)
        self.assertLess(whens.index(laptop), whens.index(server))


if __name__ == "__main__":
    unittest.main()

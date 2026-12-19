"""Activities and time reports: what is written, what is refused, and which report counts for a day."""

import csv
import io
import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path

from tests.support import ProjectCase, cli
from holonlib import datafile, merge, timelog

ACT = ".imagineering/data/activities/2026-12.js"
TIME = ".imagineering/data/time/2026.js"
MEETING = "cal:evt1:2026-12-08T15:30:00Z"

# Who wrote it: EMET's calendar job on the box, nobody asked.
EMET_JOB = ("--by", "emet", "--via", "script", "--by-what", "job:calendar-capture", "--asked-by", "none",
            "--writer-version", "v0.24.1")
# EMET's Telegram wizard, writing what the person tapped.
EMET_WIZARD = ("--by", "emet", "--via", "script", "--by-what", "plugin:time-tracking-wizard", "--asked-by", "none",
               "--writer-version", "v0.24.1")


def own_session(person):
    """The person's own Claude Code, writing at their request."""
    return ("--by", f"{person}/claude-code", "--via", "assistant", "--by-what", "holon time record",
            "--asked-by", person, "--writer-version", "1.0.60")


def records(root, rel):
    return datafile.read(Path(root) / rel)[1]


class Base(ProjectCase, unittest.TestCase):
    def setUp(self):
        self.make_project()
        os.environ["HOLON_NOW"] = "2026-12-08T23:16:04+02:00"

    def tearDown(self):
        os.environ.pop("HOLON_NOW", None)
        self.drop_project()

    def run_cli(self, *args):
        return cli(self.root, *args, who=None)

    def activity(self, *extra, id=MEETING, writer=EMET_JOB, **fields):
        values = {"person": "victor,ana", "start": "2026-12-08T17:30:00+02:00", "end": "2026-12-08T18:30:00+02:00",
                  "kind": "meeting", "what": "Team meeting", "source": "calendar", "evidence": "observed"}
        values.update(fields)
        args = ["activity", "add", "--id", id]
        for key, value in values.items():
            if value is not None:
                args += [f"--{key}", value]
        return self.run_cli(*args, *writer, *extra)

    def report(self, person="victor", day="2026-12-08", hours="3.5", how="in-session",
               at="2026-12-08T21:00:00+02:00", by=None, writer=None, *extra):
        args = ["time", "record", "--person", person, "--day", day, "--tz", "Asia/Jerusalem",
                "--confirmed-how", how, "--confirmed-at", at, "--confirmed-by", by or person]
        if hours is not None:
            args += ["--hours", hours]
        return self.run_cli(*args, *(writer or own_session(person)), *extra)

    def refused(self, result, *words):
        code, out, err = result
        self.assertEqual(code, 1, out + err)
        self.assertIn("Refused", err)
        for word in words:
            self.assertIn(word, err)
        return err

    def report_ids(self):
        return [r["id"] for r in records(self.root, TIME)]


class ActivityTest(Base):
    def test_an_activity_is_written_with_who_wrote_it(self):
        code, out, err = self.activity()
        self.assertEqual(code, 0, err)
        self.assertIn(f"Added {MEETING}", out)
        name, [record] = datafile.read(self.root / ACT)
        self.assertEqual(name, "activities/2026-12")
        self.assertEqual(record["who"], ["victor", "ana"])  # one meeting, one activity, all its people
        self.assertEqual(record["written"], {"by": "emet", "via": "script", "by_what": "job:calendar-capture",
                                             "asked_by": None, "at": "2026-12-08T21:16:04+00:00",
                                             "version": "v0.24.1"})
        self.assertEqual(list(record)[0], "id")
        self.assertEqual(self.run_cli("check")[0], 0)

    def test_one_record_a_line(self):
        self.activity()
        self.activity(id="git:acme/app:aaa..bbb", kind="code", what="Commits on the app", source="git",
                      end=None, start="2026-12-08T14:10:00+02:00", person="victor")
        lines = (self.root / ACT).read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(lines), 4)

    def test_refused_without_each_part_of_who_wrote_it(self):
        flags = dict(zip(EMET_JOB[::2], EMET_JOB[1::2]))
        for missing in flags:
            writer = [x for k, v in flags.items() if k != missing for x in (k, v)]
            err = self.refused(self.activity(writer=writer), missing)
            self.assertIn("who and what wrote it", err)
        self.assertFalse((self.root / ACT).exists())

    def test_refused_when_by_what_is_prose(self):
        writer = list(EMET_JOB)
        writer[5] = "the nightly calendar job I run"
        self.refused(self.activity(writer=writer), "exact thing that wrote it")

    def test_refused_when_an_agent_writes_as_a_person(self):
        writer = ("--by", "victor/claude-code", "--via", "person", "--by-what", "holon activity add",
                  "--asked-by", "victor", "--writer-version", "none")
        self.refused(self.activity(writer=writer), "a person writes as themselves")

    def test_refused_for_the_agent_of_someone_unknown(self):
        writer = ("--by", "zed/claude-code", "--via", "assistant", "--by-what", "holon activity add",
                  "--asked-by", "none", "--writer-version", "none")
        self.refused(self.activity(writer=writer), "'zed'")

    def test_refused_for_people_not_in_the_project(self):
        self.refused(self.activity(person="victor,zed"), "'zed' is not one of this project's people")

    def test_refused_without_an_offset_or_a_proper_id(self):
        self.refused(self.activity(start="2026-12-08T17:30:00", end=None), "start")
        self.refused(self.activity(id="team meeting"), "id")
        self.refused(self.activity(end="2026-12-08T16:00:00+02:00"), "end comes before start")
        self.assertEqual(self.activity(evidence="assumed")[0], 2)  # observed or reported only
        self.assertFalse((self.root / ACT).exists())

    def test_capturing_again_adds_nothing_and_a_change_updates_in_place(self):
        self.activity()
        os.environ["HOLON_NOW"] = "2026-12-09T23:00:00+02:00"
        code, out, _ = self.activity()
        self.assertIn("unchanged", out)
        self.assertEqual(records(self.root, ACT)[0]["written"]["at"], "2026-12-08T21:16:04+00:00")
        code, out, _ = self.activity(what="Team meeting (moved room)")
        self.assertIn("Updated", out)
        [record] = records(self.root, ACT)
        self.assertEqual(record["what"], "Team meeting (moved room)")
        self.assertEqual(record["written"]["at"], "2026-12-09T21:00:00+00:00")

    def test_only_its_own_writer_updates_an_activity(self):
        self.activity()
        other = ("--by", "victor/claude-code", "--via", "assistant", "--by-what", "holon activity add",
                 "--asked-by", "victor", "--writer-version", "none")
        self.refused(self.activity(writer=other, what="Something else"), "only that writer updates it")
        self.assertEqual(records(self.root, ACT)[0]["what"], "Team meeting")

    def test_retracting_keeps_the_record(self):
        self.activity()
        other = ("--by", "victor/claude-code", "--via", "assistant", "--by-what", "holon activity add",
                 "--asked-by", "victor", "--writer-version", "none")
        self.refused(self.run_cli("activity", "retract", "--id", MEETING, "--reason", "no", *other), "only that writer")
        code, out, err = self.run_cli("activity", "retract", "--id", MEETING, "--reason", "cancelled", *EMET_JOB)
        self.assertEqual(code, 0, err)
        [record] = records(self.root, ACT)
        self.assertEqual(record["retracted"]["reason"], "cancelled")
        self.assertEqual(record["retracted"]["written"]["by"], "emet")
        self.assertEqual(self.run_cli("activity", "list", "--from", "2026-12-08")[1].strip(), "Nothing.")
        self.assertIn("RETRACTED", self.run_cli("activity", "list", "--from", "2026-12-08", "--retracted")[1])
        self.refused(self.run_cli("activity", "retract", "--id", MEETING, "--reason", "x", *EMET_JOB), "already")

    def test_a_person_may_retract_any_activity(self):
        self.activity()
        person = ("--by", "ana", "--via", "person", "--by-what", "holon activity retract", "--asked-by", "ana",
                  "--writer-version", "none")
        code, _, err = self.run_cli("activity", "retract", "--id", MEETING, "--reason", "I wasn't there", *person)
        self.assertEqual(code, 0, err)

    def test_list_by_person_and_days(self):
        self.activity()
        self.activity(id="chat:42:7", kind="conversation", what="Talked about the article pipeline",
                      source="chat", person="ben", start="2026-12-09T10:00:00+02:00", end=None)
        out = self.run_cli("activity", "list", "--person", "ana", "--from", "2026-12-01", "--to", "2026-12-31")[1]
        self.assertIn("Team meeting", out)
        self.assertNotIn("article", out)
        data = json.loads(self.run_cli("activity", "list", "--from", "2026-12-09", "--json")[1])
        self.assertEqual([a["id"] for a in data], ["chat:42:7"])

    # -- how each person answered the invitation (#31) --

    def test_attendees_are_written_and_checked(self):
        code, _, err = self.activity("--attendee", "victor=accepted", "--attendee", "ana=unanswered")
        self.assertEqual(code, 0, err)
        [record] = records(self.root, ACT)
        self.assertEqual(record["attendees"], [{"id": "victor", "response": "accepted"},
                                               {"id": "ana", "response": "unanswered"}])
        keys = list(record)
        self.assertEqual(keys[keys.index("who") + 1], "attendees")
        self.assertEqual(self.run_cli("check")[0], 0)

    def test_attendee_not_among_the_people_is_refused(self):
        self.refused(self.activity("--attendee", "zed=accepted"), "zed", "who")
        self.assertFalse((self.root / ACT).exists())

    def test_unknown_answer_word_is_refused(self):
        self.refused(self.activity("--attendee", "ana=maybe"), "accepted", "tentative", "declined", "unanswered")
        self.assertFalse((self.root / ACT).exists())

    def test_attendee_named_twice_is_refused(self):
        self.refused(self.activity("--attendee", "ana=accepted", "--attendee", "ana=declined"), "twice")
        self.assertFalse((self.root / ACT).exists())

    def test_attendee_without_equals_is_a_usage_error(self):
        code, out, err = self.activity("--attendee", "ana")
        self.assertEqual(code, 2, out + err)
        self.assertIn("<person>=", err)
        self.assertFalse((self.root / ACT).exists())

    def test_changed_answers_update_in_place(self):
        self.activity("--attendee", "ana=unanswered")
        code, out, err = self.activity("--attendee", "ana=accepted")
        self.assertEqual(code, 0, err)
        self.assertIn("Updated", out)
        [record] = records(self.root, ACT)
        self.assertEqual(record["attendees"], [{"id": "ana", "response": "accepted"}])
        self.assertIn("Already recorded, unchanged", self.activity("--attendee", "ana=accepted")[1])

    def test_hand_edited_bad_answer_is_caught_by_check(self):
        self.activity("--attendee", "ana=accepted")
        path = self.root / ACT
        name, recs = datafile.read(path)
        recs[0]["attendees"][0]["response"] = "maybe"
        datafile.write(path, name, recs, order=None, compact=True)
        code, out, _ = self.run_cli("check")
        self.assertEqual(code, 1, out)
        self.assertIn("attendees", out)
        recs[0]["attendees"] = 1  # not a list at all: the list still shows the day
        datafile.write(path, name, recs, order=None, compact=True)
        code, out, err = self.run_cli("activity", "list", "--from", "2026-12-08")
        self.assertEqual(code, 0, err)
        self.assertIn("Team meeting", out)

    def test_list_shows_the_answers(self):
        self.activity("--attendee", "victor=accepted", "--attendee", "ana=unanswered")
        out = self.run_cli("activity", "list", "--from", "2026-12-08")[1]
        self.assertIn("answers: victor accepted, ana unanswered", out)

    def test_activity_without_attendees_is_unchanged(self):
        self.activity()
        [record] = records(self.root, ACT)
        self.assertNotIn("attendees", record)


class TimeReportTest(Base):
    def test_a_report_confirmed_in_the_persons_own_session(self):
        code, out, err = self.report()
        self.assertEqual(code, 0, err)
        self.assertIn("Recorded 3.5 h for victor on 2026-12-08", out)
        name, [record] = datafile.read(self.root / TIME)
        self.assertEqual(name, "time/2026")
        self.assertRegex(record["id"], r"^time:victor:2026-12-08:[0-9a-f]{8}$")
        self.assertEqual(record["confirmed"], {"how": "in-session", "at": "2026-12-08T19:00:00+00:00", "by": "victor"})
        self.assertEqual(record["written"]["by"], "victor/claude-code")
        self.assertEqual(record["written"]["asked_by"], "victor")
        self.assertNotIn("reported_late", record)
        self.assertEqual(self.run_cli("check")[0], 0)

    def test_a_tap_in_telegram_written_by_emet(self):
        code, _, err = self.report(person="ana", how="telegram-tap", writer=EMET_WIZARD)
        self.assertEqual(code, 0, err)

    def test_refused_when_someone_else_confirms(self):
        err = self.refused(self.report(person="ana", by="victor", writer=own_session("victor")),
                           "only the person a report is about confirms it")
        self.assertIn("a yes in a session is written by ana", err)
        self.refused(self.report(person="ana", by="victor", how="telegram-tap", writer=EMET_WIZARD),
                     "confirmed by 'victor', but the report is about 'ana'")
        self.assertFalse((self.root / TIME).exists())

    def test_refused_when_an_agent_says_the_person_confirmed_in_its_session(self):
        # Victor's Claude Code claims Ana said yes in-session: the session isn't hers.
        self.refused(self.report(person="ana", by="ana", writer=own_session("victor")),
                     "a yes in a session is written by ana or their own agent")
        writer = list(own_session("ana"))
        writer[7] = "victor"  # asked for by Victor
        self.refused(self.report(person="ana", writer=writer), "written.asked_by is them")

    def test_refused_without_a_confirmation(self):
        code, _, err = self.run_cli("time", "record", "--person", "victor", "--day", "2026-12-08", "--tz", "UTC",
                                    "--hours", "3", *own_session("victor"))
        self.assertEqual(code, 1)
        self.assertIn("confirmed.how None", err)
        self.assertIn("confirmed by None", err)

    def test_refused_without_who_wrote_it(self):
        writer = own_session("victor")[:-2]  # no --writer-version
        self.refused(self.report(writer=writer), "--writer-version")
        self.refused(self.report(writer=("--via", "assistant")), "--by", "--by-what", "--asked-by")

    def test_refused_figures(self):
        self.refused(self.report(hours="3.3"), "multiple of 0.25")
        self.refused(self.report(hours="25"), "from 0 to 24")
        self.refused(self.report(at="2026-12-07T21:00:00+02:00"), "before the day it reports")
        code, _, err = self.run_cli("time", "record", "--person", "victor", "--day", "2026-12-08", "--tz", "Mars/Base",
                                    "--hours", "2", "--confirmed-how", "in-session", "--confirmed-at",
                                    "2026-12-08T21:00:00+02:00", "--confirmed-by", "victor", *own_session("victor"))
        self.assertIn("tz 'Mars/Base'", err)

    def test_zero_is_a_real_report(self):
        self.report(hours="0")
        out = self.run_cli("time", "current", "--from", "2026-12-08", "--person", "victor")[1]
        self.assertIn("0 h", out)

    def test_lines_add_up_with_the_rest_unallocated(self):
        self.activity()
        code, _, err = self.report("victor", "2026-12-08", "3.5", "in-session", "2026-12-08T21:00:00+02:00", None, None,
                                   "--lines", json.dumps([{"hours": 1, "what": "Team meeting",
                                                           "activities": [MEETING]}]))
        self.assertEqual(code, 0, err)
        lines = records(self.root, TIME)[0]["lines"]
        self.assertEqual(lines, [{"hours": 1, "what": "Team meeting", "activities": [MEETING]},
                                 {"hours": 2.5, "what": "unallocated"}])

    def test_refused_lines(self):
        self.refused(self.report("victor", "2026-12-08", "1", "in-session", "2026-12-08T21:00:00+02:00", None, None,
                                 "--lines", '[{"hours": 2, "what": "Too much"}]'), "the lines add up to 2 h")
        self.refused(self.report("victor", "2026-12-08", "1", "in-session", "2026-12-08T21:00:00+02:00", None, None,
                                 "--lines", '[{"hours": 1, "what": "x", "activities": ["cal:nope:1"]}]'),
                     "there is no activity cal:nope:1")

    def test_a_late_report_says_so(self):
        code, _, err = self.report(day="2026-11-24", at="2026-12-08T21:00:00+02:00")
        self.assertEqual(code, 0, err)
        self.assertEqual(records(self.root, TIME)[0]["reported_late"], 14)

    def test_a_second_report_for_the_day_must_replace_the_first(self):
        self.report()
        first = self.report_ids()[0]
        err = self.refused(self.report(hours="4", how="telegram-tap", writer=EMET_WIZARD),
                           "already has a report for 2026-12-08: 3.5 h")
        self.assertIn(f"--replaces {first}", err)
        code, out, err = self.report("victor", "2026-12-08", "4", "telegram-tap", "2026-12-08T21:05:00+02:00", None,
                                     EMET_WIZARD, "--replaces", first)
        self.assertEqual(code, 0, err)
        self.assertIn(f"replacing 3.5 h [{first}]", out)
        second = self.report_ids()[1]
        self.assertEqual(records(self.root, TIME)[1]["replaces"], first)
        self.assertEqual(len(records(self.root, TIME)), 2)  # nothing overwritten
        # Correcting the old one again is refused: it no longer counts.
        self.refused(self.report("victor", "2026-12-08", "5", "in-session", "2026-12-08T22:00:00+02:00", None, None,
                                 "--replaces", first), f"replaced by {second}")
        out = self.run_cli("time", "current", "--from", "2026-12-08", "--person", "victor")[1]
        self.assertIn("4 h", out)

    def test_refused_to_replace_another_days_report(self):
        self.report(day="2026-12-07")
        other = self.report_ids()[0]
        self.refused(self.report("victor", "2026-12-08", "2", "in-session", "2026-12-08T21:00:00+02:00", None, None,
                                 "--replaces", other), "same person and day")

    def test_withdrawal_takes_the_day_back_to_a_gap(self):
        self.refused(self.report("victor", "2026-12-08", None, "in-session", "2026-12-08T21:00:00+02:00", None, None,
                                 "--withdraw", "wrong day", "--replaces", "time:victor:2026-12-08:nope"),
                     "doesn't exist")
        self.report()
        first = self.report_ids()[0]
        code, out, err = self.report("victor", "2026-12-08", None, "in-session", "2026-12-08T22:00:00+02:00", None,
                                     None, "--withdraw", "that was Tuesday", "--replaces", first)
        self.assertEqual(code, 0, err)
        self.assertIn("Withdrew victor on 2026-12-08", out)
        out = self.run_cli("time", "current", "--from", "2026-12-08", "--person", "victor")[1]
        self.assertIn("gap (withdrawn)", out)

    def test_the_same_fixed_id_twice_adds_nothing_and_never_edits(self):
        key = ("--id", "time:victor:2026-09-29:old-155")
        writer = ("--by", "emet", "--via", "script", "--by-what", "migration", "--asked-by", "none",
                  "--writer-version", "none")
        self.assertEqual(self.report("victor", "2026-09-29", "6", "telegram-reply", "2026-09-29T20:30:00+00:00",
                                     None, writer, *key)[0], 0)
        os.environ["HOLON_NOW"] = "2026-12-09T10:00:00+00:00"
        code, out, _ = self.report("victor", "2026-09-29", "6", "telegram-reply", "2026-09-29T20:30:00+00:00", None,
                                   writer, *key)
        self.assertIn("unchanged", out)
        self.refused(self.report("victor", "2026-09-29", "4", "telegram-reply", "2026-09-29T20:30:00+00:00", None,
                                 writer, *key), "never edited")
        self.assertEqual(len(records(self.root, TIME)), 1)

    def test_check_catches_a_report_edited_by_hand(self):
        self.report(person="ana", how="telegram-tap", writer=EMET_WIZARD)
        path = self.root / TIME
        name, recs = datafile.read(path)
        recs[0]["confirmed"]["by"] = "victor"
        del recs[0]["written"]
        datafile.write(path, name, recs, order=None, compact=True)
        code, out, _ = self.run_cli("check")
        self.assertEqual(code, 1)
        self.assertIn("only the person a report is about confirms it", out)
        self.assertIn("no written block", out)

    def test_totals_and_export(self):
        self.report()
        self.report(person="ana", day="2026-12-07", hours="2", how="telegram-tap", writer=EMET_WIZARD)
        out = self.run_cli("time", "totals", "--from", "2026-12-07", "--to", "2026-12-08")[1]
        self.assertIn("victor: 3.5 h over 1 reported days; 1 gaps", out)
        self.assertIn("ana: 2 h over 1 reported days; 1 gaps", out)
        target = self.root / "out.csv"
        code, _, err = self.run_cli("time", "export", "--from", "2026-12-07", "--to", "2026-12-08", "--out",
                                    str(target))
        self.assertEqual(code, 0, err)
        rows = list(csv.DictReader(io.StringIO(target.read_text(encoding="utf-8"))))
        self.assertEqual(len(rows), 6)  # three people, two days, gaps included
        victor = [r for r in rows if r["person"] == "victor" and r["day"] == "2026-12-08"][0]
        self.assertEqual((victor["status"], victor["hours"], victor["confirmed_how"]), ("reported", "3.5", "in-session"))


def rep(rid, hours=3, who="v", day="2026-12-08", replaces=None, withdrawn=False, late=None):
    r = {"id": rid, "who": who, "day": day, "hours": None if withdrawn else hours}
    if replaces:
        r["replaces"] = replaces
    if withdrawn:
        r["withdrawn"] = {"reason": "x"}
    if late:
        r["reported_late"] = late
    return r


def counting_cases():
    return {
        "nothing": ([], "gap", None),
        "single": ([rep("a")], "reported", 3),
        "correction": ([rep("a"), rep("b", 4, replaces="a")], "reported", 4),
        "correction of a correction": ([rep("a"), rep("b", 4, replaces="a"), rep("c", 5, replaces="b")],
                                       "reported", 5),
        "two with no link": ([rep("a"), rep("b", 4)], "disputed", None),
        "two corrections of one": ([rep("a"), rep("b", 4, replaces="a"), rep("c", 5, replaces="a")],
                                   "disputed", None),
        "a choice between them": ([rep("a"), rep("b", 4), rep("c", 4, replaces=["a", "b"])], "reported", 4),
        "withdrawal": ([rep("a"), rep("b", replaces="a", withdrawn=True)], "gap", None),
        "withdrawal then a new report": ([rep("a"), rep("b", replaces="a", withdrawn=True),
                                          rep("c", 2, replaces="b")], "reported", 2),
        "a real zero": ([rep("a", 0)], "reported", 0),
        "a circle": ([rep("a", replaces="b"), rep("b", 4, replaces="a")], "disputed", None),
        "a link to another day": ([rep("a"), rep("x", day="2026-12-07"), rep("b", 4, replaces="x")],
                                  "reported", 3),
    }


class CountingTest(unittest.TestCase):
    """The one function that decides which report counts (design §2.5)."""

    def state(self, reports, who="v", day="2026-12-08"):
        return timelog.day_state(reports, who, day)

    def test_cases(self):
        for name, (reports, status, hours) in counting_cases().items():
            with self.subTest(name):
                state = self.state(reports)
                self.assertEqual((state["status"], state["hours"]), (status, hours))

    def test_a_link_to_another_day_is_left_out_and_flagged(self):
        reports = [rep("a"), rep("x", day="2026-12-07"), rep("b", 4, replaces="x")]
        state = self.state(reports)
        self.assertEqual((state["status"], state["hours"]), ("reported", 3))
        self.assertIn("another person or day", state["flags"][0])

    def test_never_by_time(self):
        # The later-written report doesn't win: without a link the day is disputed.
        a = dict(rep("a"), confirmed={"at": "2026-12-08T22:00:00+02:00"})
        b = dict(rep("b", 4), confirmed={"at": "2026-12-08T21:30:00+00:00"})
        self.assertEqual(self.state([a, b])["status"], "disputed")

    def test_totals_are_the_sum_over_current(self):
        reports = [rep("a"), rep("b", 4, replaces="a"), rep("c", 2, day="2026-12-07", late=5),
                   rep("d", 1, day="2026-12-06"), rep("e", 2, day="2026-12-06"), rep("f", 6, who="w")]
        people = ["v", "w"]
        states = timelog.current(reports, people, "2026-12-05", "2026-12-08")
        [v, w] = timelog.totals(reports, people, "2026-12-05", "2026-12-08")
        for t in (v, w):
            mine = [s for s in states if s["person"] == t["person"]]
            self.assertEqual(t["hours"], sum(s["hours"] for s in mine if s["status"] == "reported"))
            self.assertEqual(t["days_reported"], sum(1 for s in mine if s["status"] == "reported"))
        self.assertEqual((v["hours"], v["days_reported"], v["gaps"], v["late_hours"]), (6, 2, 1, 2))
        self.assertEqual(v["days_disputed"], [{"day": "2026-12-06", "figures": ["1 h", "2 h"]}])
        self.assertEqual(w["hours"], 6)

    def test_export_comes_from_current(self):
        rows = timelog.csv_rows([rep("a"), rep("b", 4)], ["v"], "2026-12-08", "2026-12-08")
        self.assertEqual(rows[0]["status"], "disputed")
        self.assertEqual(rows[0]["hours"], "")
        self.assertEqual(rows[0]["disputed_figures"], "3 h or 4 h")


@unittest.skipUnless(shutil.which("node"), "needs node")
class PageCountsTheSameTest(unittest.TestCase):
    """The Time page decides each day with HP.timeDay; it must agree with timelog.day_state on every case."""

    def test_the_page_and_holon_agree(self):
        cases = counting_cases()
        from tests.test_documents import run_hp
        got = run_hp("Object.fromEntries(Object.entries(CASES).map(([k, r]) => { const s = HP.timeDay(r, 'v', "
                     "'2026-12-08'); return [k, [s.status, s.hours, s.current.map(c => c.id)]]; }))",
                     setup="const CASES=" + json.dumps({k: v[0] for k, v in cases.items()}) + ";")
        for name, (reports, _, _) in cases.items():
            want = timelog.day_state(reports, "v", "2026-12-08")
            self.assertEqual(got[name], [want["status"], want["hours"], [r["id"] for r in want["current"]]], name)


class MergeTest(unittest.TestCase):
    def test_two_writers_merge_record_by_record(self):
        base = [{"id": "time:v:2026-12-07:a", "who": "v", "day": "2026-12-07", "hours": 2}]
        ours = base + [{"id": "time:v:2026-12-08:b", "who": "v", "day": "2026-12-08", "hours": 3}]
        theirs = base + [{"id": "time:v:2026-12-08:c", "who": "v", "day": "2026-12-08", "hours": 4}]
        with tempfile.TemporaryDirectory() as tmp:
            paths = []
            for label, recs in (("base", base), ("ours", ours), ("theirs", theirs)):
                path = Path(tmp) / label
                datafile.write(path, "time/2026", recs, compact=True)
                paths.append(path)
            code, message = merge.run_driver(*paths, ".imagineering/data/time/2026.js")
            self.assertEqual(code, 0, message)
            name, merged = datafile.read(paths[1])
            self.assertEqual(name, "time/2026")
            self.assertEqual([r["id"] for r in merged], ["time:v:2026-12-07:a", "time:v:2026-12-08:b",
                                                         "time:v:2026-12-08:c"])
            self.assertEqual(len(paths[1].read_text(encoding="utf-8").splitlines()), 5)  # one record a line
        # Merged, the day holds two reports that didn't see each other: disputed, never added up.
        self.assertEqual(timelog.day_state(merged, "v", "2026-12-08")["status"], "disputed")

    def test_the_new_files_merge_by_record(self):
        self.assertIn(".imagineering/data/activities/*.js merge=holon", merge.GITATTRIBUTES)
        self.assertIn(".imagineering/data/time/*.js merge=holon", merge.GITATTRIBUTES)


if __name__ == "__main__":
    unittest.main()

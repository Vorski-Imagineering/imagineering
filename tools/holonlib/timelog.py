"""Activities and time reports: what people did, and the time each person stands behind.

An **activity** is a dated piece of evidence that someone did something: a meeting, a run of commits, a
conversation, a check-in. There are many a day, from many sources. They are never confirmed and never
count as hours; a duration on one is a fact about its source. Its id comes from the source
(`cal:<event>:<start>`, `git:<org>/<repo>:<sha>..<sha>`), so capturing the same thing twice gives the
same record, which the capture that wrote it may update in place. For a calendar meeting, an activity may
also say how each of its people answered the invitation (`attendees`).

A **time report** is what one person stands behind for one day of theirs: the hours they gave, confirmed
by them. It is never edited. A correction is a new report whose `replaces` names the one(s) it replaces;
a withdrawal is a report with `withdrawn` and no hours, which takes the day back to a gap.

Which report counts for a day is decided by those links alone, never by comparing times, in one place:
`current()`. Every total, list and export goes through it (`totals()`, `csv_rows()`); nothing else adds
up `hours`, because a day with a correction holds two reports and adding both counts it twice.

Every record carries a `written` block, filled by the writing code from required arguments, never from
a model's prose: who wrote it (`by`), how (`via`), with what (`by_what`), at whose request (`asked_by`),
when (`at`, UTC) and the version of what wrote it. The same checks run when a record is written and
over the files (`holon check`), so a record edited by hand is caught too.

Files, one JSON record a line, merged record by record by id (`merge=holon`):
    .imagineering/data/activities/<YYYY-MM>.js   by the month an activity starts
    .imagineering/data/time/<YYYY>.js            by the year of the day reported
"""

import csv
import io
import re
import secrets
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from . import datafile, layout, model

try:
    from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
except ImportError:  # pragma: no cover - Python before 3.9
    ZoneInfo = None
    ZoneInfoNotFoundError = Exception

ACTIVITY_KINDS = ("meeting", "code", "conversation", "document", "idea", "feedback", "coordination",
                  "check-in", "other")
#: How a person answered a meeting's invitation (the calendar's PARTSTAT; NEEDS-ACTION said as unanswered).
ATTENDEE_RESPONSES = ("accepted", "tentative", "declined", "unanswered")
#: Imagineering's evidence words that fit an activity: a system saw it, or a person said so.
ACTIVITY_EVIDENCE = ("observed", "reported")
CONFIRMED_HOW = ("telegram-tap", "telegram-reply", "in-session")
#: A report confirmed more than this many days after its day is marked reported_late.
LATE_AFTER_DAYS = 3
UNALLOCATED = "unallocated"

WRITTEN_ORDER = ["by", "via", "by_what", "asked_by", "at", "version"]
CONFIRMED_ORDER = ["how", "at", "by"]
LINE_ORDER = ["hours", "what", "activities", "goal"]
ATTENDEE_ORDER = ["id", "response"]

PERSON_RE = re.compile(rf"^{model.PART}$")
#: emet; victor-vorski (by hand); victor-vorski/claude-code (that person's own agent).
WRITER_RE = re.compile(rf"^{model.PART}(?:/{model.PART})?$")
#: job:daily-git-capture, plugin:time-tracking-wizard, skill:imagineering/check-in, holon activity add, migration.
BY_WHAT_RE = re.compile(r"^(?:(?:job|plugin|skill|script|hook|command|migration):[A-Za-z0-9][A-Za-z0-9._/@-]{0,99}"
                        r"|holon [a-z]+(?: [a-z-]+)*|migration)$")
ACTIVITY_ID_RE = re.compile(r"^[a-z][a-z0-9-]*:[^\s]{1,200}$")
TIME_ID_RE = re.compile(rf"^time:{model.PART}:\d{{4}}-\d{{2}}-\d{{2}}:[A-Za-z0-9._-]{{1,60}}$")
NONE = "none"  # said on purpose for asked_by or version: nobody asked (a scheduled job), or it has no version


# ---- where the files are ---------------------------------------------------------------------


def activities_folder(root):
    return Path(root) / layout.ACTIVITIES


def time_folder(root):
    return Path(root) / layout.TIME


def activity_file(root, start):
    return activities_folder(root) / f"{str(start)[:7]}.js"


def time_file(root, day):
    return time_folder(root) / f"{str(day)[:4]}.js"


def data_files(root):
    """(relative path, order) of every activity and time file there is."""
    root = Path(root)
    out = [(p.relative_to(root), model.ORDER["activity"]) for p in sorted(activities_folder(root).glob("*.js"))]
    out += [(p.relative_to(root), model.ORDER["time"]) for p in sorted(time_folder(root).glob("*.js"))]
    return out


def _read_folder(folder):
    """{path: records} for every file in the folder, oldest first."""
    return {p: datafile.read(p)[1] for p in sorted(Path(folder).glob("*.js"))}


def read_activities(root):
    return [r for records in _read_folder(activities_folder(root)).values() for r in records]


def read_reports(root):
    return [r for records in _read_folder(time_folder(root)).values() for r in records]


def _save(path, kind, records):
    datafile.write(path, f"{path.parent.name}/{path.stem}", records, order=model.ORDER[kind], compact=True)


# ---- times and dates ---------------------------------------------------------------------------


def parse_time(text):
    """A timestamp with its offset (2026-12-08T17:30:00+02:00, or ...Z), or None."""
    if not isinstance(text, str) or "T" not in text:
        return None
    try:
        value = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        return None
    return value if value.tzinfo is not None else None


def parse_day(text):
    if not isinstance(text, str) or not model.DATE_RE.match(text):
        return None
    try:
        return date.fromisoformat(text)
    except ValueError:
        return None


def utc_now():
    """Now in UTC, to the second (HOLON_NOW, when set, is taken as the time)."""
    value = parse_time(model.now()) or datetime.now(timezone.utc)
    return value.astimezone(timezone.utc).replace(microsecond=0).isoformat()


def zone(name):
    if ZoneInfo is None or not isinstance(name, str) or not name:
        return None
    try:
        return ZoneInfo(name)
    except (ZoneInfoNotFoundError, ValueError, OSError):
        return None


def days(start, end):
    """Every day from start to end, both included, as YYYY-MM-DD."""
    first, last = parse_day(start), parse_day(end)
    if first is None or last is None:
        raise ValueError(f"days are written like 2026-12-08 (got {start!r} and {end!r})")
    if last < first:
        raise ValueError(f"the range ends ({end}) before it starts ({start})")
    return [(first + timedelta(n)).isoformat() for n in range((last - first).days + 1)]


def activity_day(record):
    """The day an activity is listed under: the date of its start as its source wrote it."""
    return str(record.get("start") or "")[:10]


def multiple_of_quarter(value):
    return (isinstance(value, (int, float)) and not isinstance(value, bool) and value >= 0
            and abs(value * 4 - round(value * 4)) < 1e-9)


# ---- who wrote it ------------------------------------------------------------------------------


def _optional(value):
    """asked_by and version must be given; `none` says on purpose that there isn't one."""
    if value is None:
        return None
    value = str(value).strip()
    return None if value.lower() == NONE else value


def written(by, via, by_what, asked_by, version):
    """The written block for a record about to be written. Raises ValueError naming every argument that is
    missing; what is given is checked with the record (written_problems)."""
    missing = [flag for flag, value in (("--by", by), ("--via", via), ("--by-what", by_what),
                                        ("--asked-by", asked_by), ("--writer-version", version))
               if value is None or not str(value).strip()]
    if missing:
        raise ValueError("Refused: every activity and time report says exactly who and what wrote it. Missing: "
                         + ", ".join(missing) + f" (give --asked-by {NONE} for a scheduled job nobody asked, and "
                         f"--writer-version {NONE} for something with no version).")
    return {"by": str(by).strip(), "via": str(via).strip(), "by_what": str(by_what).strip(),
            "asked_by": _optional(asked_by), "at": utc_now(), "version": _optional(version)}


def written_problems(block, people):
    """What is wrong with a written block, in plain words."""
    if not isinstance(block, dict):
        return ["it has no written block saying who and what wrote it"]
    out = []
    for key in ("by", "via", "by_what", "at"):
        if not block.get(key):
            out.append(f"written.{key} is missing")
    for key in ("asked_by", "version"):
        if key not in block:
            out.append(f"written.{key} is missing (null when there is none)")
    unknown = sorted(set(block) - set(WRITTEN_ORDER))
    if unknown:
        out.append("written has fields it shouldn't: " + ", ".join(unknown))
    by, via, by_what, asked_by = block.get("by"), block.get("via"), block.get("by_what"), block.get("asked_by")
    if by and not WRITER_RE.match(str(by)):
        out.append(f"written.by {by!r} should be a writer like emet, victor-vorski or victor-vorski/claude-code")
    if via and via not in model.VIA:
        out.append(f"written.via {via!r} should be one of " + ", ".join(model.VIA))
    if by_what and not BY_WHAT_RE.match(str(by_what)):
        out.append(f"written.by_what {by_what!r} should name the exact thing that wrote it, like "
                   "job:calendar-capture, plugin:time-tracking-wizard, skill:imagineering/check-in or "
                   "holon activity add, not describe it")
    if by and WRITER_RE.match(str(by)):
        owner, _, agent = str(by).partition("/")
        if via == "person" and agent:
            out.append(f"written.via is person, but written.by {by!r} is an agent: a person writes as themselves")
        if via == "person" and owner not in people:
            out.append(f"written.via is person, but {owner!r} is not one of this project's people")
        if agent and owner not in people:
            out.append(f"written.by {by!r} names the agent of {owner!r}, who is not one of this project's people")
    if asked_by is not None and asked_by not in people:
        out.append(f"written.asked_by {asked_by!r} is not one of this project's people")
    if block.get("at") and parse_time(block.get("at")) is None:
        out.append(f"written.at {block.get('at')!r} should be a time with its offset, like 2026-12-08T21:16:04+00:00")
    if block.get("version") is not None and not str(block.get("version")).strip():
        out.append("written.version is empty (null when there is none)")
    return out


def _ordered(block, order):
    return {k: block[k] for k in order if k in block} | {k: v for k, v in block.items() if k not in order}


# ---- activities --------------------------------------------------------------------------------


def activity_problems(record, people):
    out = []
    rid = record.get("id")
    if not isinstance(rid, str) or not ACTIVITY_ID_RE.match(rid):
        out.append(f"id {rid!r} should come from the source, like cal:<event id>:<start> or "
                   "git:<org>/<repo>:<sha>..<sha>")
    who = record.get("who")
    if not isinstance(who, list) or not who:
        out.append("who should list the people it is about (one or more)")
    else:
        for person in who:
            if person not in people:
                out.append(f"{person!r} is not one of this project's people (add them first)")
        if len(set(who)) != len(who):
            out.append("who names someone twice")
    out += _attendee_problems(record.get("attendees"), who if isinstance(who, list) else [])
    start, end = record.get("start"), record.get("end")
    start_at, start_day = parse_time(start), parse_day(start)
    if start_at is None and start_day is None:
        out.append(f"start {start!r} should be a time with its offset (2026-12-08T17:30:00+02:00) or a day")
    if end is not None:
        end_at = parse_time(end)
        if end_at is None:
            out.append(f"end {end!r} should be a time with its offset")
        elif start_at is None:
            out.append("an activity with an end needs a start time, not only a day")
        elif end_at < start_at:
            out.append("end comes before start")
    if record.get("kind") not in ACTIVITY_KINDS:
        out.append(f"kind {record.get('kind')!r} should be one of " + ", ".join(ACTIVITY_KINDS))
    what = record.get("what")
    if not isinstance(what, str) or not what.strip() or "\n" in what or len(what) > 300:
        out.append("what should be one plain sentence (one line, up to 300 characters)")
    if not isinstance(record.get("source"), str) or not PERSON_RE.match(record.get("source") or ""):
        out.append(f"source {record.get('source')!r} should be a short name like calendar, git, chat or check-in")
    if record.get("ref") is not None and not (isinstance(record.get("ref"), str) and record["ref"].strip()):
        out.append("ref, when given, points back at the source (an event id, a commit range, a file)")
    if record.get("evidence") not in ACTIVITY_EVIDENCE:
        out.append(f"evidence {record.get('evidence')!r} should be observed (a system saw it) or reported "
                   "(a person said so)")
    retracted = record.get("retracted")
    if retracted is not None:
        if not isinstance(retracted, dict) or not str(retracted.get("reason") or "").strip():
            out.append("retracted should say why (reason) and who retracted it (written)")
        else:
            out += ["retracted: " + p for p in written_problems(retracted.get("written"), people)]
    unknown = sorted(set(record) - set(model.ORDER["activity"]))
    if unknown:
        out.append("fields an activity doesn't have: " + ", ".join(unknown))
    out += written_problems(record.get("written"), people)
    return out


def _attendee_problems(attendees, who):
    """How each of the activity's people answered the invitation: optional, one entry a person at most."""
    if attendees is None:
        return []
    if not isinstance(attendees, list) or not attendees:
        return ["attendees, when given, should list how one or more of the people answered the invitation"]
    out, seen = [], set()
    for entry in attendees:
        if not isinstance(entry, dict) or set(entry) != set(ATTENDEE_ORDER):
            out.append(f"attendees: {entry!r} should have exactly an id and a response")
            continue
        person, response = entry["id"], entry["response"]
        if not isinstance(person, str) or person not in who:
            out.append(f"attendees: {person} is not one of this activity's people (who)")
        elif person in seen:
            out.append(f"attendees names {person} twice")
        else:
            seen.add(person)
        if response not in ATTENDEE_RESPONSES:
            out.append(f"attendees: {person}'s response {response!r} should be one of " + ", ".join(ATTENDEE_RESPONSES))
    return out


def _same_owner(old, new_written):
    """Only the writer that made an activity, with the same job or skill, updates it."""
    w = old.get("written") or {}
    return w.get("by") == new_written.get("by") and w.get("by_what") == new_written.get("by_what")


def add_activity(root, people, record):
    """Write an activity, or update the one with its id written by the same writer. Returns
    ("added" | "updated" | "unchanged", record). Raises ValueError with every problem when refused."""
    problems = activity_problems(record, people)
    if problems:
        raise ValueError("Refused: " + "; ".join(problems))
    if record.get("attendees") is not None:
        record["attendees"] = [_ordered(a, ATTENDEE_ORDER) for a in record["attendees"]]
    files = _read_folder(activities_folder(root))
    for path, records in files.items():
        for i, old in enumerate(records):
            if old.get("id") != record["id"]:
                continue
            if not _same_owner(old, record["written"]):
                w = old.get("written") or {}
                raise ValueError(f"Refused: {record['id']} was written by {w.get('by')} ({w.get('by_what')}); only "
                                 "that writer updates it. Retract it and add your own, or leave it.")
            if old.get("retracted"):
                record["retracted"] = old["retracted"]
            same = {k: v for k, v in old.items() if k != "written"} == {k: v for k, v in record.items() if k != "written"}
            if same:
                return "unchanged", old
            records[i] = record
            _save(path, "activity", records)
            return "updated", record
    path = activity_file(root, record["start"])
    records = files.get(path, [])
    records.append(record)
    _save(path, "activity", records)
    return "added", record


def retract_activity(root, people, activity_id, reason, written_block):
    """Mark an activity as wrong (it is never deleted). Its own writer, or a person, retracts it."""
    if not str(reason or "").strip():
        raise ValueError("Refused: say why the activity is wrong (--reason)")
    problems = written_problems(written_block, people)
    if problems:
        raise ValueError("Refused: " + "; ".join(problems))
    for path, records in _read_folder(activities_folder(root)).items():
        for record in records:
            if record.get("id") != activity_id:
                continue
            if record.get("retracted"):
                raise ValueError(f"Refused: {activity_id} is already retracted")
            if written_block["via"] != "person" and not _same_owner(record, written_block):
                w = record.get("written") or {}
                raise ValueError(f"Refused: {activity_id} was written by {w.get('by')} ({w.get('by_what')}); only "
                                 "that writer, or a person, retracts it.")
            record["retracted"] = {"reason": reason.strip(), "written": written_block}
            _save(path, "activity", records)
            return record
    raise ValueError(f"Refused: no activity with the id {activity_id}")


def list_activities(root, person=None, start=None, end=None, retracted=False):
    """Activities on the days from start to end (by activity_day), oldest first."""
    out = []
    for record in read_activities(root):
        day = activity_day(record)
        if person and person not in (record.get("who") or []):
            continue
        if (start and day < start) or (end and day > end):
            continue
        if record.get("retracted") and not retracted:
            continue
        out.append(record)
    return sorted(out, key=lambda r: (activity_day(r), _sort_time(r.get("start")), r.get("id")))


def _sort_time(text):
    at = parse_time(text)
    return at.astimezone(timezone.utc).isoformat() if at else ""


# ---- time reports ------------------------------------------------------------------------------


def replaced_ids(record):
    value = record.get("replaces")
    if value in (None, "", []):
        return []
    return [value] if isinstance(value, str) else list(value) if isinstance(value, list) else [value]


def time_problems(record, people, activity_ids=None, reports=None):
    """What is wrong with a time report. activity_ids, when given, are the activities its lines may name;
    reports, when given, are the others it may replace."""
    out = []
    rid, who, day = record.get("id"), record.get("who"), record.get("day")
    if not isinstance(rid, str) or not TIME_ID_RE.match(rid):
        out.append(f"id {rid!r} should look like time:<person>:<day>:<something unique>")
    if not isinstance(who, str) or who not in people:
        out.append(f"who {who!r} should be one of this project's people: a report is about one person")
    the_day = parse_day(day)
    if the_day is None:
        out.append(f"day {day!r} should be a day like 2026-12-08 (the person's own day)")
    if isinstance(rid, str) and TIME_ID_RE.match(rid) and (rid.split(":")[1] != who or rid.split(":")[2] != day):
        out.append(f"id {rid} doesn't match its person and day")
    if zone(record.get("tz")) is None:
        out.append(f"tz {record.get('tz')!r} should be the timezone the day was counted in, like Asia/Jerusalem or UTC")
    withdrawn = record.get("withdrawn")
    hours = record.get("hours")
    if withdrawn is not None:
        if not isinstance(withdrawn, dict) or not str(withdrawn.get("reason") or "").strip():
            out.append("withdrawn should say why (reason)")
        if hours is not None or record.get("lines"):
            out.append("a withdrawal takes the day back to a gap: it has no hours or lines")
        if not replaced_ids(record):
            out.append("a withdrawal names the report(s) it takes back (replaces)")
    elif not multiple_of_quarter(hours) or hours > 24:
        out.append(f"hours {hours!r} should be a multiple of 0.25 from 0 to 24 (0 is a real 'nothing today')")
    lines = record.get("lines")
    if lines is not None:
        if not isinstance(lines, list):
            out.append("lines should be a list of {hours, what, activities, goal}")
        else:
            total = 0
            for n, line in enumerate(lines, 1):
                if not isinstance(line, dict):
                    out.append(f"line {n} should be {{hours, what, activities, goal}}")
                    continue
                if not multiple_of_quarter(line.get("hours")):
                    out.append(f"line {n}: hours {line.get('hours')!r} should be a multiple of 0.25")
                else:
                    total += line["hours"]
                if not isinstance(line.get("what"), str) or not line["what"].strip() or "\n" in line["what"]:
                    out.append(f"line {n}: what should say in one line what the time went to")
                ids = line.get("activities")
                if ids is not None and not (isinstance(ids, list) and all(isinstance(i, str) for i in ids)):
                    out.append(f"line {n}: activities should be a list of activity ids")
                elif ids and activity_ids is not None:
                    for i in ids:
                        if i not in activity_ids:
                            out.append(f"line {n}: there is no activity {i}")
                if line.get("goal") is not None and not (isinstance(line["goal"], str) and line["goal"].strip()):
                    out.append(f"line {n}: goal, when given, names the goal")
                extra = sorted(set(line) - set(LINE_ORDER))
                if extra:
                    out.append(f"line {n} has fields it shouldn't: " + ", ".join(extra))
            if multiple_of_quarter(hours) and abs(total - hours) > 1e-9:
                out.append(f"the lines add up to {total:g} h, not the report's {hours:g} h (any difference is one "
                           f"line marked {UNALLOCATED})")
    suggested = record.get("suggested")
    if suggested is not None and not isinstance(suggested, dict):
        out.append("suggested should be the frozen copy of the suggestion shown: {id, hours, lines}")
    confirmed = record.get("confirmed")
    if not isinstance(confirmed, dict):
        out.append("it isn't confirmed: only the person's own yes makes a time report (confirmed: {how, at, by}); "
                   "a suggestion stays a suggestion")
    else:
        how, by = confirmed.get("how"), confirmed.get("by")
        if how not in CONFIRMED_HOW:
            out.append(f"confirmed.how {how!r} should be one of " + ", ".join(CONFIRMED_HOW))
        at = parse_time(confirmed.get("at"))
        if at is None:
            out.append(f"confirmed.at {confirmed.get('at')!r} should be a time with its offset")
        if by != who:
            out.append(f"confirmed by {by!r}, but the report is about {who!r}: only the person a report is about "
                       "confirms it; an agent or anyone else may only suggest")
        w = record.get("written") or {}
        if how == "in-session" and isinstance(w, dict):
            owner = str(w.get("by") or "").partition("/")[0]
            if owner != who:
                out.append(f"confirmed in-session, but written by {w.get('by')!r}: a yes in a session is written "
                           f"by {who} or their own agent ({who}/<agent>)")
            if w.get("asked_by") != who:
                out.append(f"confirmed in-session, but asked for by {w.get('asked_by')!r}: the yes is {who}'s own, "
                           "so written.asked_by is them")
        if at is not None and the_day is not None and zone(record.get("tz")) is not None:
            said_on = at.astimezone(zone(record["tz"])).date()
            if said_on < the_day:
                out.append(f"confirmed on {said_on}, before the day it reports ({day})")
            late = (said_on - the_day).days
            wanted = late if late > LATE_AFTER_DAYS else None
            if record.get("reported_late") != wanted:
                out.append(f"reported_late should be {wanted} (confirmed {late} days after the day)")
    for ref in replaced_ids(record):
        if ref == rid:
            out.append("a report can't replace itself")
        elif reports is not None:
            old = next((r for r in reports if r.get("id") == ref), None)
            if old is None:
                out.append(f"replaces {ref}, which doesn't exist")
            elif old.get("who") != who or old.get("day") != day:
                out.append(f"replaces {ref}, a report of {old.get('who')} for {old.get('day')}: a correction "
                           "replaces a report of the same person and day")
    unknown = sorted(set(record) - set(model.ORDER["time"]))
    if unknown:
        out.append("fields a time report doesn't have: " + ", ".join(unknown))
    out += written_problems(record.get("written"), people)
    return out


def _confirmed_day(confirmed_at, tz):
    at = parse_time(confirmed_at)
    return at.astimezone(zone(tz)).date() if at is not None and zone(tz) is not None else None


def build_report(person, day, tz, hours, lines, replaces, suggested, how, at, by, written_block,
                 withdraw_reason=None, report_id=None):
    """The record for a time report, before it is checked. Lines that add up to less than the total get one
    more line, marked unallocated, for the rest."""
    record = {"id": report_id or f"time:{person}:{day}:{secrets.token_hex(4)}", "who": person, "day": day,
              "tz": tz}
    if withdraw_reason is not None:
        record["withdrawn"] = {"reason": str(withdraw_reason).strip()}
    else:
        record["hours"] = hours
    if lines:
        lines = [_ordered(l, LINE_ORDER) if isinstance(l, dict) else l for l in lines]
        given = sum(l.get("hours") for l in lines if isinstance(l, dict) and multiple_of_quarter(l.get("hours")))
        if multiple_of_quarter(hours) and given < hours - 1e-9:
            lines.append({"hours": round((hours - given) * 4) / 4, "what": UNALLOCATED})
        record["lines"] = lines
    if replaces:
        record["replaces"] = replaces[0] if len(replaces) == 1 else list(replaces)
    if suggested is not None:
        record["suggested"] = suggested
    at_utc = parse_time(at)  # stored in UTC, like every time that is compared
    record["confirmed"] = {"how": how, "at": at_utc.astimezone(timezone.utc).isoformat() if at_utc else at, "by": by}
    said_on, the_day = _confirmed_day(at, tz), parse_day(day)
    if said_on is not None and the_day is not None and (said_on - the_day).days > LATE_AFTER_DAYS:
        record["reported_late"] = (said_on - the_day).days
    record["written"] = written_block
    return record


def record_report(root, people, record):
    """Write a time report. Refused unless it is valid and, when the day already has a report that counts,
    it replaces every one of them: a day's report is the whole day, never more hours on top. A report with
    the same id already there is left alone when it says the same, refused when it doesn't (reports are
    never edited). Returns ("added" | "unchanged", record, the reports it replaces)."""
    reports = read_reports(root)
    activity_ids = {a.get("id") for a in read_activities(root)}
    problems = time_problems(record, people, activity_ids, reports)
    if problems:
        raise ValueError("Refused: " + "; ".join(problems))
    old = next((r for r in reports if r.get("id") == record["id"]), None)
    if old is not None:
        if _without_at(old) == _without_at(record):
            return "unchanged", old, []
        raise ValueError(f"Refused: {record['id']} is already recorded with other content; a report is never "
                         "edited. Record a new one that replaces it.")
    standing = day_state(reports, record["who"], record["day"])
    named = set(replaced_ids(record))
    current_ids = [r["id"] for r in standing["current"]]
    for ref in named:
        if ref not in current_ids:
            newer = [r["id"] for r in reports if ref in replaced_ids(r)]
            raise ValueError(f"Refused: {ref} no longer counts (replaced by {', '.join(newer)}); replace the report "
                             "that counts now.")
    left = [r for r in standing["current"] if r["id"] not in named]
    if left:
        figures = ", ".join(f"{describe(r)} [{r['id']}]" for r in left)
        raise ValueError(f"Refused: {record['who']} already has a report for {record['day']}: {figures}. A day's "
                         "report is the whole day, never more on top: to change it, say so to the person with the "
                         "figure it replaces and give --replaces " + ",".join(r["id"] for r in left) + ".")
    if record.get("withdrawn") is not None and not standing["current"]:
        raise ValueError(f"Refused: {record['who']} has no report for {record['day']} to withdraw.")
    path = time_file(root, record["day"])
    _, records = datafile.read(path)
    records.append(record)
    _save(path, "time", records)
    return "added", record, [r for r in standing["current"] if r["id"] in named]


def _without_at(record):
    out = dict(record)
    out["written"] = {k: v for k, v in (record.get("written") or {}).items() if k != "at"}
    return out


def describe(report):
    if report.get("withdrawn") is not None:
        return "withdrawn"
    return f"{report.get('hours'):g} h"


# ---- counting: the one place that decides which report counts -----------------------------------


def day_state(reports, person, day):
    """Which report counts for one person's day, decided only by the replaces links:

    - the day's reports are this person's for this day; one whose replaces names a report of another person
      or day is invalid, dropped, and flagged;
    - the current reports are those no other of the day's reports replaces;
    - one current report counts, unless it is a withdrawal (then the day is a gap);
    - none: the day is a gap;
    - more than one (written without seeing each other, or two corrections of one report): the day is
      disputed and counts nothing until the person chooses, in a report that replaces them all.

    Returns {person, day, status: reported | gap | disputed, hours, report, current, flags}."""
    mine = [r for r in reports if r.get("who") == person and r.get("day") == day]
    by_id = {r.get("id"): r for r in reports}
    flags, valid = [], []
    for report in mine:
        stray = [ref for ref in replaced_ids(report)
                 if ref in by_id and (by_id[ref].get("who") != person or by_id[ref].get("day") != day)]
        if stray:
            flags.append(f"{report.get('id')} replaces {', '.join(stray)}, a report of another person or day; "
                         "it is left out")
            continue
        valid.append(report)
    replaced = {ref for report in valid for ref in replaced_ids(report)}
    current = [r for r in valid if r.get("id") not in replaced]
    if valid and not current:  # reports that replace each other in a circle: nobody chose, so nothing counts
        current = valid
        flags.append("its reports replace each other in a circle")
    state = {"person": person, "day": day, "status": "gap", "hours": None, "report": None,
             "current": sorted(current, key=lambda r: r.get("id")), "flags": flags}
    if len(current) == 1:
        report = current[0]
        state["report"] = report
        if report.get("withdrawn") is None:
            state["status"], state["hours"] = "reported", report.get("hours")
    elif len(current) > 1:
        state["status"] = "disputed"
    return state


def current(reports, people, start, end):
    """day_state for every person and every day from start to end, person by person."""
    return [day_state(reports, person, day) for person in people for day in days(start, end)]


def totals(reports, people, start, end):
    """For each person: confirmed hours over the range, beside the days reported, the days disputed and the
    gaps, and the hours reported late. Summed over current() and nothing else."""
    out = {}
    for state in current(reports, people, start, end):
        t = out.setdefault(state["person"], {"person": state["person"], "hours": 0, "days_reported": 0,
                                             "days_disputed": [], "gaps": 0, "late_hours": 0})
        if state["status"] == "reported":
            t["hours"] += state["hours"]
            t["days_reported"] += 1
            if state["report"].get("reported_late"):
                t["late_hours"] += state["hours"]
        elif state["status"] == "disputed":
            t["days_disputed"].append({"day": state["day"], "figures": [describe(r) for r in state["current"]]})
        else:
            t["gaps"] += 1
    return [out[p] for p in people]


CSV_COLUMNS = ["person", "day", "status", "hours", "report", "confirmed_how", "confirmed_at", "reported_late",
               "disputed_figures", "lines"]


def csv_rows(reports, people, start, end):
    """The export, row by row, from current(): one row per person and day, gaps and disputes included."""
    rows = []
    for state in current(reports, people, start, end):
        report = state["report"] if state["status"] == "reported" else None
        confirmed = (report or {}).get("confirmed") or {}
        rows.append({"person": state["person"], "day": state["day"], "status": state["status"],
                     "hours": "" if state["hours"] is None else f"{state['hours']:g}",
                     "report": (report or {}).get("id", ""), "confirmed_how": confirmed.get("how", ""),
                     "confirmed_at": confirmed.get("at", ""),
                     "reported_late": (report or {}).get("reported_late") or "",
                     "disputed_figures": " or ".join(describe(r) for r in state["current"])
                     if state["status"] == "disputed" else "",
                     "lines": "; ".join(f"{l.get('hours'):g} h {l.get('what')}" for l in (report or {}).get("lines") or [])})
    return rows


def to_csv(rows):
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=CSV_COLUMNS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()


# ---- checks over the files (holon check) --------------------------------------------------------


def check_problems(root, people):
    """(file, id, message) for every record that the writing commands would refuse, plus ids used twice and
    reports that point across days: a record edited by hand is caught here."""
    root = Path(root)
    out = []
    try:
        activity_files = _read_folder(activities_folder(root))
        time_files = _read_folder(time_folder(root))
    except datafile.DataFileError:
        return out  # the layout check has said so already
    activity_ids = set()
    for path, records in activity_files.items():
        rel = str(path.relative_to(root))
        for record in records:
            if record.get("id") in activity_ids:
                out.append((rel, record.get("id"), "this id is used twice"))
            activity_ids.add(record.get("id"))
            # an activity whose start moved stays in the file it was first written to, so its month isn't checked
            out += [(rel, record.get("id"), p) for p in activity_problems(record, people)]
    reports = [r for records in time_files.values() for r in records]
    seen = set()
    for path, records in time_files.items():
        rel = str(path.relative_to(root))
        for record in records:
            if record.get("id") in seen:
                out.append((rel, record.get("id"), "this id is used twice"))
            seen.add(record.get("id"))
            if parse_day(record.get("day")) and time_file(root, record["day"]) != path:
                out.append((rel, record.get("id"), f"a report for {record['day']} belongs in "
                                                   f"{time_file(root, record['day']).relative_to(root)}"))
            out += [(rel, record.get("id"), p) for p in time_problems(record, people, activity_ids, reports)]
    return out

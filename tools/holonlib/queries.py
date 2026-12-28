"""Read-only questions about a project: what is waiting on whom, where a run stands, what changed,
and a few plain suggestions. Nothing here changes data or starts anything."""

from datetime import date, datetime, timezone

from . import datafile, model, runs, timelog
from .log import ACTIONS

QUIET_DAYS = 14
OPEN = ("active", "waiting")


def _name(project, person_id):
    person = project.get(person_id)
    return person["name"] if person else person_id


def waiting(project, person=None):
    return owed(project.runs, person)


def owed(runs_list, person=None, today=None):
    """The parts owed in open steps of these runs (all people, or one person's), overdue first, then by due
    date. Takes run records, so a sub-project's runs read from its file give the same items."""
    today = today or model.today()
    items = []
    for run in runs_list:
        if run.get("band") == "finished":
            continue
        for step in run.get("steps") or []:
            if step.get("band") not in OPEN:
                continue
            for part in step.get("people") or []:
                if part.get("done") or (person and part["person"] != person):
                    continue
                items.append({"run": run["id"], "run_title": run["title"], "step": step["id"],
                              "step_name": step["name"], "person": part["person"], "asked": part.get("asked"),
                              "due": part.get("due"), "overdue": runs.overdue(part, today)})
    items.sort(key=lambda i: (not i["overdue"], i["due"] or "9999", i["run_title"], i["person"]))
    return items


def todos(project, person=None):
    """Open to-dos (not finished), with their owner: what someone has taken on outside any flow step, as from
    a meeting logged with no flow. Overdue first, then by due date."""
    today = model.today()
    items = []
    for todo in project.artifacts.get("to-do", []):
        if todo.get("band") == "finished" or (person and todo.get("owner") != person):
            continue
        due = todo.get("due")
        items.append({"kind": "to-do", "id": todo["id"], "title": todo.get("title") or todo["id"],
                      "person": todo.get("owner"), "due": due, "overdue": bool(due) and due < today})
    items.sort(key=lambda i: (not i["overdue"], i["due"] or "9999", i["title"]))
    return items


def status(project, run_id):
    run = project.require(run_id, "run")
    today = model.today()
    steps = []
    for step in run.get("steps") or []:
        parts = step.get("people") or []
        owed = [p["person"] for p in parts if not p.get("done")]
        late = [p["person"] for p in parts if runs.overdue(p, today)]
        state = step.get("state")
        if late and step.get("band") in OPEN:
            state = runs.derived_state(project, step)
        steps.append({"id": step["id"], "name": step["name"], "state": state, "band": step.get("band"),
                      "owed_by": owed, "given_by": [p["person"] for p in parts if p.get("done")],
                      "overdue_by": late, "current": step["id"] == run.get("step")})
    artifacts = []
    for artifact_id in run.get("artifacts") or []:
        record = project.get(artifact_id) or {"id": artifact_id, "title": "(missing)", "type": None, "state": None}
        artifacts.append({k: record.get(k) for k in ("id", "type", "title", "state", "band")})
    children = []
    for child_id in run.get("children") or []:
        child = project.get(child_id) or {}
        children.append({"id": child_id, "title": child.get("title"), "state": child.get("state"),
                         "band": child.get("band")})
    summary = {k: run.get(k) for k in ("id", "process", "title", "state", "band", "step", "deadline", "started",
                                        "started_by", "participants")}
    return {"run": summary, "steps": steps, "artifacts": artifacts, "parent": run.get("parent"),
            "children": children}


def _mentions(record, person):
    if record.get("id") == person:
        return True
    for key in ("participants", "attended", "by"):
        value = record.get(key)
        if value == person or (isinstance(value, list) and person in value):
            return True
    if person in (record.get("started_by"), record.get("owner")):
        return True
    return any(p.get("person") == person for s in record.get("steps") or [] for p in s.get("people") or [])


def find(project, type=None, state=None, band=None, person=None, since=None, text=None):
    touched = {}
    if since:
        for action in changes(project, since):
            for record_id in action.get("on") or []:
                touched[record_id] = True
    found = []
    for kind, record in project.records():
        record_type = record.get("type") if kind == "artifact" else kind
        if type and record_type != type:
            continue
        if state and state.lower() not in str(record.get("state") or "").lower():
            continue
        if band and record.get("band") != band:
            continue
        if person and not _mentions(record, person):
            continue
        if since and not (touched.get(record.get("id")) or (record.get("updated") or "") >= _since_day(since)):
            continue
        if text:
            haystack = " ".join(str(record.get(k) or "") for k in ("title", "name", "state", "body", "role"))
            if text.lower() not in haystack.lower():
                continue
        found.append({"id": record.get("id"), "kind": record_type,
                      "title": record.get("title") or record.get("name"), "state": record.get("state"),
                      "band": record.get("band")})
    return found


def _since_moment(since):
    """The moment in UTC a `--since` with a time names, or None for a plain date, an empty or unreadable one.

    A time written without an offset is read in this computer's own zone.
    """
    if not since or model.DATE_RE.match(since):
        return None
    try:
        value = datetime.fromisoformat(since.replace("Z", "+00:00"))
        if value.tzinfo is None:
            value = value.astimezone()
        return value.astimezone(timezone.utc)
    except (ValueError, TypeError, OverflowError):
        return None


def _since_day(since):
    """The day to hold a record's `updated` (a plain date) against: the since's own date when it has a time."""
    return since[:10] if _since_moment(since) else since


def _on_or_after(when, since):
    """True when an action logged at `when` is at or after `since`.

    Each machine logs its own offset, so a since with a time is compared as a moment (22:00+02:00 is before
    21:00+00:00). A plain date keeps the day as each writer's clock showed it. A time with no offset, or one
    that does not parse, is compared as text, as `merge._when_key` does.
    """
    moment = _since_moment(since)
    at = timelog.parse_time(when) if moment else None
    if at is not None:
        try:
            return at.astimezone(timezone.utc) >= moment
        except OverflowError:  # a time at the very edge of the calendar
            pass
    return str(when or "") >= since


def changes(project, since):
    _, actions = datafile.read(project.root / ACTIONS)
    return [a for a in actions if _on_or_after(a.get("when", ""), since)]


def _days_between(earlier, later):
    return (date.fromisoformat(later[:10]) - date.fromisoformat(earlier[:10])).days


def suggest(project):
    today = model.today()
    out = []
    for item in waiting(project):
        if item["overdue"]:
            out.append({"kind": "overdue", "on": [item["run"]],
                        "text": f"{_name(project, item['person'])}'s {item['asked']} for {item['run_title']} "
                                f"were due {item['due']}. Send a reminder, or go on without them?"})

    catalogue = runs.processes(project)
    for run in project.runs:
        if run.get("band") == "finished":
            continue
        definition = catalogue.get(run.get("process"), {})
        step_defs = {s["id"]: s for s in definition.get("steps", [])}
        wanted = []
        for step in run.get("steps") or []:
            if step.get("band") == "finished":
                wanted += step_defs.get(step["id"], {}).get("may_trigger", [])
        if run.get("steps") and all(s.get("band") == "finished" for s in run["steps"]):
            wanted += definition.get("may_trigger", [])
        if any(s.get("job") for s in step_defs.values()):
            wanted = []  # its journey says what the job is at each step; the Board shows it
        started = {(project.get(c) or {}).get("process") for c in run.get("children") or []}
        for process_id in dict.fromkeys(wanted):
            if process_id in started:
                continue
            name = catalogue.get(process_id, {}).get("name", process_id).lower()
            out.append({"kind": "trigger", "on": [run["id"]], "process": process_id,
                        "text": f"{run['title']} could lead to a {name}. Start one?"})

    last_change = {}
    for action in changes(project, ""):
        for record_id in action.get("on") or []:
            last_change[record_id] = action["when"]
    for run in project.runs:
        if run.get("band") == "finished":
            continue
        last = last_change.get(run["id"], run.get("started") or today)
        if _days_between(last, today) >= QUIET_DAYS:
            out.append({"kind": "quiet", "on": [run["id"]],
                        "text": f"{run['title']} has had no change since {last[:10]}. Still going?"})
    return out

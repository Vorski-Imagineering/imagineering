"""Where a flow stands, beyond the step it is at: what an overview of many flows needs and the steps don't say.

Kept in one field of the run, `stand`, and only what someone told us:

    talked      {"state": "started" | "done", "on": day}    the talk with the person it is for
    written     {"file": page, "on": day}                    its page exists
    reviewed    {"file": review, "on": day}                  a fresh reader has been through it
    blocked     what holds it up, in one sentence
    running     what already runs, in one sentence
    can_start   what can start now, in one sentence
    hours       the person's hours a week it asks for (null: nobody knows yet), hours_note, and
    more        [{"hours", "when"}]: weeks that ask for more
    session     the assistant's session where it is worked on
    replaced    what took its place, in words, and replaced_by: the flows that did
    week, taken on the flow above them all: the hours there are, and [{"hours", "what"}] already spoken for
    seen        a short fingerprint of the page when all this was last said, so a later change to it shows
"""

import hashlib
from pathlib import Path

from . import model
from .project import Refused

FIELD = "stand"
SENTENCES = ("blocked", "running", "can_start", "hours_note", "session", "replaced")
TALKED = ("no", "started", "done")


def fingerprint(root, path):
    target = Path(root) / path
    return hashlib.sha256(target.read_bytes()).hexdigest()[:12] if target.is_file() else None


def _number(text):
    try:
        value = float(text)
    except ValueError as error:
        raise Refused(f"{text!r} is not a number of hours") from error
    if not 0 <= value <= 168:
        raise Refused(f"{text} hours don't fit in a week")
    return int(value) if value == int(value) else value


def _pair(text, name):
    hours, _, words = text.partition(":")
    if not words.strip():
        raise Refused(f'{text!r} should look like "8:a few words"')
    return {"hours": _number(hours), name: words.strip()}


def say(project, run, said):
    """Change what is known about where a flow stands. `said` holds only what was given; an empty text or list
    takes a thing away. Returns {field: [before, after]}."""
    before = dict(run.get(FIELD) or {})
    now = dict(before)

    def put(key, value):
        if value in ("", [], None):
            now.pop(key, None)
        else:
            now[key] = value

    if "talked" in said:
        put("talked", None if said["talked"] == "no" else {"state": said["talked"], "on": model.today()})
    for key in ("written", "reviewed"):
        if key in said:
            path = said[key]
            if path and not (project.root / path).is_file():
                raise Refused(f"there is no file {path}")
            old = before.get(key) or {}
            put(key, path and {"file": path, "on": old.get("on") if old.get("file") == path else model.today()})
    for key in SENTENCES:
        if key in said:
            put(key, said[key])
    if "hours" in said:
        text = said["hours"]
        if text == "":
            now.pop("hours", None)
        else:
            now["hours"] = None if text == "unknown" else _number(text)
    if "week" in said:
        put("week", said["week"] and _number(said["week"]))
    if "more" in said:
        put("more", [_pair(t, "when") for t in said["more"] if t])
    if "taken" in said:
        put("taken", [_pair(t, "what") for t in said["taken"] if t])
    if "replaced_by" in said:
        for other in said["replaced_by"]:
            if other:
                project.require(other, "run")
            if other == run["id"]:
                raise Refused("a flow can't be replaced by itself")
        put("replaced_by", [o for o in said["replaced_by"] if o])
    page = (now.get("written") or {}).get("file")
    put("seen", fingerprint(project.root, page) if page else None)
    if now:
        run[FIELD] = now
    else:
        run.pop(FIELD, None)
    change = {k: [before.get(k), now.get(k)] for k in list(before) + [k for k in now if k not in before]
              if before.get(k) != now.get(k) or (k in before) != (k in now)}
    if now.get("replaced") and not before.get("replaced"):
        change["state"], change["band"] = [run["state"], "replaced"], [run["band"], "finished"]
        run["state"], run["band"] = "replaced", "finished"
    return change


def changed_since(project):
    """Flows whose page has changed since someone last said where they stand."""
    out = []
    for run in project.runs:
        stand = run.get(FIELD) or {}
        page = (stand.get("written") or {}).get("file")
        if page and stand.get("seen") != fingerprint(project.root, page):
            out.append((run, page))
    return out


def problems(run, known):
    stand = run.get(FIELD)
    if stand is None:
        return []
    if not isinstance(stand, dict):
        return ["stand should hold named fields; use holon.py stand"]
    out = []
    talked = stand.get("talked")
    if talked is not None and (not isinstance(talked, dict) or talked.get("state") not in TALKED[1:]):
        out.append("stand: talked should be started or done")
    hours = stand.get("hours")
    if hours is not None and (isinstance(hours, bool) or not isinstance(hours, (int, float))):
        out.append(f"stand: hours should be a number, or null when nobody knows, not {hours!r}")
    out += [f"stand: replaced by {o}, which doesn't exist" for o in stand.get("replaced_by") or [] if o not in known]
    return out

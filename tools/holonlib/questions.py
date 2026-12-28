"""Open questions, as records of their own: who is asked, what is asked, and which flow it belongs to.

A question isn't a step. The flow stays where it is while someone thinks, and the question says whether it holds
the flow back (`holds`). The answer is kept in the person's own words, with the day.

Keeping a question for a person apart from an item's status, and gathering them in one place, is learned from
Backlog.md (https://github.com/MrLesk/Backlog.md, MIT licence, (c) 2025 Backlog.md); no code is copied.
"""

from . import artifacts, model
from .project import Refused

TYPE = "question"
STATES = {"open": "waiting", "answered": "finished", "dropped": "finished"}


def ask(project, run_id, text, of=None, step=None, body=None, options=None, holds=False, slug=None):
    run = project.require(run_id, "run")
    if of:
        project.require(of, "person")
    record, _ = artifacts.create(project, TYPE, text, slug=slug, state="open", band="waiting", run_id=run_id,
                                 step=step or run.get("step"), run_role="uses",
                                 extra={"asked": of, "asked_on": model.today(), "body": body, "options": options or [],
                                        "holds": bool(holds), "answer": None, "answered_on": None})
    return record


def answer(project, question_id, text, by=None, drop=False):
    record = project.require(question_id)
    if record.get("type") != TYPE:
        raise Refused(f"{question_id} is not a question")
    if not drop and not str(text or "").strip():
        raise Refused("an answer needs words; to let a question go without one: --drop")
    if by:
        project.require(by, "person")
    before = {k: record.get(k) for k in ("state", "answer", "answered_by", "answered_on")}
    state = "dropped" if drop else "answered"
    record.update({"state": state, "band": STATES[state], "answer": text or None, "answered_by": by or record.get("asked"),
                   "answered_on": model.today(), "updated": model.today()})
    return record, {k: [v, record.get(k)] for k, v in before.items() if v != record.get(k)}


def open_ones(project, person=None):
    """Questions not answered yet, those that hold a flow back first."""
    out = []
    for q in project.artifacts.get(TYPE, []):
        if q.get("state") != "open" or (person and q.get("asked") != person):
            continue
        run_id = (q.get("runs") or [{}])[0].get("run")
        run = project.get(run_id) if run_id else None
        out.append({"kind": "question", "id": q["id"], "title": q["title"], "person": q.get("asked"),
                    "run": run_id, "run_title": (run or {}).get("title"), "holds": bool(q.get("holds"))})
    out.sort(key=lambda i: (not i["holds"], i["run_title"] or "", i["title"]))
    return out


def problems(record, known, runs_by_id):
    if record.get("type") != TYPE:
        return []
    out = []
    if record.get("state") not in STATES:
        out.append(f"a question's state {record.get('state')!r} should be one of " + ", ".join(STATES))
    for field in ("asked", "answered_by"):
        if record.get(field) and record[field] not in known:
            out.append(f"{field} {record[field]} doesn't exist")
    if record.get("state") == "answered" and not record.get("answer"):
        out.append("is answered, but holds no answer")
    if not record.get("runs"):
        out.append("belongs to no flow: link it to one")
    return out

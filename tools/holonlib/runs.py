"""Runs of processes: starting them, opening steps, and recording each person's part.

Nothing here starts a run by itself. A run starts only when a person asks (start_run); a finished
step moves the run's pointer to its next step, which is record keeping, not starting work.
A deadline passing never completes a step: people decide what happens next.
"""

from pathlib import Path

from . import datafile, model, tree
from .project import Refused

CATALOGUE = Path(".imagineering") / "catalogue.js"


def processes(project):
    _, entries = datafile.read(project.root / CATALOGUE)
    return {e["id"]: e for e in entries if e.get("kind") == "process"}


def _names(project, ids):
    names = []
    for person_id in ids:
        person = project.get(person_id)
        names.append(person["name"] if person else person_id)
    if len(names) <= 1:
        return "".join(names)
    return ", ".join(names[:-1]) + " and " + names[-1]


def _part(person, asked, due):
    return {"person": person, "asked": asked, "due": due, "done": False, "given": None, "artifact": None,
            "note": None}


def _asked_again(part):
    """Gave before and owes again: set back by open_step, with what they gave kept until they give anew."""
    return not part.get("done") and bool(part.get("given"))


def step_complete(step):
    parts = step.get("people") or []
    if any(_asked_again(p) for p in parts):
        return False  # someone else's earlier answer never closes a step one person was asked to redo
    done = sum(1 for p in parts if p.get("done"))
    when = (step.get("complete") or {}).get("when", "all")
    if when in ("any", "flows"):  # flows: give() has checked the flows inside it; one person's word closes it
        return done >= 1
    if isinstance(when, int):
        return done >= when
    return bool(parts) and done == len(parts)


def overdue(part, today=None):
    today = today or model.today()
    return not part.get("done") and bool(part.get("due")) and part["due"] < today


def derived_state(project, step):
    """Plain words for an open step: who it waits on and for what."""
    owed = [p for p in step.get("people") or [] if not p.get("done")]
    if not owed:
        return "open: anyone can do this"
    late = [p["person"] for p in owed if overdue(p)]
    if late:
        return "deadline passed, still owed by " + _names(project, [p["person"] for p in owed])
    asked = owed[0].get("asked") or "their part"
    return f"waiting on {_names(project, [p['person'] for p in owed])} for {asked}"


def _refresh_step(project, step, state=None):
    if step_complete(step):
        step["band"], step["state"] = "finished", state or "done"
        return
    owed = any(not p.get("done") for p in step.get("people") or [])
    step["band"] = "waiting" if owed else "active"
    step["state"] = state or derived_state(project, step)


def _sync_run(run, reopen=False):
    if run.get("band") == "finished" and not reopen:
        return  # a finished run keeps its outcome ("parked: …", "grew into …"); only step --band active|waiting reopens it
    current = next((s for s in run["steps"] if s["id"] == run.get("step")), None)
    if current is None or current["band"] == "finished":
        if all(s["band"] == "finished" for s in run["steps"]):
            run["state"] = "all steps done"
            run["band"] = "active"
        return
    run["state"] = current["state"]
    run["band"] = "waiting" if current["band"] == "waiting" else "active"


def _find_step(run, step_id):
    for step in run["steps"]:
        if step["id"] == step_id:
            return step
    known = ", ".join(s["id"] for s in run["steps"])
    raise Refused(f"{run['id']} has no step {step_id!r}. Its steps: {known}.")


def start_run(project, process_id, title, participants, who, why, slug=None, deadline=None, parent=None,
              outline=None, responsible=None, in_step=None):
    known = processes(project)
    process = known.get(process_id)
    if process is None:
        raise Refused(f"There is no process called {process_id!r}. Known: {', '.join(sorted(known)) or 'none'}.")
    project.require(who, "person")
    responsible = responsible or who
    project.require(responsible, "person")
    for person in participants:
        project.require(person, "person")
    parent_run = project.require(parent, "run") if parent else None
    if in_step:
        if parent_run is None:
            raise Refused("a step needs a parent flow too")
        tree.require_step(parent_run, in_step)

    steps = []
    for definition in process["steps"]:
        whom = definition.get("who") or {"kind": "any"}
        people = []
        if whom.get("kind") == "person":
            ref = whom.get("ref")
            people = [who] if ref in (None, "starter") else [ref]
        elif whom.get("kind") == "everyone":
            people = list(participants)
        asked = definition.get("gives") or "their part"
        steps.append({"id": definition["id"], "name": definition["name"], "state": "not started",
                      "band": "not started", "complete": definition.get("complete") or {"when": "all"},
                      "people": [_part(p, asked, deadline) for p in people]})

    run = {"id": project.new_id("run", title, slug), "process": process_id, "title": title, "state": "",
           "band": "active", "step": steps[0]["id"] if steps else None, "started": model.today(),
           "started_by": who, "responsible": responsible, "deadline": deadline, "participants": list(participants),
           "outline": outline if outline is not None else process.get("outline"), "steps": steps,
           "artifacts": [], "parent": parent, "children": []}
    if in_step:
        run["in_step"] = in_step
    if steps:
        _refresh_step(project, steps[0])
    _sync_run(run)
    project.runs.append(run)
    on = [run["id"]]
    if parent_run is not None:
        parent_run.setdefault("children", []).append(run["id"])
        on.append(parent_run["id"])
    project.save()
    project.log(who, "started run", on, why)
    return run


def open_step(project, run_id, step_id, who, why, state=None, band=None, ask=None, asked=None, due=None):
    run = project.require(run_id, "run")
    step = _find_step(run, step_id)
    present = {p["person"] for p in step["people"]}
    again = {}
    for person in ask or []:
        project.require(person, "person")
        if person not in present:
            step["people"].append(_part(person, asked or "their part", due))
            present.add(person)
        else:
            for part in step["people"]:
                if part["person"] != person:
                    continue
                if part.get("given") and run.get("band") == "finished" and not band:
                    raise Refused(f"{run_id} is finished ({run['state']}). To reopen it and ask "
                                  f"{_names(project, [person])} again, add --band active.")
                if not part.get("done"):
                    part["asked"] = asked or part["asked"]
                    part["due"] = due or part["due"]
                elif band not in ("finished", "not started"):
                    before = dict(part)
                    part.update({"done": False, "asked": asked or part["asked"], "due": due})
                    again[f"{step_id}.{person}"] = [before, dict(part)]  # the next give replaces the note
    if band:
        if band not in model.BANDS:
            raise Refused(f"band must be one of: {', '.join(model.BANDS)}")
        step["band"] = band
        if state:
            step["state"] = state
        elif band in ("active", "waiting"):
            step["state"] = derived_state(project, step)  # never "done" on a reopened step
        else:
            step["state"] = "done" if band == "finished" else "not started"
    else:
        _refresh_step(project, step, state)
    if step["band"] in ("active", "waiting"):
        run["step"] = step_id
    _sync_run(run, reopen=band in ("active", "waiting"))
    # Logged before saving: the entry holds what was given, so a log that can't be written changes nothing.
    project.log(who, "opened step " + step_id, [run_id], why, change=again or None)
    project.save()
    return run


def go_back(project, run_id, step_id, who, why):
    """Do a step and all the later ones again: a review sent the flow back. Unlike opening one step again
    (open_step), the later steps are to be done again too, so the flow can't jump over them."""
    run = project.require(run_id, "run")
    before = tree.go_back(run, step_id, why)
    step = _find_step(run, step_id)
    run["step"] = step_id
    _refresh_step(project, step)
    _sync_run(run, reopen=True)
    project.log(who, "went back to step " + step_id, [run_id], why, change=before)
    project.save()
    return run


def give(project, run_id, step_id, person, who, why, artifact=None, note=None):
    run = project.require(run_id, "run")
    project.require(person, "person")
    step = _find_step(run, step_id)
    ready, reason = tree.step_ready(project, run, step)
    if not ready:
        raise Refused(reason + ". To close it all the same: holon.py step " + f"{run_id} {step_id} --band finished")
    if step["band"] == "not started":
        raise Refused(f"The step {step['name']!r} hasn't started yet. Open it first: holon.py step {run_id} {step_id}")
    part = next((p for p in step["people"] if p["person"] == person), None)
    if part is None:
        others = [p["person"] for p in step["people"]]
        if others and _is_personal(project, run, step_id):
            raise Refused(f"{step['name']!r} is {_names(project, others)}'s to do, not {person}'s.")
        part = _part(person, step["people"][0]["asked"] if step["people"] else "their part", run.get("deadline"))
        step["people"].append(part)
    if artifact:
        record = project.require(artifact)
        links = record.setdefault("runs", [])
        if not any(l.get("run") == run_id and l.get("step") == step_id for l in links):
            links.append({"run": run_id, "step": step_id, "role": "made"})
        if artifact not in run.setdefault("artifacts", []):
            run["artifacts"].append(artifact)
    if note is None and not _asked_again(part):  # an earlier "endorsed" never speaks for a new part
        note = part.get("note")
    part.update({"done": True, "given": model.today(), "artifact": artifact or part.get("artifact"), "note": note})

    if step["band"] != "finished" or not any(_asked_again(p) for p in step["people"]):
        _refresh_step(project, step)  # a step closed without someone asked again stays closed
    if step["band"] == "finished":
        _move_on(project, run)
    _sync_run(run)
    project.save()
    on = [run_id] + ([artifact] if artifact else [])
    project.log(who, f"gave {part['asked']}" + ("" if person == who else f" for {person}"), on, why)
    return run


def _lead_steps(project, run):
    """Ids of the run's steps that its journey gives to the lead (a person step with no ref, or ref starter)."""
    definition = processes(project).get(run["process"], {})
    return {d["id"] for d in definition.get("steps", [])
            if (d.get("who") or {}).get("kind") == "person" and (d.get("who") or {}).get("ref") in (None, "starter")}


def hand_over(project, run, old_lead, new_lead):
    """Move the lead's own unfinished steps from the old lead (or the starter) to the new one.

    Parts already given stay as they were, and so does one its person was asked to give again. A part the new
    lead already holds is not doubled: the moved part is dropped. Returns (moved, still_owed): the names of the
    steps changed, and of the unfinished steps where the old lead still owes a part (someone asked them by
    name). Neither saves nor logs: the caller does.
    """
    lead_steps = _lead_steps(project, run)
    leaving = {old_lead, run.get("started_by")}
    moved, still_owed = [], []
    for step in run["steps"]:
        if step["band"] == "finished":
            continue
        if step["id"] in lead_steps:
            changed = False
            has_new = any(p["person"] == new_lead for p in step["people"])
            kept = []
            for part in step["people"]:
                if part["person"] in leaving and part["person"] != new_lead and not part.get("done") \
                        and not _asked_again(part):
                    changed = True
                    if has_new:
                        continue
                    part["person"] = new_lead
                    has_new = True
                kept.append(part)
            if changed:
                step["people"] = kept
                moved.append(step["name"])
                if step["band"] in ("active", "waiting"):
                    _refresh_step(project, step)
                    if step["band"] == "finished" and run.get("step") == step["id"]:
                        _move_on(project, run)  # the new lead had already given their part
        if any(p["person"] == old_lead and not p.get("done") for p in step["people"]):
            still_owed.append(step["name"])
    _sync_run(run)
    return moved, still_owed


def _move_on(project, run):
    """Point the run at its first unfinished step, opening it when it had not started."""
    nxt = next((s for s in run["steps"] if s["band"] != "finished"), None)
    if nxt is not None:
        run["step"] = nxt["id"]
        if nxt["band"] == "not started":
            _refresh_step(project, nxt)


def _is_personal(project, run, step_id):
    definition = processes(project).get(run["process"], {})
    for step in definition.get("steps", []):
        if step["id"] == step_id:
            return (step.get("who") or {}).get("kind") == "person"
    return False

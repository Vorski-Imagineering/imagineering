"""Flows inside flows, and the lines between them.

A flow has at most one parent; that makes the tree. Lines between flows in different branches are kept in the
run's `links`, on the flow they start from:

    waits-for   can't go on until the other flow is finished, or has got past a named step. The only one that
                holds work back.
    hands-to    gives something to the other flow once both are going (what, in `what`)
    came-from   found while working on the other flow

A step of a journey can be handed to the flows inside it: {"complete": {"when": "flows", "reach": "agree"}} can
only be given once every flow inside that step has finished its own step "agree" (with no reach: is finished).
Whether something is ready or held back is worked out here each time and never written down.

The kinds of line, and keeping the one that blocks apart from those that only inform, are adapted from Beads
(https://github.com/gastownhall/beads, MIT licence, (c) 2025 Beads Contributors), as an idea; no code is copied.
"""

from . import model
from .project import Refused

KINDS = ("waits-for", "hands-to", "came-from")


def _runs(project):
    return {r["id"]: r for r in project.runs}


def ancestors(runs_by_id, run_id):
    """Ids of the flows above this one, nearest first; stops where a circle closes."""
    seen, here = [], (runs_by_id.get(run_id) or {}).get("parent")
    while here and here not in seen:
        seen.append(here)
        here = (runs_by_id.get(here) or {}).get("parent")
    return seen


def require_step(run, step_id):
    if step_id not in [s.get("id") for s in run.get("steps") or []]:
        raise Refused(f"{run['id']} has no step {step_id!r}. Its steps: "
                      + ", ".join(s["id"] for s in run.get("steps") or []) + ".")


def move(project, run, parent_id, step=None):
    """Put a flow inside another (or, with no parent, at the top): both lists of children stay right."""
    runs_by_id = _runs(project)
    if parent_id:
        parent = project.require(parent_id, "run")
        if parent_id == run["id"] or run["id"] in ancestors(runs_by_id, parent_id):
            raise Refused(f"{parent_id} is inside {run['id']} already, so {run['id']} can't go inside it.")
        if step:
            require_step(parent, step)
    elif step:
        raise Refused("a step needs a parent flow too")
    for other in project.runs:
        if run["id"] in (other.get("children") or []) and other["id"] != parent_id:
            other["children"] = [c for c in other["children"] if c != run["id"]]
    run["parent"] = parent_id
    run.pop("in_step", None)
    if parent_id:
        if run["id"] not in parent.setdefault("children", []):
            parent["children"].append(run["id"])
        if step:
            run["in_step"] = step


def connect(project, run, kind, to_id, what=None, step=None):
    """Draw a line from a flow to another. The same line drawn again only changes its words."""
    if kind not in KINDS:
        raise Refused(f"a line is one of: {', '.join(KINDS)}")
    other = project.require(to_id, "run")
    if to_id == run["id"]:
        raise Refused("A flow can't be connected to itself.")
    if step:
        if kind != "waits-for":
            raise Refused("only waits-for takes a step of the other flow")
        require_step(other, step)
    if kind == "waits-for" and run["id"] in _waits_on(project, to_id):
        raise Refused(f"{to_id} already waits for {run['id']}: each would hold the other back for good.")
    line = {"kind": kind, "to": to_id}
    if step:
        line["step"] = step
    if what:
        line["what"] = what
    links = [l for l in run.get("links") or [] if (l.get("kind"), l.get("to")) != (kind, to_id)]
    run["links"] = links + [line]
    return line


def disconnect(run, kind, to_id):
    links = run.get("links") or []
    left = [l for l in links if (l.get("kind"), l.get("to")) != (kind, to_id)]
    if len(left) == len(links):
        raise Refused(f"{run['id']} has no {kind} line to {to_id}.")
    if left:
        run["links"] = left
    else:
        run.pop("links", None)


def _waits_on(project, run_id):
    """Every flow this one waits for, directly or through others."""
    runs_by_id, seen, todo = _runs(project), set(), [run_id]
    while todo:
        for line in (runs_by_id.get(todo.pop()) or {}).get("links") or []:
            if line.get("kind") == "waits-for" and line.get("to") not in seen:
                seen.add(line["to"])
                todo.append(line["to"])
    return seen


def passed(run, step_id=None):
    """Has this flow got past the step (or, with none named, is it finished)?"""
    if run is None:
        return False
    if run.get("band") == "finished" and not step_id:
        return True
    if step_id:
        return any(s.get("id") == step_id and s.get("band") == "finished" for s in run.get("steps") or [])
    return False


def held_by(project, run):
    """The flows this one waits for that haven't got there yet."""
    runs_by_id = _runs(project)
    return [runs_by_id.get(l["to"], {"id": l["to"], "title": l["to"]}) for l in run.get("links") or []
            if l.get("kind") == "waits-for" and not passed(runs_by_id.get(l["to"]), l.get("step"))]


def inside(project, run, step_id=None):
    """The flows directly inside a flow, or inside one step of it."""
    return [r for r in project.runs if r.get("parent") == run["id"]
            and (step_id is None or r.get("in_step") == step_id)]


def step_held_by(project, run, step):
    """For a step handed to the flows inside it: those that haven't got far enough."""
    complete = step.get("complete") or {}
    if complete.get("when") != "flows":
        return []
    return [r for r in inside(project, run, step["id"]) if not passed(r, complete.get("reach"))]


def step_ready(project, run, step):
    """(can it be given now, why not). A step with nothing inside it yet isn't ready either."""
    if (step.get("complete") or {}).get("when") != "flows":
        return True, None
    if not inside(project, run, step["id"]):
        return False, f"{step['name']!r} is done by the flows inside it, and there are none yet"
    late = step_held_by(project, run, step)
    if late:
        return False, f"{step['name']!r} waits for " + ", ".join(r["title"] for r in late)
    return True, None


def problems(runs):
    """(run id, message) for every place the tree or its lines don't hold together."""
    out, runs_by_id = [], {r.get("id"): r for r in runs}
    for run in runs:
        rid, parent = run.get("id"), runs_by_id.get(run.get("parent"))
        if rid in ancestors(runs_by_id, rid):
            out.append((rid, "is inside itself, further down: holon.py move it somewhere else"))
        if parent is not None and rid not in (parent.get("children") or []):
            out.append((rid, f"is inside {parent['id']}, which doesn't list it: holon.py move {rid} --into {parent['id']}"))
        for child_id in run.get("children") or []:
            child = runs_by_id.get(child_id)
            if child is not None and child.get("parent") != rid:
                out.append((rid, f"lists {child_id}, which is inside {child.get('parent') or 'no flow'}: "
                                 f"holon.py move {child_id} --into " + (child.get("parent") or rid)))
        step = run.get("in_step")
        if step and (parent is None or step not in [s.get("id") for s in parent.get("steps") or []]):
            out.append((rid, f"is in step {step!r}, which its parent doesn't have"))
        for line in run.get("links") or []:
            if line.get("kind") not in KINDS:
                out.append((rid, f"has a line of kind {line.get('kind')!r}; it should be one of {', '.join(KINDS)}"))
            if line.get("to") not in runs_by_id:
                out.append((rid, f"{line.get('kind')} {line.get('to')}, which doesn't exist"))
    return out


def lines(project, run_id=None, depth=0, journeys=None):
    """The tree in words, two spaces for each level."""
    from . import runs  # here, because runs.py uses this module
    out, journeys = [], runs.processes(project) if journeys is None else journeys
    tops = [project.require(run_id, "run")] if run_id else \
        [r for r in project.runs if not r.get("parent") or project.get(r["parent"]) is None]
    for run in tops:
        out.append("  " * depth + f"{run['title']}: {where(run, journeys.get(run.get('process'), {}))} [{run['id']}]")
        for child in inside(project, run):
            out += lines(project, child["id"], depth + 1, journeys)
    return out


def step_name(run):
    return next((s["name"] for s in run.get("steps") or [] if s["id"] == run.get("step")), run.get("state"))


def where(run, definition):
    """Where a flow is, in words, as HP.where on the pages: a journey whose steps are named by what is reached
    ("names": "reached") isn't at "Agreed" until that step is finished."""
    if (run.get("stand") or {}).get("replaced"):
        return "replaced"
    if run.get("band") == "finished":
        return "finished"
    step = next((s for s in definition.get("steps") or [] if s.get("id") == run.get("step")), {})
    if definition.get("names") != "reached" or step.get("stays"):
        return step_name(run)
    done = [s["name"] for s in run["steps"][:[s["id"] for s in run["steps"]].index(run["step"])] if s["band"] == "finished"]
    return f"{done[-1] if done else 'not begun'}, next: {step_name(run).lower()}"


def go_back(run, step_id, why):
    """Send a flow back to a step: that step and every later one is to be done again. What people gave before is
    returned (for the log), and the round is counted on the flow."""
    require_step(run, step_id)
    ids = [s["id"] for s in run["steps"]]
    again = run["steps"][ids.index(step_id):]
    if again[0]["band"] != "finished":
        raise Refused(f"{run['id']} hasn't finished {step_id!r}, so there is nothing to go back over.")
    before = {}
    for step in again:
        if step["band"] == "not started" and not any(p.get("given") for p in step.get("people") or []):
            continue
        before[step["id"]] = [{k: step.get(k) for k in ("state", "band")} | {"people": [dict(p) for p in step["people"]]},
                              {"state": "not started", "band": "not started"}]
        step["state"], step["band"] = "not started", "not started"
        for part in step["people"]:
            part.update({"done": False, "given": None, "artifact": None, "note": None, "due": None})
    run.setdefault("rounds", []).append({"on": model.today(), "back_to": step_id, "why": why})
    return before

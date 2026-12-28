"""Borders between flows: one thing that has to be somebody's, and whether both sides say so.

A line (tree.py) says that one flow gives something to another. A border says how settled that is, as someone found
by reading both sides: both agree, only one side says it, both claim it, or nobody has it.
"""

from . import artifacts, model
from .project import Refused

TYPE = "border"
STATES = {"both": "finished", "one": "waiting", "twice": "waiting", "nobody": "waiting", "unchecked": "not started"}


def say(project, what, one, other, state, note=None, slug=None):
    """Write down a border, or change the one between the same two flows with the same words. Returns (record, change);
    change is None for a new one."""
    if state not in STATES:
        raise Refused("a border is one of: " + ", ".join(STATES))
    if one == other:
        raise Refused("a border is between two flows")
    flows = [project.require(i, "run") for i in (one, other)]
    for record in project.artifacts.get(TYPE, []):
        if record["title"] == what and set(record.get("between") or []) == {one, other}:
            wanted = {"state": state, "band": STATES[state], "body": record.get("body") if note is None else note or None}
            change = {k: [record.get(k), v] for k, v in wanted.items() if record.get(k) != v}
            record.update(wanted, updated=model.today())
            return record, change
    record, _ = artifacts.create(project, TYPE, what, slug=slug, state=state, band=STATES[state], run_id=one,
                                 step=flows[0].get("step"), run_role="uses",
                                 extra={"between": [one, other], "body": note or None})
    record["runs"].append({"run": other, "step": flows[1].get("step"), "role": "uses"})
    flows[1].setdefault("artifacts", []).append(record["id"])
    return record, None


def problems(record, runs_by_id):
    if record.get("type") != TYPE:
        return []
    out, between = [], record.get("between")
    if record.get("state") not in STATES:
        out.append(f"a border's state {record.get('state')!r} should be one of " + ", ".join(STATES))
    if not isinstance(between, list) or len(between) != 2 or between[0] == between[1]:
        out.append("a border is between two flows")
    else:
        out += [f"is a border of {i}, which doesn't exist" for i in between if i not in runs_by_id]
    return out

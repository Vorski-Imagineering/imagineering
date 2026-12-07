"""Decisions: where each stands (agreed, proposed, superseded), what a new one replaces, and where it came from.

A decision's state is its status. A changed decision is a new record whose `replaces` names the decision(s) it
supersedes; once the new one is agreed, the old ones are marked superseded (by holon.py, with the change logged).
`source` points at what the decision came from when no flow made it: a record id (meeting notes, a document),
a file in the repository or a web address.
"""

from . import model

TYPE = "decision"


def replaced_ids(record):
    """The ids a decision replaces: `replaces` may be one id or a list of them."""
    value = record.get("replaces")
    if value in (None, ""):
        return []
    return [value] if isinstance(value, str) else list(value) if isinstance(value, list) else [value]


def settle_band(record, given):
    """Fill in the band that goes with a decision's state, unless the band was given."""
    if record.get("type") == TYPE and not given and record.get("state") in model.DECISION_STATES:
        record["band"] = model.DECISION_STATES[record["state"]]


def problems(project, record):
    """Why this record can't be written as it stands (plain words): its dates and, for a decision, its state,
    what it replaces and its source. An empty list when all is well."""
    out = []
    for field in model.DATE_FIELDS:
        value = record.get(field)
        if value is not None and not (isinstance(value, str) and model.DATE_RE.match(value)):
            out.append(f"{field} should be a date like 2026-11-29, not {value!r}")
    if record.get("type") != TYPE:
        if record.get("replaces") is not None:
            out.append("only a decision can replace another decision")
        return out
    state = record.get("state")
    if state not in model.DECISION_STATES:
        out.append(f"a decision's state is one of {', '.join(model.DECISION_STATES)}, not {state!r}")
    for ref in replaced_ids(record):
        if ref == record.get("id"):
            out.append("a decision can't replace itself")
        elif not isinstance(ref, str) or project.get(ref) is None:
            out.append(f"replaces {ref!r}, which isn't in this project")
        elif project.get(ref).get("type") != TYPE:
            out.append(f"replaces {ref}, which is not a decision")
    source = record.get("source")
    if isinstance(source, str) and model.ID_RE.match(source) and project.get(source) is None:
        out.append(f"source {source} isn't in this project")
    return out


def supersede(project, record):
    """Once a decision is agreed, mark the decisions it replaces as superseded. Returns {id: change} made."""
    changes = {}
    if record.get("type") != TYPE or record.get("state") != "agreed":
        return changes
    for ref in replaced_ids(record):
        old = project.get(ref)
        if old is None or old.get("type") != TYPE:
            continue
        wanted = {"state": "superseded", "band": model.DECISION_STATES["superseded"]}
        change = {k: [old.get(k), v] for k, v in wanted.items() if old.get(k) != v}
        if change:
            old.update(wanted)
            if "updated" in old:
                old["updated"] = model.today()
            changes[ref] = change
    return changes

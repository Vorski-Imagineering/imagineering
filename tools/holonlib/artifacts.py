"""Making a new artifact record: the one place `add artifact` and `grow` both go through."""

from __future__ import annotations

from . import decisions, model
from .project import Refused


def create(project, type_id, title, slug=None, state=None, band=None, extra=None, run_id=None, step=None,
           run_role=None):
    """Build a new artifact, check it and add it to the project in memory. The caller saves and logs.
    Returns (record, ids of decisions it superseded). `extra` is {field: value} set on the record."""
    model.slugify(type_id)
    run = project.require(run_id, "run") if run_id else None
    if run is not None and not step:
        raise Refused("a run needs a step too")
    today = model.today()
    default_state = "proposed" if type_id == decisions.TYPE else "drafted"
    record = {"id": project.new_id(type_id, title, slug), "type": type_id, "title": title,
              "state": state or default_state, "band": band or "active", "files": [], "runs": [],
              "evidence": None, "approved": None, "created": today, "updated": today}
    if record["band"] not in model.BANDS:
        raise Refused(f"band must be one of: {', '.join(model.BANDS)}")
    extra = extra or {}
    for key in ("id", "created", "type"):
        if key in extra:
            raise Refused(f"{key} is set by holon.py and can't be given")
    record.update(extra)
    decisions.settle_band(record, given=band is not None or "band" in extra)
    refused = decisions.problems(project, record)
    if refused:
        raise Refused("; ".join(refused))
    if run is not None:
        record["runs"].append({"run": run["id"], "step": step, "role": run_role})
        run.setdefault("artifacts", []).append(record["id"])
    project.add_artifact(record)
    superseded = decisions.supersede(project, record)
    return record, superseded

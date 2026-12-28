"""Check a project's data: the files' format and layout, ids, states and bands, references, and the
process definitions. Reports problems in plain words; changes nothing (except check --fix, which
only rewrites the layout)."""

import copy
from collections import Counter, namedtuple
from pathlib import Path

from . import borders, datafile, decisions, layout, model, questions, standing, subprojects, timelog, tree
from .project import tidy_run

Problem = namedtuple("Problem", "file line id message")
PERSON_RE = model.re.compile(rf"^{model.PART}$")


def data_files(root):
    """(relative path, order, compact, tidy) for every data file in the project."""
    root = Path(root)
    holon, runs, people, actions = (layout.holon(root), layout.runs(root), layout.people(root), layout.actions(root))
    files = [(holon, model.ORDER["holon"], False, None), (runs, model.ORDER["run"], False, tidy_run),
             (people, model.ORDER["person"], False, None), (actions, model.ORDER["action"], True, None)]
    for path in sorted((root / layout.artifacts(root)).glob("*/records.js")):
        files.append((path.relative_to(root), model.ORDER["artifact"], False, None))
    files += [(rel, order, True, None) for rel, order in timelog.data_files(root)]
    return files


def _canonical(name, records, order, compact, tidy):
    records = copy.deepcopy(records)
    if tidy:
        records = [tidy(r) for r in records]
    return datafile.dumps(name, records, order=order, compact=compact)


def _load(root, problems):
    loaded = {}
    files = data_files(root)
    required = {rel for rel, _, _, _ in files[:4]}
    for rel, order, compact, tidy in files:
        path = Path(root) / rel
        if not path.exists():
            if rel in required:
                problems.append(Problem(str(rel), None, None, "missing; run holon.py init"))
            continue
        try:
            name, records = datafile.read(path)
        except datafile.DataFileError as error:
            problems.append(Problem(str(rel), error.line, None, error.message))
            continue
        if path.read_text(encoding="utf-8") != _canonical(name, records, order, compact, tidy):
            problems.append(Problem(str(rel), None, None,
                                    "not in holon.py layout (edited by hand?); run holon.py check --fix"))
        loaded[str(rel)] = (name, records)
    return loaded


def check_process(definition, where):
    problems = []
    pid = definition.get("id", "?")
    seen = Counter(s.get("id") for s in definition.get("steps") or [])
    for step_id, count in seen.items():
        if count > 1:
            problems.append(Problem(where, None, pid, f"step id {step_id!r} is used twice"))
    for step in definition.get("steps") or []:
        kind = (step.get("who") or {}).get("kind")
        if kind not in model.WHO_KINDS:
            problems.append(Problem(where, None, pid, f"step {step.get('id')!r}: who.kind {kind!r} should be one of "
                                                      + ", ".join(model.WHO_KINDS)))
        when = (step.get("complete") or {}).get("when", "all")
        if not (when in ("all", "any", "flows") or (isinstance(when, int) and not isinstance(when, bool) and when > 0)):
            problems.append(Problem(where, None, pid,
                                    f"step {step.get('id')!r}: complete.when {when!r} should be all, any, flows or a number"))
    return problems


def check(root):
    root = Path(root)
    problems = []
    holon, runs_path, people_path = layout.holon(root), layout.runs(root), layout.people(root)
    loaded = _load(root, problems)
    if any(p.line is not None for p in problems) or str(holon) not in loaded or not loaded[str(holon)][1]:
        return problems  # a file that can't be read comes first; references are checked once it reads
    short = loaded[str(holon)][1][0].get("short")
    runs = loaded.get(str(runs_path), (None, []))[1]
    people = loaded.get(str(people_path), (None, []))[1]
    artifacts = []
    for rel, (_, records) in loaded.items():
        if "/artifacts/" in "/" + rel.replace("\\", "/"):
            artifacts += [(rel, r) for r in records]

    holon_record = loaded[str(holon)][1][0]
    children = holon_record.get("children")
    if children is not None and not isinstance(children, list):
        problems.append(Problem(str(holon), None, None, "children should be a list of sub-projects"))
    paths = Counter()
    for child in children if isinstance(children, list) else []:
        for problem in subprojects.problems(child):
            problems.append(Problem(str(holon), None, None, "children: " + problem))
        if isinstance(child, dict) and isinstance(child.get("path"), str):
            paths[subprojects.clean_path(child["path"])] += 1
    for path, count in paths.items():
        if count > 1:
            problems.append(Problem(str(holon), None, None, f"children: the sub-project at {path!r} is listed twice"))

    person_ids = {p.get("id") for p in people}
    for person in people:
        if not PERSON_RE.match(str(person.get("id"))):
            problems.append(Problem(str(people_path), None, person.get("id"), "a person's id should be a short name like ana"))
    for pid, count in Counter(p.get("id") for p in people).items():
        if count > 1:
            problems.append(Problem(str(people_path), None, pid, "this id is used twice"))

    def check_id(rel, record):
        record_id = record.get("id")
        try:
            owner, _, _ = model.parse_id(record_id)
        except ValueError as error:
            problems.append(Problem(rel, None, record_id, str(error)))
            return
        if owner != short:
            problems.append(Problem(rel, None, record_id, f"id belongs to {owner!r}, not this project ({short!r})"))

    def check_state(rel, record_id, record, what):
        if not str(record.get("state") or "").strip():
            problems.append(Problem(rel, None, record_id, f"{what} has no state; every record says where it stands"))
        if record.get("band") not in model.BANDS:
            problems.append(Problem(rel, None, record_id,
                                    f"{what} band {record.get('band')!r} should be one of " + ", ".join(model.BANDS)))

    all_ids = [r.get("id") for r in runs] + [r.get("id") for _, r in artifacts]
    for record_id, count in Counter(all_ids).items():
        if count > 1:
            problems.append(Problem("", None, record_id, "this id is used twice"))
    known = set(all_ids) | person_ids

    def need(rel, record_id, ref, what):
        if ref and ref not in known:
            problems.append(Problem(rel, None, record_id, f"{what} {ref} doesn't exist"))

    rel = str(runs_path)
    for run in runs:
        rid = run.get("id")
        check_id(rel, run)
        check_state(rel, rid, run, "the run")
        need(rel, rid, run.get("started_by"), "person")
        need(rel, rid, run.get("responsible"), "lead (responsible)")
        for person in run.get("participants") or []:
            need(rel, rid, person, "participant")
        for ref in run.get("artifacts") or []:
            need(rel, rid, ref, "artifact")
        need(rel, rid, run.get("parent"), "parent run")
        for ref in run.get("children") or []:
            need(rel, rid, ref, "child run")
        for step in run.get("steps") or []:
            what = f"step {step.get('id')!r}"
            check_state(rel, rid, step, what)
            owed = [p for p in step.get("people") or [] if not p.get("done")]
            for part in step.get("people") or []:
                need(rel, rid, part.get("person"), f"{what}: person")
                need(rel, rid, part.get("artifact"), f"{what}: artifact")
            if step.get("band") == "waiting" and not owed:
                problems.append(Problem(rel, None, rid, f"{what} is waiting, but on no one: say on whom, or move it on"))

        for message in standing.problems(run, known):
            problems.append(Problem(rel, None, rid, message))

    for rid, message in tree.problems(runs):
        problems.append(Problem(rel, None, rid, message))

    by_id = {r.get("id"): r for _, r in artifacts}

    def check_decision(rel, record):
        out, aid, state = [], record.get("id"), record.get("state")
        if state not in model.DECISION_STATES:
            out.append(Problem(rel, None, aid, f"a decision's state {state!r} should be one of "
                                               + ", ".join(model.DECISION_STATES)
                                               + " (holon.py set <id> state=agreed)"))
        elif (record.get("band") == "finished") != (state != "proposed"):
            wanted = "finished" if state != "proposed" else "active or waiting"
            out.append(Problem(rel, None, aid, f"a decision that is {state} should be {wanted}, "
                                               f"not {record.get('band')!r}"))
        by = record.get("by")
        for person in ([by] if isinstance(by, str) else by if isinstance(by, list) else []):
            need(rel, aid, person, "person (by)")
        for ref in decisions.replaced_ids(record):
            replaced = by_id.get(ref)
            if ref == aid:
                out.append(Problem(rel, None, aid, "a decision can't replace itself"))
            elif replaced is None:
                out.append(Problem(rel, None, aid, f"replaces {ref!r}, which doesn't exist"))
            elif replaced.get("type") != decisions.TYPE:
                out.append(Problem(rel, None, aid, f"replaces {ref}, which is not a decision"))
            elif state == "agreed" and replaced.get("state") != "superseded":
                out.append(Problem(rel, None, aid, f"replaces {ref}, but that one is still {replaced.get('state')!r}: "
                                                   f"holon.py set {ref} state=superseded"))
        source = record.get("source")
        if isinstance(source, str) and model.ID_RE.match(source):
            need(rel, aid, source, "source")
        elif source is not None and not (isinstance(source, str) and source.strip()):
            out.append(Problem(rel, None, aid, "source should be a record id, a file in the repository or a web address"))
        return out

    for rel, record in artifacts:
        aid = record.get("id")
        check_id(rel, record)
        check_state(rel, aid, record, "the artifact")
        for link in record.get("runs") or []:
            need(rel, aid, link.get("run"), "run")
            if link.get("role") is not None and link.get("role") not in model.LINK_ROLES:
                problems.append(Problem(rel, None, aid, f"link role {link.get('role')!r} should be one of "
                                                        + ", ".join(model.LINK_ROLES)))
        if record.get("readers") is not None and not isinstance(record.get("readers"), list):
            problems.append(Problem(rel, None, aid, "readers should be a list, like [\"advisors\", \"ana\"]"))
        if record.get("evidence") not in model.EVIDENCE + (None,):
            problems.append(Problem(rel, None, aid, f"evidence {record.get('evidence')!r} should be one of "
                                                    + ", ".join(model.EVIDENCE)))
        for message in questions.problems(record, known, {r.get("id"): r for r in runs}) + \
                borders.problems(record, {r.get("id"): r for r in runs}):
            problems.append(Problem(rel, None, aid, message))
        for field in model.DATE_FIELDS:
            value = record.get(field)
            if value is not None and not (isinstance(value, str) and model.DATE_RE.match(value)):
                problems.append(Problem(rel, None, aid, f"{field} should be a date like 2026-11-29, not {value!r}"))
        if record.get("type") == decisions.TYPE:
            problems += check_decision(rel, record)
        elif record.get("replaces") is not None:
            problems.append(Problem(rel, None, aid, "only a decision can replace another decision"))

    for rel, record_id, message in timelog.check_problems(root, person_ids):
        problems.append(Problem(rel, None, record_id, message))

    for where in (Path(".imagineering") / "catalogue.js",):
        try:
            _, entries = datafile.read(root / where)
        except datafile.DataFileError as error:
            problems.append(Problem(str(where), error.line, None, error.message))
            continue
        for entry in entries:
            if entry.get("kind") == "process":
                problems += check_process(entry, str(where))
    definitions = root / layout.project_definitions(root)
    for path in sorted((definitions / "processes").glob("*/process.js")):
        try:
            _, entries = datafile.read(path)
        except datafile.DataFileError as error:
            problems.append(Problem(str(path.relative_to(root)), error.line, None, error.message))
            continue
        for entry in entries:
            problems += check_process(entry, str(path.relative_to(root)))
    return problems


def fix_layout(root):
    """Rewrite every readable data file in the fixed layout. Returns the files changed."""
    changed = []
    for rel, order, compact, tidy in data_files(root):
        path = Path(root) / rel
        if not path.exists():
            continue
        try:
            name, records = datafile.read(path)
        except datafile.DataFileError:
            continue
        text = _canonical(name, records, order, compact, tidy)
        if path.read_text(encoding="utf-8") != text:
            path.write_text(text, encoding="utf-8")
            changed.append(str(rel))
    return changed

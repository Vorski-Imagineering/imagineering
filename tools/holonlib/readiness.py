"""Is a State of the Nation flow ready for its workshop? `holon.py sotn-ready <run id>`. Reads only.

It looks at what the workshop stands on, in the flow's folder (where its report or theme map is recorded,
else `<documents folder>/<run slug>/`) and its record:

- **answers**: who has given their answers in the Reflect step, and who still owes them, or the lead's
  recorded choice to go on without them;
- **theme map**: it holds the record's points (written in step 1), and the answers once they are in;
- **report**: report.html exists, and whether it is v0 (sections from the record, the rest still to write)
  or v1 (every section written);
- **workshop page**: the page plan-workshop built from the journey's workshop kind is recorded on the flow,
  filled, carries the five questions word for word, takes the project's theme, refreshes itself and is
  approved by the lead (the checks of `workshop-ready`, workshopready.py).

The workshop goes through everyone's answers question by question, then where report v1 stands, then
endorsement. Without report v1 there is nothing to show on its report slide, and without an approved page
there is no workshop: it says what to do first, in order.
"""

import re
from pathlib import Path

from . import directory, docfolder, workshopready

PLACEHOLDER = re.compile(r"\{\{[^{}\n]{0,200}\}\}")
SECTION = re.compile(r'<section class="report-section" id="([a-z0-9-]+)"[^>]*>(.*?)</section>', re.S)
TEMPLATE_ROW = re.compile(r"\[a plain phrase\]")


def theme_rows(text):
    """The Who cell of every row in the map's theme tables (headed "| Theme |"), template rows left out."""
    rows, in_table = [], False
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")] if line.lstrip().startswith("|") else None
        if cells is None:
            in_table = False
        elif cells[0] == "Theme":
            in_table = True
        elif in_table and not set(cells[0]) <= set("-: ") and not TEMPLATE_ROW.search(line) and len(cells) > 1:
            rows.append(cells[1])
    return rows


def voices(who):
    """The people named in a Who cell, outside the record's own (where, when; who) citation."""
    bare = who
    while re.search(r"\([^()]*\)", bare):
        bare = re.sub(r"\([^()]*\)", "", bare)
    bare = re.sub(r"\brecord\b", "", bare, flags=re.I)
    return [n.strip() for n in re.split(r"[,;/&]| and ", bare) if n.strip() and n.strip() not in ("—", "-")]


FLOW_FILES = ("report.html", "theme-map.md", "baseline.md")


def folder_for(project, run):
    """The flow's folder: where its report (or theme map, or baseline) is recorded, else the default,
    <documents folder>/<run slug>/ (docfolder.py)."""
    recorded = {}
    for _, record in project.records():
        if any((link.get("run") if isinstance(link, dict) else link) == run["id"] for link in record.get("runs") or []):
            for rel in directory.paths(record):
                recorded.setdefault(Path(rel).name, rel)
    for name in FLOW_FILES:
        if name in recorded:
            return project.root / Path(recorded[name]).parent
    slug = run["id"].split("/", 1)[1]
    try:
        return project.root / docfolder.flow_folder(project.root, slug)
    except docfolder.Refused:
        return project.root / "Documents" / slug


def _name(project, person_id):
    person = project.get(person_id)
    return person["name"] if person else person_id


def check(project, run_id):
    run = project.require(run_id, "run")
    folder = folder_for(project, run)
    rel = folder.relative_to(project.root)
    results, next_steps = {}, []

    # Answers.
    reflect = next((s for s in run.get("steps") or [] if s.get("id") == "reflect"), None)
    if reflect is None:
        results["answers"] = {"ok": False, "lines": [f"{run['id']} has no Reflect step: is it a State of the "
                                                     f"Nation flow?"]}
        answered, owed = [], []
    else:
        parts = reflect.get("people") or []
        answered = [_name(project, p["person"]) for p in parts if p.get("done")]
        owed = [_name(project, p["person"]) for p in parts if not p.get("done")]
        went_on = reflect.get("band") == "finished" and owed
        lines = [f"{len(answered)} of {len(parts)} have answered" + (f": {', '.join(answered)}" if answered else "")]
        if owed:
            lines.append(f"still owed by {', '.join(owed)}"
                         + (f"; the lead chose to go on ({reflect.get('state')})" if went_on else ""))
        results["answers"] = {"ok": not owed or bool(went_on), "lines": lines}
        if owed and not went_on:
            next_steps.append(
                f"Answers are missing from {', '.join(owed)}. The lead chooses: wait; interview them today (the "
                f"same answer prompt, 15 minutes); open the workshop with a round of the five questions and draft "
                f"during a short break; or go on and say whose view is missing. Record the choice: holon step "
                f"{run['id']} reflect --band finished --state \"<the choice>\" --why \"<lead>'s call\".")

    # Theme map.
    tmap = folder / "theme-map.md"
    if not tmap.is_file():
        results["theme map"] = {"ok": False, "lines": [f"no {rel}/theme-map.md"]}
        next_steps.append("Write the theme map: the record's points first (step 1 of the state-of-the-nation "
                          "skill), then the answers (step 3).")
    else:
        text = tmap.read_text(encoding="utf-8", errors="replace")
        rows = theme_rows(text)
        record = sum(1 for who in rows if re.search(r"\brecord\b", who, re.I))
        heard = [v.lower() for who in rows for v in voices(who)]
        people = sum(1 for who in rows if voices(who))
        lines = [f"{len(rows)} themes: {record} hold the record's points, {people} the answers"]
        missing_in_map = [n for n in answered
                          if not any(n.lower() == v or n.split()[0].lower() == v.split()[0] for v in heard)]
        if missing_in_map:
            lines.append(f"answers not yet in the map: {', '.join(missing_in_map)}")
        ok = record > 0 and not missing_in_map
        results["theme map"] = {"ok": ok, "lines": lines}
        if record == 0:
            next_steps.append("The theme map has none of the record's points: research first (step 1), so the "
                              "synthesis only has to add the answers.")
        elif missing_in_map:
            next_steps.append("Add the answers to the theme map and re-sort it (step 3, passes 1 and 2).")

    # Report.
    report = folder / "report.html"
    version = None
    if not report.is_file():
        results["report"] = {"ok": False, "lines": [f"no {rel}/report.html"]}
        next_steps.append("Write the report: v0 from the record while people answer (step 1), v1 once the answers "
                          "are in (step 3). The workshop's report slide shows it.")
    else:
        html = report.read_text(encoding="utf-8", errors="replace")
        sections = SECTION.findall(html)
        unwritten = [sid for sid, body in sections if PLACEHOLDER.search(re.sub(r"<aside.*?</aside>", "", body,
                                                                                flags=re.S))]
        written = len(sections) - len(unwritten)
        version = "v1" if sections and not unwritten else ("v0" if written else "empty")
        lines = [f"{written} of {len(sections)} sections written ({version})"]
        if unwritten:
            lines.append(f"still to write: {', '.join(unwritten)}")
        results["report"] = {"ok": version == "v1", "lines": lines}
        if version != "v1":
            next_steps.append("Finish report v1 before the workshop (step 3), so its report slide has a written "
                              "report to show.")

    # The workshop page, from plan-workshop.
    ws = workshopready.check(project, run["id"])
    lines = []
    for name, outcome in ws["checks"].items():
        lines += [f"{name}: {line}" for line in outcome["lines"]]
    results["workshop page"] = {"ok": ws["ok"], "lines": lines}
    if not ws["ok"]:
        next_steps += ws["next"]

    ok = all(c["ok"] for c in results.values())
    return {"run": run["id"], "folder": str(rel), "checks": results, "ok": ok, "version": version,
            "next": next_steps}


def report_lines(result):
    lines = [f"Ready for the workshop? {result['run']} ({result['folder']}):"]
    for name, outcome in result["checks"].items():
        lines.append(f"{'PASS' if outcome['ok'] else 'TODO'}  {name}")
        lines += ["      " + l for l in outcome["lines"]]
    if result["ok"]:
        lines.append("Ready: run the workshop on the approved page (run-workshop).")
    else:
        lines.append("Not ready yet. In order:")
        lines += [f"  {n}. {s}" for n, s in enumerate(result["next"], 1)]
    return lines

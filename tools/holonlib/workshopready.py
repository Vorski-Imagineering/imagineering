"""Is a flow's workshop page ready for the room? `holon.py workshop-ready <run id>`. Reads only.

Every workshop, of every kind, is prepared with plan-workshop and held with run-workshop, which runs this
first and doesn't start on a page that fails it. It looks at the workshop record on the flow and its page:

- **page**: a workshop record on the flow, and its page file;
- **filled**: nothing of the template's left to fill ({{...}}), and none of its guidance showing on screen
  (a comment that contains another comment's opening ends early and spills its text onto the page);
- **questions**: every question of the flow's questionnaire (or its parent's) is on the page word for word;
- **theme**: the page links the project's theme, so it takes the project's look;
- **live**: the page still reloads itself, so edits show on the shared screen;
- **approved**: the lead approved the page (`approved` on its record, set by plan-workshop's last stage),
  and in the Workshop journey the `prepare` step is given.
"""

import html as htmllib
import re
from pathlib import Path

from . import directory, layout, publish

PLACEHOLDER = re.compile(r"\{\{[^{}\n]{0,200}\}\}")
RELOAD = re.compile(r"location\.reload\s*\(")
THEME_LINK = re.compile(r"""<link\b[^>]*\bhref\s*=\s*["']([^"']*theme\.css)["']""", re.I)


def comment_leaks(text):
    """Comments that contain another comment's opening: the inner `-->` ends them early, and the rest of the
    guidance shows on the page. Returns the first words of each."""
    leaks, at = [], 0
    while True:
        start = text.find("<!--", at)
        if start < 0:
            return leaks
        end = text.find("-->", start + 4)
        if end < 0:
            leaks.append(text[start + 4:start + 60].strip())
            return leaks
        if "<!--" in text[start + 4:end]:
            leaks.append(" ".join(text[start + 4:start + 60].split()))
        at = end + 3


def normalise(text):
    return publish.normalise(htmllib.unescape(text))


def workshops(project, run):
    """The workshop records on the flow, newest first, approved ones first."""
    found = []
    for _, record in project.records():
        if record.get("type") != "workshop":
            continue
        if any((link.get("run") if isinstance(link, dict) else link) == run["id"] for link in record.get("runs") or []):
            found.append(record)
    found.sort(key=lambda r: (bool(r.get("approved")), r.get("updated") or "", r.get("created") or ""), reverse=True)
    return found


def questions(project, run):
    """The questions of the flow's questionnaire, else its parent's: [(id, text)]."""
    for run_id in (run["id"], run.get("parent")):
        if not run_id:
            continue
        for _, record in project.records():
            if record.get("type") != "questionnaire" or not record.get("questions"):
                continue
            if any((link.get("run") if isinstance(link, dict) else link) == run_id for link in record.get("runs") or []):
                return [(q.get("id"), q.get("text") or "") for q in record["questions"] if isinstance(q, dict)]
    return []


def page_checks(project, page, wanted_questions=()):
    """The checks on one page file: filled, questions, theme, live. Returns {name: {ok, lines}}."""
    root = project.root
    text = page.read_text(encoding="utf-8", errors="replace")
    visible, _ = publish.page_text(text)
    results = {}

    leaks = comment_leaks(text)
    unfilled = sorted(set(PLACEHOLDER.findall(re.sub(r"<!--.*?-->", " ", text, flags=re.S))))
    lines = []
    if unfilled:
        lines.append(f"{len(unfilled)} left to fill, first: {unfilled[0]}")
    if leaks or "-->" in visible:
        lines.append("guidance shows on the page: a comment holds another comment's opening "
                     f"({leaks[0] if leaks else 'a stray -->'}), so it ends early")
    results["filled"] = {"ok": not lines, "lines": lines or ["every {{...}} filled, no guidance showing"]}

    if wanted_questions:
        on_page = normalise(visible)
        missing = [qid or text[:40] for qid, text in wanted_questions if normalise(text) not in on_page]
        results["questions"] = {
            "ok": not missing,
            "lines": [f"all {len(wanted_questions)} questions word for word"] if not missing else
                     [f"not on the page word for word: {', '.join(missing)} (copy them from the questionnaire "
                      f"record; a rewording needs the lead's yes and goes into the record first)"]}

    link = THEME_LINK.search(text)
    theme = root / layout.theme(root)
    if not link:
        results["theme"] = {"ok": False, "lines": ["the page doesn't link the project's theme: copy the page with "
                                                   "holon template, which links it"]}
    else:
        target = (page.parent / link.group(1)).resolve()
        if target != theme.resolve():
            results["theme"] = {"ok": False, "lines": [f"its theme link ({link.group(1)}) doesn't reach "
                                                       f"{layout.theme(root).as_posix()}: holon template sets it "
                                                       f"for where the page is"]}
        elif not target.is_file():
            results["theme"] = {"ok": False, "lines": [f"the project has no {layout.theme(root).as_posix()} yet: "
                                                       f"holon sync writes the default theme"]}
        else:
            results["theme"] = {"ok": True, "lines": [f"takes the project's theme ({link.group(1)})"]}

    live = bool(RELOAD.search(text))
    results["live"] = {"ok": live, "lines": ["the page refreshes itself, so edits show on the shared screen"
                                             if live else "the reload line is gone: put it back from the "
                                                          "template before the workshop"]}
    return results


def check(project, run_id):
    run = project.require(run_id, "run")
    results, next_steps = {}, []
    found = workshops(project, run)
    record = found[0] if found else None
    page = None
    if record:
        files = directory.paths(record)
        page = project.root / files[0] if files else None
    if not record:
        results["page"] = {"ok": False, "lines": [f"no workshop page recorded on {run['id']}"]}
        next_steps.append("Prepare the workshop with plan-workshop: the kind, the framing, readiness, the questions, "
                          "then the page.")
    elif not page or not page.is_file():
        results["page"] = {"ok": False, "lines": [f"{record['id']}: its page "
                                                  f"{files[0] if files else '(none recorded)'} isn't there"]}
        next_steps.append("Copy the page with holon template, as plan-workshop's page stage says.")
    else:
        rel = page.relative_to(project.root).as_posix()
        results["page"] = {"ok": True, "lines": [f"{record['id']}: {rel}"]}
        checks = page_checks(project, page, questions(project, run))
        results.update(checks)
        if not checks["filled"]["ok"]:
            next_steps.append("Fill the page (plan-workshop's page stage), and keep the template's guidance in its "
                              "comments.")
        if "questions" in checks and not checks["questions"]["ok"]:
            next_steps.append("Bring the questions in word for word from the questionnaire record.")
        if not checks["theme"]["ok"]:
            next_steps.append(f"Copy the page again with holon template so it links the project's theme.")
        if not checks["live"]["ok"]:
            next_steps.append("Put the reload line back at the end of the page.")

    if record:
        approved = record.get("approved")
        lines = [f"approved by {approved}"] if approved else ["not approved yet: no workshop without it"]
        prepare = next((s for s in run.get("steps") or [] if s.get("id") == "prepare"), None)
        given = prepare is None or prepare.get("band") == "finished"
        if approved and not given:
            lines.append("the prepare step isn't given yet")
        results["approved"] = {"ok": bool(approved) and given, "lines": lines}
        if not approved:
            next_steps.append("The lead walks through the page as the room will see it and approves it, one yes per "
                              "item, the evening before (plan-workshop's walkthrough and approval). run-workshop "
                              "doesn't start without it.")
        elif not given:
            next_steps.append(f"Give the prepare step: holon give {run['id']} prepare --artifact {record['id']}.")

    ok = all(c["ok"] for c in results.values())
    return {"run": run["id"], "workshop": record["id"] if record else None,
            "page": page.relative_to(project.root).as_posix() if page and page.is_file() else None,
            "checks": results, "ok": ok, "next": next_steps}


def report_lines(result):
    lines = [f"Ready for the workshop? {result['run']}:"]
    for name, outcome in result["checks"].items():
        lines.append(f"{'PASS' if outcome['ok'] else 'TODO'}  {name}")
        lines += ["      " + l for l in outcome["lines"]]
    if result["ok"]:
        lines.append("Ready: run the workshop on the approved page (run-workshop).")
    else:
        lines.append("Not ready yet. In order:")
        lines += [f"  {n}. {s}" for n, s in enumerate(result["next"], 1)]
    return lines

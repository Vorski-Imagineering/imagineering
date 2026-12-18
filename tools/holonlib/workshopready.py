"""Is a flow's workshop page ready for the room? `holon.py workshop-ready <run id>`. Reads only.

Every workshop, of every kind, is prepared with plan-workshop and held with run-workshop, which runs this
first and doesn't start on a page that fails it. It looks at the workshop record on the flow and its page:

- **page**: a workshop record on the flow, and its page file;
- **filled**: nothing of the template's left to fill ({{...}}), and none of its guidance showing on screen
  (a comment that contains another comment's opening ends early and spills its text onto the page);
- **questions**: every question of the flow's questionnaire (or its parent's) is on the page word for word;
- **theme**: the page links the project's theme, so it takes the project's look;
- **slides**: every question slide is built to be held live in Claude: a Said today slot for each person,
  and steps to check off, each with its icon, speaking order and answer slot, none re-asking the written
  question; every slide with a focusable h2;
  no round cards for the facilitator on screen;
- **review**: a review slide's document is beside the page and doesn't reload itself;
- **design**: the page links the shared workshop design and behaviour in the viewer (workshop.css,
  workshop-live.js), so it looks like every other workshop and takes each improvement; a page with its own
  styles or old round cards is from an older template and is rebuilt from the current one;
- **flow**: every question step says where its answer goes (data-feeds: later slides on the page, or `report`
  for the write-up), and every content slide after the first, but the brief, readback and open questions,
  carries earlier answers back in (ws-carried data-from="<slide>:<step>"), so nothing is asked that feeds
  nothing and the room never has to remember;
- **order**: speaking order: whoever has no written answer on a slide speaks first, and the others' written
  answers wait (data-after) until they have; otherwise the first speaker changes from slide to slide;
- **live**: the page has the shared live script, which draws what `holon workshop` puts on screen, and
  doesn't reload or poll (a reload flickers and loses the place);
- **fit**: with a headless Chrome on the computer, every slide fits a 1440x900 and a 1280x720 screen without
  scrolling;
- **approved**: the lead approved the page (`approved` on its record, set by plan-workshop's last stage),
  and in the Workshop journey the `prepare` step is given.
"""

import html as htmllib
import re
from pathlib import Path

from . import directory, layout, publish

PLACEHOLDER = re.compile(r"\{\{[^{}\n]{0,200}\}\}")
RELOAD = re.compile(r"location\.reload\s*\(")
LIVE = re.compile(r"""<script\b[^>]*\bsrc\s*=\s*["'][^"']*viewer/workshop-live\.js["'][^>]*\bdata-workshop-live\b""")
DESIGN = re.compile(r"""<link\b[^>]*\bhref\s*=\s*["']([^"']*viewer/workshop\.css)["']""")
POLLING = re.compile(r"""setInterval\s*\([^)]*fetch|http-equiv\s*=\s*["']refresh""", re.S)
SCREENS = ((1440, 900), (1280, 720))
SLIDE = re.compile(r"<section\b([^>]*\bworkshop-slide\b[^>]*)>(.*?)</section>", re.S)
SLIDE_ID = re.compile(r"""\bid\s*=\s*["']([^"']+)["']""")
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
    """The checks on one page file: filled, questions, theme, slides, live. Returns {name: {ok, lines}}."""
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

    results["slides"] = slide_check(text)
    review = review_check(page, text)
    if review:
        results["review"] = review

    design = DESIGN.search(text)
    if not design or "<style" in re.sub(r"<!--.*?-->", " ", text, flags=re.S):
        results["design"] = {"ok": False, "lines": [
            "the page carries its own styles instead of the shared workshop design (an older template): rebuild "
            "it from the current one with holon template, and move the content across" if design else
            "the page doesn't link the shared workshop design (viewer/workshop.css): it is from an older "
            "template; rebuild it with holon template and move the content across"]}
    elif not (page.parent / design.group(1)).resolve().is_file():
        results["design"] = {"ok": False, "lines": [f"its design link ({design.group(1)}) reaches no file: "
                                                    f"holon sync puts workshop.css in the viewer"]}
    else:
        results["design"] = {"ok": True, "lines": ["the shared workshop design, coloured by the project's theme"]}

    results["length"] = length_check(text)
    results["flow"] = flow_check(text)
    results["order"] = order_check(text)

    if RELOAD.search(text) or POLLING.search(text):
        results["live"] = {"ok": False, "lines": ["the page reloads or polls itself, which flickers and loses the "
                                                  "place: take that script out and link the shared live script"]}
    elif not LIVE.search(text):
        results["live"] = {"ok": False, "lines": ["the page doesn't link the shared live script "
                                                  "(viewer/workshop-live.js, data-workshop-live): put it back from "
                                                  "the template"]}
    else:
        results["live"] = {"ok": True, "lines": ["held with holon workshop serve, the page draws every change "
                                                 "the moment it is made, with no reload"]}
    fit = fit_check(page)
    if fit:
        results["fit"] = fit
    return results


def _count(cls, body):
    return len(re.findall(r"""class\s*=\s*["'][^"']*\b""" + re.escape(cls) + r"""\b(?![-\w])""", body))


def slide_check(text):
    """Question slides, built to be held live in Claude: the written answers each with a Said today slot, and the
    steps, each with its icon, its speaking order, an answer slot and a check button, none asking the written
    question again. Every slide has a focusable h2, which the slide script moves to. The page sets which step is current, never the markup; round cards for the facilitator don't
    belong on the shared screen."""
    bare = re.sub(r"<!--.*?-->", " ", text, flags=re.S)
    asked, stepped, problems = 0, 0, []
    for attrs, body in SLIDE.findall(bare):
        found = SLIDE_ID.search(attrs)
        name = found.group(1) if found else "a slide"
        if not re.search(r"""<h2\b[^>]*\btabindex\s*=\s*["']-1["']""", body):
            problems.append(f"{name}: no focusable h2 (the slide's title, tabindex=\"-1\"); the slide script moves "
                            f"to it")
        if "data-round=" in body:
            problems.append(f"{name}: round cards on screen (the old design); rebuild it from the template")
            continue
        if re.search(r"""class\s*=\s*["'][^"']*\bws-asked\b[^>]*>\s*We answered:""", body):
            round_line = re.search(r"""class\s*=\s*["'][^"']*\bws-round\b[^>]*>(.*?)</p>""", body, re.S)
            said = re.sub(r"<[^>]+>", " ", round_line.group(1)).strip() if round_line else ""
            if not said:
                problems.append(f"{name}: no round instruction (<p class=\"ws-round\">) under the question; say what "
                                f"this round is and what to do, so the room knows what to answer")
        steps = _count("ws-step", body)
        if not steps:
            continue
        stepped += 1
        people, slots = _count("ws-answer", body), _count("ws-said", body)
        asked += bool(people)
        if slots < people:
            problems.append(f"{name}: {people - slots} of {people} people have no Said today slot")
        for part, what in (("ws-icon", "an icon"), ("ws-order", "a speaking order"), ("ws-a", "an answer slot"),
                           ("ws-check", "a check button")):
            if _count(part, body) < steps:
                problems.append(f"{name}: {steps - _count(part, body)} of {steps} steps have no {what}")
        asked_q = re.search(r"""class\s*=\s*["'][^"']*\bws-asked\b[^>]*>\s*We answered:\s*(.*?)</h2>""", body, re.S)
        if asked_q:
            original = normalise(re.sub(r"<[^>]+>", " ", asked_q.group(1)))
            for q in re.findall(r"""class\s*=\s*["'][^"']*\bws-q\b[^>]*>(.*?)</h3>""", body, re.S):
                if original and normalise(re.sub(r"<[^>]+>", " ", q)) == original:
                    problems.append(f"{name}: a step asks the written question again word for word; ask what the "
                                    f"output needs instead")
        if re.search(r"""class\s*=\s*["'][^"']*\bis-(current|done)\b""", body):
            problems.append(f"{name}: a step is marked current or done in the file; the page sets that itself "
                            f"from the host's check-offs")
    if problems:
        return {"ok": False, "lines": problems}
    if not stepped:
        return {"ok": True, "lines": ["no slides with steps"]}
    return {"ok": True, "lines": [f"{asked} question slide{'' if asked == 1 else 's'}, each with a Said today slot per "
                                  f"person; every step on {stepped} slide{'' if stepped == 1 else 's'} with its icon, "
                                  f"speaking order, answer slot and check button"]}


STEP = re.compile(r"""<li\b([^>]*\bclass\s*=\s*["'][^"']*\bws-step\b(?![-\w])[^"']*["'][^>]*)>(.*?)</li>""", re.S)
FEEDS = re.compile(r"""\bdata-feeds\s*=\s*["']([^"']*)["']""")
CARRIED = re.compile(r"""<div\b[^>]*\bclass\s*=\s*["'][^"']*\bws-carried\b[^"']*["'][^>]*>""")
FROM = re.compile(r"""\bdata-from\s*=\s*["']([^"']*)["']""")
NO_CARRY = {"brief", "readback", "open-questions"}


def _text(fragment):
    return " ".join(re.sub(r"<[^>]+>", " ", htmllib.unescape(fragment)).split())


def flow_check(text):
    """The workshop flows: every question feeds something later, and the room sees its earlier answers come
    back. A question step (any step but the open discussion, data-kind="discuss", and a Read step) names where
    its answer goes: data-feeds="<later slide id> ... | report". Every content slide (one with steps) after the
    first, but the brief, readback and open questions, holds a carried-in box, <div class="ws-carried"
    data-from="<earlier slide>:<step> ...">, which the page fills with those steps' answers. Victor, 17 December
    2026: "We should only ask questions which meaningfully affect what happens in following on slides or
    report"."""
    bare = re.sub(r"<!--.*?-->", " ", text, flags=re.S)
    slides = []
    for attrs, body in SLIDE.findall(bare):
        found = SLIDE_ID.search(attrs)
        slides.append((found.group(1) if found else "a slide", body))
    order = {sid: n for n, (sid, _) in enumerate(slides)}
    problems, fed, carried, content = [], 0, 0, 0
    for at, (name, body) in enumerate(slides):
        steps = STEP.findall(body)
        if not steps:
            continue
        content += 1
        for n, (s_attrs, s_body) in enumerate(steps, 1):
            kind = re.search(r"""\bdata-kind\s*=\s*["']([^"']*)["']""", s_attrs)
            label = re.search(r"""class\s*=\s*["'][^"']*\bws-label\b[^>]*>(.*?)</p>""", s_body, re.S)
            if (kind and kind.group(1) == "discuss") or (label and _text(label.group(1)).lower() == "read"):
                continue
            q = re.search(r"""class\s*=\s*["'][^"']*\bws-q\b[^>]*>(.*?)</h3>""", s_body, re.S)
            what = f"step {n}" + (f" ({_text(q.group(1))[:50]})" if q else "")
            feeds = FEEDS.search(s_attrs)
            targets = feeds.group(1).split() if feeds else []
            if not targets:
                problems.append(f"{name}: {what} feeds nothing: name the later slides or the report its answer "
                                f"changes (data-feeds=\"<slide id> report\"), or cut the question")
                continue
            fed += 1
            for target in targets:
                if target == "report":
                    continue
                if target not in order:
                    problems.append(f"{name}: {what} feeds {target}, which is no slide on the page (a slide id, "
                                    f"or report for the write-up)")
                elif order[target] <= at:
                    problems.append(f"{name}: {what} feeds {target}, which is not a later slide")
        box = CARRIED.search(body)
        if not box:
            if content > 1 and name not in NO_CARRY:
                problems.append(f"{name}: nothing carried in from earlier slides: put <div class=\"ws-carried\" "
                                f"data-from=\"<earlier slide>:<step>\"></div> under its ws-round instruction, so the "
                                f"room sees what it decided before")
            continue
        sources = (FROM.search(box.group(0)) or [None, ""])[1].split()
        if not sources:
            problems.append(f"{name}: its carried-in box names no source (data-from=\"<earlier slide>:<step>\")")
        carried += bool(sources)
        for source in sources:
            sid, _, step = source.partition(":")
            if sid not in order or order[sid] >= at:
                problems.append(f"{name}: carries in {source}, but {sid} is no earlier slide on the page")
            elif not step.isdigit() or not 1 <= int(step) <= len(STEP.findall(slides[order[sid]][1])):
                problems.append(f"{name}: carries in {source}, but {sid} has no step {step or '(none given)'}")
    if problems:
        return {"ok": False, "lines": problems}
    if not content:
        return {"ok": True, "lines": ["no slides with steps"]}
    return {"ok": True, "lines": [f"{fed} question step{'' if fed == 1 else 's'}, each feeding a later slide or the "
                                  f"report; {carried} slide{'' if carried == 1 else 's'} carrying earlier answers in"]}


ORDER = re.compile(r"""class\s*=\s*["'][^"']*\bws-order\b[^>]*>\s*Speaking order:\s*(.*?)</""", re.S)
ANSWER = re.compile(r"""<div\b([^>]*\bws-answer\b[^>]*)>\s*<h3>(.*?)</h3>(.*?)(?=<div\b[^>]*\bws-answer\b|</div>\s*</div>\s*<div\b[^>]*\bws-steps)""", re.S)


LENGTHS = (30, 45, 60, 90)
ROUND_MINUTES = re.compile(r"""<p\b[^>]*\bclass\s*=\s*["'][^"']*\bws-round\b[^"']*["'][^>]*>\s*(\d+)\s*min\b""")


def length_check(text):
    """The workshop's length (data-minutes on <main>: 30, 45, 60 or 90) against what its slides plan (the minutes
    each ws-round instruction starts with, and 10 for the readback). Learned on 18 December 2026: a 90-minute plan of eight
    subjects took two hours, and the room was tired long before the end."""
    text = re.sub(r"<!--.*?-->", " ", text, flags=re.S)
    main = re.search(r"<main\b[^>]*>", text)
    length = re.search(r"""\bdata-minutes\s*=\s*["'](\d+)["']""", main.group(0)) if main else None
    planned = sum(int(m) for m in ROUND_MINUTES.findall(text)) + (10 if re.search(r"""\bid\s*=\s*["']readback["']""", text) else 0)
    if not length:
        return {"ok": True, "lines": [f"no length set ({planned} min planned): give <main data-minutes=\"60\"> "
                                      f"(30, 45, 60 or 90), and the check holds the slides to it"]}
    minutes = int(length.group(1))
    if minutes not in LENGTHS:
        return {"ok": False, "lines": [f"a workshop is 30, 45, 60 or 90 minutes, not {minutes}: longer is two "
                                       f"sessions, on different days if it can be"]}
    if planned > minutes:
        return {"ok": False, "lines": [f"{planned} min planned for a {minutes}-minute workshop: cut slides, or "
                                       f"split the subject into two sessions"]}
    return {"ok": True, "lines": [f"{planned} of {minutes} min planned"]}


def order_check(text):
    """Who speaks first, slide by slide. Whoever hasn't written an answer speaks before they see the others',
    and those answers stay hidden until they have (data-after); with everyone written, the first speaker
    changes from slide to slide, so no one sets the frame every time."""
    bare = re.sub(r"<!--.*?-->", " ", text, flags=re.S)
    firsts, problems = [], []
    for attrs, body in SLIDE.findall(bare):
        found = SLIDE_ID.search(attrs)
        name = found.group(1) if found else "a slide"
        orders = [re.split(r"\s*,\s*(?:then\s+)?|\s+then\s+", re.sub(r"<[^>]+>", "", o).strip())
                  for o in ORDER.findall(body)]
        orders = [o for o in orders if len(o) > 1]
        if not orders or "ws-answer" not in body:
            continue
        unwritten, written = [], []
        for a_attrs, who, rest in ANSWER.findall(body):
            who = re.sub(r"<[^>]+>", "", who).strip()
            (unwritten if "ws-none" in rest.split("ws-said")[0] else written).append((who, a_attrs))
        first = orders[0][0]
        firsts.append((name, first))
        if unwritten and first not in [w for w, _ in unwritten]:
            problems.append(f"{name}: {first} speaks first, but {', '.join(w for w, _ in unwritten)} has no written "
                            f"answer: they speak first, before seeing the others'")
        if unwritten and any("data-after" not in a for _, a in written):
            problems.append(f"{name}: the written answers don't wait for {unwritten[0][0]} (data-after=\"<id>\" on "
                            f"each), so they would set the frame")
    if len(firsts) >= 2 and len({f for _, f in firsts}) == 1 and not problems:
        problems.append(f"{firsts[0][1]} speaks first on every slide: rotate who opens, slide by slide")
    if problems:
        return {"ok": False, "lines": problems}
    if not firsts:
        return {"ok": True, "lines": ["no speaking order to check"]}
    return {"ok": True, "lines": ["first to speak: " + ", ".join(f"{n} {f}" for n, f in firsts)]}


def fit_check(page, screens=SCREENS):
    """Measure every slide in a headless Chrome at each screen size; None without a browser."""
    import json
    import subprocess
    import tempfile
    from . import pdf

    browser = pdf.find_browser()
    if not browser:
        return None
    problems, measured, seen = [], 0, {}
    for width, height in screens:
        with tempfile.TemporaryDirectory() as profile:
            try:
                out = subprocess.run([browser, "--headless", "--disable-gpu", "--no-first-run",
                                      "--no-default-browser-check", f"--user-data-dir={profile}",
                                      f"--window-size={width},{height}", "--virtual-time-budget=3000",
                                      "--allow-file-access-from-files", "--dump-dom",
                                      Path(page).resolve().as_uri() + "?ws-fit"],
                                     capture_output=True, text=True, timeout=60).stdout
            except (OSError, subprocess.TimeoutExpired):
                return None
        found = re.search(r'<pre id="ws-fit">(.*?)</pre>', out, re.S)
        if not found:
            return None
        data = json.loads(htmllib.unescape(found.group(1)))
        for slide in data["slides"]:
            measured += 1
            where = []
            if slide["over"] > 4:
                where.append(f"the page scrolls by {slide['over']}px")
            where += [f"its {col} column scrolls" for col in slide["scrolls"]]
            if where:
                problems.append(f"{slide['slide']} at {width}x{height}: {', '.join(where)}: shorten the gists or "
                                f"move a step to its own slide")
                seen.setdefault(slide["slide"], f"{width}x{height}")
    if problems:
        first, size = next(iter(seen.items()))
        problems.append(f"To see it as the room will: serve the page (holon workshop serve <run id>, in the "
                        f"background) and open the address it prints with #{first} in your browser pane at "
                        f"{size}. Never open the .html by file:// or in a file preview: the theme and scripts "
                        f"don't load there, and the page looks broken when it isn't.")
        return {"ok": False, "lines": problems}
    return {"ok": True, "lines": [f"every slide fits {' and '.join(f'{w}x{h}' for w, h in screens)}"]}


DOC_FRAME = re.compile(r"""<div\b[^>]*\bws-doc\b[^>]*>(?:\s*<div\b[^>]*\bws-carried\b[^>]*>\s*</div>)?\s*<iframe\b[^>]*\bsrc\s*=\s*["']([^"']+)["']""", re.S)


def review_check(page, text):
    """A review slide shows its document live in a frame: the document must be there, beside the page, and must
    not reload itself (the workshop page reloads the frame; a reload of its own flickers inside it)."""
    sources = DOC_FRAME.findall(re.sub(r"<!--.*?-->", " ", text, flags=re.S))
    if not sources:
        return None
    problems, fine = [], []
    for src in sources:
        doc = page.parent / re.split(r"[?#]", src)[0]  # a section (#s3) or a query is part of the address only
        if doc.suffix.lower() == ".md":
            problems.append(f"the review slide shows {src}, raw Markdown: make it a page with holon doc-page and "
                            f"show the page ({doc.with_suffix('.html').name})")
        elif not doc.is_file():
            problems.append(f"the review slide shows {src}, which isn't beside the page")
        elif RELOAD.search(doc.read_text(encoding="utf-8", errors="replace")):
            problems.append(f"{src} reloads itself and would flicker in the frame: take out its reload line")
        else:
            fine.append(src)
    return {"ok": not problems, "lines": problems or [f"the review slide shows {', '.join(fine)}, live"]}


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
        if not checks["slides"]["ok"]:
            next_steps.append("Build every question slide as the template has it: a Said today slot per person, the "
                              "steps with their icons, speaking order, answer slots and check buttons, and a "
                              "focusable h2 on every slide; keep the facilitator's notes in comments.")
        if "review" in checks and not checks["review"]["ok"]:
            next_steps.append("Point the review slide's frame at the document beside the page, and take the "
                              "document's own reload line out.")
        if not checks["design"]["ok"]:
            next_steps.append("Rebuild the page from the current template (holon template), so it takes the shared "
                              "workshop design, and move its content across.")
        if not checks["flow"]["ok"]:
            next_steps.append("Make the workshop flow (plan-workshop's flow map): give every question step its "
                              "data-feeds, cut a question that feeds nothing, and put a ws-carried box on every "
                              "later slide naming the earlier steps it builds on.")
        if not checks["order"]["ok"]:
            next_steps.append("Set the speaking order: whoever hasn't written speaks first, with the others' "
                              "written answers marked data-after; otherwise rotate who opens.")
        if not checks["live"]["ok"]:
            next_steps.append("Link the shared live script at the end of the page, as the template does; no reload "
                              "or polling script.")
        if "fit" in checks and not checks["fit"]["ok"]:
            next_steps.append("Make every slide fit the screen: shorter gists in the written answers, fewer steps "
                              f"on a slide. Look at it through holon workshop serve {run_id}, never by file://.")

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

"""A workshop held live: the state the room sees, the commands that change it, and the server that pushes it.

`holon.py workshop <action> <run id>`. The workshop page's HTML holds what is fixed (the slides, the questions,
the written answers). What happens in the room lives in a state file beside it, `<page>.live.json`, and the
page draws it: each person's Said today, the proposal on a step and whether it was agreed or left open, the
questions added in the room, the parked points, the readback cards, the steps checked off and the slide on
screen. Only these commands and the server (which takes the host's clicks) write it, so every question the
assistant puts to the room is on the screen, and every change is logged with its time in `<page>.log.jsonl`:
the telemetry evaluate-workshop reads. Each person's words go word for word into `<page stem>-answers.md`.

`serve` runs a small server on 127.0.0.1 that serves the project and pushes every change to the page over
server-sent events: no reload, no polling. Opened as a file, the page shows the state written into it by
`close`. Python standard library only.
"""

import contextlib
import datetime as dt
import html as htmllib
import json
import os
import re
import threading
import time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

STATUSES = ("proposed", "agreed", "open")
CARDS = ("agreed", "open", "todos", "more", "decisions")  # decisions: pages made before 18 December 2026
TYPES = ("decision", "direction", "announcement", "wording", "question", "todo")
KEY_CARDS = {"agreed": ("decision", "direction"), "open": ("question",)}  # three at most each
SLIDE = re.compile(r"<section\b([^>]*\bworkshop-slide\b[^>]*)>(.*?)</section>", re.S)
SLIDE_ID = re.compile(r"""\bid\s*=\s*["']([^"']+)["']""")
STEP = re.compile(r"""<li\b[^>]*\bclass\s*=\s*["'][^"']*\bws-step\b""")
FRAME = re.compile(r"""<iframe\b[^>]*\bsrc\s*=\s*["']([^"'#?]+)""")
LI = re.compile(r"<li\b[^>]*>")
FEEDS = re.compile(r"""\bdata-feeds\s*=\s*["']([^"']*)["']""")
TITLE_ATTR = re.compile(r"""\bdata-title\s*=\s*["']([^"']+)["']""")
SPEAKER = re.compile(r"""<div\b[^>]*\bclass\s*=\s*["'][^"']*\bws-answer\b[^"']*["'][^>]*\bdata-speaker\s*=\s*["']([^"']+)["'][^>]*>\s*<h3>(.*?)</h3>""", re.S)
BAKED = re.compile(r"""(<script\b[^>]*\bid\s*=\s*["']ws-state["'][^>]*>)(.*?)(</script>)""", re.S)
_lock = threading.Lock()


class Refused(Exception):
    pass


def now():
    return dt.datetime.now(dt.timezone.utc).astimezone().isoformat(timespec="seconds")


def files(page):
    page = Path(page)
    return {"state": page.with_name(page.stem + ".live.json"), "log": page.with_name(page.stem + ".log.jsonl"),
            "answers": page.with_name(page.stem + "-answers.md")}


def outline(page):
    """The page's slides, in order: [{id, steps, speakers: {id: name}}], from its HTML."""
    text = re.sub(r"<!--.*?-->", " ", Path(page).read_text(encoding="utf-8", errors="replace"), flags=re.S)
    found = []
    for attrs, body in SLIDE.findall(text):
        sid = SLIDE_ID.search(attrs)
        if not sid:
            continue
        speakers = {pid: re.sub(r"<[^>]+>", "", name).strip() for pid, name in SPEAKER.findall(body)}
        title = re.search(r"<h2\b[^>]*>(.*?)</h2>", body, re.S)
        title = htmllib.unescape(re.sub(r"<[^>]+>", "", title.group(1))).strip() if title else sid.group(1)
        found.append({"id": sid.group(1), "title": title, "steps": len(STEP.findall(body)), "speakers": speakers})
    return found


def empty(page, root=None):
    rel = Path(page).relative_to(root).as_posix() if root else Path(page).name
    return {"page": rel, "started": None, "closed": None, "current": None, "slides": {}, "parked": [],
            "readback": {card: [] for card in CARDS}}


def load(page):
    path = files(page)["state"]
    if path.is_file():
        return json.loads(path.read_text(encoding="utf-8"))
    return empty(page)


def _write_json(path, data):
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def _log(page, entry):
    with open(files(page)["log"], "a", encoding="utf-8") as out:
        out.write(json.dumps(entry, ensure_ascii=False) + "\n")


@contextlib.contextmanager
def changing(page):
    """Read the state, let the caller change it, write it back and log what happened, under one lock (the
    server and the assistant's commands write the same file)."""
    lock = files(page)["state"].with_suffix(".lock")
    with _lock, open(lock, "w") as handle:
        try:
            import fcntl
            fcntl.flock(handle, fcntl.LOCK_EX)
        except ImportError:  # Windows: the thread lock is enough for one server
            pass
        state = load(page)
        events = []
        yield state, events
        stamp = now()
        state["started"] = state.get("started") or stamp
        _write_json(files(page)["state"], state)
        for event in events:
            _log(page, {"at": stamp, **event})


def _slide(page, state, slide):
    slides = outline(page)
    ids = [s["id"] for s in slides]
    slide = slide or (state.get("current") or {}).get("slide") or (ids[0] if ids else None)
    if slide not in ids:
        raise Refused(f"no slide {slide!r} on the page; its slides are: {', '.join(ids)}")
    return next(s for s in slides if s["id"] == slide)


def _step(info, step):
    try:
        n = int(step)
    except (TypeError, ValueError):
        raise Refused(f"--step is the step's number on its slide (1 to {info['steps']})")
    if not 1 <= n <= info["steps"]:
        raise Refused(f"slide {info['id']} has {info['steps']} step{'s' if info['steps'] != 1 else ''}; "
                      f"no step {n}")
    return str(n)


def _slot(state, sid):
    return state["slides"].setdefault(sid, {"said": {}, "steps": {}, "asked": []})


def say(page, person, gist, full, slide=None, step=None):
    """A person's words on the current slide: the gist on screen, the full words folded under it and word for
    word in the answers log."""
    if not (gist or "").strip():
        raise Refused("give the gist (--gist): one or two lines in their words")
    with changing(page) as (state, events):
        info = _slide(page, state, slide)
        if info["speakers"] and person not in info["speakers"]:
            raise Refused(f"{person} has no place on slide {info['id']}; the people there are: "
                          f"{', '.join(info['speakers'])}")
        entry = {"gist": gist.strip(), "full": (full or gist).strip(), "at": now()}
        if step:
            entry["step"] = _step(info, step)
        _slot(state, info["id"])["said"].setdefault(person, []).append(entry)
        events.append({"kind": "said", "slide": info["id"], "step": entry.get("step"), "person": person,
                       "words": len(entry["full"].split()), "text": entry["full"]})
    write_answers(page)
    return {"slide": info["id"], "person": person}


def propose(page, text, step, slide=None):
    """A proposed answer, on the step, for the room to say yes to."""
    if not (text or "").strip():
        raise Refused("give the proposed answer as text")
    with changing(page) as (state, events):
        info = _slide(page, state, slide)
        n = _step(info, step)
        _slot(state, info["id"])["steps"].setdefault(n, {}).update(
            {"status": "proposed", "text": text.strip(), "at": now(), "by": []})
        events.append({"kind": "proposed", "slide": info["id"], "step": n, "text": text.strip()})
    return {"slide": info["id"], "step": n, "status": "proposed"}


def agree(page, step, by, slide=None, text=None):
    """The room said yes: every person on the slide, by name. Refused while anyone's yes is missing."""
    with changing(page) as (state, events):
        info = _slide(page, state, slide)
        n = _step(info, step)
        current = _slot(state, info["id"])["steps"].get(n) or {}
        final = (text or current.get("text") or "").strip()
        if not final:
            raise Refused(f"nothing proposed on slide {info['id']} step {n}: propose it first, on screen")
        missing = [p for p in info["speakers"] if p not in by]
        if missing:
            raise Refused(f"no yes yet from {', '.join(info['speakers'][p] for p in missing)}: ask them by name; "
                          f"a nod or \"I'm good\" is not a yes")
        current.update({"status": "agreed", "text": final, "by": list(by), "agreed_at": now(), "done": True})
        _slot(state, info["id"])["steps"][n] = current
        events.append({"kind": "agreed", "slide": info["id"], "step": n, "by": list(by), "text": final,
                       "waited": _seconds(current.get("at"), current["agreed_at"])})
    return {"slide": info["id"], "step": n, "status": "agreed"}


def left_open(page, step, slide=None, note=None):
    """No agreement: the step says so, on screen, and stays in the open list."""
    with changing(page) as (state, events):
        info = _slide(page, state, slide)
        n = _step(info, step)
        current = _slot(state, info["id"])["steps"].setdefault(n, {})
        current.update({"status": "open", "note": (note or "").strip(), "open_at": now(), "done": True})
        events.append({"kind": "left-open", "slide": info["id"], "step": n, "note": current["note"]})
    return {"slide": info["id"], "step": n, "status": "open"}


def ask(page, text, slide=None):
    """A question the assistant puts to the room, added to the slide as a step: never asked only in chat."""
    if not (text or "").strip():
        raise Refused("give the question as text")
    with changing(page) as (state, events):
        info = _slide(page, state, slide)
        asked = _slot(state, info["id"])["asked"]
        qid = f"q{len(asked) + 1}"
        asked.append({"id": qid, "text": text.strip(), "at": now(), "status": "asked"})
        events.append({"kind": "asked", "slide": info["id"], "step": qid, "text": text.strip()})
    return {"slide": info["id"], "question": qid}


def answer(page, question, text, slide=None):
    """The room's answer to an added question."""
    with changing(page) as (state, events):
        info = _slide(page, state, slide)
        found = next((q for q in _slot(state, info["id"])["asked"] if q["id"] == question), None)
        if not found:
            raise Refused(f"no question {question} on slide {info['id']}")
        found.update({"status": "answered", "answer": (text or "").strip(), "answered_at": now()})
        events.append({"kind": "answered", "slide": info["id"], "step": question, "text": found["answer"]})
    return {"slide": info["id"], "question": question}


def park(page, text, slide=None):
    with changing(page) as (state, events):
        info = _slide(page, state, slide)
        state["parked"].append({"text": text.strip(), "from": info["id"], "at": now()})
        events.append({"kind": "parked", "slide": info["id"], "text": text.strip()})
    return {"parked": len(state["parked"])}


def note(page, card, text, kind=None):
    """An item on the readback slide, built as the workshop goes, each with its type. The key points lead:
    at most three clearly agreed (a decision the room weighed, or a direction) and three important open
    questions; to-dos; and everything else under "Also noted" (an announcement nobody weighed, wording to
    polish later). Victor, after the workshop of 18 December 2026: a yes measures agreement, not importance."""
    if card not in CARDS:
        raise Refused(f"the card is one of: {', '.join(CARDS)}")
    kind = kind or {"open": "question", "todos": "todo", "decisions": "decision"}.get(card)
    if kind not in TYPES:
        raise Refused(f"say what kind of item it is (--type): {', '.join(TYPES)}")
    if card in KEY_CARDS and kind not in KEY_CARDS[card]:
        raise Refused(f"a key point on the {card} card is a {' or a '.join(KEY_CARDS[card])}, not this "
                      f"{kind}: put it on --card more")
    if not (text or "").strip():
        raise Refused("give the item as text")
    with changing(page) as (state, events):
        items = state["readback"].setdefault(card, [])
        if card in KEY_CARDS and len(items) >= 3:
            raise Refused(f"the {card} card holds three at most, the ones that change the most: "
                          f"move the least of them to --card more first")
        items.append({"text": text.strip(), "type": kind, "at": now()})
        events.append({"kind": "readback", "card": card, "type": kind, "text": text.strip()})
    return {"card": card, "type": kind}


def click(page, action, slide, step=None, done=None):
    """The host's clicks on the page, through the server: a slide on screen, a step checked off or back."""
    with changing(page) as (state, events):
        info = _slide(page, state, slide)
        if action == "slide":
            if (state.get("current") or {}).get("slide") != info["id"]:
                state["current"] = {"slide": info["id"], "since": now()}
                events.append({"kind": "slide", "slide": info["id"]})
        elif action == "done":
            n = _step(info, step)
            current = _slot(state, info["id"])["steps"].setdefault(n, {})
            current["done"] = bool(done)
            current["done_at" if done else "undone_at"] = now()
            events.append({"kind": "done" if done else "undone", "slide": info["id"], "step": n})
            # The host checks a step off when everyone has agreed to what is on it (Victor, 18 December 2026):
            # a proposal checked off is agreed by everyone on the slide; checked back, it is proposed again.
            if done and current.get("status") == "proposed" and (current.get("text") or "").strip():
                current.update({"status": "agreed", "by": list(info["speakers"]), "agreed_at": now(), "via": "check"})
                events.append({"kind": "agreed", "slide": info["id"], "step": n, "by": current["by"],
                                "text": current["text"], "via": "check",
                                "waited": _seconds(current.get("at"), current["agreed_at"])})
            elif not done and current.get("status") == "agreed":
                current.update({"status": "proposed", "by": []})
                current.pop("agreed_at", None)
                current.pop("via", None)
                events.append({"kind": "unagreed", "slide": info["id"], "step": n})
        elif action == "dismiss":
            if state.get("notice"):
                state["notice"] = None
                events.append({"kind": "notice-dismissed", "slide": info["id"]})
        else:
            raise Refused(f"unknown action {action!r}")
    return state


def _seconds(start, end):
    try:
        return int((dt.datetime.fromisoformat(end) - dt.datetime.fromisoformat(start)).total_seconds())
    except (TypeError, ValueError):
        return None


def read_log(page):
    path = files(page)["log"]
    if not path.is_file():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_answers(page):
    """Everything each person said, word for word, in order, by slide: the answers log for later processing."""
    names, titles = {}, {}
    for info in outline(page):
        names.update(info["speakers"])
        titles[info["id"]] = info["title"]
    lines = [f"<!-- Written by holon workshop from {Path(page).name}'s log: every person's words, word for word, "
             f"with the time and the slide. Internal. -->", "", f"# Answers given in the workshop", ""]
    slide = None
    for entry in read_log(page):
        if entry.get("kind") != "said":
            continue
        if entry["slide"] != slide:
            slide = entry["slide"]
            lines += [f"## {titles.get(slide, slide)}", ""]
        who = names.get(entry["person"], entry["person"])
        step = f", step {entry['step']}" if entry.get("step") else ""
        lines += [f"**{who}** ({entry['at'][11:16]}{step}): {entry['text']}", ""]
    files(page)["answers"].write_text("\n".join(lines), encoding="utf-8")


def notice(page, text=None):
    """A note from the assistant to the host, on the page, never only in the chat: who said that, which slide,
    a document being updated. The host clicks it away; with no text, it goes."""
    with changing(page) as (state, events):
        text = (text or "").strip()
        slide = (state.get("current") or {}).get("slide")
        state["notice"] = {"text": text, "at": now(), "slide": slide} if text else None
        events.append({"kind": "notice" if text else "notice-cleared", "slide": slide, "text": text})
    return {"notice": text or "cleared"}


def flow(page):
    """Each slide's steps and where their answers go (data-feeds), and the documents its frames show."""
    text = re.sub(r"<!--.*?-->", " ", Path(page).read_text(encoding="utf-8", errors="replace"), flags=re.S)
    found = []
    for attrs, body in SLIDE.findall(text):
        sid = SLIDE_ID.search(attrs)
        if not sid:
            continue
        feeds = []
        for tag in LI.findall(body):
            if re.search(r"""\bclass\s*=\s*["'][^"']*\bws-step\b""", tag):
                f = FEEDS.search(tag)
                feeds.append(f.group(1).split() if f else [])
        short = TITLE_ATTR.search(attrs)
        found.append({"id": sid.group(1), "title": short.group(1) if short else sid.group(1),
                      "feeds": feeds, "frames": FRAME.findall(body)})
    return found


def _stamp(iso):
    try:
        return dt.datetime.fromisoformat(iso).timestamp()
    except (TypeError, ValueError):
        return None


def stale(page, state):
    """Slides whose document is older than an answer agreed for it: {slide: [{from, step, title}]}. The page
    shows it on the slide ("Updating from: ...") until the document is rebuilt, so a later slide never shows the
    room a document the room has already changed (the outreach plan of 18 December 2026 kept five personas
    after the room chose three)."""
    page = Path(page)
    slides = flow(page)
    by_id = {s["id"]: s for s in slides}
    out = {}
    for s in slides:
        for i, targets in enumerate(s["feeds"], 1):
            step = ((state.get("slides") or {}).get(s["id"]) or {}).get("steps", {}).get(str(i)) or {}
            when = _stamp(step.get("agreed_at")) if step.get("status") == "agreed" else None
            if when is None:
                continue
            for target in targets:
                for src in (by_id.get(target) or {}).get("frames", []):
                    doc = page.parent / src
                    if doc.is_file() and doc.stat().st_mtime < when:
                        out.setdefault(target, []).append({"from": s["id"], "step": i, "title": s["title"]})
                        break
    return out


def view(page):
    """The state as the page draws it: the state file, and which slides' documents are behind the room."""
    state = load(page)
    state["stale"] = stale(page, state)
    return state


def reset(page):
    """Back to an empty screen, after the walkthrough's try-out: the state and its log go. Refused once the
    workshop has started for real (a slide shown for more than the walkthrough) or closed."""
    state = load(page)
    if state.get("closed"):
        raise Refused("the workshop is closed: its state is the record now")
    said = sum(len(v) for slot in state.get("slides", {}).values() for v in slot.get("said", {}).values())
    if said > 2:
        raise Refused(f"{said} things said are on record: this is a workshop, not a try-out")
    for name in ("state", "log", "answers"):
        files(page)[name].unlink(missing_ok=True)
    return {"reset": Path(page).name}


def close(page):
    """The end of the workshop: write the final state into the page, so it stands on its own as the record."""
    with changing(page) as (state, events):
        state["closed"] = now()
        events.append({"kind": "closed"})
    text = Path(page).read_text(encoding="utf-8")
    baked = json.dumps(state, ensure_ascii=False).replace("</", "<\\/")
    if BAKED.search(text):
        text = BAKED.sub(lambda m: m.group(1) + baked + m.group(3), text, count=1)
    else:
        tag = f'<script type="application/json" id="ws-state">{baked}</script>\n'
        live = re.search(r"<script\b[^>]*workshop-live\.js", text)
        text = text[:live.start()] + tag + text[live.start():] if live else text.replace("</body>", tag + "</body>", 1)
    # Over: the page keeps its script, which now draws the state above, but is no longer live.
    text = re.sub(r"(<script\b[^>]*workshop-live\.js[^>]*?)\s+data-workshop-live\b", r"\1", text)
    Path(page).write_text(text, encoding="utf-8")
    write_answers(page)
    return {"closed": state["closed"], "page": str(page)}


def summary(page):
    """What happened, from the log: time per slide, words and first speakers, proposals agreed and open."""
    log = read_log(page)
    slides, words, firsts, last_slide, talk = {}, {}, {}, None, {}
    for entry in log:
        if entry["kind"] == "slide":
            if last_slide:
                slides[last_slide[0]] = slides.get(last_slide[0], 0) + (_seconds(last_slide[1], entry["at"]) or 0)
            last_slide = (entry["slide"], entry["at"])
        if entry["kind"] == "said":
            words[entry["person"]] = words.get(entry["person"], 0) + entry.get("words", 0)
            here = talk.setdefault(entry["slide"], {"words": 0, "turns": 0, "by": {}})
            here["words"] += entry.get("words", 0)
            here["turns"] += 1
            here["by"][entry["person"]] = here["by"].get(entry["person"], 0) + entry.get("words", 0)
            key = (entry["slide"], entry.get("step"))
            firsts.setdefault(key, entry["person"])
    if last_slide and log:
        slides[last_slide[0]] = slides.get(last_slide[0], 0) + (_seconds(last_slide[1], log[-1]["at"]) or 0)
    state = load(page)
    statuses = {}
    for sid, slot in state.get("slides", {}).items():
        for n, step in slot.get("steps", {}).items():
            if step.get("status"):
                statuses.setdefault(step["status"], []).append(f"{sid}/{n}")
        for q in slot.get("asked", []):
            if q.get("status") == "asked":
                statuses.setdefault("asked, unanswered", []).append(f"{sid}/{q['id']}")
    first_count = {}
    for person in firsts.values():
        first_count[person] = first_count.get(person, 0) + 1
    talk = dict(sorted(talk.items(), key=lambda kv: -kv[1]["words"]))
    return {"seconds_per_slide": slides, "words": words, "spoke_first": first_count, "steps": statuses,
            "talk_per_slide": talk,
            "parked": len(state.get("parked", [])), "events": len(log)}


# ---- the server -------------------------------------------------------------------------------------------

def _page_from(root, url_path):
    path = (Path(root) / unquote(url_path).lstrip("/")).resolve()
    if Path(root).resolve() not in path.parents or not path.is_file() or path.suffix != ".html":
        raise Refused("not a page in this project")
    return path


def _watch(page):
    """The modification times that matter to a page: its state, itself, and the files beside it (a document
    shown in a frame)."""
    page = Path(page)
    stamps = {}
    for path in page.parent.iterdir():
        if path.is_file() and not path.name.endswith((".log.jsonl", ".lock", ".tmp")):
            try:
                stamps[path.name] = path.stat().st_mtime_ns
            except OSError:
                pass
    return stamps


def handler_for(root):
    root = Path(root).resolve()

    class Handler(SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(root), **kwargs)

        def log_message(self, *args):  # quiet: the workshop log is the record
            pass

        def end_headers(self):
            self.send_header("Cache-Control", "no-store")
            super().end_headers()

        def _json(self, code, data):
            body = json.dumps(data, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            url = urlparse(self.path)
            if url.path == "/_ws/state":
                try:
                    page = _page_from(root, parse_qs(url.query).get("page", [""])[0])
                except Refused as problem:
                    return self._json(404, {"error": str(problem)})
                return self._json(200, view(page))
            if url.path == "/_ws/events":
                return self._events(parse_qs(url.query).get("page", [""])[0])
            return super().do_GET()

        def _events(self, page_path):
            try:
                page = _page_from(root, page_path)
            except Refused as problem:
                return self._json(404, {"error": str(problem)})
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Connection", "keep-alive")
            self.end_headers()
            state_name = files(page)["state"].name
            seen, quiet = _watch(page), 0.0

            def send(kind, data):
                self.wfile.write(f"event: {kind}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n".encode("utf-8"))
                self.wfile.flush()

            try:
                send("state", view(page))
                while True:
                    time.sleep(0.25)
                    quiet += 0.25
                    stamps = _watch(page)
                    changed = [name for name in set(stamps) | set(seen) if stamps.get(name) != seen.get(name)]
                    seen = stamps
                    for name in changed:
                        if name == state_name:
                            continue
                        if name == page.name:
                            send("page", {})
                        else:
                            send("file", {"name": name})
                    if changed:  # the state, or a document that may now be up to date
                        send("state", view(page))
                        quiet = 0
                    if quiet >= 15:
                        self.wfile.write(b": still here\n\n")
                        self.wfile.flush()
                        quiet = 0
            except (BrokenPipeError, ConnectionResetError, OSError):
                return

        def do_POST(self):
            url = urlparse(self.path)
            if url.path != "/_ws/click":
                return self._json(404, {"error": "not here"})
            try:
                data = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
                page = _page_from(root, data.get("page", ""))
                state = click(page, data.get("action"), data.get("slide"), data.get("step"), data.get("done"))
            except (Refused, ValueError) as problem:
                return self._json(400, {"error": str(problem)})
            return self._json(200, {"ok": True, "current": state.get("current"),
                                    "step": ((state.get("slides") or {}).get(data.get("slide")) or {}).get("steps", {}).get(str(data.get("step")))})

    return Handler


def serve(root, page, port=8765):
    try:
        server = ThreadingHTTPServer(("127.0.0.1", port), handler_for(root))
    except OSError:
        raise Refused(f"port {port} is taken (another server is running there?): stop it, or give --port")
    server.daemon_threads = True
    rel = Path(page).resolve().relative_to(Path(root).resolve()).as_posix()
    print(f"The workshop page, live: http://localhost:{port}/{rel}", flush=True)
    print("Every change the assistant makes with holon workshop shows on it within a second. Ctrl-C stops it.",
          flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


def report_lines(action, result):
    if action == "summary":
        lines = ["Time on each slide (minutes):"]
        lines += [f"  {s}: {round(v / 60, 1)}" for s, v in result["seconds_per_slide"].items()]
        lines.append("Words spoken: " + ", ".join(f"{p} {n}" for p, n in result["words"].items()))
        lines.append("Spoke first: " + ", ".join(f"{p} {n}" for p, n in result["spoke_first"].items()))
        lines.append("Talk per slide, most first (a topic talked about at length matters, decided or not):")
        lines += [f"  {s}: {v['words']} words, {v['turns']} turns ("
                  + ", ".join(f"{p} {n}" for p, n in v["by"].items()) + ")"
                  for s, v in result.get("talk_per_slide", {}).items()]
        for status, steps in result["steps"].items():
            lines.append(f"{status}: {', '.join(steps)}")
        lines.append(f"Parked: {result['parked']}; events logged: {result['events']}")
        return lines
    return [f"{action}: " + ", ".join(f"{k} {v}" for k, v in result.items()) + " (on screen now)"]

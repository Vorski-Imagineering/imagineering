"""Turn a team chat export into plain text the researcher can read: `holon.py chat-export <export> --people ... --out <file>`.

A team's year often lives in its group chat more than in its repository. This reads an export the lead made
themselves (Telegram's "Export chat history" as HTML or JSON, or WhatsApp's "Export chat" .txt) and writes one
line a message, `[date] who: text`, keeping:

- only the people named with --people (the team's members), so a bot's or an agent's own messages stay out;
- nothing the sensitive-information guard flags, and no long code-like tokens (login codes, keys, links with
  tokens): those messages are held back and counted, never written.

The output is private working material. It is refused anywhere inside a Git repository, so it can't be
committed by accident: write it to a scratch folder, read it, and keep only paraphrased themes (by month and
who) in the project. It reads the export and writes only the output file; it never touches project data.
"""

import json
import re
from html.parser import HTMLParser
from pathlib import Path

CODE_LIKE = re.compile(r"(?<![\w/])(?=[A-Za-z0-9_\-]{20,})(?=[A-Za-z_\-]*\d)(?=[\d_\-]*[A-Za-z])[A-Za-z0-9_\-]+")
WHATSAPP = re.compile(r"^\[?(\d{1,4}[./-]\d{1,2}[./-]\d{2,4}),? (\d{1,2}:\d{2}(?::\d{2})?(?:\s?[APap][Mm])?)\]?"
                      r"(?: -)? ([^:]{1,60}): (.*)$")


VOID = {"br", "img", "hr", "input", "meta", "link", "wbr", "source"}


class Refused(Exception):
    pass


class _TelegramHtml(HTMLParser):
    """Telegram Desktop's HTML export: div.message.default with from_name, a dated details div and text."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.messages, self.current, self.field, self.stack = [], None, None, []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        classes = (attrs.get("class") or "").split()
        if tag not in VOID:
            self.stack.append((tag, classes))
        if tag == "div" and "message" in classes and "default" in classes:
            self.current = {"who": "", "when": "", "text": "", "reply": False}
            self.messages.append(self.current)
            return
        if self.current is None:
            return
        if tag == "div" and "reply_to" in classes:
            self.current["reply"] = True
        if tag == "div" and classes == ["from_name"] and not self.current["text"]:
            self.field = "who"
            self.current["who"] = ""
        elif tag == "div" and "date" in classes and "details" in classes:
            self.current["when"] = attrs.get("title") or ""
        elif tag == "div" and classes == ["text"]:
            self.field = "text"
        elif tag == "br" and self.field == "text":
            self.current["text"] += "\n"

    def handle_endtag(self, tag):
        if self.stack:
            _, classes = self.stack.pop()
            if tag == "div" and classes in (["from_name"], ["text"]):
                self.field = None

    def handle_data(self, data):
        if self.current is not None and self.field:
            self.current[self.field] += data


def _telegram_html(paths):
    messages, last = [], ""
    for path in paths:
        parser = _TelegramHtml()
        parser.feed(path.read_text(encoding="utf-8", errors="replace"))
        for m in parser.messages:
            who = m["who"].strip() or last  # a run of messages shows the name once
            last = who
            messages.append((m["when"].split(" UTC")[0].strip(), who, m["text"]))
    return messages


def _telegram_json(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    messages = []
    for m in data.get("messages") or []:
        if m.get("type") != "message":
            continue
        text = m.get("text")
        if isinstance(text, list):
            text = "".join(t if isinstance(t, str) else str(t.get("text") or "") for t in text)
        messages.append((str(m.get("date") or "").replace("T", " "), str(m.get("from") or ""), str(text or "")))
    return messages


def _whatsapp(path):
    messages = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.replace("‎", "").replace(" ", " ")
        match = WHATSAPP.match(line)
        if match:
            day, time, who, text = match.groups()
            messages.append([f"{day} {time}", who.strip(), text])
        elif messages and line.strip():
            messages[-1][2] += "\n" + line  # a message over several lines
    return [tuple(m) for m in messages]


def read_export(export):
    """(when, who, text) for every message in the export, and the format's name."""
    export = Path(export)
    if export.is_dir():
        pages = sorted(export.glob("messages*.html"), key=lambda p: int(re.sub(r"\D", "", p.stem) or 1))
        if pages:
            return _telegram_html(pages), "Telegram (HTML)"
        if (export / "result.json").is_file():
            return _telegram_json(export / "result.json"), "Telegram (JSON)"
        texts = sorted(export.glob("*.txt"))
        if texts:
            return _whatsapp(texts[0]), "WhatsApp"
        raise Refused(f"{export} holds no chat export this reads: Telegram's messages*.html or result.json, "
                      f"or WhatsApp's .txt")
    if export.suffix.lower() == ".json":
        return _telegram_json(export), "Telegram (JSON)"
    if export.suffix.lower() in (".html", ".htm"):
        return _telegram_html([export]), "Telegram (HTML)"
    if export.suffix.lower() == ".txt":
        return _whatsapp(export), "WhatsApp"
    raise Refused(f"{export} isn't a chat export this reads (a Telegram export folder or result.json, or a "
                  f"WhatsApp .txt)")


def _inside_git(path):
    for folder in [path.parent, *path.parent.parents]:
        if (folder / ".git").exists():
            return folder
    return None


def _matches(who, people):
    lowered = who.lower()
    return any(p and p.lower() in lowered for p in people)


def convert(export, people, out):
    """Write the members' messages to `out`, one a line; return counts. Nothing flagged is written."""
    import guard

    out = Path(out).expanduser().resolve()
    repo = _inside_git(out)
    if repo is not None:
        raise Refused(f"{out} is inside the Git repository {repo}. A chat's text must never be committed: write it "
                      f"to a scratch folder outside any repository.")
    people = [p.strip() for p in people if p.strip()]
    if not people:
        raise Refused("Name the team members with --people (first names are enough), so a bot's messages stay out.")
    messages, kind = read_export(export)
    kept, held, others, per_person, dates = [], 0, 0, {}, []
    for when, who, text in messages:
        text = re.sub(r"[ \t]+", " ", text or "").strip()
        if not text:
            continue
        if not _matches(who, people):
            others += 1
            continue
        if guard.scan_text(text) or CODE_LIKE.search(text):
            held += 1
            continue
        kept.append(f"[{when}] {who}: {text}")
        per_person[who] = per_person.get(who, 0) + 1
        dates.append(when)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(kept) + ("\n" if kept else ""), encoding="utf-8")
    return {"format": kind, "out": str(out), "kept": len(kept), "held_back": held, "others": others,
            "people": per_person, "first": dates[0] if dates else None, "last": dates[-1] if dates else None,
            "approx_tokens": sum(len(k) for k in kept) // 4}


def report_lines(result):
    lines = [f"Read a {result['format']} export: {result['kept']} messages from the team kept, "
             f"{result['others']} from others (bots, agents, people not named) left out, "
             f"{result['held_back']} held back because they looked like a code, a key or a contact detail."]
    if result["kept"]:
        lines.append(f"From {result['first']} to {result['last']}, about {result['approx_tokens']:,} tokens; "
                     + ", ".join(f"{who} {n}" for who, n in sorted(result["people"].items(), key=lambda x: -x[1])))
    lines.append(f"Written to {result['out']}. Read it there; keep only paraphrased themes, by month and who, in "
                 f"the project. Delete the file when the research is done.")
    return lines

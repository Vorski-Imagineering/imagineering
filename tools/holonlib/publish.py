"""The publish check: what a document must pass before it goes public. It reads only; it changes nothing.

`holon.py publish-check <document id>` looks at the document's files and the flow it belongs to:

- **guard**: the sensitive-information scan (tools/guard.py) over the document's text files;
- **word for word**: no sentence from a response in the flow, or from the flow's exploration notes, appears in
  the document word for word (internal words stay internal). One exception: a member's own sentence inside a
  quote marked with them, `<q data-by="<person id>">…</q>`, which is how report v1 quotes people by name;
  someone else's words under their name, and the exploration notes, are never let through;
- **endorsements**: every member of the flow's endorsement step (`workshop`) has given their part with a note
  that starts "endorsed";
- **stats**: every number tile on a page (`class="stat"`, keyed by `data-stat`) has a line `key: source` in a
  `<!-- stats: ... -->` comment of the same page, so no number goes public without where it came from;
- **workshop parts**: nothing for the workshop is left on the page (`workshop-only` parts, `changed`
  highlights, the reload line), and nothing unfilled from the template (`{{...}}`).

With `--draft`, only the guard, the word-for-word check and the stats: what must already hold while report v1
is written.

Used by the State of the Nation journey before publishing; any flow with those parts can use it.
"""

import re
from html.parser import HTMLParser
from pathlib import Path

from .project import Refused

MIN_WORDS = 8  # a shorter sentence ("We build tools for teams.") can match by chance
TEXT_SUFFIXES = (".html", ".htm", ".md", ".txt", ".css")
NOTES_NAME = "exploration-notes.md"
SKIP_NOTES_HEADINGS = ("workshop change log",)  # the editor's log describes changes to the public text
ENDORSED = re.compile(r"^\s*endorsed\b", re.I)
LEFTOVER_CLASSES = ("workshop-only", "changed")
BLOCKS = ("p", "li", "div", "section", "h1", "h2", "h3", "h4", "td", "th", "br", "aside", "blockquote")
RELOAD = re.compile(r"location\.reload\s*\(")
LIVE = re.compile(r"<script\b[^>]*\bdata-workshop-live\b")
PLACEHOLDER = re.compile(r"\{\{[^{}\n]{0,80}\}\}")
STATS_COMMENT = re.compile(r"<!--\s*stats:(.*?)-->", re.S)
STAT_LINE = re.compile(r"^\s*([^:\s][^:]*?)\s*:\s*(\S.*)$")


class _Stats(HTMLParser):
    """The data-stat keys of a page's number tiles (elements with class "stat"), in order."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.keys = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "stat" in (attrs.get("class") or "").split():
            self.keys.append((attrs.get("data-stat") or "").strip())


def stats_problems(rel, text):
    """(tiles found, what is wrong): each tile needs a non-empty `key: source` line in a stats comment."""
    parser = _Stats()
    parser.feed(text)
    named = {}
    for block in STATS_COMMENT.findall(text):
        for line in block.splitlines():
            match = STAT_LINE.match(line)
            if match:
                named[match.group(1).strip()] = match.group(2).strip()
    problems = []
    for key in parser.keys:
        if not key:
            problems.append(f"{rel}: a number tile with no data-stat key, so its source can't be named")
        elif not named.get(key) or PLACEHOLDER.search(key) or PLACEHOLDER.search(named[key]):
            problems.append(f"{rel}: the tile \"{key}\" has no source in the page's stats: comment")
    return len(parser.keys), problems


class _Text(HTMLParser):
    """The visible text of a page, the workshop classes it still uses, and who each piece of text is quoted as:
    `quoted[i]` is the set of people whose `<q data-by>` quotes hold `parts[i]`."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts, self.quoted, self.classes, self._skip, self._quotes = [], [], [], 0, []

    def _add(self, text):
        self.parts.append(text)
        self.quoted.append(frozenset(q for q in self._quotes if q))

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self._skip += 1
        if tag == "q":
            self._quotes.append((dict(attrs).get("data-by") or "").strip())
        for name, value in attrs:
            if name == "class" and value:
                self.classes += [c for c in value.split() if c in LEFTOVER_CLASSES]
        if tag in BLOCKS:
            if tag != "br":
                self._quotes.clear()  # a quote never spans blocks: an unclosed <q> ends with its paragraph
            self._add("\n")

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self._skip:
            self._skip -= 1
        if tag == "q" and self._quotes:
            self._quotes.pop()
        if tag in BLOCKS and tag != "br":
            self._quotes.clear()

    def handle_data(self, data):
        if not self._skip:
            self._add(data)


def _parse(text, html=True):
    if not html:
        return [text], [frozenset()], []
    parser = _Text()
    parser.feed(text)
    return parser.parts, parser.quoted, parser.classes


def page_text(text, html=True):
    parts, _, classes = _parse(text, html)
    return "".join(parts), classes


def _split_by_quotes_of(parts, quoted, person):
    """The text inside this person's quotes, and the text outside them (a line break where the other was)."""
    inside = "".join(part if person in by else "\n" for part, by in zip(parts, quoted))
    outside = "".join("\n" if person in by else part for part, by in zip(parts, quoted))
    return " " + normalise(inside) + " ", " " + normalise(outside) + " "


def normalise(text):
    text = text.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    return " ".join(re.findall(r"[^\W_]+(?:'[^\W_]+)*", text.lower()))


def sentences(text):
    """Sentences of at least MIN_WORDS words, split at full stops, line ends and list marks."""
    text = re.sub(r"<!--.*?-->", " ", text, flags=re.S)
    found = []
    for line in text.splitlines():
        line = re.sub(r"^\s*(?:[-*+]|\d+[.)]|#+|>|\|)\s*", "", line)
        for piece in re.split(r"(?<=[.!?;:])\s+|\s+[–—]\s+|\|", line):
            if len(normalise(piece).split()) >= MIN_WORDS:
                found.append(piece.strip())
    return found


def _without_sections(markdown, headings):
    kept, skipping = [], False
    for line in markdown.splitlines():
        match = re.match(r"^(#{1,6})\s+(.*)$", line)
        if match:
            skipping = match.group(2).strip().lower() in headings
        if not skipping:
            kept.append(line)
    return "\n".join(kept)


def _paths(record):
    found = []
    for entry in record.get("files") or []:
        path = entry if isinstance(entry, str) else (entry or {}).get("path") if isinstance(entry, dict) else None
        if path and not re.match(r"^[a-z][a-z0-9+.-]*:", path, re.I):
            found.append(path)
    return found


def _run_for(project, record, run_id):
    if run_id:
        return project.require(run_id, "run")
    ids = [link.get("run") for link in record.get("runs") or [] if link.get("run")]
    ids += [r["id"] for r in project.runs if record["id"] in (r.get("artifacts") or [])]
    found = []
    for rid in ids:
        run = project.get(rid)
        if run is not None and run not in found:
            found.append(run)
    if not found:
        raise Refused(f"{record['id']} isn't part of a flow, so there are no answers or endorsements to check "
                      "against. Name the flow with --run.")
    preferred = [r for r in found if r.get("process") == "state-of-the-nation"]
    return (preferred or found)[0]


def check(project, record_id, run_id=None, step_id="workshop", without=(), draft=False):
    """Every check, as a dict of {name: {"ok": bool, "lines": [...]}}; nothing is written. A draft is checked
    only for what must hold while it is still being written: the guard, no internal words, and every number
    tile's source."""
    import guard

    record = project.require(record_id)
    run = _run_for(project, record, run_id)
    root = project.root
    allow = guard.load_allow(root)
    results = {}

    # The document's own text.
    pages, findings, missing, scanned = [], [], [], []
    for rel in _paths(record):
        path = root / rel
        if guard.sensitive_name(rel):
            findings.append(f"{rel}: a file that holds secrets or personal settings")
        if not path.is_file():
            if not rel.endswith("/"):
                missing.append(rel)
            continue
        if path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        findings += [guard.describe(f).strip() for f in guard.scan_text(text, rel, allow)]
        scanned.append(rel)
        if path.suffix.lower() in (".html", ".htm", ".md", ".txt"):
            pages.append((rel, text))
    notes = [f"{rel} is in the document's files but not on disk" for rel in missing]
    if not pages:
        raise Refused(f"{record_id} has no page or text file on disk to check (its files: "
                      f"{', '.join(_paths(record)) or 'none'}).")
    results["guard"] = {"ok": not findings, "lines": findings or [f"nothing sensitive in {', '.join(scanned)}"]}

    # Word for word: internal sentences that reached the page.
    public, leftovers, parts, quoted = "", [], [], []
    for rel, text in pages:
        page_parts, page_quoted, classes = _parse(text, html=rel.lower().endswith((".html", ".htm")))
        visible = "".join(page_parts)
        public += "\n" + visible
        parts += ["\n"] + page_parts
        quoted += [frozenset()] + page_quoted
        leftovers += [f"{rel}: class \"{c}\"" for c in sorted(set(classes))]
        if RELOAD.search(text):
            leftovers.append(f"{rel}: the workshop's reload line")
        if LIVE.search(text):
            leftovers.append(f"{rel}: the workshop's live-edit script")
        unfilled = PLACEHOLDER.search(visible)
        if unfilled:
            leftovers.append(f"{rel}: unfilled from the template: {unfilled.group(0)}")
    haystack = " " + normalise(public) + " "
    sources, responses, notes_files = [], 0, 0
    for artifact_id in run.get("artifacts") or []:
        other = project.get(artifact_id)
        if other is None or other["id"] == record["id"]:
            continue
        if other.get("type") == "response":
            responses += 1
            text = "\n".join(str(a.get("text") or "") for a in other.get("answers") or [] if isinstance(a, dict))
            sources.append((other["id"], text, str(other.get("by") or "").strip()))
        for rel in _paths(other):
            if Path(rel).name == NOTES_NAME and (root / rel).is_file():
                notes_files += 1
                kept = (root / rel).read_text(encoding="utf-8", errors="replace")
                sources.append((rel, _without_sections(kept, SKIP_NOTES_HEADINGS), None))
    copied, counted, quoted_ok, split = [], 0, 0, {}
    for source, text, person in sources:
        if person and person not in split:
            split[person] = _split_by_quotes_of(parts, quoted, person)
        for sentence in sentences(text):
            counted += 1
            needle = " " + normalise(sentence) + " "
            if needle not in haystack:
                continue
            # A member's own sentence may stand whole inside a quote marked with them; anywhere else it counts.
            if person and needle in split[person][0] and needle not in split[person][1]:
                quoted_ok += 1
                continue
            copied.append(f"from {source}: \"{sentence}\"")
    said = (f"{counted} sentences from {responses} response{'s' if responses != 1 else ''} and "
            f"{notes_files} exploration notes file{'s' if notes_files != 1 else ''}; none on the page"
            + (f" outside a quote marked with who said it ({quoted_ok} quoted)" if quoted_ok else ""))
    if not notes_files:
        notes.append(f"the flow has no {NOTES_NAME} among its documents' files, so only responses were compared")
    results["word for word"] = {"ok": not copied, "lines": copied or [said]}

    # Stats: every number tile names its source.
    tiles, missing_sources = 0, []
    for rel, text in pages:
        if rel.lower().endswith((".html", ".htm")):
            found, wrong = stats_problems(rel, text)
            tiles += found
            missing_sources += wrong
    results["stats"] = {"ok": not missing_sources,
                        "lines": missing_sources or ([f"{tiles} number tile{'s' if tiles != 1 else ''}, each with "
                                                      "its source"] if tiles else ["no stats on the page"])}

    if draft:
        return {"document": record["id"], "run": run["id"], "checks": results,
                "ok": all(c["ok"] for c in results.values()), "notes": notes, "draft": True}

    # Endorsements.
    step = next((s for s in run.get("steps") or [] if s.get("id") == step_id), None)
    if step is None:
        results["endorsements"] = {"ok": False, "lines": [f"{run['id']} has no step {step_id!r} to hold endorsements"]}
    else:
        people = [p["person"] for p in step.get("people") or []]
        people += [p for p in run.get("participants") or [] if p not in people]
        parts = {p["person"]: p for p in step.get("people") or []}
        missing, excused, endorsed = [], [], 0
        for person in people:
            part = parts.get(person) or {}
            if part.get("done") and ENDORSED.match(str(part.get("note") or "")):
                endorsed += 1
                continue
            said = "no answer yet" if not part.get("done") else f"said \"{part.get('note') or 'nothing'}\""
            (excused if person in without else missing).append(f"{_name(project, person)}: {said}")
        lines = [f"{endorsed} of {len(people)} endorsed"]
        lines += [f"not endorsed: {m}" for m in missing]
        lines += [f"going on without, on the lead's say-so: {e}" for e in excused]
        results["endorsements"] = {"ok": not missing and bool(people), "lines": lines}

    results["workshop parts"] = {"ok": not leftovers,
                                 "lines": [f"still on the page: {l}" for l in leftovers] or ["none left"]}
    return {"document": record["id"], "run": run["id"], "checks": results,
            "ok": all(c["ok"] for c in results.values()), "notes": notes}


def _name(project, person_id):
    person = project.get(person_id)
    return person["name"] if person else person_id


def report_lines(result):
    lines = [f"Publish check for {result['document']} (flow {result['run']}):"]
    for name, outcome in result["checks"].items():
        lines.append(f"{'PASS' if outcome['ok'] else 'FAIL'}  {name}")
        lines += ["      " + l for l in outcome["lines"]]
    lines += ["Note: " + n for n in result.get("notes") or []]
    failed = [n for n, c in result["checks"].items() if not c["ok"]]
    done = "The draft passes; endorsements and the tidy-up are checked before publishing." if result.get("draft") \
        else "Ready to publish."
    lines.append(done if not failed else f"Not ready: {', '.join(failed)}.")
    return lines

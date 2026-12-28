"""The model's fixed words: bands, evidence labels, ids, slugs, field orders and the clock."""

import os
import re
import unicodedata
from datetime import datetime

BANDS = ("not started", "active", "waiting", "finished")
EVIDENCE = ("assumed", "reported", "observed", "simulated", "validated", "contradicted")
KINDS_OF_REPO = ("organisation", "programme", "project")
WHO_KINDS = ("person", "role", "everyone", "any")
#: How a change was made, as the log records it.
VIA = ("person", "assistant", "script")
#: How a process worked on a record. made/used are the first words, kept for older links.
LINK_ROLES = ("starts", "drafts", "reviews", "revises", "uses", "made", "used")
#: Where a decision stands (its state), and the band each state goes with.
DECISION_STATES = {"agreed": "finished", "proposed": "active", "superseded": "finished"}
#: Fields that hold a calendar date (YYYY-MM-DD) when they are set.
DATE_FIELDS = ("decided_on", "held_on", "asked_on", "answered_on")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

PART = r"[a-z0-9]+(?:-[a-z0-9]+)*"
ID_RE = re.compile(rf"^({PART}):({PART})/({PART})$")

ORDER = {
    "holon": ["name", "short", "kind", "description", "parent", "children", "github", "types",
              "plugin_version", "schema_version", "migrations", "document_folders"],
    "run": ["id", "process", "title", "state", "band", "step", "started", "started_by", "responsible", "deadline",
            "participants", "outline", "steps", "artifacts", "parent", "in_step", "children", "links", "rounds", "stand"],
    "step": ["id", "name", "state", "band", "complete", "people"],
    "part": ["person", "asked", "due", "done", "given", "artifact", "note"],
    "artifact": ["id", "type", "title", "state", "band", "body", "files", "runs", "outline", "evidence",
                 "approved", "created", "updated", "folder", "purpose", "readers", "owner"],
    "person": ["id", "name", "organisation", "role", "bio"],
    "action": ["when", "who", "did", "on", "why", "via", "change", "checkin"],
    # Activities and time reports (timelog.py): one record a line in data/activities/ and data/time/.
    "activity": ["id", "who", "attendees", "start", "end", "kind", "what", "source", "ref", "evidence", "retracted", "written"],
    "time": ["id", "who", "day", "tz", "hours", "lines", "replaces", "withdrawn", "suggested", "confirmed",
             "reported_late", "written"],
}


def slugify(text, max_len=60):
    ascii_text = unicodedata.normalize("NFKD", str(text)).encode("ascii", "ignore").decode("ascii")
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_text.lower()).strip("-")
    slug = slug[:max_len].rstrip("-")
    if not slug:
        raise ValueError(f"can't make a short name from {text!r}")
    return slug


def make_id(short, kind, slug):
    record_id = f"{short}:{kind}/{slug}"
    parse_id(record_id)
    return record_id


def parse_id(record_id):
    match = ID_RE.match(str(record_id))
    if not match:
        raise ValueError(f"{record_id!r} is not an id like riverside:run/chapter-3")
    return match.groups()


def now():
    override = os.environ.get("HOLON_NOW")
    if override:
        return override
    return datetime.now().astimezone().replace(microsecond=0).isoformat()


def today():
    return now()[:10]

"""The text of the project's Markdown documents, formatted for the dashboard.

Pages opened from disk can't read files beside them, only load scripts. So the documents' Markdown is turned
into HTML here, on this computer, and written as one data file in the viewer folder
(`HOLON.data("doc-texts", [...])`), which the standard document page loads. It is built, never committed: the
viewer's own .gitignore lists it. A document whose files include an HTML page is shown as that page instead,
so it isn't written here.
"""
from __future__ import annotations

import re
from pathlib import Path

from . import datafile, docpage, layout

NAME = "doc-texts.js"
FRONT_MATTER = re.compile(r"\A---\s*\n.*?\n---\s*\n", re.S)


def _path(entry):
    path = entry if isinstance(entry, str) else (entry or {}).get("path") if isinstance(entry, dict) else None
    if not path or re.match(r"^[a-z][a-z0-9+.-]*:", path, re.I):
        return None
    return path


def _paths(record):
    return [p for p in (_path(f) for f in record.get("files") or []) if p]


def has_page(record):
    """True when the record's files include an HTML page of its own: the page is what people see."""
    return any(p.lower().endswith((".html", ".htm")) for p in _paths(record))


def markdown_file(record):
    """The record's first Markdown file (a path from the project root), or None."""
    return next((p for p in _paths(record) if p.lower().endswith(".md")), None)


def records(root):
    root = Path(root)
    found = []
    for path in sorted((root / layout.ARTIFACTS).glob("*/records.js")):
        _, recs = datafile.read(path)
        found += [r for r in recs if isinstance(r, dict) and r.get("id")]
    return found


def render(text):
    """A Markdown document as HTML, without any front matter."""
    return docpage.markdown(FRONT_MATTER.sub("", text.replace("\r\n", "\n")))


def document_types(root):
    """The record types the dashboard lists as documents: "document", and any type the catalogue marks so."""
    _, entries = datafile.read(Path(root) / layout.IMAGINEERING / "catalogue.js")
    return {"document"} | {e.get("id") for e in entries if e.get("kind") == "type" and e.get("document")}


def entries(root):
    root = Path(root).resolve()
    kinds = document_types(root)
    out = []
    for record in records(root):
        if record.get("type") not in kinds or has_page(record):
            continue
        rel = markdown_file(record)
        if not rel:
            continue
        source = (root / rel).resolve()
        if root not in source.parents or not source.is_file():
            out.append({"id": record["id"], "path": rel, "missing": True})
            continue
        out.append({"id": record["id"], "path": rel,
                    "html": render(source.read_text(encoding="utf-8", errors="replace"))})
    return out


def write(root):
    """Write the viewer's doc-texts.js when the pages are built here; return its path, or None."""
    root = Path(root)
    viewer = root / layout.viewer(root)
    if not (viewer / "holon-pages.js").is_file():
        return None
    target = viewer / NAME
    datafile.write(target, "doc-texts", entries(root), order=["id", "path", "missing", "html"])
    return target

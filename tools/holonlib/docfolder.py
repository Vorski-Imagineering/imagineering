"""Where a flow's documents go: the project's documents folder, never `.imagineering/`.

`.imagineering/` holds the records and the machinery. Everything people read (reports, baselines,
invitations, questionnaires, workshop pages, notes) goes where people look for documents:

    <documents folder>/<flow slug>/

The documents folder is the first of the project's `document_folders` (the holon record's existing field;
`init` records the repository's own `docs/` there). With none recorded it is the project's `Documents/` (or a
`docs/`, `documents/`, `doc/` folder it already has). With none of those either, there is no default: the
assistant asks the person once and records it with `holon.py documents-folder --set <folder>`.

A page that links the viewer (its theme, its scripts) is relinked for wherever it lands: `holon.py template`
does it when it copies an HTML template, and `move-documents` when it moves a page.
"""

import os
import re
import subprocess
from pathlib import Path

from . import datafile, layout, model
from .directory import DEFAULT_FOLDERS, all_artifact_records, paths

DOCUMENT_ALIASES = ("Documents", "documents", "docs", "doc")
HIDDEN = ".imagineering/"
DATA = ".imagineering/data/"
# A link to the viewer, whatever depth it was written for: ../../../../viewer/theme.css,
# .imagineering/viewer/theme.css, ../.imagineering/viewer/holon-pages.js ...
VIEWER_LINK = re.compile(r"""((?:href|src)\s*=\s*["'])(?:\.\./)*(?:\./)?(?:\.imagineering/)?viewer/""")


class Refused(Exception):
    pass


def _holon(root):
    try:
        _, holon = datafile.read(Path(root) / layout.holon(root))
    except (FileNotFoundError, datafile.DataFileError):
        return {}
    return holon[0] if holon else {}


def _existing(root, names):
    """The repository's own folder with one of these names, an exact match first, then whatever its case."""
    folders = [p.name for p in Path(root).iterdir() if p.is_dir() and not p.name.startswith(".")]
    for name in names:
        if name in folders:
            return name
    for name in names:
        loose = [f for f in folders if f.lower() == name.lower()]
        if loose:
            return loose[0]
    return None


def clean(folder):
    """A folder as the project records it: relative, forward slashes, no trailing slash. Refuses a folder
    outside the project or inside .imagineering/."""
    text = str(folder or "").strip().replace("\\", "/").strip("/")
    while text.startswith("./"):
        text = text[2:]
    parts = [p for p in text.split("/") if p not in ("", ".")]
    if not parts or Path(str(folder)).is_absolute() or ".." in parts:
        raise Refused(f"{folder!r} isn't a folder inside the project: give a path like Documents or docs/reports")
    if parts[0].startswith("."):
        raise Refused(f"{folder!r} is hidden: documents go where people look for them, never in "
                      f"{parts[0]}/. Give a folder like Documents or docs.")
    return "/".join(parts)


def documents_folder(root):
    """(folder, how) for the project's documents folder, or (None, why not) when there is none to use yet."""
    root = Path(root)
    recorded = _holon(root).get("document_folders") or []
    if recorded:
        try:
            return clean(recorded[0]), "recorded"
        except Refused:
            pass  # a hidden folder recorded by hand: fall back to what the repository has
    found = _existing(root, DOCUMENT_ALIASES)
    if found:
        return found, "found"
    return None, ("The project has no documents folder yet. Ask the person once where the project keeps its "
                  "documents (Documents, docs, or another folder), then record it: "
                  "holon.py documents-folder --set <folder> --why \"<their answer>\".")


def require(root):
    folder, how = documents_folder(root)
    if folder is None:
        raise Refused(how)
    return folder


def flow_slug(run_id):
    """The slug of a run id (demo:run/state-of-the-nation-2026 -> state-of-the-nation-2026)."""
    return model.parse_id(run_id)[2]


def flow_folder(root, slug):
    """<documents folder>/<slug>, as a path relative to the project."""
    return f"{require(root)}/{model.slugify(slug)}"


def set_documents_folder(project, folder):
    """Record folder as the project's documents folder (first in document_folders). Returns the change, or
    None when it already was."""
    folder = clean(folder)
    if (project.root / folder).exists() and not (project.root / folder).is_dir():
        raise Refused(f"{folder} is a file, not a folder")
    before = project.holon.get("document_folders")
    current = list(before or [])
    if not current:
        defaults = list(DEFAULT_FOLDERS if layout.compact(project.root) else ("docs", "research", "plan"))
        current = [f for f in defaults[1:]]
    rest = [f for f in current if f != folder]
    if before and before[0] == folder:
        return None
    after = [folder] + rest
    project.holon["document_folders"] = after
    (project.root / folder).mkdir(parents=True, exist_ok=True)
    return {"document_folders": [before, after]}


def viewer_href(root, page_dir):
    """The relative link from a page in page_dir (relative to root) to the viewer folder, with a slash."""
    root = Path(root)
    rel = os.path.relpath(root / layout.viewer(root), root / page_dir)
    return Path(rel).as_posix().rstrip("/") + "/"


def relink(text, root, page_dir):
    """The page's links to the viewer, rewritten for a page in page_dir."""
    href = viewer_href(root, page_dir)
    return VIEWER_LINK.sub(lambda m: m.group(1) + href, text)


def relink_file(root, page):
    """Rewrite a page's viewer links in place, for where it is. Returns True if anything changed."""
    root, page = Path(root), Path(page)
    full = page if page.is_absolute() else root / page
    if full.suffix.lower() not in (".html", ".htm") or not full.is_file():
        return False
    try:
        page_dir = full.parent.resolve().relative_to(root.resolve())
    except ValueError:
        return False
    text = full.read_text(encoding="utf-8")
    new = relink(text, root, page_dir)
    if new == text:
        return False
    full.write_text(new, encoding="utf-8")
    return True


# ---- documents left in .imagineering/data/ ---------------------------------------------------------


def hidden(path):
    return str(path).replace("\\", "/").lstrip("/").startswith(DATA)


def _target_slug(record, rel):
    """The flow folder a hidden file belongs in: its flow's slug, else the folder it was kept in."""
    for link in record.get("runs") or []:
        run = link.get("run") if isinstance(link, dict) else link
        try:
            return flow_slug(run)
        except (TypeError, ValueError):
            continue
    parts = rel.split("/")
    # .imagineering/data/artifacts/<type>/<slug>/...
    if len(parts) > 5 and parts[2] == "artifacts":
        return parts[4]
    return model.slugify(record.get("title") or record["id"].rsplit("/", 1)[-1])


def _tail(rel):
    """The part of a hidden path kept under the flow folder: what follows artifacts/<type>/<slug>/."""
    parts = rel.split("/")
    if len(parts) > 5 and parts[2] == "artifacts":
        return "/".join(parts[5:])
    return parts[-1]


def misplaced(root):
    """[(record, [hidden paths])] for every record with files under .imagineering/data/."""
    out = []
    for record in all_artifact_records(root):
        bad = [p for p in paths(record) if "://" not in p and hidden(p)]
        if bad:
            out.append((record, bad))
    return out


def problems(root):
    """Plain sentences for doctor: documents kept where people don't look."""
    found = misplaced(root)
    if not found:
        return []
    folder, _ = documents_folder(root)
    where = f"{folder}/<flow>/" if folder else "the project's documents folder"
    ids = ", ".join(r["id"] for r, _ in found)
    return [f"{len(found)} document record{'s' if len(found) != 1 else ''} keep{'s' if len(found) == 1 else ''} "
            f"files in .imagineering/data/, where nobody looks for them ({ids}). Documents belong in {where}. "
            "Show the person what would move (holon.py move-documents --dry-run) and, on their yes, "
            "run holon.py move-documents --why \"<their yes>\"."]


def plan_moves(root, record_ids=None):
    """[(record, [(old, new)])] for the hidden files of the named records (all of them by default)."""
    folder = require(root)
    plan = []
    for record, bad in misplaced(root):
        if record_ids and record["id"] not in record_ids:
            continue
        moves = []
        for rel in bad:
            clean_rel = rel.replace("\\", "/").lstrip("/")
            moves.append((rel, f"{folder}/{_target_slug(record, clean_rel)}/{_tail(clean_rel)}"))
        plan.append((record, moves))
    if record_ids:
        missing = set(record_ids) - {r["id"] for r, _ in plan}
        if missing:
            raise Refused(f"{', '.join(sorted(missing))}: no files in .imagineering/data/ to move")
    return plan


def _git_tracked(root, rel):
    return subprocess.run(["git", "-C", str(root), "ls-files", "--error-unmatch", "--", rel],
                          capture_output=True, text=True).returncode == 0


def move_file(root, old, new):
    """git mv when Git knows the file, else a plain move; a folder (a trailing /) moves whole. Relinks the
    viewer in any page that moved."""
    root = Path(root)
    src, dst = root / old.rstrip("/"), root / new.rstrip("/")
    if not src.exists():
        raise Refused(f"{old} isn't there to move")
    if dst.exists():
        raise Refused(f"{new} already exists; nothing was moved. Move it by hand or choose another name.")
    dst.parent.mkdir(parents=True, exist_ok=True)
    if _git_tracked(root, old.rstrip("/")):
        done = subprocess.run(["git", "-C", str(root), "mv", "--", old.rstrip("/"), new.rstrip("/")],
                              capture_output=True, text=True)
        if done.returncode != 0:
            raise Refused(f"git mv {old} {new} failed: {done.stderr.strip()}")
    else:
        os.replace(src, dst)
    pages = [dst] if dst.is_file() else sorted(dst.rglob("*.htm*"))
    for page in pages:
        relink_file(root, page)

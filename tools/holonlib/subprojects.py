"""A project's sub-projects: the repositories it is made of, and which of them are on this computer.

The list is kept in one place a project, never two:

- in the project's record, `children` in holon.js, one entry a sub-project: {"name", "path", "github",
  "description"}, written only by `holon.py sub-projects add` and `remove`;
- or, in holon-control's checkout (Holons), in its `portfolio.json`, which bin/holons, clone-repo and
  sync-all already keep. A portfolio there *is* the list; the record's stays empty.

A page opened from disk can't see whether a folder exists, so `look` does that here and `write` puts what it
saw in the viewer's sub-projects.js. That file says what is on one computer, so it is never committed (the
viewer's .gitignore lists it). Nothing is fetched: branch and last commit are read from the local checkout.

A sub-project can be shared with another project: kept in that project's folder and linked from this one by a
path that goes up first ("../Gaia/Pop-Up Village"). If it isn't at that path, and the project sits inside the
Holons workspace, it is looked for by its GitHub address in the workspace's portfolio.json, so a move there
doesn't lose it.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path, PurePosixPath

from . import datafile, layout, model, queries

NAME = "sub-projects.js"
PORTFOLIO = "portfolio.json"
ENTRY_ORDER = ["name", "path", "github", "description"]
RECORD_ORDER = ["name", "path", "group", "github", "description", "listed", "here", "git", "worktree", "branch",
                "last_commit", "imagineering", "dashboard", "shared"]
SCAN_DEPTH = 4  # how far down the project's folder unlisted repositories are looked for
SKIP_DIRS = {"node_modules", "vendor", "__pycache__", "venv"}
SHARED_GROUP = "Shared with other projects"  # the group of sub-projects kept outside this project's folder


class Refused(Exception):
    pass


# ---- the list ---------------------------------------------------------------------------------


def portfolio(root):
    """holon-control's portfolio.json in this folder, read, or None when there isn't one of that shape."""
    path = Path(root) / PORTFOLIO
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(data, dict) or data.get("version") != 1 or not isinstance(data.get("repositories"), list):
        return None
    return data


def github_url(value):
    """A web address for where a repository lives: owner/name, an https address or git@github.com:owner/name."""
    value = str(value or "").strip()
    if not value:
        return None
    ssh = re.match(r"^git@([^:]+):(.+?)(?:\.git)?/?$", value)
    if ssh:
        return f"https://{ssh.group(1)}/{ssh.group(2)}"
    if re.match(r"^https?://", value):
        return re.sub(r"\.git/?$", "", value).rstrip("/")
    if re.match(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$", value):
        return "https://github.com/" + re.sub(r"\.git$", "", value)
    return None


def outside(path):
    """True when a sub-project's path leads out of the project's folder (it starts by going up)."""
    parts = PurePosixPath(clean_path(path)).parts if path else ()
    return bool(parts) and parts[0] == ".."


def _group(path):
    if outside(path):
        return SHARED_GROUP
    parts = PurePosixPath(path).parts if path else ()
    return parts[0] if len(parts) > 1 else None


def from_portfolio(data):
    entries = []
    for repo in data.get("repositories") or []:
        if not isinstance(repo, dict):
            continue
        checkouts = [c for c in repo.get("checkouts") or [] if isinstance(c, dict) and c.get("path")]
        primary = next((c for c in checkouts if c.get("type") == "primary"), checkouts[0] if checkouts else None)
        path = primary["path"] if primary else None
        holon = repo.get("holon")
        entries.append({"name": repo.get("name") or (PurePosixPath(path).name if path else repo.get("id")),
                        "path": path, "group": holon if holon and holon != "(unassigned)" else
                        _group(path) if path else "No place set",
                        "github": github_url(repo.get("remote")), "description": repo.get("description"),
                        "also": [clean_path(c["path"]) for c in checkouts if c is not primary]})
    return entries


def from_record(holon):
    return [{"name": c.get("name") or PurePosixPath(c.get("path") or "").name, "path": c.get("path"),
             "group": _group(c.get("path")), "github": github_url(c.get("github")),
             "description": c.get("description")}
            for c in holon.get("children") or [] if isinstance(c, dict)]


def listed(root, holon=None):
    """(where the list is kept, its entries): ("portfolio.json", [...]) or ("record", [...])."""
    data = portfolio(root)
    if data is not None:
        return PORTFOLIO, from_portfolio(data)
    if holon is None:
        holon = _holon(Path(root))
    return "record", from_record(holon or {})


def problems(entry):
    """What is wrong with one entry of a project record's children, as plain sentences."""
    if not isinstance(entry, dict):
        return ["a sub-project should be {\"name\", \"path\", \"github\", \"description\"}"]
    found = []
    path = entry.get("path")
    if not isinstance(path, str) or not path.strip():
        found.append("a sub-project needs a path: where it is checked out, from this project's folder")
    elif path.startswith("/") or re.match(r"^[A-Za-z]:", path) or "\\" in path or _goes_back(path):
        found.append(f"the path {path!r} should lead from this project's folder, with / between folders: inside "
                     "it, or for a shared sub-project kept elsewhere, up first (../Other project/Its folder)")
    if not isinstance(entry.get("name"), str) or not entry.get("name", "").strip():
        found.append("a sub-project needs a name")
    if entry.get("github") is not None and not github_url(entry.get("github")):
        found.append(f"{entry.get('github')!r} isn't a GitHub address (owner/name or https://...)")
    return found


def add_child(project, entry, who, why):
    """List a sub-project in the project's own record: checked, saved and logged. Returns the entry as stored."""
    from .project import Refused as ProjectRefused  # the error the commands report; project.py imports this module

    children = project.holon.get("children")
    children = children if isinstance(children, list) else []
    refused = problems(entry)
    if any(clean_path(c.get("path")) == entry.get("path") for c in children if isinstance(c, dict)):
        refused.append(f"a sub-project is already listed at {entry.get('path')!r}")
    if refused:
        raise ProjectRefused("; ".join(refused))
    entry = {k: v for k, v in entry.items() if v is not None}
    project.holon["children"] = children + [entry]
    project.save()
    project.log(who, "added sub-project", [], why, change={"children": [None, entry]})
    return entry


def _goes_back(path):
    """True when ".." comes after a folder name (a/../b), or the path is only ups: only leading ups are allowed."""
    parts = PurePosixPath(clean_path(path)).parts
    ups = 0
    while ups < len(parts) and parts[ups] == "..":
        ups += 1
    return ups == len(parts) or ".." in parts[ups:]


def clean_path(path):
    text = str(path or "").strip().replace("\\", "/").rstrip("/")
    while text.startswith("./"):
        text = text[2:]
    return text


# ---- looking on this computer -----------------------------------------------------------------


def _holon(folder):
    try:
        records = datafile.read(folder / layout.holon(folder))[1]
    except (datafile.DataFileError, OSError):
        return None
    return records[0] if records and isinstance(records[0], dict) else None


def git_dir(folder):
    """(the folder's Git directory, True when it is a worktree), or (None, False) when it isn't a checkout."""
    dot = Path(folder) / ".git"
    if dot.is_dir():
        return dot, False
    if dot.is_file():
        try:
            line = dot.read_text(encoding="utf-8").strip()
        except OSError:
            return None, False
        if line.startswith("gitdir:"):
            target = Path(line[7:].strip())
            target = target if target.is_absolute() else (Path(folder) / target)
            return target, "/worktrees/" in target.as_posix()
    return None, False


def _branch(gitdir):
    try:
        head = (Path(gitdir) / "HEAD").read_text(encoding="utf-8").strip()
    except OSError:
        return None
    return head[len("ref: refs/heads/"):] if head.startswith("ref: refs/heads/") else "detached"


def _last_commit(folder):
    try:
        out = subprocess.run(["git", "-C", str(folder), "log", "-1", "--format=%cI"], capture_output=True,
                             text=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return None
    return out.stdout.strip() or None if out.returncode == 0 else None


def _records(folder, path):
    try:
        return datafile.read(folder / path)[1]
    except (datafile.DataFileError, OSError):
        return []


def imagineering(folder):
    """What a child that is an Imagineering project says of itself, and the counts its own Home shows."""
    folder = Path(folder)
    holon = _holon(folder) if layout.exists(folder) else None
    if holon is None:
        return None
    runs = _records(folder, layout.runs(folder))
    open_flows = sum(1 for r in runs if r.get("band") != "finished")
    people = [{k: p[k] for k in ("id", "name", "github") if p.get(k)}
              for p in _records(folder, layout.people(folder))]
    try:  # the page works out "overdue" itself: this file can be days old
        waiting = [{k: v for k, v in item.items() if k != "overdue"} for item in queries.owed(runs)]
    except (KeyError, TypeError, AttributeError):  # a damaged runs file mustn't stop the parent's pages
        waiting = []
    document_types = {"document"} | {e.get("id") for e in _records(folder, layout.IMAGINEERING / "catalogue.js")
                                      if e.get("kind") == "type" and e.get("document")}
    open_todos = documents = 0
    for type_id in holon.get("types") or []:
        for record in _records(folder, layout.artifact(folder, type_id)):
            if type_id == "to-do" and record.get("band") != "finished":
                open_todos += 1
            if record.get("type", type_id) in document_types:
                documents += 1
    return {"name": holon.get("name"), "short": holon.get("short"), "kind": holon.get("kind"),
            "description": holon.get("description"), "release": holon.get("plugin_version"),
            "flows": open_flows, "todos": open_todos, "documents": documents,
            "people": people, "waiting": waiting}


def _dashboard(folder, path):
    for name in ("Dashboard.html", "Dashboard (single file).html"):
        if (folder / name).is_file():
            return f"{path}/{name}"
    return None


def workspace_portfolio(root):
    """(the folder, its portfolio.json read) of the Holons workspace this project sits in, or (None, None)."""
    for folder in Path(root).resolve().parents:
        data = portfolio(folder)
        if data is not None:
            return folder, data
    return None, None


def find_shared(root, github):
    """Where a shared sub-project is checked out, found by its GitHub address in the workspace's portfolio:
    a path from this project's folder (../...), or None."""
    github = github_url(github)
    folder, data = workspace_portfolio(root)
    if not github or data is None:
        return None
    for entry in from_portfolio(data):
        if entry.get("path") and entry.get("github") and entry["github"].lower() == github.lower():
            place = folder / entry["path"]
            if place.is_dir():
                return clean_path(os.path.relpath(place, Path(root).resolve()).replace(os.sep, "/"))
    return None


def describe(root, entry):
    """One sub-project as the page shows it: the entry, and what is at its place on this computer."""
    root = Path(root)
    path = clean_path(entry.get("path")) or None
    record = {k: entry.get(k) for k in ("name", "path", "group", "github", "description")}
    record.update({"path": path, "listed": True, "here": False, "git": False})
    if path and outside(path):
        record["shared"] = True
        if not (root / path).is_dir() and entry.get("github"):
            path = find_shared(root, entry.get("github")) or path  # moved within the workspace: follow it
            record["path"] = path
    folder = root / path if path else None
    if folder is None or not folder.is_dir():
        return record
    record["here"] = True
    gitdir, worktree = git_dir(folder)
    if gitdir is not None:
        record.update({"git": True, "branch": _branch(gitdir), "last_commit": _last_commit(folder)})
        if worktree:
            record["worktree"] = True
    info = imagineering(folder)
    if info:
        record["imagineering"] = info
        record["dashboard"] = _dashboard(folder, path)
        if not record.get("description"):
            record["description"] = info.get("description")
    if not record.get("github") and gitdir is not None:
        record["github"] = github_url(remote(folder))
    return record


def missing(root):
    """The sub-projects the project's record lists that aren't on this computer: [{"name", "path", "github"}].
    Cheap (no Git calls), for the session-start note. A portfolio's list (Holons) is left out: there, most
    repositories are missing on purpose."""
    root = Path(root)
    source, entries = listed(root)
    if source != "record":
        return []
    out = []
    for entry in entries:
        path = clean_path(entry.get("path"))
        if not path or (root / path).is_dir():
            continue
        if outside(path) and entry.get("github") and find_shared(root, entry["github"]):
            continue
        out.append({"name": entry.get("name"), "path": path, "github": entry.get("github")})
    return out


def projects_here(root):
    """The listed sub-projects that are Imagineering projects on this computer: [{"name", "path", "folder"}],
    path from this project's folder. Only a project record's list: a portfolio's (Holons) is left out."""
    root = Path(root)
    source, entries = listed(root)
    if source != "record":
        return []
    out = []
    for entry in entries:
        path = clean_path(entry.get("path"))
        if path and outside(path) and not (root / path).is_dir() and entry.get("github"):
            path = find_shared(root, entry["github"]) or path
        folder = root / path if path else None
        if folder is not None and folder.is_dir() and layout.exists(folder) and _holon(folder) is not None:
            out.append({"name": entry.get("name") or PurePosixPath(path).name, "path": path, "folder": folder})
    return out


def _fold(text):
    """A name compared without case, accents or extra spaces ("Vladimír Dolejš" is "vladimir dolejs")."""
    text = unicodedata.normalize("NFKD", str(text or ""))
    return " ".join("".join(c for c in text if not unicodedata.combining(c)).lower().split())


def same_person(people, person):
    """The person in another project's people who is this one: by GitHub username, then id, then full name."""
    if not person:
        return None
    github = str(person.get("github") or "").lower().lstrip("@")
    tests = [lambda p: github and str(p.get("github") or "").lower().lstrip("@") == github,
             lambda p: p.get("id") == person.get("id"),
             lambda p: _fold(p.get("name")) == _fold(person.get("name"))]
    for test in tests:
        found = [p for p in people if test(p)]
        if len(found) == 1:
            return found[0]
    return None


def remote(folder):
    """The checkout's origin address, or None."""
    try:
        out = subprocess.run(["git", "-C", str(folder), "remote", "get-url", "origin"], capture_output=True,
                             text=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return None
    return out.stdout.strip() or None if out.returncode == 0 else None


def found(root, known, depth=SCAN_DEPTH):
    """Checkouts under the project's folder (not the project itself) whose paths aren't in known."""
    root = Path(root)
    out = []

    def walk(folder, level):
        try:
            children = sorted(p for p in folder.iterdir() if p.is_dir() and not p.is_symlink())
        except OSError:
            return
        for child in children:
            if child.name.startswith(".") or child.name in SKIP_DIRS:
                continue
            rel = child.relative_to(root).as_posix()
            if git_dir(child)[0] is not None and rel not in known:
                out.append(rel)
            if level < depth:
                walk(child, level + 1)

    walk(root, 1)
    return out


def _order(entry):
    """The project's own sub-projects first (its folder, then its subfolders by name), shared ones last."""
    group = entry.get("group")
    rank = 0 if not group else 2 if group == SHARED_GROUP else 1
    return rank, (group or "").lower(), str(entry.get("name") or "").lower()


def look(root, holon=None):
    """{"source", "checked", "sub_projects": [...]}: the listed ones first, in order, then the unlisted ones."""
    root = Path(root)
    source, entries = listed(root, holon)
    entries = sorted(entries, key=_order)
    with ThreadPoolExecutor(max_workers=8) as pool:  # one git call a checkout: side by side, not one by one
        records = list(pool.map(lambda e: describe(root, e), entries))
    known = {r["path"] for r in records if r.get("path")} | {p for e in entries for p in e.get("also") or []}
    if entries:
        for rel in found(root, known):
            extra = describe(root, {"name": PurePosixPath(rel).name, "path": rel, "group": _group(rel)})
            extra["listed"] = False
            records.append(extra)
    return {"source": source, "checked": model.now(), "sub_projects": records}


# ---- the file the page reads --------------------------------------------------------------------


def ignore_line():
    return "/" + NAME


def _ensure_ignored(viewer):
    ignore = viewer / ".gitignore"
    if not ignore.is_file():
        return
    text = ignore.read_text(encoding="utf-8")
    if ignore_line() not in text.splitlines():
        ignore.write_text(text + ("" if text.endswith("\n") or not text else "\n") + ignore_line() + "\n",
                          encoding="utf-8")


def write(root, seen=None):
    """Write the viewer's sub-projects.js when the project has sub-projects (and remove it when it has none
    any more); return what was seen, or None. Only where the pages are built (the viewer has holon-pages.js)."""
    root = Path(root)
    viewer = root / layout.viewer(root)
    target = viewer / NAME
    if not (viewer / "holon-pages.js").is_file():
        return None
    seen = seen or look(root)
    if not seen["sub_projects"]:
        if target.is_file():
            target.unlink()
        return seen
    _ensure_ignored(viewer)
    about = {"about": True, "source": seen["source"], "checked": seen["checked"]}
    clean = [{k: v for k, v in r.items() if v not in (None, False) or k in ("here", "listed")}
             for r in seen["sub_projects"]]
    datafile.write(target, "sub-projects", [about] + clean, order=RECORD_ORDER, compact=True)
    return seen


def text(seen):
    """A plain summary for the assistant to read out."""
    subs = seen["sub_projects"]
    listed_ones = [s for s in subs if s.get("listed")]
    here = [s for s in listed_ones if s.get("here")]
    where = "portfolio.json" if seen["source"] == PORTFOLIO else "the project's record"
    if not listed_ones:
        lines = ["No sub-projects are listed" + (" in portfolio.json." if seen["source"] == PORTFOLIO else
                                                   ". Add one with: holon.py sub-projects add --path <folder>")]
    else:
        lines = [f"{len(listed_ones)} sub-projects (listed in {where}); {len(here)} on this computer, "
                 f"{len(listed_ones) - len(here)} not."]
    group = object()
    for s in listed_ones:
        if s.get("group") != group:
            group = s.get("group")
            lines.append(f"\n{group or 'In this project' + chr(39) + 's folder'}:")
        mark = "here" if s.get("here") else "NOT HERE"
        extra = []
        if s.get("branch"):
            extra.append(s["branch"])
        if s.get("last_commit"):
            extra.append("last commit " + s["last_commit"][:10])
        if s.get("imagineering"):
            extra.append("Imagineering")
        if s.get("here") and not s.get("git"):
            extra.append("a folder, not a Git checkout")
        if s.get("shared"):
            extra.append("shared, kept in another project's folder")
        if not s.get("path"):
            mark = "no place set"
        lines.append(f"  [{mark}] {s.get('name')}  {s.get('path') or ''}" + (f"  ({', '.join(extra)})" if extra else ""))
    unlisted = [s for s in subs if not s.get("listed")]
    if unlisted:
        lines.append(f"\nOn this computer but not listed ({len(unlisted)}):")
        lines += [f"  {s['path']}" for s in unlisted]
    return "\n".join(lines)

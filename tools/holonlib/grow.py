"""Grow: what a seed would grow into, read from its brief and the parent project (`holon.py grow <run> --plan`),
and carrying it out once the new project exists (`--apply`, safe to run again).

`plan` is read-only: it writes no file and logs no action. `apply` writes through the project's own records."""

from __future__ import annotations

import filecmp
import json
import os
import shutil
from datetime import date
from pathlib import Path, PurePosixPath

from . import artifacts, catalogue, layout, model, subprojects
from .project import NotAProject, Project, Refused, document_folders

SEEDS = "Seeds"
BRIEF_KEYS = ("name", "holon", "look", "public", "sentence", "why")
DEFAULT_THEME = Path(__file__).resolve().parents[2] / "default-theme.css"


def slug_of(run_id):
    """The seed's folder name: the slug of its run id (<short>:run/<slug>)."""
    try:
        return model.parse_id(run_id)[2]
    except ValueError as error:
        raise Refused(str(error)) from error


def seed_folder(root, run_id):
    return Path(root) / SEEDS / slug_of(run_id)


def read_brief(project, run):
    """The brief's front matter: `public` a bool, blanks None. Refused when there is no brief."""
    path = seed_folder(project.root, run) / "brief.md"
    if not path.is_file():
        raise Refused(f"No brief at {path.relative_to(project.root).as_posix()}: capture the seed first.")
    return _fields(catalogue.front_matter(path))


def _fields(raw):
    brief = {key: (raw.get(key) or "").strip() or None for key in BRIEF_KEYS}
    brief["public"] = (brief["public"] or "").lower() in ("yes", "true", "y")
    return brief


def _rel(root, path):
    return PurePosixPath(Path(path).resolve().relative_to(Path(root).resolve())).as_posix()


def _theme(folder):
    return Path(folder) / layout.VIEWER / "theme.css"


def _has_theme_of_its_own(folder):
    theme = _theme(folder)
    return theme.is_file() and not (DEFAULT_THEME.is_file() and filecmp.cmp(theme, DEFAULT_THEME, shallow=False))


def _holon_project(folder):
    """The short name of the project a folder is, or None when it isn't an Imagineering project."""
    if not (Path(folder) / layout.IMAGINEERING / "data" / "holon.js").is_file():
        return None
    record = subprojects._holon(Path(folder))
    return record.get("short") if record else None


def _holons_owner(root, holon):
    try:
        data = json.loads((Path(root) / "holons.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    owners = data.get("github") if isinstance(data, dict) else None
    if not isinstance(owners, dict):
        return None
    return owners.get(holon) or owners.get("*") or None


def _holons_holon(root, holon):
    """The holon's name when holons.json knows it, or its folder is here; else None."""
    if not holon:
        return None
    try:
        data = json.loads((Path(root) / "holons.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        data = {}
    known = data.get("holons") if isinstance(data, dict) else None
    if isinstance(known, dict) and holon in known:
        return holon
    return holon if (Path(root) / holon).is_dir() else None


def _newest_themed_sibling(root, data, holon):
    best = None
    for repo in data.get("repositories") or []:
        if not isinstance(repo, dict) or repo.get("holon") != holon:
            continue
        for checkout in repo.get("checkouts") or []:
            path = checkout.get("path") if isinstance(checkout, dict) else None
            if not path:
                continue
            folder = Path(root) / path
            if _holon_project(folder) is None or not _has_theme_of_its_own(folder):
                continue
            stamp = _theme(folder).stat().st_mtime
            if best is None or stamp > best[0]:
                best = (stamp, folder)
    return best[1] if best else None


def _named(root, text):
    return Path(text) if Path(text).is_absolute() else Path(root) / text


def _look(root, brief_look, copy_from):
    if brief_look:
        if brief_look.lower().startswith(("http://", "https://")):
            return {"how": "create-theme", "from": brief_look}
        named = _named(root, brief_look)
        if named.exists():
            if named.name == "theme.css":
                return {"how": "copy", "from": _rel(root, named) if named.resolve().is_relative_to(Path(root).resolve())
                        else str(named)}
            return {"how": "create-theme", "from": brief_look}
    if copy_from is not None and Path(copy_from).is_file():
        return {"how": "copy", "from": _rel(root, copy_from)}
    return {"how": "default", "from": None}


def _documents(root, run_id):
    folder = seed_folder(root, run_id)
    found = []
    if folder.is_dir():
        for path in folder.rglob("*"):
            relative = path.relative_to(root)
            if path.is_file() and not any(part.startswith(".") for part in path.relative_to(folder).parts):
                found.append(PurePosixPath(relative).as_posix())
    return sorted(found)


def _blockers(root, folder, repo, owner, resuming=False):
    """What is in the way. When resuming (the target is already the new project), its own folder and its own
    listing at that folder are not in the way."""
    blockers = []
    if folder and not resuming:
        target = Path(root) / folder
        if target.is_dir() and any(target.iterdir()):
            blockers.append(f"The folder {folder} already exists and is not empty.")
        elif target.exists() and not target.is_dir():
            blockers.append(f"{folder} already exists and is a file.")
    for entry in subprojects.listed(root)[1]:
        same_path = folder and entry.get("path") and subprojects.clean_path(entry["path"]) == folder
        parts = (entry.get("github") or "").rstrip("/").lower().rsplit("/", 2)
        same_repo = bool(repo) and len(parts) == 3 and parts[2] == repo.lower() \
            and (not owner or parts[1] == owner.lower())
        if resuming and same_path and subprojects.clean_path(entry.get("path")) == folder \
                and (not entry.get("github") or same_repo):
            continue
        if same_path or same_repo:
            blockers.append(f"{entry.get('name') or repo} is already listed as a sub-project"
                            f"{' at ' + entry['path'] if entry.get('path') else ''}.")
            break
    return blockers


def plan(project, run_id):
    """The filled-in plan for growing a seed, with anything missing and anything in the way, as plain sentences."""
    root = project.root
    missing = []
    brief_path = seed_folder(root, run_id) / "brief.md"
    if brief_path.is_file():
        brief = read_brief(project, run_id)
    else:
        brief = _fields({})
        missing.append(f"the seed's brief ({SEEDS}/{slug_of(run_id)}/brief.md) doesn't exist yet")
    name = brief["name"]
    if name is None:
        missing.append("the seed's name (brief.md has none)")
    short = repo = model.slugify(name) if name else None
    for key, label in (("sentence", "the sentence on what it is"), ("why", "why it is wanted")):
        if brief[key] is None:
            missing.append(f"{label} (the brief's {key} is blank)")

    owner = folder = parent = copy_from = None
    data = subprojects.portfolio(root)
    if data is not None:  # in Holons
        holon = _holons_holon(root, brief["holon"])
        listing = "portfolio"
        if holon is None:
            missing.append("which holon it belongs to (the brief's holon is blank or not one of Holons')"
                           if not brief["holon"] else f"a known holon (the brief names {brief['holon']!r})")
        else:
            owner = _holons_owner(root, holon)
            if owner is None:
                missing.append(f"the GitHub owner for the holon {holon} (holons.json has no github map)")
            folder = f"{holon}/{name}" if name else None
            holon_folder = Path(root) / holon
            parent = _holon_project(holon_folder)
            if parent is not None:
                copy_from = _theme(holon_folder)
            else:
                copy_from = _newest_themed_sibling(root, data, holon)
                if copy_from is not None:
                    copy_from = _theme(copy_from)
    else:
        listing = "record"
        origin = subprojects.remote(root)
        github = subprojects.github_url(origin) if origin else None
        on_github = bool(github) and github.lower().startswith("https://github.com/")
        owner = github.rstrip("/").rsplit("/", 2)[-2] if on_github else None
        if owner is None:
            missing.append("the GitHub owner (the parent has no remote on github.com)")
        folder = name
        parent = project.short
        copy_from = _theme(root)
    look = _look(root, brief["look"], copy_from)
    stated = brief["look"]
    if stated and not stated.lower().startswith(("http://", "https://")) and not _named(root, stated).exists():
        missing.append(f"the look the brief names ({stated}) isn't a web address or a file I can find")

    return {"run": run_id, "name": name, "short": short, "repo": repo, "owner": owner,
            "private": not brief["public"], "folder": folder, "kind": "project", "parent": parent,
            "sentence": brief["sentence"], "why": brief["why"], "look": look,
            "documents": _documents(root, run_id), "listing": listing, "missing": missing,
            "blockers": _blockers(root, folder, repo, owner)}


# ---- apply ------------------------------------------------------------------------------------------


def _safe_target(root, into):
    """The new project's folder as a resolved path, refused when it could lead anywhere unexpected."""
    text = str(into or "").strip()
    if not text:
        raise Refused("say which folder the new project is in: --into <folder>")
    if ".." in PurePosixPath(text.replace("\\", "/")).parts:
        raise Refused(f"--into {text!r} goes up with ..; name the folder from the project's own folder.")
    target = _named(root, text).resolve()
    top = Path(root).resolve().parent
    if target == Path(root).resolve() or not target.is_relative_to(top):
        raise Refused(f"--into {text!r} isn't a folder inside {top}.")
    return target


def _long_date(text):
    try:
        day = date.fromisoformat(str(text)[:10])
    except ValueError:
        day = date.fromisoformat(model.today())
    return f"{day.day} {day.strftime('%b')} {day.year}"


def _parent_record(project, path):
    """The parent's document that holds this file, or None."""
    for kind, record in project.records():
        if kind == "artifact" and record.get("type") == "document" and path in _paths_of(record):
            return record
    return None


def _paths_of(record):
    return [f if isinstance(f, str) else (f or {}).get("path") for f in record.get("files") or []]


def _look_lines(project, plan_, new_root, who, why):
    look = plan_["look"]
    if look["how"] == "create-theme":
        return [f"Run create-theme with {look['from']}"]
    if look["how"] != "copy":
        return []
    source = _named(project.root, look["from"])
    target = _theme(new_root)
    if _has_theme_of_its_own(new_root):
        return []
    notes = target.parent / "theme" / "SOURCES.md"
    marker = f"Copied from {project.holon.get('name')} on "
    if notes.is_file() and marker in notes.read_text(encoding="utf-8"):
        return []
    if not source.is_file():
        return []
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)
    folder = source.parent / "theme"
    if folder.is_dir():
        shutil.copytree(folder, target.parent / "theme", dirs_exist_ok=True)
    notes.parent.mkdir(parents=True, exist_ok=True)
    old = notes.read_text(encoding="utf-8") if notes.is_file() else ""
    line = f"{marker}{_long_date(model.today())} by grow."
    notes.write_text(old + ("" if not old or old.endswith("\n") else "\n") + line + "\n", encoding="utf-8")
    Project(new_root).log(who, "copied the look from " + str(project.holon.get("name")), [], why)
    return [f"Copied the look from {look['from']}."]


def _document_lines(project, plan_, run, new_root, who, why):
    new = Project(new_root)
    base = document_folders(new_root)[0][0]
    slug = slug_of(plan_["run"])
    folder = f"{base}/{slug}"
    seed = f"{SEEDS}/{slug}/"
    done, made = [], False
    titles = {}
    for path in plan_["documents"]:
        titles.setdefault(PurePosixPath(path).name, []).append(path)
    for path in plan_["documents"]:
        inside = path[len(seed):] if path.startswith(seed) else PurePosixPath(path).name
        destination = f"{folder}/{inside}"
        parent_doc = _parent_record(project, path)
        title = (parent_doc or {}).get("title") or (PurePosixPath(path).name if len(titles[PurePosixPath(path).name]) == 1
                                                     else inside)
        copied = Path(new_root) / destination
        if not copied.exists():
            copied.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(Path(project.root) / path, copied)
            done.append(f"Copied {path} to {destination}.")
        known = any(d.get("title") == title and d.get("folder") == folder
                    or destination in _paths_of(d) for d in new.artifacts.get("document", []))
        if known:
            continue
        source = (parent_doc or {}).get("body") or (parent_doc or {}).get("purpose") or "the seed's files"
        source = str(source).strip().rstrip(".")
        captured = _long_date((parent_doc or {}).get("created"))
        body = (f'From the seed "{run.get("title")}" in {project.holon.get("name")}, captured {captured} '
                f"from {source}.")
        record, _ = artifacts.create(new, "document", title,
                                     extra={"body": body, "files": [destination], "folder": folder})
        new.save()
        new.log(who, "added document", [record["id"]], why)
        done.append(f"Recorded the document {title} ({record['id']}).")
    return done


def _listing_lines(project, plan_, target, who, why):
    where = os.path.relpath(target, Path(project.root).resolve()).replace(os.sep, "/")
    listed = [e for e in subprojects.listed(project.root)[1]
              if e.get("path") and subprojects.clean_path(e["path"]) == where]
    if plan_["listing"] == "portfolio":
        if listed:
            return []
        line = f'Run: bin/holons add {plan_["owner"]}/{plan_["repo"]} --holon "{_holon_of(plan_)}" --path "{where}"'
        return [line + ("" if plan_["private"] else " --public")]
    if listed:
        return []
    entry = {"name": plan_["name"], "path": where,
             "github": subprojects.github_url(f"{plan_['owner']}/{plan_['repo']}")}
    subprojects.add_child(project, entry, who, why)
    return [f"Listed {plan_['name']} as a sub-project at {where}."]


def _holon_of(plan_):
    return PurePosixPath(plan_["folder"]).parts[0]


def _finish_lines(project, plan_, who, why):
    run = project.require(plan_["run"], "run")
    state = f"grew into {plan_['owner']}/{plan_['repo']}"
    if run.get("band") == "finished" and run.get("state") == state:
        return []
    change = {k: [run.get(k), v] for k, v in (("band", "finished"), ("state", state)) if run.get(k) != v}
    run.update(band="finished", state=state)
    if "updated" in run:
        run["updated"] = model.today()
    project.save()
    project.log(who, "changed " + ", ".join(change), [run["id"]], why, change=change)
    return [f"Finished the seed: {state}."]


def _require_its_own(target, plan_):
    """Refuse a project that isn't the one this seed grows into: its name is the seed's name, or its origin is
    the planned repository."""
    if (Project(target).holon.get("name") or "").strip().lower() == plan_["name"].strip().lower():
        return
    origin = subprojects.github_url(subprojects.remote(target) or "") or ""
    if origin.lower().rstrip("/").endswith(f"/{plan_['owner']}/{plan_['repo']}".lower()):
        return
    raise Refused(f"{target.name} isn't the project for this seed (it is not named {plan_['name']!r} and its origin "
                  f"is not {plan_['owner']}/{plan_['repo']}); not carrying anything into it.")


def apply(project, run_id, new_root, who, why):
    """Carry a seed into its new project, from the first step not yet done. Returns what it did, as plain lines."""
    run = project.get(run_id)
    if run is None or project.kind_of(run_id) != "run":
        raise Refused(f"No run {run_id!r}; holon.py runs lists them.")
    if run.get("process") != "seed":
        raise Refused(f"{run_id} is a {run.get('process')} flow, not a seed; only a seed grows.")
    target = _safe_target(project.root, new_root)
    try:
        Project(target)
    except (NotAProject, OSError):
        raise Refused(f"{new_root} isn't an Imagineering project yet: run new-repo's steps first.") from None
    plan_ = plan(project, run_id)
    if plan_["name"] is None or plan_["owner"] is None or plan_["folder"] is None:
        raise Refused("The plan is not complete: " + "; ".join(plan_["missing"]) + ".")
    if "/" in plan_["name"] or "\\" in plan_["name"]:
        raise Refused(f"The name {plan_['name']!r} has a / in it; a folder can't be named so.")
    _require_its_own(target, plan_)
    where = os.path.relpath(target, Path(project.root).resolve()).replace(os.sep, "/")
    blockers = _blockers(project.root, where, plan_["repo"], plan_["owner"], resuming=True)
    if blockers:
        raise Refused("Not growing: " + " ".join(blockers))
    lines = _look_lines(project, plan_, target, who, why)
    lines += _document_lines(project, plan_, run, target, who, why)
    lines += _listing_lines(project, plan_, target, who, why)
    lines += _finish_lines(project, plan_, who, why)
    return lines

"""Paths for the compact Imagineering project layout, with legacy-project compatibility."""

from __future__ import annotations

import os
from pathlib import Path


IMAGINEERING = Path(".imagineering")
DATA = IMAGINEERING / "data"
VIEWER = IMAGINEERING / "viewer"
PROJECT = IMAGINEERING / "project"
SETTINGS = IMAGINEERING / "settings"

HOLON = DATA / "holon.js"
RUNS = DATA / "runs.js"
PEOPLE = DATA / "people.js"
ACTIONS = DATA / "actions.js"
ARTIFACTS = DATA / "artifacts"
CHECKINS = DATA / "checkins"
ACTIVITIES = DATA / "activities"  # <YYYY-MM>.js, by the month an activity starts (timelog.py)
TIME = DATA / "time"  # <YYYY>.js, by the year of the day a time report covers

LEGACY_HOLON = Path("holon.js")
LEGACY_RUNS = Path("runs") / "runs.js"
LEGACY_PEOPLE = Path("people") / "people.js"
LEGACY_ACTIONS = Path("log") / "actions.js"
LEGACY_ARTIFACTS = Path("artifacts")
LEGACY_CHECKINS = Path("log") / "checkins"


def compact(root):
    return (Path(root) / HOLON).is_file()


def exists(root):
    root = Path(root)
    return (root / HOLON).is_file() or (root / LEGACY_HOLON).is_file()


def holon(root):
    return HOLON if compact(root) else LEGACY_HOLON


def runs(root):
    return RUNS if compact(root) else LEGACY_RUNS


def people(root):
    return PEOPLE if compact(root) else LEGACY_PEOPLE


def actions(root):
    return ACTIONS if compact(root) else LEGACY_ACTIONS


def artifacts(root):
    return ARTIFACTS if compact(root) else LEGACY_ARTIFACTS


def artifact(root, type_id):
    return artifacts(root) / type_id / "records.js"


def checkins(root):
    return CHECKINS if compact(root) else LEGACY_CHECKINS


def settings(root):
    return SETTINGS if compact(root) else Path("settings")


def viewer(root):
    return VIEWER if compact(root) else Path("pages")


def theme(root):
    return viewer(root) / "theme.css" if compact(root) else Path("theme.css")


def project_definitions(root):
    return PROJECT if compact(root) else Path(".")


def find_root(start):
    here = Path(start).resolve()
    for folder in (here, *here.parents):
        if exists(folder):
            return folder
    raise FileNotFoundError(f"no Imagineering project in {here} or any folder above it")


MOVES = (
    (LEGACY_HOLON, HOLON),
    (LEGACY_RUNS, RUNS),
    (LEGACY_PEOPLE, PEOPLE),
    (LEGACY_ACTIONS, ACTIONS),
    (LEGACY_CHECKINS, CHECKINS),
    (LEGACY_ARTIFACTS, ARTIFACTS),
    (Path("processes"), PROJECT / "processes"),
    (Path("types"), PROJECT / "types"),
    (Path("prompts"), PROJECT / "prompts"),
    (Path("settings"), SETTINGS),
    (Path("pages"), VIEWER),
    (Path("theme.css"), VIEWER / "theme.css"),
    (Path("theme"), VIEWER / "theme"),
    (Path("serve.py"), IMAGINEERING / "serve.py"),
    (Path("DIRECTORY.md"), Path("Documents") / "INDEX.md"),
)


def _merge_move(source, target):
    """Move a file/tree into an existing tree without overwriting anything."""
    if not source.exists():
        return []
    changed = []
    if source.is_dir():
        target.mkdir(parents=True, exist_ok=True)
        for child in sorted(source.iterdir()):
            changed += _merge_move(child, target / child.name)
        try:
            source.rmdir()
        except OSError:
            pass
        return changed
    if target.exists():
        if source.read_bytes() != target.read_bytes():
            raise FileExistsError(f"can't move {source}: {target} already exists with different content")
        source.unlink()
    else:
        target.parent.mkdir(parents=True, exist_ok=True)
        os.replace(source, target)
    changed.append((source, target))
    return changed


def migrate(root):
    """Move one legacy project into the compact layout. Return relative (old, new) paths."""
    root = Path(root).resolve()
    if (root / HOLON).exists():
        return []
    if not (root / LEGACY_HOLON).exists():
        raise FileNotFoundError(f"{root} is not an Imagineering project")
    moved = []
    # Move the marker last: helpers continue to see the legacy layout until all legacy paths are gone.
    for source, target in [m for m in MOVES if m[0] != LEGACY_HOLON] + [(LEGACY_HOLON, HOLON)]:
        for old, new in _merge_move(root / source, root / target):
            moved.append((old.relative_to(root).as_posix(), new.relative_to(root).as_posix()))
    for old_folder in (Path("runs"), Path("people"), Path("log")):
        try:
            (root / old_folder).rmdir()
        except OSError:
            pass
    return moved

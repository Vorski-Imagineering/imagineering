"""Journeys and kinds of record that another plugin brings to a project.

A pack is a folder with pack.json ({"id", "name", "version"}), processes/ and types/, in the same form as this
plugin's own. `holon.py add-journeys <folder>` copies its definitions into .imagineering/project/packs/<id>/, so a
fresh clone shows the flows with nothing installed. Run it again to bring in a newer version. The pack's skills are
not copied: they come with the plugin they belong to.
"""

import json
import shutil
from pathlib import Path

from . import layout, model


def _refused(message):
    from .project import Refused  # here, because project.py reads the catalogue, which reads the packs
    return Refused(message)


def home(root):
    return Path(root) / layout.project_definitions(root) / "packs"


def read(folder):
    try:
        about = json.loads((Path(folder) / "pack.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise _refused(f"{folder} holds no readable pack.json ({error})") from error
    if not isinstance(about, dict) or not about.get("id") or model.slugify(str(about["id"])) != about["id"]:
        raise _refused("pack.json needs an id like audax-os")
    return about


def folders(root):
    base = home(root)
    return [(p.name, p) for p in sorted(base.iterdir()) if (p / "pack.json").is_file()] if base.is_dir() else []


def add(root, folder):
    """Copy a pack in, replacing the version that was there. Returns (its name, the journeys it brings)."""
    folder = Path(folder).expanduser().resolve()
    about = read(folder)
    journeys = sorted(p.parent for p in (folder / "processes").glob("*/process.js"))
    if not journeys:
        raise _refused(f"{folder} brings no journeys (processes/<id>/process.js)")
    target = home(root) / about["id"]
    if target.exists():
        shutil.rmtree(target)
    target.mkdir(parents=True)
    shutil.copy(folder / "pack.json", target / "pack.json")
    for journey in journeys:
        to = target / "processes" / journey.name
        to.mkdir(parents=True)
        for name in ("process.js", "PROCESS.md"):
            if (journey / name).is_file():
                shutil.copy(journey / name, to / name)
    for kind in sorted((folder / "types").glob("*/TYPE.md")):
        to = target / "types" / kind.parent.name
        to.mkdir(parents=True)
        shutil.copy(kind, to / "TYPE.md")
    return about.get("name") or about["id"], [j.name for j in journeys]

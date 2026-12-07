"""Versioned, ordered changes to an Imagineering project's stored layout and data."""

from __future__ import annotations

import json
from pathlib import Path

from . import layout, release
from .project import Project


class MigrationError(Exception):
    pass


MANIFEST = "migrations.json"


def manifest(plugin):
    """Read and validate a plugin's (or a project copy's) ordered list of migrations.

    The release itself is not written here: it is the plugin's build (release.py).
    """
    path = Path(plugin) / MANIFEST
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise MigrationError(f"can't read {path}: {error}") from error
    required = ("schema_version", "migrations")
    missing = [key for key in required if key not in value]
    if missing:
        raise MigrationError(f"{path} is missing: {', '.join(missing)}")
    schema = 1
    ids = set()
    for migration in value["migrations"]:
        migration_id = migration.get("id")
        if not migration_id or migration_id in ids:
            raise MigrationError(f"{path} has a missing or repeated migration id")
        if migration.get("from_schema") != schema or migration.get("to_schema") != schema + 1:
            raise MigrationError(f"migration {migration_id} must take schema {schema} to {schema + 1}")
        ids.add(migration_id)
        schema += 1
    if value["schema_version"] != schema:
        raise MigrationError(f"{path} says schema {value['schema_version']}, but its migrations reach {schema}")
    return value


def _inferred_schema(root):
    """Recognise projects made before schema metadata was introduced."""
    return 2 if layout.compact(root) else 1


def status(root, available=None):
    project = Project(root)
    schema = project.holon.get("schema_version") or _inferred_schema(project.root)
    applied = list(project.holon.get("migrations") or [])
    if not applied and available:
        applied = [m["id"] for m in available["migrations"] if m["to_schema"] <= schema]
    return {
        "plugin_version": project.holon.get("plugin_version"),
        "schema_version": schema,
        "migrations": applied,
    }


def _apply(root, migration_id, plugin, force=False):
    if migration_id == "2026-12-06-compact-layout":
        return layout.migrate(root)
    if migration_id == "2026-12-07-plugin-only-install":
        from . import sync

        return sync.remove_copies(root, plugin, force=force)
    raise MigrationError(f"the code for migration {migration_id} is missing")


def upgrade(root, plugin, who, why, force=False):
    """Apply missing migrations and record the installed release. Return a plain summary."""
    root = Path(root).resolve()
    try:
        release.refuse_backwards(root, plugin, force)
    except release.Backwards as error:
        raise MigrationError(str(error)) from error
    available = dict(manifest(plugin), version=release.identify(plugin)["version"])
    before = status(root, available)
    schema = before["schema_version"]
    applied = list(before["migrations"])
    if schema > available["schema_version"]:
        raise MigrationError(
            f"this project uses schema {schema}, newer than plugin {available['version'] or 'here'} "
            f"(schema {available['schema_version']}); refusing to downgrade")
    ran = []
    moved = []
    for migration in available["migrations"]:
        if migration["id"] in applied:
            continue
        if migration["to_schema"] <= schema:
            applied.append(migration["id"])
            continue
        if migration["from_schema"] != schema:
            raise MigrationError(f"can't reach schema {migration['to_schema']} from schema {schema}")
        try:
            changed = _apply(root, migration["id"], plugin, force)
        except (FileExistsError, FileNotFoundError) as error:
            raise MigrationError(str(error)) from error
        moved += changed
        schema = migration["to_schema"]
        applied.append(migration["id"])
        ran.append(migration["id"])

    project = Project(root)
    if available["version"] is None:  # a plugin copy whose build can't be counted: keep what was recorded
        available["version"] = project.holon.get("plugin_version")
    metadata_changed = (project.holon.get("plugin_version") != available["version"] or
                        project.holon.get("schema_version") != schema or
                        list(project.holon.get("migrations") or []) != applied)
    if metadata_changed:
        old_version = project.holon.get("plugin_version") or "unversioned"
        project.holon["plugin_version"] = available["version"]
        project.holon["schema_version"] = schema
        project.holon["migrations"] = applied
        project.save()
        project.log(who, f"upgraded Imagineering from {old_version} to {available['version']}",
                    [f"{project.short}:holon/{project.short}"], why,
                    change={"plugin_version": [None if old_version == "unversioned" else old_version,
                                                available["version"]],
                            "schema_version": [before["schema_version"], schema],
                            "migrations": [before["migrations"], applied]})
    return {"before": before, "after": status(root, available), "ran": ran, "moved": moved,
            "changed": metadata_changed}

"""Merge two people's changes to a data file, record by record.

Git calls `holon.py merge-driver %O %A %B %P` for the data files named in .gitattributes. Records are
matched by id (the log, which has no ids, is merged as a union sorted by time). A record changed on
one side takes that side; changed on both, it merges field by field, steps by step id and people's
parts by person. Nothing is ever deleted. When both sides set the same field differently, ours is
kept and the clash is reported, and Git marks the file as conflicted.
"""

import json
from datetime import datetime, timezone
from pathlib import Path

from . import datafile, model

GITATTRIBUTES = """# Imagineering data files merge record by record (holon.py merge-driver)
holon.js merge=holon
runs/runs.js merge=holon
people/people.js merge=holon
artifacts/*/records.js merge=holon
log/actions.js merge=holon
.imagineering/data/holon.js merge=holon
.imagineering/data/runs.js merge=holon
.imagineering/data/people.js merge=holon
.imagineering/data/artifacts/*/records.js merge=holon
.imagineering/data/actions.js merge=holon
.imagineering/data/activities/*.js merge=holon
.imagineering/data/time/*.js merge=holon
# Written from the records; a pull keeps both sides and the next save or doctor --tidy writes it again
DIRECTORY.md merge=union
Documents/INDEX.md merge=union
"""

LIST_KEYS = ("id", "person", "outline")


def _key(record):
    if "id" in record:
        return ("id", record["id"])
    if "short" in record:
        return ("short", record["short"])
    return ("content", json.dumps(record, sort_keys=True, ensure_ascii=False))


def _list_key(items):
    for key in LIST_KEYS:
        if items and all(isinstance(i, dict) and key in i for i in items):
            return key
    return None


def _union(*lists):
    out = []
    seen = set()
    for items in lists:
        for item in items:
            marker = json.dumps(item, sort_keys=True, ensure_ascii=False)
            if marker not in seen:
                seen.add(marker)
                out.append(item)
    return out


def _merge_list(base, ours, theirs, path, conflicts):
    key = _list_key((base or []) + (ours or []) + (theirs or []))
    if key is None:
        return _union(ours or [], theirs or [])
    b = {i[key]: i for i in base or []}
    o = {i[key]: i for i in ours or []}
    t = {i[key]: i for i in theirs or []}
    order = list(dict.fromkeys([i[key] for i in base or []] + [i[key] for i in ours or []] +
                               [i[key] for i in theirs or []]))
    merged = []
    for k in order:
        if k in o and k in t:
            merged.append(_merge_value(b.get(k), o[k], t[k], f"{path}[{k}]", conflicts))
        elif k in o or k in t:
            merged.append(o[k] if k in o else t[k])
        else:
            merged.append(b[k])  # removed on both sides: nothing is ever deleted
    return merged


def _merge_value(base, ours, theirs, path, conflicts):
    if ours == theirs:
        return ours
    if ours == base:
        return theirs
    if theirs == base:
        return ours
    if isinstance(ours, dict) and isinstance(theirs, dict):
        base = base if isinstance(base, dict) else {}
        merged = {}
        for k in list(dict.fromkeys(list(ours) + list(theirs))):
            if k in ours and k in theirs:
                merged[k] = _merge_value(base.get(k), ours[k], theirs[k], f"{path}.{k}", conflicts)
            else:
                merged[k] = ours[k] if k in ours else theirs[k]
        return merged
    if isinstance(ours, list) and isinstance(theirs, list):
        return _merge_list(base if isinstance(base, list) else [], ours, theirs, path, conflicts)
    conflicts.append(f"{path}: ours {json.dumps(ours, ensure_ascii=False)}, "
                     f"theirs {json.dumps(theirs, ensure_ascii=False)} (kept ours)")
    return ours


def _when_key(record):
    """Sort key for a logged action: (the moment in UTC, the time as written).

    Each machine writes its own offset, so the text alone sorts 22:00+02:00 after 21:30+00:00. The text
    breaks ties so two actions at the same moment written with different offsets keep one order on
    every machine. Never raises: a time with no offset, or one that does not parse, sorts by its text
    (inside `git merge` an error would leave the file in conflict).
    """
    text = str(record.get("when", ""))
    instant = text
    try:
        value = datetime.fromisoformat(text.replace("Z", "+00:00"))
        if value.tzinfo is not None:
            instant = value.astimezone(timezone.utc).isoformat()
    except (ValueError, TypeError, OverflowError):
        pass
    return (instant, text)


def merge_records(base, ours, theirs):
    """Return (merged records, list of clashes in plain words)."""
    conflicts = []
    if all("when" in r and "id" not in r for r in base + ours + theirs) and (ours or theirs):
        merged = _union(base, ours, theirs)
        merged.sort(key=_when_key)
        return merged, conflicts
    b = {_key(r): r for r in base}
    o = {_key(r): r for r in ours}
    t = {_key(r): r for r in theirs}
    order = list(dict.fromkeys([_key(r) for r in base] + [_key(r) for r in ours] + [_key(r) for r in theirs]))
    merged = []
    for k in order:
        if k in o and k in t:
            merged.append(_merge_value(b.get(k), o[k], t[k], k[1], conflicts))
        elif k in o or k in t:
            merged.append(o.get(k) or t.get(k))
        else:
            merged.append(b[k])  # removed on both sides: records are never deleted
    return merged, conflicts


def _read(path):
    path = Path(path)
    if not path.exists() or not path.read_text(encoding="utf-8").strip():
        return None, []
    return datafile.read(path)


def _layout(rel):
    rel = str(rel).replace("\\", "/")
    if "/data/activities/" in "/" + rel:
        return model.ORDER["activity"], True
    if "/data/time/" in "/" + rel:
        return model.ORDER["time"], True
    if rel.endswith(("log/actions.js", ".imagineering/data/actions.js")):
        return model.ORDER["action"], True
    if rel.endswith(("runs/runs.js", ".imagineering/data/runs.js")):
        return model.ORDER["run"], False
    if rel.endswith(("people/people.js", ".imagineering/data/people.js")):
        return model.ORDER["person"], False
    if rel.endswith("holon.js"):
        return model.ORDER["holon"], False
    return model.ORDER["artifact"], False


def run_driver(base_path, ours_path, theirs_path, rel):
    """Merge into ours_path. Returns (exit code, message)."""
    try:
        name_b, base = _read(base_path)
        name_o, ours = _read(ours_path)
        name_t, theirs = _read(theirs_path)
    except datafile.DataFileError as error:
        return 1, f"{rel}: can't merge by record, a version doesn't read ({error}). Merge it by hand."
    name = name_o or name_t or name_b
    merged, conflicts = merge_records(base, ours, theirs)
    order, compact = _layout(rel)
    if rel and str(rel).replace("\\", "/").endswith(("runs/runs.js", ".imagineering/data/runs.js")):
        from .project import tidy_run
        merged = [tidy_run(r) for r in merged]
    datafile.write(ours_path, name, merged, order=order, compact=compact)
    if conflicts:
        return 1, f"{rel}: both sides changed the same thing:\n  " + "\n  ".join(conflicts)
    return 0, ""

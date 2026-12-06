"""Read and write Imagineering data files.

A data file is plain JSON records inside a fixed JavaScript wrapper, so pages can load it with a
classic <script src> tag when opened by double-click:

    HOLON.data("runs", [
    {
      "id": "demo:run/x"
    },
    ]);

The first and last lines never change. Every record is followed by a comma, the last one too
(valid JavaScript), so adding a record only adds lines and Git merges stay simple. Keys come in a
fixed order: the given order first, then the rest alphabetically. One layout, so diffs stay small.
"""

import json
import re
from pathlib import Path

FIRST_LINE = re.compile(r'^HOLON\.data\("([a-z0-9/:_-]+)", \[$')
LAST_LINE = "]);"


class DataFileError(Exception):
    def __init__(self, path, line, message):
        super().__init__(message)
        self.path = Path(path)
        self.line = line
        self.message = message

    def __str__(self):
        where = f"{self.path}:{self.line}" if self.line else str(self.path)
        return f"{where}: {self.message}"


def _ordered(record, order):
    if not isinstance(record, dict):
        return record
    order = order or []
    keys = [k for k in order if k in record] + sorted(k for k in record if k not in order)
    return {k: record[k] for k in keys}


def dumps(name, records, order=None, compact=False):
    """Return the file text for these records, in the one fixed layout."""
    lines = [f'HOLON.data("{name}", [']
    for record in records:
        record = _ordered(record, order)
        if compact:
            lines.append(json.dumps(record, ensure_ascii=False, separators=(", ", ": ")) + ",")
        else:
            lines.append(json.dumps(record, ensure_ascii=False, indent=2) + ",")
    lines.append(LAST_LINE)
    return "\n".join(lines) + "\n"


def read(path):
    """Return (name, records). A missing file reads as (None, [])."""
    path = Path(path)
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return None, []
    lines = text.splitlines()
    if not lines:
        raise DataFileError(path, 1, "the file is empty; it should start with HOLON.data(\"<name>\", [")
    match = FIRST_LINE.match(lines[0])
    if not match:
        raise DataFileError(path, 1, 'the first line must be exactly HOLON.data("<name>", [')
    last = len(lines)
    while last > 1 and not lines[last - 1].strip():
        last -= 1
    if last < 2 or lines[last - 1] != LAST_LINE:
        raise DataFileError(path, last, "the last line must be exactly ]);")
    middle = "\n".join(lines[1 : last - 1])
    middle = re.sub(r",\s*\Z", "", middle)
    try:
        records = json.loads("[\n" + middle + "\n]")
    except json.JSONDecodeError as error:
        # "[\n" adds one line before the middle; the middle starts on file line 2.
        raise DataFileError(path, error.lineno, error.msg) from None
    return match.group(1), records


def write(path, name, records, order=None, compact=False):
    """Write the records, creating folders; leave the file alone if nothing changed."""
    path = Path(path)
    text = dumps(name, records, order=order, compact=compact)
    try:
        if path.read_text(encoding="utf-8") == text:
            return
    except FileNotFoundError:
        pass
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")

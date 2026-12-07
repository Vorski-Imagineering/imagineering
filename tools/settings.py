#!/usr/bin/env python3
"""Read and write personal settings in the project's git-ignored .imagineering/settings/ folder.

Two plain Markdown files, one "- Name: value" line each, so a person can read and edit them:
  .imagineering/settings/my_preferences.md   choices such as "Me", "Auto-send updates", "Plugin path"
  .imagineering/settings/contacts.md         "<person id>: <email>"; contact details never go anywhere else
Names match without regard to case, spacing or punctuation. Setting "Me" also writes
.imagineering/settings/me.js, so pages opened by double-click know who is looking.

    python3 .imagineering/holon settings get "Me"            # prints the value; exit 1 if not set
    python3 .imagineering/holon settings set "Me" victor
    python3 .imagineering/holon settings --file contacts set christine name@example.org
    python3 .imagineering/holon settings list
"""

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from holonlib import datafile, layout  # noqa: E402

FILES = {"preferences": "my_preferences.md", "contacts": "contacts.md"}
HEADERS = {
    "preferences": "# My preferences\n\nOne line per setting: `- Setting name: value`. "
                   "Edit a line here, or ask the assistant to change it.\nThis file stays on your computer and is never committed.\n",
    "contacts": "# Contacts\n\nOne line per person: `- <person id>: <email>`.\n"
                "Contact details live only here, on your computer, and are never committed.\n",
}
LINE = re.compile(r"^\s*[-*]\s+([^:]+?)\s*:\s*(.*?)\s*$")


def normalise(name):
    return " ".join(re.findall(r"[a-z0-9]+", str(name).lower()))


def path_for(root, file="preferences"):
    return Path(root) / layout.settings(root) / FILES[file]


def _lines(path):
    try:
        return path.read_text(encoding="utf-8").splitlines()
    except FileNotFoundError:
        return []


def entries(root, file="preferences"):
    found = []
    for line in _lines(path_for(root, file)):
        match = LINE.match(line)
        if match:
            found.append((match.group(1), match.group(2)))
    return found


def get(name, root, file="preferences"):
    wanted = normalise(name)
    for label, value in entries(root, file):
        if normalise(label) == wanted and value:
            return value
    return None


def set_value(name, value, root, file="preferences"):
    """Replace the setting's line, or add it. Never leaves two lines for one setting."""
    value = " ".join(str(value).split())
    wanted = normalise(name)
    if not wanted or not value:
        raise ValueError("a setting needs a name and a value")
    path = path_for(root, file)
    lines = _lines(path)
    out, done = [], False
    for line in lines:
        match = LINE.match(line)
        if match and normalise(match.group(1)) == wanted:
            if not done:
                out.append(f"- {match.group(1)}: {value}")
                done = True
            continue
        out.append(line)
    if not done:
        if not lines:
            out = HEADERS[file].splitlines() + [""]
        while out and out[-1] == "" and lines:
            out.pop()
        out.append(f"- {' '.join(str(name).split())}: {value}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(out) + "\n", encoding="utf-8")
    if file == "preferences" and wanted == "me":
        datafile.write(Path(root) / layout.settings(root) / "me.js", "me", [{"person": value}])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", default=".", help="the project folder (default: here)")
    parser.add_argument("--file", choices=sorted(FILES), default="preferences")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("get").add_argument("name")
    put = commands.add_parser("set")
    put.add_argument("name")
    put.add_argument("value")
    commands.add_parser("list")
    commands.add_parser("path")
    args = parser.parse_args(argv)
    root = Path(args.root)

    if args.command == "get":
        value = get(args.name, root, args.file)
        if value is None:
            return 1
        print(value)
    elif args.command == "set":
        try:
            set_value(args.name, args.value, root, args.file)
        except ValueError as error:
            print(error, file=sys.stderr)
            return 2
        print(f"{args.name}: saved")
    elif args.command == "list":
        for label, value in entries(root, args.file):
            print(f"{label}: {value}")
    else:
        print(path_for(root, args.file))
    return 0


if __name__ == "__main__":
    sys.exit(main())

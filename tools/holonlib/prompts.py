"""The shared prompts (how we write team emails, the start and follow-up block), kept in each project.

The plugin holds the standard in prompts/. Sync copies each one into the project's
.imagineering/project/prompts/ when the project has none of that name, and never overwrites one. A copy
carries a `from plugin:` line in its front matter: the fingerprint of the plugin's text it was made from.
That tells doctor two things without any other record: whether the plugin's version has changed since,
and whether the copy has been edited here. A copy without the line (made by hand) is the project's own,
and doctor leaves it alone.
"""

import hashlib
import re
from pathlib import Path

from . import layout

STAMP = re.compile(r"^from plugin: ([0-9a-f]{12})\n", re.M)


def plugin_folder(plugin):
    return Path(plugin) / "prompts"


def project_folder(root):
    return Path(root) / layout.project_definitions(root) / "prompts"


def names(plugin):
    return sorted(p.stem for p in plugin_folder(plugin).glob("*.md"))


def fingerprint(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]


def stamped(text):
    """The plugin's text with a `from plugin:` line added to its front matter (or a front matter made for it)."""
    line = f"from plugin: {fingerprint(text)}\n"
    if text.startswith("---\n") and "\n---\n" in text[4:]:
        head, rest = text[4:].split("\n---\n", 1)
        return "---\n" + head + "\n" + line + "---\n" + rest
    return "---\n" + line + "---\n\n" + text


def state(root, plugin, name):
    """missing, own (no stamp: made by hand), current, newer (plugin changed, copy untouched), edited (copy edited,
    plugin unchanged) or both (copy edited and plugin changed)."""
    path = project_folder(root) / f"{name}.md"
    if not path.is_file():
        return "missing"
    text = path.read_text(encoding="utf-8")
    match = STAMP.search(text)
    if not match:
        return "own"
    made_from = match.group(1)
    untouched = fingerprint(STAMP.sub("", text, count=1)) == made_from
    source = plugin_folder(plugin) / f"{name}.md"
    changed = source.is_file() and fingerprint(source.read_text(encoding="utf-8")) != made_from
    if untouched:
        return "newer" if changed else "current"
    return "both" if changed else "edited"


def seed(root, plugin):
    """Copy in every plugin prompt the project doesn't have yet. Returns the paths written."""
    written = []
    for name in names(plugin):
        if state(root, plugin, name) != "missing":
            continue
        path = project_folder(root) / f"{name}.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(stamped((plugin_folder(plugin) / f"{name}.md").read_text(encoding="utf-8")), encoding="utf-8")
        written.append(path)
    return written


def update(root, plugin, name, force=False):
    """Replace the project's copy with the plugin's current version. Refuses (ValueError) to overwrite a copy
    edited here, or one made by hand, unless force."""
    if name not in names(plugin):
        raise ValueError(f"The plugin has no prompt called {name!r}.")
    now = state(root, plugin, name)
    if now in ("edited", "both", "own") and not force:
        raise ValueError(f"This project's {name} prompt has its own changes, which taking the plugin's would lose. "
                         f"Compare them (holon.py prompt {name} --plugin), carry over what matters, then "
                         "pass --force.")
    path = project_folder(root) / f"{name}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(stamped((plugin_folder(plugin) / f"{name}.md").read_text(encoding="utf-8")), encoding="utf-8")
    return path


def problems(root, plugin):
    """Plain sentences for doctor: a prompt whose plugin version has changed since the project's copy was made."""
    found = []
    for name in names(plugin):
        now = state(root, plugin, name)
        if now == "newer":
            found.append(f"The plugin has a newer version of the {name} prompt than this project's copy. Say what "
                         f"changed (holon.py prompt {name} --plugin) and, on the person's yes, take it: "
                         f"holon.py prompt {name} --update.")
        elif now == "both":
            found.append(f"The plugin's {name} prompt changed since this project's copy was made, and the copy has "
                         f"been edited here. Compare them (holon.py prompt {name} --plugin) and offer to carry "
                         "over what's new.")
    return found

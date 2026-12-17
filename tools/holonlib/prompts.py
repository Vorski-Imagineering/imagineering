"""The shared prompts (how we write team emails, the start and follow-up block).

The plugin holds the standard in prompts/, and that is the one copy: `holon.py prompt <name>` reads it from
the plugin, so every project gets an improvement with its next plugin update and nothing can drift.
A project overrides a prompt only by writing .imagineering/project/prompts/<name>.md itself (the
project's voice is one, made by create-voice); that file then wins. Until 17 December 2026 sync copied every
prompt into every project with a `from plugin:` fingerprint line; sync now removes the copies still
identical to the plugin's text, and keeps one that was edited, as an override. doctor tells such a kept
copy when the plugin's text has changed under it.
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
    """plugin (no project file: the plugin's text is used), own (the project's override, written here),
    or for a copy sync once made: current, newer (plugin changed, copy untouched; sync removes it), edited
    (copy edited here, plugin unchanged) or both (copy edited and plugin changed)."""
    path = project_folder(root) / f"{name}.md"
    if not path.is_file():
        return "plugin"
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


def migrate(root, plugin):
    """Remove the project's copies that sync once made and nobody edited: the plugin's prompt is read from the
    plugin now. A copy that was edited, or written by hand, is the project's override and stays.
    Returns the paths removed."""
    removed = []
    for path in sorted(project_folder(root).glob("*.md")):
        if state(root, plugin, path.stem) in ("current", "newer"):
            path.unlink()
            removed.append(path)
    return removed


def update(root, plugin, name, force=False):
    """Drop the project's override of a prompt, so the plugin's current text is used. Refuses (ValueError)
    to drop one with changes of its own unless force."""
    if name not in names(plugin):
        raise ValueError(f"The plugin has no prompt called {name!r}.")
    now = state(root, plugin, name)
    if now in ("edited", "both", "own") and not force:
        raise ValueError(f"This project's {name} prompt has its own changes, which dropping it would lose. "
                         f"Compare them (holon.py prompt {name} --plugin), carry over what matters, then "
                         "pass --force.")
    path = project_folder(root) / f"{name}.md"
    path.unlink(missing_ok=True)
    return path


def problems(root, plugin):
    """Plain sentences for doctor: an override made from a plugin prompt that has changed since."""
    found = []
    for name in names(plugin):
        if state(root, plugin, name) == "both":
            found.append(f"The plugin's {name} prompt changed since this project's edited copy was made. Compare "
                         f"them (holon.py prompt {name} --plugin) and offer to carry over what's new.")
    return found

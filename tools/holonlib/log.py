"""The action log and who is at the keyboard."""

import os
import subprocess
from pathlib import Path

from . import datafile, layout, model

ACTIONS = layout.ACTIONS


class WhoError(Exception):
    pass


def _git_name(root):
    try:
        result = subprocess.run(["git", "-C", str(root), "config", "user.name"],
                                capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return None
    return result.stdout.strip() or None


def who_am_i(root, explicit=None):
    """The person id of whoever is at the keyboard: given, else the Me setting, else Git's name."""
    if explicit:
        return explicit
    import settings  # tools/ is on the path whenever holonlib is

    me = settings.get("Me", root)
    if me:
        return me
    name = _git_name(root)
    if name:
        try:
            return model.slugify(name)
        except ValueError:
            pass
    raise WhoError("I don't know who you are yet. Tell me: python3 .imagineering/holon.py whoami <person id>")


_via = None


def set_via(via):
    """Say how the changes of this command are made (holon.py's --via); None means guess."""
    global _via
    _via = via


def detect_via(environ=None):
    """assistant when Claude Code or Codex runs us, else person."""
    environ = os.environ if environ is None else environ
    if environ.get("CLAUDECODE") or environ.get("CLAUDE_CODE_ENTRYPOINT") or \
            any(key.startswith("CODEX_") for key in environ):
        return "assistant"
    return "person"


def append_action(root, who, did, on, why, change=None, checkin=None, via=None):
    """Append one change to log/actions.js and return it."""
    if not str(why or "").strip():
        raise ValueError("every change needs a reason (--why)")
    record = {"when": model.now(), "who": who, "via": via or _via or detect_via(), "did": did,
              "on": list(on), "why": why.strip()}
    if change:
        record["change"] = change
    if checkin:
        record["checkin"] = checkin
    path = Path(root) / layout.actions(root)
    _, records = datafile.read(path)
    records.append(record)
    datafile.write(path, "actions", records, order=model.ORDER["action"], compact=True)
    return record

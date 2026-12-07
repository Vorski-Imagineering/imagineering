"""The action log and who is at the keyboard."""

import os
import shlex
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


WHO_COMMAND = "Who command"


def _speaker(root, command):
    """Ask the host's Who command who is speaking now. None when it says nobody is (it printed nothing).

    For an assistant that serves several people from one clone (a team's agent in a group chat), the
    Me setting can't say who is at the keyboard: it changes with every message. The host knows, so the
    setting names a command that prints the person id of whoever sent the message being answered.
    A command that fails refuses the change rather than falling back to Me: someone is speaking, and
    recording their change as the assistant's own would put it under the wrong name."""
    try:
        result = subprocess.run(shlex.split(command), capture_output=True, text=True, timeout=30, cwd=str(root))
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        raise WhoError(f"The {WHO_COMMAND} setting ({command}) couldn't run: {error}") from None
    if result.returncode != 0:
        said = (result.stderr or result.stdout).strip() or f"it exited {result.returncode}"
        raise WhoError(f"I can't tell who is speaking ({WHO_COMMAND}: {said}).")
    return result.stdout.strip() or None


def who_am_i(root, explicit=None):
    """The person id of whoever is at the keyboard: given; else whoever the host's Who command says is
    speaking; else the Me setting; else Git's name."""
    if explicit:
        return explicit
    import settings  # tools/ is on the path whenever holonlib is

    command = settings.get(WHO_COMMAND, root)
    if command:
        speaker = _speaker(root, command)
        if speaker:
            return speaker
    me = settings.get("Me", root)
    if me:
        return me
    name = _git_name(root)
    if name:
        try:
            return model.slugify(name)
        except ValueError:
            pass
    raise WhoError("I don't know who you are yet. Tell me: python3 .imagineering/holon whoami <person id>")


_via = None


def set_via(via):
    """Say how the changes of this command are made (holon.py's --via); None means guess."""
    global _via
    _via = via


def detect_via(environ=None):
    """assistant when Claude Code, Codex or a Hermes agent runs us, else person.

    Hermes gives every command an agent runs for a message its HERMES_SESSION_* variables
    (gateway/session_context.py, read on Hermes v0.21.5, 2026-12-07); without this a team agent's
    changes were logged as made by a person by hand."""
    environ = os.environ if environ is None else environ
    if environ.get("CLAUDECODE") or environ.get("CLAUDE_CODE_ENTRYPOINT") or \
            any(key.startswith("CODEX_") for key in environ) or \
            environ.get("HERMES_SESSION_PLATFORM") or environ.get("HERMES_SESSION_ID"):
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

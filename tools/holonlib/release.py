"""Which Imagineering release is which, named the gogogo way (gogogo references/versioning.md).

A release is named by its build: the number of commits up to it on main (git rev-list --count).
Its version is <major>.0.<build>, where major is `[release] major` in .agents/dev-process.md and is
raised by a person, never automatically. People see <build> · <sha7>. Nothing else is bumped by
hand, and .claude-plugin/plugin.json carries no version, so Claude Code tracks the plugin by commit.

A project remembers the release it was last upgraded to, so the release it needs, in
.imagineering/release.json (older projects: the commit alone, in .imagineering/VERSION). Claude Code's own copy of the marketplace is a shallow
clone, which can't count builds; there the commit's date orders two releases instead. From that, doctor says when the installed plugin is
newer (an update to ask about) or older (sync and upgrade refuse to go backwards). Nothing here
changes a project by itself. Standard library only, and Python 3.8 or newer: no tomllib.
"""

import json
import os
import re
import subprocess
from datetime import datetime
from pathlib import Path

NAME = "imagineering"
RELEASE_FILE = "release.json"


class Backwards(Exception):
    """The plugin is older than the project, or on another line of history."""


def _git(repo, *args):
    """stdout of a git command, or None when it fails (so "" means success with no output)."""
    try:
        result = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return None
    return result.stdout.strip() if result.returncode == 0 else None


def claude_home():
    return Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")


def major(plugin):
    """`[release] major` from the plugin's process profile; 1 when it is missing or not a whole number."""
    try:
        text = (Path(plugin) / ".agents" / "dev-process.md").read_text(encoding="utf-8")
    except OSError:
        return 1
    match = re.search(r"^\[release\][^\[]*?^major\s*=\s*(\d+)\s*$", text, re.M | re.S)
    return max(int(match.group(1)), 1) if match else 1


def _installs():
    """Claude Code's installs of this plugin, from installed_plugins.json."""
    try:
        data = json.loads((claude_home() / "plugins" / "installed_plugins.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    plugins = data.get("plugins", data) if isinstance(data, dict) else {}
    found = []
    for key, entries in (plugins.items() if isinstance(plugins, dict) else []):
        name, _, market = key.partition("@")
        if name != NAME or not isinstance(entries, list):
            continue
        found += [dict(e, marketplace=market) for e in entries if isinstance(e, dict) and e.get("installPath")]
    return found


def _checkout(plugin):
    top = _git(plugin, "rev-parse", "--show-toplevel")
    return Path(plugin) if top and Path(top).resolve() == Path(plugin).resolve() else None


def _has(repo, sha):
    return bool(repo and sha) and _git(repo, "cat-file", "-e", sha + "^{commit}") is not None


def _shallow(repo):
    return _git(repo, "rev-parse", "--is-shallow-repository") == "true"


def _count(repo, sha):
    if not _has(repo, sha) or _shallow(repo):
        return None  # a shallow clone counts only what it has, and would give a wrong build
    count = _git(repo, "rev-list", "--count", sha)
    return int(count) if count and count.isdigit() else None


def identify(plugin):
    """{version, build, sha, date, repo} of a plugin folder; parts that can't be known are None.

    A Git checkout answers for itself. A Claude Code install (a plain copy) is found in
    installed_plugins.json for its commit, and its marketplace clone counts the build (or, when that
    clone is shallow, gives only the commit's date).
    """
    plugin = Path(plugin).resolve()
    repo, sha = _checkout(plugin), None
    if repo:
        sha = _git(repo, "rev-parse", "HEAD")
    else:
        for entry in _installs():
            if Path(entry["installPath"]).resolve() == plugin:
                sha = entry.get("gitCommitSha")
                clone = claude_home() / "plugins" / "marketplaces" / entry["marketplace"]
                repo = clone if entry["marketplace"] and _has(clone, sha) else None
                break
    build = _count(repo, sha)
    date = _git(repo, "show", "-s", "--format=%cI", sha) if _has(repo, sha) else None
    return {"version": f"{major(plugin)}.0.{build}" if build is not None else None,
            "build": build, "sha": sha or None, "date": date or None, "repo": repo}


def label(info):
    """How people see a release: 1.0.52 (52 · 1726a19)."""
    if not info or not info.get("sha"):
        return info.get("version") if info and info.get("version") else "an unrecorded release"
    sha7 = info["sha"][:7]
    if info.get("build") is None:
        return f"commit {sha7}" + (f" of {info['date'][:10]}" if info.get("date") else "")
    return f"{info['version'] or info['build']} ({info['build']} · {sha7})"


def _counted_on(repo, sha, previous, limit=100):
    """The build of `sha` counted on from the project's previous release, when `sha` descends from it along
    the commits this copy holds: Claude Code's marketplace clone is shallow (one commit), but a commit's own
    record still names its parent, so a release taken right after the project's last one is still named.
    None when the chain leaves what this copy holds before reaching it."""
    if not (repo and sha and previous and isinstance(previous.get("build"), int) and previous.get("sha")):
        return None
    here, steps = sha, 0
    while steps < limit and _has(repo, here):
        if here.startswith(previous["sha"]) or previous["sha"].startswith(here):
            return previous["build"] + steps
        header = _git(repo, "cat-file", "-p", here) or ""
        parents = [line.split()[1] for line in header.splitlines() if line.startswith("parent ")]
        if len(parents) != 1:
            return None  # main is one line of squashed commits; a merge is not counted through
        here, steps = parents[0], steps + 1
    if here.startswith(previous["sha"]) or previous["sha"].startswith(here):
        return previous["build"] + steps
    return None


def record(plugin, previous=None):
    """What sync writes into .imagineering/release.json. `previous` is the project's release before this one
    (previous_release), which names the build when this copy cannot count it (_counted_on)."""
    info = identify(plugin)
    if info["build"] is None:
        build = _counted_on(info.get("repo"), info["sha"], previous)
        if build is not None:
            info = dict(info, build=build, version=f"{major(plugin)}.0.{build}")
    return {"version": info["version"], "build": info["build"], "sha": info["sha"], "date": info["date"]}


def project_release(root):
    """What a project's tools were last copied from."""
    folder = Path(root) / ".imagineering"
    try:
        value = json.loads((folder / RELEASE_FILE).read_text(encoding="utf-8"))
        if isinstance(value, dict):
            return {key: value.get(key) for key in ("version", "build", "sha", "date")}
    except (OSError, ValueError):
        pass
    try:
        sha = (folder / "VERSION").read_text(encoding="utf-8").strip()
    except OSError:
        sha = ""
    return {"version": None, "build": None, "date": None,
            "sha": sha if re.fullmatch(r"[0-9a-f]{7,40}", sha) else None}


def previous_release(root, limit=50):
    """The release to count a new one on from (record's `previous`): project_release, or, when its build is
    unknown (an upgrade from a shallow copy wrote null), the newest earlier .imagineering/release.json in the
    project's Git history that names a build. So a null release.json heals on the next upgrade."""
    current = project_release(root)
    if isinstance(current.get("build"), int):
        return current
    path = ".imagineering/" + RELEASE_FILE
    for commit in (_git(root, "log", "--format=%H", f"-{limit}", "--", path) or "").splitlines():
        try:
            value = json.loads(_git(root, "show", f"{commit}:./{path}") or "")
        except ValueError:
            continue
        if isinstance(value, dict) and isinstance(value.get("build"), int) and value.get("sha"):
            return {key: value.get(key) for key in ("version", "build", "sha", "date")}
    return current


def relation(project, plugin):
    """How the plugin stands to the project: same, newer, older, diverged or unknown.

    When the plugin's full history doesn't hold the project's release at all (the plugin's history was
    replaced, as when it was made public with a new one), builds counted on two histories can't be trusted:
    a plugin release made after the project's is newer, and upgrade takes it without --force."""
    mine, theirs = project.get("sha"), plugin.get("sha")
    if mine and theirs and (mine.startswith(theirs) or theirs.startswith(mine)):
        return "same"
    repo = plugin.get("repo")
    if _has(repo, mine) and _has(repo, theirs):
        if _git(repo, "merge-base", "--is-ancestor", mine, theirs) is not None:
            return "newer"
        if _git(repo, "merge-base", "--is-ancestor", theirs, mine) is not None:
            return "older"
        return "diverged"
    if foreign(project, plugin):
        a, b = _when(project.get("date")), _when(plugin.get("date"))
        if a and b and b > a:
            return "newer"
    a, b = project.get("build"), plugin.get("build")
    if isinstance(a, int) and isinstance(b, int):
        if a == b:
            return "diverged" if mine and theirs else "same"
        return "newer" if b > a else "older"
    a, b = _when(project.get("date")), _when(plugin.get("date"))
    if a and b and a != b:  # main is one line of squashed commits, so later means newer
        return "newer" if b > a else "older"
    return "unknown"


def foreign(project, plugin):
    """True when the plugin's full history has its own release but not the project's: its history was replaced,
    or the project was upgraded from a release this copy hasn't fetched."""
    repo = plugin.get("repo")
    return bool(project.get("sha")) and _has(repo, plugin.get("sha")) and not _has(repo, project["sha"]) \
        and not _shallow(repo)


def _when(text):
    try:
        return datetime.fromisoformat(text) if text else None
    except ValueError:
        return None


def filled(project, plugin):
    """The project's release with its build worked out from the plugin's history when it was never recorded."""
    if project.get("build") is None and plugin.get("repo"):
        build = _count(plugin["repo"], project.get("sha"))
        if build is not None:
            return dict(project, build=build, date=project.get("date") or _git(plugin["repo"], "show", "-s",
                                                                               "--format=%cI", project["sha"]),
                        version=f"{plugin['version'].rsplit('.', 1)[0]}.{build}" if plugin.get("version") else None)
    return project


def changes(project, plugin, limit=8):
    """What the newer release brings: commit subjects since the project's release (newest first)."""
    repo = plugin.get("repo")
    if not (_has(repo, project.get("sha")) and plugin.get("sha")):
        return []
    out = _git(repo, "log", "--format=%s", f"{project['sha']}..{plugin['sha']}")
    lines = out.splitlines() if out else []
    return lines[:limit] + ([f"and {len(lines) - limit} more"] if len(lines) > limit else [])


def _codex_installs():
    cache = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex") / "plugins" / "cache"
    found = [p for p in cache.glob("*/" + NAME + "/*") if (p / "tools" / "holon.py").is_file()]
    return sorted(found, key=lambda p: p.stat().st_mtime, reverse=True)


def installed(root):
    """The plugin this computer runs for the project, looked for as the project's .imagineering/holon does:
    IMAGINEERING_PLUGIN, the Plugin path setting, Claude Code's install (this project's, then the person's),
    Codex's install."""
    root = Path(root).resolve()
    env = os.environ.get("IMAGINEERING_PLUGIN")
    if env and (Path(env) / "tools" / "holon.py").is_file():
        return Path(env)
    try:
        import settings

        path = settings.get("Plugin path", root)
    except Exception:  # noqa: BLE001 - settings are optional here
        path = None
    if path and (Path(path) / "tools" / "holon.py").is_file():
        return Path(path)
    ours = [Path(e["installPath"]) for e in claude_code_installs(root)]
    ours = [folder for folder in ours if (folder / "tools" / "holon.py").is_file()]
    codex = _codex_installs()
    return ours[0] if ours else codex[0] if codex else None


def _stamp(entry):
    return str(entry.get("lastUpdated") or entry.get("installedAt") or "")


def _for_project(entry, root):
    return bool(entry.get("projectPath")) and Path(entry["projectPath"]).resolve() == Path(root).resolve()


def claude_code_installs(root):
    """Claude Code's installs that serve this project (its own project-scope ones and the person's), the most
    recently installed or updated first; this project's own first when two are equally recent. `claude plugin
    update` updates one scope only, so after an update the other may still point at the old release."""
    found = [e for e in _installs() if e.get("scope") != "project" or _for_project(e, root)]
    found.sort(key=lambda e: e.get("scope") != "project")
    return sorted(found, key=_stamp, reverse=True)


def update_steps(root):
    """The commands that bring the installed plugin up to date, as one sentence."""
    entries = claude_code_installs(root)
    if not entries and _codex_installs():
        return ("In Codex, update the vorski-imagineering marketplace and the imagineering plugin, then start a "
                "new task.")
    market = next((e["marketplace"] for e in entries if e.get("marketplace")), "vorski-imagineering")
    steps = [f"claude plugin marketplace update {market}", f"claude plugin update {NAME}@{market}"]
    if any(e.get("scope") == "project" for e in entries):
        steps.append(f"claude plugin update {NAME}@{market} --scope project (in the project folder)")
    return "In a terminal: " + "; then ".join(steps) + ". Then restart Claude Code."


def stale_installs(root, plugin):
    """Plain sentences: this project's own Claude Code install points at an older release than the one used."""
    found, used = [], identify(plugin)
    for entry in claude_code_installs(root):
        folder = Path(entry["installPath"])
        if entry.get("scope") != "project" or folder.resolve() == Path(plugin).resolve():
            continue
        if relation(identify(folder), used) != "newer":
            continue
        market = entry.get("marketplace") or "vorski-imagineering"
        found.append(f"Claude Code's install of the plugin for this project is {label(identify(folder))}, older "
                     f"than {label(used)} installed on this computer, so this project's skills may still come "
                     f"from the old release. In the project folder run: claude plugin update {NAME}@{market} "
                     "--scope project, then restart Claude Code.")
    return found


def _pending(root, plugin):
    try:
        from . import migrations

        available = migrations.manifest(plugin)
        done = set(migrations.status(root, available)["migrations"])
        return [m for m in available["migrations"] if m["id"] not in done]
    except Exception:  # noqa: BLE001 - an older plugin may have no migration list
        return []


def problems(root, plugin=None):
    """Plain sentences for doctor: an update to ask about, or a plugin older than the project."""
    plugin = Path(plugin) if plugin else installed(root)
    if not plugin:
        return []
    theirs = identify(plugin)
    mine = filled(project_release(root), theirs)
    how = relation(mine, theirs)
    if how == "newer":
        text = (f"An Imagineering update is available: the installed plugin is {label(theirs)}, this project has "
                f"{label(mine)}. Ask the person whether to update now; if they agree, run "
                f"python3 \"{plugin}/tools/holon.py\" upgrade --root . --plugin \"{plugin}\" "
                f"--why \"bring the project up to date\", then commit and push.")
        steps = _pending(root, plugin)
        if steps:
            text += " It also changes how the project's data is kept: " + "; ".join(
                m.get("description", m["id"]).rstrip(".") for m in steps) + "."
        notes = changes(mine, theirs)
        if notes:
            text += " What's new: " + "; ".join(notes) + "."
        return [text]
    found = stale_installs(root, plugin)
    if how == "older":
        return [f"This project needs Imagineering {label(mine)}, newer than the plugin installed here, "
                f"{label(theirs)}.{_replaced_note(mine, theirs)} Update the installed plugin first. "
                f"{update_steps(root)} Until then the tools won't change the project."] + found
    if how == "diverged":
        return [f"This project was last upgraded to Imagineering {label(mine)}, which is not in the history of the "
                f"installed plugin, {label(theirs)}: one of them is from another branch. Update the installed "
                f"plugin first ({update_steps(root)}); if they still differ, sync and upgrade run from it only "
                "with --force."] + found
    return found


def _replaced_note(mine, theirs):
    if not foreign(mine, theirs):
        return ""
    return (" The project's release isn't in the installed plugin's history at all: the plugin's history may have "
            "been replaced, or this copy hasn't fetched the project's release.")


def refuse_backwards(root, plugin, force=False):
    """Raise Backwards when copying from this plugin would replace newer tools with older ones."""
    if force:
        return
    theirs = identify(plugin)
    mine = filled(project_release(root), theirs)
    how = relation(mine, theirs)
    if how == "older":
        raise Backwards(f"the plugin at {plugin} is {label(theirs)}, older than this project's {label(mine)}."
                        f"{_replaced_note(mine, theirs)} Update the plugin first ({update_steps(root)}), or pass "
                        "--force to go back on purpose")
    if how == "diverged":
        raise Backwards(f"the plugin at {plugin} is {label(theirs)} and this project has {label(mine)}, from "
                        "another line of history; pass --force if that is what you mean")


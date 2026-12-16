# Imagineering (instructions for every assistant)

This is the Imagineering plugin's own repository. Run the tests with `python3 -m unittest discover -s tests -t .`. Ask before any change listed under Hard Stops below: among them, only `tools/holon.py` writes project data, and sensitive information is never committed.

When a larger piece of work is done and its tests pass, commit it and get it onto `main` without asking: push, or open the pull request and squash-merge it. Say in a line what went. If someone else pushed first, pull and merge their changes with care; never force-push or discard someone else's work.

## Development process

The process skills (spec, dev, auto-dev, status, wrap-up) come from the `gogogo` plugin. This repo's specifics (tracker board, test lanes, Hard Stops, release shape) are in `.agents/dev-process.md`.

## Hard Stops

Ask before a change of any of these kinds. Each one either reaches every project that installs the plugin
on its next update, or touches someone's private information or name.

- **Who writes project data.** Only `tools/holon.py` writes project data. Never add another writer, and
  never change a skill so it edits the data files by hand.
- **The data format and its migrations.** The record fields in `tools/holonlib/model.py`, the data-file
  wrapper `holon.py` writes, `migrations.json`, and any change that makes existing projects' data need
  rewriting.
- **What sync puts into projects.** The tools, page templates, the viewer, `project/AGENTS.md`, the `CLAUDE.md` link and the
  `.gitignore` block that `holon.py sync` copies or rewrites in every project.
- **The sensitive-information guard.** What `tools/guard.py` and the pre-commit hook let through or
  refuse. Never weaken it to make a commit pass.
- **Personal settings and contact details.** What is kept under `.imagineering/settings/`, and keeping it
  out of Git.
- **Messages for someone.** Anything that sends a message in a person's name (reminders, invitations,
  issues filed for them) or changes when that is allowed without showing a draft first.
- **Sensitive information.** Never commit it here: no contact details, credentials, keys or private
  project data.

`CLAUDE.md` is a link to this file, so Claude, Codex and Hermes read the same rules. Write any rule here, never in a separate `CLAUDE.md`.

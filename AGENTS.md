# Imagineering (instructions for every assistant)

This is the Imagineering plugin's own repository. Run the tests with `python3 -m unittest discover -s tests -t .`. Ask before any change listed under Hard Stops below: among them, only `tools/holon.py` writes project data, and sensitive information is never committed.

When a larger piece of work is done and its tests pass, commit it and get it onto `main` without asking: push, or open the pull request and squash-merge it. Say in a line what went. If someone else pushed first, pull and merge their changes with care; never force-push or discard someone else's work.

Several sessions share this checkout, its index and its checked-out branch. For a pull request, work in your own worktree (`git worktree add -b <branch> <path> origin/main`). Stage files by name, never `git add -A`. Run `git branch --show-current` and `git diff --cached --stat` right before every commit. Before `gh pr create` and again before `gh pr merge`, check that `git log origin/main..HEAD` shows only your commits.

## Development process

The process skills (spec, dev, auto-dev, status, wrap-up) come from the `gogogo` plugin. This repo's specifics (tracker board, test lanes, Hard Stops, release shape) are in `.agents/dev-process.md`.

## Working beside other sessions

Several assistants often work in this repository at once. Make each pull request in its own worktree cut
from `origin/main`. Right before every commit, run `git branch --show-current` and `git diff --cached --stat`,
and stage files by name. Before `gh pr create` and `gh pr merge`, check that `git log origin/main..HEAD`
holds only your commits.

## When a learning changes a skill: the conflict check

A learning from a real run (a workshop that went wrong, a check-in, a look-back) changes a skill, a
template, a prompt or a tool. Before committing it, search the whole plugin for every place that says
otherwise: the skills, `PROCESS.md` and `process.js`, the templates and prompts, the kinds, the tools'
messages and help, `project/AGENTS.md`, and `CHANGELOG.md`. Grep for the old rule's key phrases, not only the
file you changed. Change or delete each one, so no old rule sits beside the new one: an assistant that reads
only one skill must still get the new rule. A past `CHANGELOG.md` entry stays as history, with a line saying
what replaced it. Where a test can hold the new rule (a phrase that must be gone, an order of steps), add it,
as `tests/test_workshop_journey.py` does for the workshop rules of 16 December 2026: on that day the State of
the Nation skill still told assistants to keep question rounds out of its workshop while the workshop skills
said the opposite, and an assistant followed the old line.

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

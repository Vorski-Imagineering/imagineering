---
name: start-project
description: Set up a Git repository as an Imagineering project, or bring an existing project up to date with the plugin. Use when someone says "start a project here", "set this repo up", "make this an Imagineering project", "update the project from the plugin", or "sync", or when the session starts in a repository that isn't set up to run from the plugin yet, still carries a copy of the plugin, or needs an upgrade.
---

# Start a project

A project is a Git repository that holds everything about a piece of work as plain data, with pages that open by double-click. This skill sets one up, or brings one up to date with the plugin. A project keeps no copy of the plugin: its `.imagineering/holon` finds the plugin installed on each person's computer and runs it.

Talk about the project, not about files. Say in one line what you set up.

## Where the plugin is

In both Claude Code and Codex, the plugin folder is two levels above this skill's own folder (the
`Base directory` you were given, then `../..`). In an existing project,
`python3 .imagineering/holon where` prints the installed folder it finds.

## A repository that is already a project (it has `.imagineering/data/holon.js` or legacy `holon.js`)

1. Run `python3 <plugin>/tools/holon.py version --root . --plugin <plugin>` to show the project's release (`1.0.<build>`, as `<build> · <sha7>`), its schema and migrations, and whether the plugin is newer. If the plugin is older than the project, stop: say the installed plugin needs updating first, and give the commands `version` prints (`claude plugin marketplace update vorski-imagineering`, `claude plugin update imagineering@vorski-imagineering`, and, when the project has its own install, the same with `--scope project` run inside the project; then restart). `claude plugin update` updates one scope only, so a project with its own install needs both; `version` says when this project's install is behind. Don't use `--force` unless the person asks to go back on purpose. When the plugin's history was replaced (the project's release isn't in it), a plugin release made after the project's is taken as newer, with no `--force`.
2. Explain any migrations listed in `<plugin>/migrations.json` that the project has not applied, then run `python3 <plugin>/tools/holon.py upgrade --root . --plugin <plugin> --why "bring the project up to date"`. Run the plugin's own tools: a project from before plugin-only-install carries an old copy that doesn't know the new migrations. `upgrade` applies only missing migrations, records them, sets the project up to run from the plugin and builds the pages. It never overwrites the project's theme or its own processes. If it stops because copies of plugin files have changes Git hasn't recorded, show the person `git diff` of them: a half-finished earlier update can be discarded (`git checkout -- <files>`); a fix someone made belongs in the plugin, so note it before discarding.
3. Keep `migrate-layout` only as a compatibility fallback for a checkout older than the versioned upgrade system.
4. `python3 .imagineering/holon doctor --fix` turns on the guard and the data-file merging for this clone.
5. Say what changed in a line, and commit it (`git add -A && git commit -m "Update from the Imagineering plugin"`). Everyone who works in the project needs the plugin at least at this release; say so when the commit is pushed.

## A new project

Ask, in one go and conversationally:
- its name;
- a short name for ids (lower case, hyphens, for example `riverside`); suggest one from the name;
- whether it is a **project**, a **programme** or an **organisation**, and whether it sits under a parent repository;
- one sentence on what it is for.

When the folder is not a Git repository but holds checked-out repositories (an organisation's folder that is to become their parent), use new-repo's *An existing folder that holds other repositories* instead: it makes the repository on GitHub, keeps the checkouts out of Git and lists them as sub-projects.

Then:
1. `python3 <plugin>/tools/holon.py init --name "<name>" --short <short> --kind <kind> --description "<sentence>" [--parent <short>] --plugin <plugin> --why "<their words on why>"`. This makes the records, writes `.imagineering/holon` and the Git settings, builds the pages, and offers the plugin to whoever opens the project in Claude Code (`.claude/settings.json`) or Codex (`.agents/plugins/marketplace.json` and `.codex/config.toml`).
2. Add the person at the keyboard: `python3 .imagineering/holon add person --name "<name>" --organisation "<organisation>" --role "<a sentence on their role>" --why "starting the project"`, then `python3 .imagineering/holon whoami <their id>`. Ask about the other people when they come up, not now.
3. Offer to give the project its own look with `create-theme` (from a website or a brand guide). The default theme is fine to start.
4. Commit: `git add -A && git commit -m "Start <name> as an Imagineering project"`.
5. Show `Dashboard.html` (it opens by double-click) and suggest a first flow (for example "plan the next chapter").

## A repository with history that isn't a project yet

Full onboarding comes later. For now, do the simple version, and **show the person the proposal before moving anything**:
1. Look through what is there: folders, conventions, scripts and tests that depend on paths, and any existing Git hooks.
2. Run `python3 <plugin>/tools/guard.py scan-all` and summarise what it finds by kind and folder, never the values themselves. What isn't sensitive (a constant that only looks like a key) can be allowed, one pattern a line, in `.imagineering/guard-allow.txt` once the project is set up.
3. See what init would write: the same `init` command as in "A new project", with `--dry-run` added. It lists every file it would add or change and the Git settings it would make, and changes nothing. Init uses the repository's own document folders (`research/`, `docs/`, in any case) rather than adding `Research/` or `Documents/` beside them; keeps the repository's own Git hooks running (`.githooks/`, `.husky/`, an earlier `core.hooksPath` or `.git/hooks/`), through `.imagineering/hooks/pre-commit.local` and files named after the other hooks; and leaves the project's own `.gitignore` lines where they are.
4. Propose: what stays where it is; what moves (with `git mv`, so history follows) and why; what the plugin adds beside it; the people to add; what is left as it is. Never rewrite Git history. If the repository has its own checks that read every file (a copy-and-paste or duplicate-text check, for example), say they should skip `.imagineering/**`: its log repeats each change's reason on purpose.
5. Only after a yes: apply it, then follow "A new project" from step 1 (init leaves existing files alone).

## Rules

- Never put contact details in the repository. People's emails go in `.imagineering/settings/contacts.md`, which Git ignores.
- If Python is missing, say so: data can still be read on the pages, but changes need Python 3.

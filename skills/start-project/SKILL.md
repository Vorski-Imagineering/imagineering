---
name: start-project
description: Set up a Git repository as an Imagineering project, or bring an existing project up to date with the plugin. Use when someone says "start a project here", "set this repo up", "make this an Imagineering project", "update the project from the plugin", or "sync", or when the session starts in a repository whose .imagineering tools are missing or older than the plugin's.
---

# Start a project

A project is a Git repository that holds everything about a piece of work as plain data, with pages that open by double-click. This skill sets one up, or refreshes one from the plugin.

Talk about the project, not about files. Say in one line what you set up.

## Where the plugin is

In Claude Code, the plugin folder is two levels above this skill's own folder (the `Base directory` you were given, then `../..`). In Codex, use the person's `Plugin path` setting (`python3 .imagineering/settings.py get "Plugin path"`), or ask them where they cloned the plugin.

## A repository that is already a project (it has `.imagineering/data/holon.js` or legacy `holon.js`)

1. Run `python3 <plugin>/tools/holon.py version --root . --plugin <plugin>` to show the project's release (`1.0.<build>`, as `<build> · <sha7>`), its schema and migrations, and whether the plugin is newer. If the plugin is older than the project, stop: say the installed plugin needs updating first. Don't use `--force` unless the person asks to go back on purpose.
2. Explain any migrations listed in `<plugin>/migrations.json` that the project has not applied, then run `python3 <plugin>/tools/holon.py upgrade --root . --plugin <plugin> --why "bring the project up to date"`. Run the plugin's own copy, not the project's: the project copy may be too old to know the new migrations. `upgrade` applies only missing migrations, records them, and then syncs tools, pages and skills. It never overwrites the project's theme or its own processes.
3. Keep `migrate-layout` only as a compatibility fallback for a checkout older than the versioned upgrade system.
4. `python3 .imagineering/holon.py doctor --fix` turns on the guard and the data-file merging for this clone.
5. Say what changed in a line, and commit it (`git add -A && git commit -m "Update from the Imagineering plugin"`).

## A new project

Ask, in one go and conversationally:
- its name;
- a short name for ids (lower case, hyphens, for example `riverside`); suggest one from the name;
- whether it is a **project**, a **programme** or an **organisation**, and whether it sits under a parent repository;
- one sentence on what it is for.

Then:
1. `python3 <plugin>/tools/holon.py init --name "<name>" --short <short> --kind <kind> --description "<sentence>" [--parent <short>] --plugin <plugin> --why "<their words on why>"`. This makes the records, copies the tools, pages and skills, and sets up Git.
2. Add the person at the keyboard: `python3 .imagineering/holon.py add person --name "<name>" --organisation "<organisation>" --role "<a sentence on their role>" --why "starting the project"`, then `python3 .imagineering/holon.py whoami <their id>`. Ask about the other people when they come up, not now.
3. Offer to give the project its own look with `create-theme` (from a website or a brand guide). The default theme is fine to start.
4. Commit: `git add -A && git commit -m "Start <name> as an Imagineering project"`.
5. Show `Dashboard.html` (it opens by double-click) and suggest a first flow (for example "plan the next chapter").

## A repository with history that isn't a project yet

Full onboarding comes later. For now, do the simple version, and **show the person the proposal before moving anything**:
1. Look through what is there: folders, conventions, scripts and tests that depend on paths, and any existing Git hooks.
2. Run `python3 <plugin>/tools/guard.py scan-all` and summarise what it finds by kind and folder, never the values themselves.
3. Propose: what stays where it is; what moves (with `git mv`, so history follows) and why; what the plugin adds beside it; the people to add; what is left as it is. Never rewrite Git history.
4. Only after a yes: apply it, then follow "A new project" from step 1 (init leaves existing files alone).

## Rules

- Never put contact details in the repository. People's emails go in `.imagineering/settings/contacts.md`, which Git ignores.
- If Python is missing, say so: data can still be read on the pages, but changes need Python 3.

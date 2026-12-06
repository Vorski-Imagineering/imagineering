# Imagineering history

Releases are named the way gogogo names them: version `1.0.<build>`, where the build is the number
of commits on `main` up to that release, and people see it as `<build> · <sha7>`. Nothing is bumped
by hand except the major number (`[release] major` in `.agents/dev-process.md`). A project's
`.imagineering/release.json` says which build its tools came from; `holon.py version` shows it next
to the installed plugin's.

This page records what changed for projects, newest first. Entries are dated rather than numbered:
the build of a change is only known once it is on `main`. Each migration names its id and the schema
change it makes, and `migrations.json` lists them in order.

## 6 December 2026: wrap up a session; workshops start from a brief and learn from the last one

- A new `wrap-up` skill closes a session: it finds what was said or made but not recorded
  (decisions, to-dos, documents, steps not given, reminders not sent, commits not pushed), asks what
  was learned and keeps it in the right place (a document in the project, an issue on the plugin on
  the person's yes, or their settings), records only what the person confirms, ends with a check-in,
  and says whether it is safe to close. "Wrap up" and "I'm done for today" now start it; `check-in`
  still runs alone when asked for. The session note and the project's AGENTS block offer it.
- Workshops: `plan-workshop` frames a brief first (outcome, decide or inform, who is in the room,
  what if we don't get there, constraints), shown as the page's first slide; reads what earlier
  workshops said they'd do differently; and offers to invite the members. `write-up-workshop` ends
  the summary with **What we'd do differently**. Adapted from 90n's Workshop Pack. Projects get the
  new page template on their next sync; pages already made are unchanged. No migration.

## 6 December 2026: METIS's words on the pages and in the skills

- People see METIS's words: a process definition is a **journey**, each time one is started (a run)
  is a **flow**, its participants are its **members**, and the person who leads it is its
  **lead (responsible)**. The menu's Processes is now Flows; Home shows "flows under way"; About
  lists the journeys you can start. The data, the tools and the commands keep `process`, `run`,
  `participants` and `artifact`, so no project data changes and no migration is needed.
- Every flow has one lead: `start-run --lead <person>` (by default whoever starts it), stored as the
  run's `responsible` and checked like `started_by`. A flow's page shows its lead and its members.
  Flows started before this show "Who leads this flow?" until someone sets
  `holon.py set <run> responsible=<person>`.
- The session note and the project's AGENTS block name the new words.

## 6 December 2026: a project can add its own pre-commit check

- The pre-commit hook runs the project's own check after the sensitive-information guard, when there is
  an executable `.imagineering/hooks/pre-commit.local`; if it fails, the commit is refused. Sync never
  writes or removes that file, so it survives every update.
- `doctor` says when `pre-commit.local` isn't executable (the hook refuses every commit until it is), and
  points an old `.git/hooks/pre-commit` at `pre-commit.local`.

## 6 December 2026: Conversations, and the project's own pages marked in More

- A standard Conversations page lists the project's meetings (its meeting-notes records), newest
  first, with who came and the transcript. It is in the menu of every project.
- In the More menu, the project's own pages sit under a "Made for this project" heading, below
  History and About. One new theme class, `.nav-more-heading`: the doctor asks a project's theme to
  style it.

## 6 December 2026: one standard dashboard, opened from disk

- `Dashboard.html` always opens the standard Home page. A project's own `dashboard.html` no longer
  replaces it; it shows under More like any other page of the project's own.
- `show-dashboard` opens the dashboard in the person's own browser straight from disk. It replaces
  `open-local-viewer`, and `serve.py` is gone: sync removes `.imagineering/serve.py`. The pages never
  needed a server.
- Home shows "At a glance" (processes under way, open to-dos, documents, decisions) and "Next up"
  (the three soonest open dates). Its totals use four new classes (`.stats`, `.stat`, `.stat-number`,
  `.stat-label`): the doctor asks a project's theme to style them.
- The doctor names theme rules for classes no page uses (left over from a project's own menu or
  page). A theme changes the look only; the pages and the menu are the same in every project.

## 6 December 2026: updates are named, flagged and never go backwards

- Releases are named by build (`1.0.<build>`, shown as `<build> · <sha7>`), and
  `.claude-plugin/plugin.json` carries no version, so Claude Code tracks the plugin by commit and
  offers each new one as an update. (It was stuck at `0.1.0`.)
- Sync writes `.imagineering/release.json`: the version, build and commit the project's tools came from.
- `doctor`, which runs at the start of every session, compares the project with the installed plugin. When
  the plugin is newer it says so, with what is new, and asks the person before upgrading; nothing upgrades
  by itself. When the plugin is older than the project it says to update the plugin first.
- `sync` and `upgrade` refuse to copy from a plugin older than the project, or from another line of
  history, unless given `--force`.
- `upgrade` and `version` find the installed plugin by themselves (the Plugin path setting, else Claude
  Code's install).
- The migration list moved from `plugin.json` to `migrations.json`.

## 6 December 2026: versioned upgrades

- Added a data schema version, an ordered list of migrations and a per-project record of which ones ran.
- Added `holon.py version` and `holon.py upgrade`, so a project can be checked and safely brought up to date.
- This history is copied into every project with the migration list.

## 6 December 2026, build 49: a clear project root (1.0.49)

- Kept project roots clear: human documents stay at the top; generated records, tools, settings and
  viewer files moved under `.imagineering/`.
- Added the stable root `Dashboard.html` launcher and local viewer command.
- Put project-specific pages in the viewer's **More** menu.

Migration: `2026-12-06-compact-layout` (schema 1 → 2).

## 2 December 2026, build 36: first installed release (1.0.36)

Installed by Claude Code under the label `0.1.0`.

- Introduced plain-file project records, processes, documents, people and history.
- Added the first project viewer, skills, data checks, merge driver and sensitive-data guard.

Initial schema: 1.

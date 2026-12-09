# Proposal: a Sub-projects page for projects made of repositories

*Status: built 9 December 2026, on the branch `sub-projects-page`. Victor asked for "a nice card display of
the sub-projects, with which ones are checked out and which aren't", like holon-control's tree, and left the
design to the assistant. It takes up the "Later" part of the spec's section 15 (holons within holons).*

## In one paragraph

Some projects are made of other repositories: Holons (66 of them), METIS-control, and the parent repos the
spec names (Gaia Evolution Foundation, Vorski Imagineering, the Slavonice Project). Such a project gets a
**Sub-projects** page: a card for each repository it is made of, grouped by folder, saying whether it is
on this computer, and, for the ones that are Imagineering projects, how they stand (flows under way, open
to-dos, documents) with a link to their own dashboard. Repositories found in the folder but not listed are
shown too, so the list stays honest. The page appears in the menu, and on Home's "At a glance", only in a
project that has sub-projects.

## Where the list comes from

**One list a parent, never two.**

- **In the project's record.** `children` in `.imagineering/data/holon.js` has been in every project since
  the first release and was always empty. It now holds the sub-projects, one entry each:
  `{"name", "path", "github", "description"}`. `path` is where it is checked out, relative to the
  parent's folder; `github` is where it lives (`owner/name` or a full address); `description` is
  optional. Only `holon.py sub-projects add` and `remove` write it, and each change is logged, as every
  other change is.
- **Or in holon-control's `portfolio.json`.** Holons already keeps its repositories in `portfolio.json`,
  which `bin/holons`, `clone-repo` and `sync-all` use. Copying 66 entries into the record would give two
  lists that drift. So when a project's folder holds a holon-control portfolio (`"version": 1` and a
  `repositories` list), that *is* its list: the primary checkout is the path, `holon` is the group, and
  `holon.py sub-projects add` refuses there and says to use `clone-repo` (or edit the portfolio), which
  record it in the portfolio.

No other formats are read. METIS-control's `repositories.json` stays its own; if METIS-control becomes an
Imagineering project, its four repositories go in its record.

## What is looked at on each computer

A page opened from disk can't see whether a folder exists, so the looking is done by the tools and written
down: `.imagineering/viewer/sub-projects.js`, made on each computer whenever the pages are refreshed (after
every change, on `build-pages`, and by `holon.py sub-projects`). It is never committed: it says what is on
one computer, and a parent may be more public than its children. The viewer's `.gitignore` lists it;
the tools add the line when they first write the file, so a project not yet upgraded can't commit it by
mistake.

For each sub-project it records: on this computer or not; whether the folder is a Git checkout (or a
worktree); its branch and the date of its last commit (read locally, never fetched); and, for an Imagineering
project, its name, description, release, and the counts its own Home shows, read from its own data files
(old layouts included, and a project that can't be read is still shown, just without counts). Repositories
found under the parent's folder (four levels down, skipping hidden folders and `node_modules`) that aren't
listed come last.

Nothing is copied from a child's data beyond those counts, and nothing is fetched from the network.

## The page

```
Sub-projects
The repositories Holons is made of, and which are on this computer.

[ 66 sub-projects ] [ 58 on this computer ] [ 8 not here ] [ 7 Imagineering projects ]
[ Find a sub-project…        ]   All · On this computer · Not here

Vorski Imagineering · 21 of 23 here
┌────────────────────────┐ ┌────────────────────────┐
│ NION-Bridge  Imagineering│ │ AudaxOS                │
│ ✓ On this computer     │ │ ○ Not on this computer │
│ main · 8 Dec 2026      │ │ git clone …            │
│ 2 flows · 1 to-do      │ │ GitHub                 │
│ Open its dashboard     │ │                        │
└────────────────────────┘ └────────────────────────┘
...
Found on this computer, not listed
```

Before the first look on a computer (a fresh clone of a parent that lists its sub-projects in its record),
the page still shows the cards from the record, with "not checked here yet".

New theme classes: `.cards` (the grid), `.checkout`, `.checkout-here`, `.checkout-missing` (the mark on a
card). The default theme styles them; a project with its own theme is told by the existing check that its
theme doesn't style them yet, and looks plain until it does.

## Commands and skill

- `holon.py sub-projects` lists them, looks again and rewrites the file (`--json` for the details).
- `holon.py sub-projects add --path P [--name N] [--github G] [--description D] --why …`; the name and
  GitHub address are read from the folder when it is already checked out.
- `holon.py sub-projects remove P --why …`.
- The `sub-projects` skill: "which sub-projects are checked out?", "add X as a sub-project", "check out
  the missing ones" (a clone on the person's yes, into the recorded place).

## What this touches among the Hard Stops

- **The data format:** `children` entries in the project record get their shape. Every project's list is
  empty today, so nothing needs migrating; `holon.py check` checks the entries.
- **What sync puts into projects:** a new standard page (`projects.html`), the made-on-each-computer file and
  its `.gitignore` line, and the theme classes above.

## Later

- A child's dashboard saying which project it is part of (`parent`), with a link back.
- Uncommitted work and ahead/behind on the cards (`bin/holons status` has it; it costs a `git status` per
  repository, too slow to run after every change).
- Flows that span a parent and its children (spec section 15, point 4).

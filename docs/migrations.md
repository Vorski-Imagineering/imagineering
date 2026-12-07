# Plugin releases and project migrations

Imagineering keeps three things apart:

- the **release**, named the gogogo way (gogogo `references/versioning.md`): version
  `<major>.0.<build>`, where the build is `git rev-list --count` on `main` and `major` is
  `[release] major` in `.agents/dev-process.md`. People see `<build> · <sha7>`. Nothing is bumped by
  hand except a deliberate major, and `.claude-plugin/plugin.json` carries no `version`, so Claude
  Code tracks the plugin by commit and offers every new commit on `main` as an update;
- the **schema version** (`3`), the shape and place of a project's data. It changes only with a migration;
- the **migrations**, in `migrations.json`: ordered steps from schema `n` to `n + 1`.

`tools/holonlib/release.py` works out a release. A Git checkout of the plugin answers for itself. A
Claude Code install is a plain copy: its commit comes from `installed_plugins.json` and its build is
counted in Claude Code's clone of the marketplace. A shallow clone gives no build, never a wrong one.

## What a project keeps

- `.imagineering/release.json`: the release it was last upgraded to, so the release it needs (written
  by sync, which upgrade and init run). A plugin older than it refuses to change the project. Projects
  from before it have the commit alone in `.imagineering/VERSION`, and their build is counted from the
  plugin's history.
- its holon record: `plugin_version` (the release it was last upgraded to), `schema_version` and
  `migrations`, the ids that have run, in order.
- `.imagineering/holon`, which finds the installed plugin and runs it. Since schema 3
  (`2026-12-07-plugin-only-install`) a project keeps no copy of the plugin's tools, templates,
  skills, `migrations.json` or `CHANGELOG.md`; the standard pages are written by `sync` and `upgrade` and committed with the project.

## Flagged, never automatic

`holon.py doctor`, which every session runs at its start (the session-start hook, and the project's
AGENTS.md), compares the project with the installed plugin (the Plugin path setting, else Claude
Code's install):

- **plugin newer**: it says an update is available, lists the commits it brings and any migrations,
  and tells the assistant to ask the person before running `upgrade`. `doctor --fix` never upgrades;
- **plugin older**: it says to update the installed plugin first;
- **another line of history** (a branch checkout): it says so.

`sync` and `upgrade` refuse an older plugin or another line of history unless given `--force`, and
the other commands refuse to change a project that needs a newer plugin than the one installed.

## Upgrade contract

Run the installed plugin's own command, because an old project tool can't know later migrations:

```bash
python3 <plugin>/tools/holon.py upgrade --root <project> --why "bring the project up to date"
```

The command:

1. refuses an older plugin or another line of history unless `--force`;
2. reads and validates `migrations.json`;
3. infers schema 1 for an unversioned root-layout project and schema 2 for an unversioned compact project;
4. refuses to run if the project schema is newer than the plugin's;
5. applies each missing migration exactly once, in schema order;
6. records the release, resulting schema and migration ids through `holon.py`, with an action-log entry;
7. sets the project up to run from the plugin (`.imagineering/holon`, the hook, `release.json`, the
   AGENTS.md and Git settings blocks, the plugin declaration) and builds the pages;
8. repairs clone-local hooks and merge-driver settings.

Sync by itself sets the project up but does not claim that a data migration happened, and refuses a
project that still carries a copy of the plugin. Upgrade is the operation that changes and records the
project schema.

## Adding a migration

For every schema change:

1. Add one entry to `migrations.json`. Schema changes are contiguous, `n` to `n + 1`; migration ids
   never change or disappear. `introduced` is filled in with the release once it is on `main`.
2. Add its code to `tools/holonlib/migrations.py`. It must be deterministic, keep project content and
   be safe to run only after all earlier migrations.
3. Add a dated `CHANGELOG.md` entry in plain words, naming the migration id and schema change.
4. Add tests for an old project, the upgraded result, a second run that does nothing, and refusal of
   unsafe or ambiguous input.
5. Raise `schema_version` only when stored project data or layout changes. Never write a release
   number by hand: the build names it.

Never reuse a released migration id, reorder released migrations, silently infer a downgrade, or make
`sync` rewrite project data.

# Proposal: stop copying the plugin into projects

*Status: agreed 7 December 2026 (option B) and built: see the CHANGELOG entry of that date. Victor asked
for the established practice on the open questions, so they were settled that way: a small committed
shim (`.imagineering/holon`) that hands every call to the installed plugin, as git-lfs and husky hooks
do; the commit is refused when the plugin is missing; `release.json` is the release a project needs.
Codex packaging (question 3) and the version numbering (question 5) are still open.*

## In one paragraph

Today `holon.py init` and `holon.py sync` copy the plugin's tools, viewer, templates and skills into
every project and commit them there. That gives each project about 100 files that belong to the plugin,
that people can edit, that drift, and that can't be updated once the plugin's history changes. Claude Code
and Codex both now have a supported way for a repository to *declare* the plugin it needs instead of
carrying a copy. This proposal is to use it: a project keeps only its own work and a note of the plugin
version it needs; the tools come from the installed plugin; anything generated on a person's computer is
ignored by Git.

## What happens today

What `sync` writes into a project (see `tools/holonlib/sync.py`):

| In the project | What it is |
|---|---|
| `.imagineering/holon.py`, `holonlib/`, `settings.py`, `guard.py` | the tools |
| `.imagineering/hooks/` | the pre-commit guard; Git's `core.hooksPath` points here |
| `.imagineering/viewer/`, `pages.js`, `page-template.html`, `Dashboard.html` | the pages |
| `.imagineering/templates/` | the journey templates |
| `.agents/skills/` | copies of the skills, for Codex |
| `.imagineering/VERSION`, `release.json`, `CHANGELOG.md`, `migrations.json` | which release the copies came from |
| the project's `AGENTS.md` block and `.gitignore` block | instructions and ignore rules |

The project's `AGENTS.md` then tells every assistant to run `python3 .imagineering/holon.py`, the copy,
and the merge driver for data files runs the copy too.

A project in the current layout tracks about 95 to 125 such files.

## Why it was done (inferred)

No decision about this is recorded in this repository's current history. (The history before
6 December is in `imagineering-private-archive`, not checked.) The reasons the docs give:

- **Codex.** The README says skills are copied into `.agents/skills/` "so anyone who clones the
  project has them". *Stated* in `README.md`.
- **Working without the plugin.** `docs/migrations.md` keeps copies "so `holon.py version` works
  without the plugin". *Stated*. The data tools, guard and dashboard all run from the project's copy.
- **Everyone on the same version.** The tools that read the data travel with the data. *Inferred.*

## What goes wrong

Seen in real projects on 6 December 2026 (*stated*: checked on disk):

1. **Copies drift.** One project had seven synced plugin files left uncommitted, so its collaborators
   had different tools from the person who ran sync.
2. **The version check broke.** The plugin's history was restarted on 6 December with two commits, so
   it now calls itself build 2. A project synced before then says build 61. `doctor` reports "another
   line of history", and `sync` and `upgrade` refuse without `--force`. Projects synced after the restart
   say build 2, so projects of the same family now disagree with each other.
3. **Two places to fix everything.** A copy can be edited by a person or an assistant in the project.
   The next sync overwrites the edit or conflicts with it, and nothing warns.
4. **Not every project offers the plugin.** `new-repo` writes `.claude/settings.json`; `start-project`
   doesn't. One of the three projects checked had no way for a Claude Code user who cloned it to learn
   it needed the plugin. Copying hid this, because the copied tools half-worked without it.
5. **Every project carries the plugin's code.** Each change to the plugin becomes a large diff in every
   project, mixed in with the project's own history.

## What current practice says

- **Claude Code** lets a repository declare plugins in `.claude/settings.json` (`extraKnownMarketplaces`
  plus `enabledPlugins`). It applies once the person trusts the folder; each person then installs the
  plugin for the project. One open issue reports the install prompt doesn't always appear, so a check at
  session start is still worth having.
  [Claude Code: plugins for organisations](https://code.claude.com/docs/en/plugins/org),
  [claude-code issue 32606](https://github.com/anthropics/claude-code/issues/32606).
- **Codex** has had plugins since March 2026. A repository can list plugins in
  `.agents/plugins/marketplace.json`, including ones held in another GitHub repository at a chosen
  ref. *Unverified detail*: the `url` / `git-subdir` source fields are documented on OpenAI's enterprise
  pages, not yet on an English Codex page; check before building on them.
  [Codex plugins](https://developers.openai.com/codex/plugins),
  [build a plugin](https://developers.openai.com/codex/plugins/build/),
  [plugin management](https://developers.openai.com/fr-FR/docs/enterprise/plugin-management).
- **Copying code in ("vendoring") in general** is a deliberate trade, not a default. It works when a
  tool makes every copy, nobody edits the copies, and each update lands as one reviewed change. The more
  common practice is to record the exact version needed (a lockfile) and fail loudly on a mismatch.
  [dfetch on vendoring](https://dfetch.readthedocs.io/en/latest/explanation/vendoring.html),
  [Google Cloud on dependency management](https://cloud.google.com/blog/topics/developers-practitioners/best-practices-dependency-management),
  [Deno on supply chain](https://docs.deno.com/runtime/packages/supply_chain/).

We copy without those protections.

## Options

**A. Keep copying, with guard rails.** Each sync is its own commit; a check refuses edits to synced
files; `doctor` refuses to start work while synced files are uncommitted. Cheapest. Keeps all five
problems' causes, only catches them sooner.

**B. Declare the plugin; keep only the project's own work (recommended).** Described below.

**C. Pin the plugin as a Git submodule.** One source of truth at an exact version, no copies. But
submodules need extra Git steps on clone and pull, and several people in our projects don't use Git
themselves. Assistants can hide that, but it fails in confusing ways when they don't.

## Recommendation: option B

### What a project keeps

- Its own work: documents, `.imagineering/data/`, `.imagineering/project/` (its own journeys, types,
  prompts), its theme, its own pages.
- `.imagineering/requires.json`: the plugin and the release it needs, like a lockfile. Written by
  `init` and `upgrade` only.
- `.claude/settings.json` declaring the plugin (every project, not only those made with `new-repo`).
- `.agents/plugins/marketplace.json` declaring the plugin for Codex.
- The `AGENTS.md` block, saying how to find the plugin's tools instead of naming a copy.

### What it stops keeping

`holon.py`, `holonlib/`, `settings.py`, `guard.py`, `viewer/`, `pages.js`, `page-template.html`,
`templates/`, `.agents/skills/`, `CHANGELOG.md`, `migrations.json`, `VERSION`, `release.json`.

### What is generated on each computer and ignored by Git

The viewer files that `Dashboard.html` needs to open from disk. `doctor --fix` builds them from the
installed plugin at session start. This keeps the dashboard working by double-click without
sharing or committing the viewer.

### Questions to settle before building

1. **The guard.** Today the pre-commit guard runs from the project's copy, so it protects commits even
   without the plugin. If it comes from the plugin, a person without the plugin commits unguarded.
   Options: keep `guard.py` as the one copied file (small, rarely changes); or have the hook refuse to
   commit when the plugin can't be found. *Proposed:* the hook refuses, with a message saying how to
   install the plugin.
2. **The data merge driver.** Git's merge driver for data files runs `holon.py`. Same choice as the
   guard: it needs the plugin to be found. *Proposed:* the driver finds the plugin the way
   `release.installed()` does, and falls back to Git's normal merge with a warning.
3. **Finding and declaring the plugin in Codex (settled 7 December 2026).** Checked against Codex CLI
   `0.154.0-alpha.6.2`, its installed and bundled plugins, and OpenAI's current
   [plugin packaging documentation](https://developers.openai.com/plugins/build/plugins):
   - A compatibility manifest at `.codex-plugin/plugin.json` can list several skill roots. OpenAI's
     submission field table documents `skills` as a path or an array of paths, although its current
     validation-errors page contradicts that and says it must be one string pointing at root
     `skills/`. The installed Codex settled the question for this plugin: a local probe with two
     paths installed successfully with `codex plugin add`, and both paths were copied into the
     installed plugin. Imagineering can therefore list `./skills/` and the five existing process
     skill folders directly; none of those folders needs to move.
   - For `codex plugin marketplace add Vorski-Imagineering/imagineering`, the repository keeps the
     catalog at `.agents/plugins/marketplace.json`. A Git-backed entry whose plugin is the repository
     root uses a `source` object with `"source": "url"` and the repository URL (rather than
     `git-subdir`, which is for a plugin below the root).
   - Codex installs marketplace plugins at
     `~/.codex/plugins/cache/<marketplace>/<plugin>/<version>/`; a local plugin uses `local` as the
     version. The installed plugins on this computer have that layout. Both `.imagineering/holon`
     and `tools/holonlib/release.py` already search `plugins/cache/*/imagineering/*`, so their Codex
     lookup is correct and remains in agreement.
   - A project repository can make a plugin discoverable with `.agents/plugins/marketplace.json`.
     In a trusted project, `.codex/config.toml` can additionally enable or disable that marketplace's
     plugin with `[plugins."imagineering@vorski-imagineering"] enabled = true`. This is the Codex
     counterpart of the Claude declaration, but adding it to `sync` changes what every project gets
     and therefore still requires the Hard Stop approval before it is built.
4. **People with no assistant and no plugin.** They could no longer run `holon.py` or open the
   dashboard. Is that acceptable? Everyone in current projects works through an assistant.
5. **Version numbering.** Builds are counted from `main`'s history, so restarting the history made the
   numbers go backwards. Fix this whichever option is chosen: for example, carry a base build in the
   repository so the count continues, and say once in the CHANGELOG what happened on 6 December.

### Moving existing projects

One migration, run by `upgrade` with the person's yes, per project:

1. Write `requires.json`, `.claude/settings.json` and `.agents/plugins/marketplace.json`.
2. Rewrite the `AGENTS.md` and `.gitignore` blocks.
3. Remove the copied files with `git rm`, after checking each against the plugin. If a copy was edited
   locally, stop and show the difference instead of deleting it.
4. Point `core.hooksPath` and the merge driver at the plugin.
5. Commit as one change that says what moved and why.

Projects synced before the history restart need `--force` once, or the version fix in question 5
first.

## Next steps (proposed)

- [ ] Victor decides between A, B and C, and on the five questions.
- [ ] Get the pre-restart history from `imagineering-private-archive` to check whether a reason for
      copying was recorded.
- [ ] Fix the version numbering (question 5) first, since it blocks updates now under any option.
- [ ] If B: build it behind a test project, then migrate one real project, then the rest.

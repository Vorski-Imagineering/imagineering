# Imagineering

Imagineering turns a Git repository into the working home of a project that a team from several organisations builds together: its research, conversations, people, decisions, commitments and plans.

**Why and how, for people joining a project:** https://vorski-imagineering.github.io/imagineering/

It is built around **processes** (ways of doing work, such as planning a chapter, running a questionnaire or holding a meeting). Each time a process happens it becomes a **run**, kept as its own record. Runs work on **artifacts** (a questionnaire, someone's answers, a decision), and a step can need a part from many **people**, each tracked. The assistant suggests what to do next; people decide.

Everything is plain data in the repo. Pages open by double-click with nothing installed. Changing data needs Python 3 (standard library only) and Git.

New projects keep their top level for people: `Dashboard.html`, `Documents/`, `Transcripts/` and `Research/`. The viewer, records, settings and scripts are contained in `.imagineering/`. Existing projects continue to work and move forward through the versioned upgrade command below.

Releases are named as gogogo names them: version `1.0.<build>`, the build being the number of commits on `main`, shown as `<build> · <sha7>`; nothing is bumped by hand. `migrations.json` lists the data migrations in order and `CHANGELOG.md` explains the history. Each project records which release its tools came from (`.imagineering/release.json`) and which migrations it has applied. At the start of each session `doctor` compares the project with the installed plugin and flags an update, which is applied only when someone says so: the plugin's `tools/holon.py upgrade --why "stay current"`. Sync and upgrade refuse to go back to an older plugin. See [docs/migrations.md](docs/migrations.md).

## Use it

- **Claude Code:** install the plugin from this repository:

  ```
  /plugin marketplace add Vorski-Imagineering/imagineering
  /plugin install imagineering@vorski-imagineering
  ```

  On Claude Code 2.1.275 or later, one line does both: `/plugin install imagineering --marketplace Vorski-Imagineering/imagineering`. Then open your project and say "start a project here".
- **Codex:** install the plugin from this repository, then start a new task in the project:

  ```sh
  codex plugin marketplace add Vorski-Imagineering/imagineering
  codex plugin add imagineering@vorski-imagineering
  ```

  A project made or synced by Imagineering also declares the marketplace in
  `.agents/plugins/marketplace.json` and enables the plugin in `.codex/config.toml`, so Codex can
  offer it when the folder is trusted. The installed plugin supplies all core and journey skills;
  `.imagineering/holon` finds its tools in Codex's plugin cache without a `Plugin path` setting.

A project keeps no copy of the plugin. It holds its own data, its own journeys and pages, the release it needs (`.imagineering/release.json`) and a small `.imagineering/holon` that finds the installed plugin and runs it, for assistants, Git hooks and the data merge driver alike. The standard pages are committed with the project, written by `sync` and `upgrade`, so a fresh clone opens its dashboard with nothing installed; the documents' formatted text and the dashboard in one file are made on each computer and ignored by Git. Everyone who works in a project installs the plugin; `.claude/settings.json` offers it in Claude Code, and `.agents/plugins/marketplace.json` plus `.codex/config.toml` do the same in Codex.

## Inside

| Folder | Holds |
|---|---|
| `tools/` | `holon.py` (reads, changes and checks project data), `guard.py` (keeps sensitive information out of commits), `settings.py` (personal settings) |
| `processes/` | The process catalogue, each with its steps, skills and templates |
| `types/` | The artifact types |
| `skills/` | The core skills |
| `pages/` | The standard viewer pages, copied into each project's `.imagineering/viewer/` |
| `docs/` | The public info pages (published with GitHub Pages at https://vorski-imagineering.github.io/imagineering/), a note on data migrations, proposals, the [library](docs/library/README.md) of frameworks and practice cases, and research (start with [decision methods](docs/research/decision-methods/README.md), before working on decisions) |
| `migrations.json` | The data schema and its ordered migrations |
| `CHANGELOG.md` | Human-readable release and migration history |

`REGISTRY.md` lists every process and type; it is generated.

## Tests

```bash
python3 -m unittest discover -s tests -t .
```

## Licence

MIT. Methods borrowed from other libraries are rewritten in our own words.

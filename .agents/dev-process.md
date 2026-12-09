+++
profile = 1
independence = "product-owner"

[tracker]
kind = "github-project"
issues_repo = "Vorski-Imagineering/imagineering"
code_repo = "Vorski-Imagineering/imagineering"
public = false
ready_marker = "dev ready"
tool = "shared"
project_owner = "Vorski-Imagineering"
project_number = 13
queue = "Dev Ready"
columns = { in_progress = "In progress", needs_human = "Human!Help!" }

[hard_stops]
source = "CLAUDE.md § Hard Stops"
form = "categories"
items = [
  "Who writes project data: only `tools/holon.py`.",
  "The data format and its migrations.",
  "What sync puts into projects.",
  "The sensitive-information guard.",
  "Personal settings and contact details.",
  "Messages sent in someone's name.",
  "Committing sensitive information.",
]

[[lanes]]
name = "unit"
run = "python3 -m unittest discover -s tests -t ."
focused = "python3 -m unittest tests.<test_module>"
tests = ["tests/*"]
ci = false

[[lanes]]
name = "live"
env = "local"

# The plugin's "production" is its main branch: every project that installs it
# picks it up on its next plugin update. Merging to main is the release.
[[environments]]
name = "local"
roles = ["pre-merge"]
serves = "this working tree, loaded with --plugin-dir in a scratch project folder"
writes = "only in a scratch project made for the check; never in a real project's data"

[[environments]]
name = "main"
roles = ["production"]
url = "https://github.com/Vorski-Imagineering/imagineering"
reached_by = "a merge to main; projects pick it up on their next plugin update"
writes = "through a PR"

[[stages]]
code_is = "merged to main"
environment = "main"
column = "Released"
moved_by = "the loop or /gogogo:dev, after the merge is verified"

[verify]
agent = ["local"]
human = "main"
rungs = ["seen-failing", "unit", "live"]

[state]
forbidden = [
  "writing project data other than through tools/holon.py",
  "committing personal settings or contact details (settings/ is git-ignored)",
  "sending a reminder or any message for a real person",
]

[gates]
always = ["python3 -m unittest discover -s tests -t ."]

[integration]
strategy = "pr-squash"
base = "main"
ci_before_merge = false
workspace = "checkout"

[handback]
reporter = "none"

# Releases are named the gogogo way (gogogo references/versioning.md): version <major>.0.<build>,
# build = commits on main. Only major is set by hand. tools/holonlib/release.py reads it.
[release]
major = 1
+++

## Recon traps

| Trap | How it bites | Check |
|---|---|---|
| **This checkout is live** | A session that loads the plugin with `--plugin-dir` pointed here runs whatever branch is checked out | Don't run such a session against a real project while an issue's branch is checked out |
| **`REGISTRY.md` is generated** | Editing it by hand is overwritten and drifts from `processes/` and `types/` | Regenerate it with the repo's tool; a test compares it |
| **Pages are copied into each project** | A change to `pages/` reaches projects only when they sync (`start-project`) | Say in the change whether projects need to sync |
| **A project's theme.css is never rewritten** | `sync` writes `theme.css` only when it is missing, so a style rule added only to `default-theme.css` never reaches existing projects, and the elements it styles render unstyled there | A rule that new viewer markup needs goes in `holon-pages.js` (the `hp-base-style` block) too; check the change in an existing project's dashboard, not only a fresh one |
| **Data written outside `holon.py`** | Breaks the fixed wrapper and stable layout of data files | Only `tools/holon.py` writes project data |

## Lane constraints

- **unit**: `python3 -m unittest discover -s tests -t .` (standard library only). Each new test is seen failing first.
- **live**: a real run of the changed skill or page in a scratch project folder, with the plugin loaded from this tree. Never in a real project. Say what was run and what was seen.

## superpowers boundary

Design exploration may use `superpowers:brainstorming`. Its output goes into
an issue through `/gogogo:spec`, not into `docs/superpowers/`. Decisions and
plans stay in the issues.

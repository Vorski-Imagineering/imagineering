# Seed journey Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a "Seed an idea" journey to the plugin. A seed is a flow that captures an idea and develops it,
and then grows it, with one confirmation, into a finished sub-project. Holons gets the pieces it needs to
host seeds and list what they grow into.

**Architecture:** The journey is a process (`processes/seed/`) with three skills. The parts that must not vary
live in a new `tools/holonlib/grow.py`, reached by `holon.py grow <run> --plan|--apply`:
- reading the seed brief;
- working out owner, folder, look and parent;
- copying the look;
- carrying documents in;
- finishing the flow.

GitHub and pushing stay in skills, reusing `new-repo`'s steps. Holons gets `bin/holons add`, a `github` map
in `holons.json` and a tracked `Seeds/` folder.

**Tech Stack:** Python 3 standard library and `unittest`. Skills are Markdown. Two repositories: the plugin
(`~/Holons/Vorski Imagineering/imagineering`) and Holons (`~/Holons`).

**Spec:** `docs/proposals/2026-12-16-seed-journey.md` (approved 16 Dec 2026). Read it before any task.

## Global Constraints

- Only `tools/holon.py` (and the `holonlib` modules it calls) writes project data. Skills never edit data files
  by hand.
- No change to the data format. No new band, no new artifact field, no migration. `model.BANDS` stays
  `("not started", "active", "waiting", "finished")`.
- Park = the run set to `band=finished`, `state="parked: <what would bring it back>"`. Drop =
  `band=finished`, `state="dropped: <reason>"`. Grew = `band=finished`, `state="grew into <owner>/<repo>"`.
- A seed's files live in `Seeds/<run slug>/` at the parent project's root.
- A carried-in document's origin goes in its `body`, worded:
  `From the seed "<run title>" in <parent name>, captured <D Mon YYYY> from <source>.`
- Holons' organisations: `The Coherence Company` → `TheCoherenceCompany`, everything else →
  `Vorski-Imagineering`. Never any other owner.
- New repositories are private unless the brief says `public: yes`.
- Nothing is made on GitHub before the person's one yes on the grow plan.
- With people, skills say journey / flow / members / Lead / document. Data and tools keep
  process / run / artifact.
- Python standard library only. Plugin tests: `python3 -m unittest discover -s tests -t .`

## Review Focus

1. **Grow run twice** (it stopped after the repository was made). `--plan` and `--apply` must see what
   exists and do only what is left, never duplicating documents, theme files or listings. Test in Task 4.
2. **A brief with blanks.** The name is set but the holon is unknown, or there is no brief at all. `--plan`
   lists what is missing and doesn't crash or guess an owner. Test in Task 3.
3. **A look that is a website or brand guide** (`look: https://…`). Grow must not copy a theme; it reports
   that `create-theme` runs with that source. Test in Task 3.
4. **A parked seed** must not appear in `waiting` or get a "still going?" suggestion. It is brought back with
   `step <run> decide --band active`. Test in Task 2.
5. **The target folder already exists and isn't empty, or the name is already listed** (in the portfolio or
   the record). `--plan` reports a blocker and doesn't propose a plan. Test in Task 3.

---

### Task 1: The journey definition

**Files:**
- Create: `processes/seed/PROCESS.md`, `processes/seed/process.js`, `processes/seed/templates/seed-brief.md`
- Modify: `.claude-plugin/plugin.json` (add `"./processes/seed/skills/"` to `skills`)
- Regenerate: `catalogue.js`, `REGISTRY.md` (`python3 tools/holon.py registry --plugin`)
- Modify: `docs/journeys.html` (a card for Seed an idea, in the style of the Research card)
- Test: `tests/test_seed.py` (new)

**Interfaces:**
- Produces: process id `seed`, name `Seed an idea`, length `long`, maturity `draft`. Its step ids, in order:
  `capture`, `develop`, `share`, `decide`, `grow`. Each step is `who: {"kind": "person", "ref": "starter"}`.
  `may_trigger`: `["research", "meeting", "questionnaire", "workshop"]`.
- Produces: the brief template, with this front matter (blank values allowed), then free text under the
  headings `## What it is`, `## Why now`, `## Who it is for`:

  ```
  ---
  name:
  holon:
  look:
  public: no
  sentence:
  why:
  ---
  ```

- [ ] **Step 1: Write the failing test** `SeedProcessTest.test_seed_is_in_the_catalogue`. It loads
      `catalogue.js` with `datafile.read`, finds `id == "seed"` and asserts:
      - the step ids are `["capture","develop","share","decide","grow"]`;
      - `may_trigger` is the list above;
      - `skills` is `["capture-seed","develop-seed","grow-seed"]` (sorted).

      Also `test_brief_template_has_the_fields`: `catalogue.front_matter(<template>)` has exactly the keys
      `name, holon, look, public, sentence, why`.
- [ ] **Step 2: Run it.** `python3 -m unittest tests.test_seed`. It is expected to fail: no `seed` in the catalogue.
- [ ] **Step 3: Write `PROCESS.md`** in the house style of `processes/research/PROCESS.md`: For / Use it when /
      How it goes (the five steps as in the spec's table) / What it makes / Templates / Skills. **Write
      `process.js`** in the shape of `processes/research/process.js`. Add `seed` to `PROCESS_SKILLS` in
      `tests/test_skills.py` with an empty set for now, to be filled by Tasks 2 and 5.
- [ ] **Step 4: Regenerate** (`python3 tools/holon.py registry --plugin`) and run
      `python3 -m unittest tests.test_seed tests.test_skills tests.test_catalogue`. They are expected to pass.
- [ ] **Step 5: Commit** `Seed journey: the process definition and brief template`.

### Task 2: Capture, develop, share, decide (the skills), and park

**Files:**
- Create: `processes/seed/skills/capture-seed/SKILL.md`, `processes/seed/skills/develop-seed/SKILL.md`
- Modify: `tests/test_skills.py` (`seed: {"capture-seed", "develop-seed"}` for now)
- Test: `tests/test_seed.py`

**Interfaces:**
- Consumes: process `seed` (Task 1).
- Produces: the conventions Task 4 relies on. The brief is `Seeds/<slug>/brief.md`. Sources go in
  `Seeds/<slug>/sources/`. The concept is `Seeds/<slug>/concept.md`. Each is recorded with
  `holon.py add artifact --type document --title … --set folder=Seeds/<slug> --set files=<path> --run <run>
  --step <step>`.

**What the skills say:**
- **`capture-seed`** is used for "new idea: X", "start a seed for …" and "here's a ChatGPT thread about …".
  It:
  - runs `start-run seed --title "<working name>" --participants <me> --slug <slug>`;
  - makes the folder;
  - brings sources in (ChatGPT via `export-chatgpt-as-markdown`, then pasted text, files and links);
  - writes the brief from the template, leaving unknowns blank;
  - records each as a document and gives the person's part in `capture`.

  It asks nothing beyond the idea.
- **`develop-seed`** covers:
  - rounds on `concept.md`;
  - offering `doc-page`;
  - starting `research`, `meeting`, `questionnaire` or `workshop` flows with `--parent <seed run>`;
  - Share, only on request: a PDF made with `doc-page` and then `holon doc-page --pdf <page>.html`, or a Google Doc where that connector exists, recorded in the concept's
    `body` with the date and who it went to, and never sent without a yes;
  - Decide: a decision record with outcome grow, park or drop;
  - Park, Drop and "bring X back" exactly as in Global Constraints (`set <run> band=finished state="parked: …"`;
    `step <run> decide --band active`);
  - a skipped Share: `step <run> share --band finished --state "not needed"`.

- [ ] **Step 1: Write the failing tests** in `tests/test_seed.py`, using `ProjectCase`. Start a `seed` run as
      victor and park it with `cli(root,"set",run,"band=finished","state=parked: waiting for funding","--why","x")`.
      Then:
      - `test_parked_seed_is_not_waiting`: `cli(root,"waiting","--person","victor")` output doesn't contain
        the run's title.
      - `test_parked_seed_gets_no_nudge`: back-date the run's `started` and the last action 30 days, then
        assert `cli(root,"suggest")` output doesn't contain the title.
      - `test_bring_back_reopens_decide`: `cli(root,"step",run,"decide","--band","active","--why","x")`
        leaves the run's `step` as `decide` and its band not `finished`.
- [ ] **Step 2: Run it.** `python3 -m unittest tests.test_seed`. The new tests are expected to fail until the
      process exists in the test project's catalogue. If they already pass, the convention works as it is:
      keep the tests as guards.
- [ ] **Step 3: Write the two skills.** Check that every `holon.py` command they name exists:
      `test_skills` already checks command names against `holon.build_parser()`.
- [ ] **Step 4: Run** `python3 -m unittest tests.test_seed tests.test_skills`. They are expected to pass.
- [ ] **Step 5: Commit** `Seed journey: capture and develop skills; park and drop as finished states`.

### Task 3: `grow --plan`

**Files:**
- Create: `tools/holonlib/grow.py`
- Modify: `tools/holon.py` (a `grow` subparser and `cmd_grow`, in the pattern of `sub-projects`)
- Test: `tests/test_grow.py` (new; reuse `checkout` and `git` from `tests/test_subprojects.py`)

**Interfaces:**
- Consumes: `subprojects.portfolio(root)`, `subprojects.listed(root)`, `subprojects.remote(folder)`,
  `catalogue.front_matter(path)`, `Project`.
- Produces:
  - `grow.read_brief(project, run) -> dict`: the brief's front matter. `public` becomes a bool. Blanks are
    `None`. There is no file when the brief is missing.
  - `grow.plan(project, run_id) -> dict`, with exactly these keys:
    `run, name, short, repo, owner, private, folder, kind, parent, sentence, why, look, documents, listing,
    missing, blockers`.
    - `kind` is always `"project"`.
    - `look` is `{"how": "copy"|"create-theme"|"default", "from": <path or url or None>}`.
    - `documents` lists the paths under `Seeds/<slug>/`.
    - `listing` is `"portfolio"` or `"record"`.
    - `missing` and `blockers` are lists of plain sentences.
  - CLI: `holon.py grow <run> --plan` prints `json.dumps(plan, indent=2)`, and exits 0 even with
    missing or blockers.

**Rules `plan` follows:**
- `short` and `repo` are the name slugified (lower case, hyphens).
- **In Holons** (`subprojects.portfolio(root)` is not None):
  - The owner comes from `holons.json`'s `github` map for the brief's `holon`, falling back to its `"*"`.
    An unknown or blank `holon` adds to `missing` and leaves the owner and folder `None`.
  - The folder is `<holon>/<name>`.
  - The holon folder's own project: when `<root>/<holon>/.imagineering/data/holon.js` exists, its `short` is
    `parent` and its `.imagineering/viewer/theme.css` is the look (`copy`).
  - Otherwise the look is the newest `theme.css` (by modification time) among the portfolio's checkouts in
    that holon that have `.imagineering/data/holon.js`, with `parent` `None`.
  - Otherwise the look is `default`.
  - `listing` is `"portfolio"`.
- **Elsewhere:**
  - The owner is the owner part of `subprojects.remote(root)`. If there is none, it goes in `missing`.
  - The folder is `<name>` inside the parent.
  - `parent` is the parent's `short`.
  - The look is `copy` from the parent's `theme.css` when it exists, else `default`.
  - `listing` is `"record"`.
- A brief `look` starting with `http` or naming an existing path that isn't a `theme.css` is
  `{"how":"create-theme","from":<it>}`.
- Blockers: the folder exists and isn't empty; or the repo or folder is already in `subprojects.listed(root)`.

- [ ] **Step 1: Write the failing tests:**
  - `test_holons_owner_folder_and_parent_from_the_holon_project`: a temp Holons with `portfolio.json`
    (version 1, repositories []), `holons.json` with the `github` map, and a holon folder
    `The Coherence Company/` that is an initialised project with a `theme.css`. Assert `owner ==
    "TheCoherenceCompany"`, `folder == "The Coherence Company/Riverside Commons"`,
    `parent == <that short>`, `look["how"] == "copy"` and `listing == "portfolio"`.
  - `test_holons_look_from_newest_themed_sibling`
  - `test_unknown_holon_is_missing_not_guessed`: the owner is `None` and "holon" appears in `missing`.
  - `test_website_look_means_create_theme`
  - `test_existing_folder_blocks`
  - `test_record_parent_uses_remote_owner_and_record_listing`
  - `test_private_unless_public_yes`
- [ ] **Step 2: Run it.** `python3 -m unittest tests.test_grow`. It is expected to fail with no module `grow`.
- [ ] **Step 3: Implement** `read_brief` and `plan` in `tools/holonlib/grow.py`, and `cmd_grow` (the `--plan`
      branch) in `tools/holon.py`.
- [ ] **Step 4: Run** `python3 -m unittest tests.test_grow tests.test_skills`. They are expected to pass.
- [ ] **Step 5: Commit** `grow --plan: what a seed grows into, read from its brief and the parent`.

### Task 4: `grow --apply`

**Files:**
- Modify: `tools/holonlib/grow.py`, `tools/holon.py`
- Test: `tests/test_grow.py`

**Interfaces:**
- Consumes: `grow.plan` (Task 3); the new project made by `new-repo` steps 4 to 7 (Task 5).
- Produces: `grow.apply(project, run_id, new_root, who, why) -> list[str]`, the plain lines of what it did.
  CLI: `holon.py grow <run> --apply --into <folder> --why "…"`. It refuses if `<folder>` isn't an Imagineering
  project yet ("run new-repo's steps first"). In this order, each step skipped when already done:
  1. **Look.** For `copy`: copy `theme.css` and the `theme/` folder into the new project's viewer. Add a line
     `Copied from <source project name> on <date> by grow.` to `theme/SOURCES.md`. This is skipped when the
     new project's `theme.css` already differs from `default-theme.css`. For `create-theme`: do nothing, and
     return the line "Run create-theme with <from>". For `default`: nothing.
  2. **Documents.** Copy each `Seeds/<slug>/…` file to the new project's first document folder
     (`project.document_folders(new_root)[0][0]`) under `<slug>/`. Then `add artifact --type document` in the
     new project, with the `body` origin line from Global Constraints. Skipped per file when a document with
     the same title and folder exists.
  3. **Listing.** For `record`: `sub-projects add --path <folder> --github <owner>/<repo>`, through the
     existing function, skipped when already listed. For `portfolio`: return the line
     `Run: bin/holons add <owner>/<repo> --holon "<holon>" --path "<folder>"`. The plugin never writes
     `portfolio.json`.
  4. **Finish.** `set <run> band=finished state="grew into <owner>/<repo>"`, and link the run to nothing
     outside the parent.

- [ ] **Step 1: Write the failing tests:**
  - `test_apply_copies_look_documents_and_lists_in_record`
  - `test_apply_twice_changes_nothing_the_second_time`: compare the new project's `actions.js` record
    count and the parent's sub-project list before and after the second run.
  - `test_apply_in_holons_returns_the_bin_holons_line_and_leaves_portfolio_alone`
  - `test_apply_refuses_a_folder_that_is_not_a_project`
  - `test_origin_line_in_body`: assert the exact `From the seed "…" in Demo, captured …` text.
- [ ] **Step 2: Run** `python3 -m unittest tests.test_grow`. It is expected to fail.
- [ ] **Step 3: Implement** `apply` and the `--apply` branch.
- [ ] **Step 4: Run** `python3 -m unittest discover -s tests -t .`. All tests are expected to pass.
- [ ] **Step 5: Commit** `grow --apply: look, documents, listing and finishing the seed, safe to run again`.

### Task 5: The `grow-seed` skill, and `new-repo` callable without asking again

**Files:**
- Create: `processes/seed/skills/grow-seed/SKILL.md`
- Modify: `skills/new-repo/SKILL.md`, `tests/test_skills.py` (`seed` gets `grow-seed`)
- Test: `tests/test_skills.py`

**What changes:**
- **`new-repo`** gets a section "When another skill has the answers". It skips steps 1 and 3 (the calling
  skill gathered the answers and got the yes), runs 2 and 4 to 7, and returns to the caller instead of
  step 8. Its step 5 is the only place the person is added and `whoami` is set.
- **`grow-seed`:**
  1. runs `grow <run> --plan`;
  2. asks only for what is in `missing`, and stops on any `blockers`;
  3. shows the plan in a few lines (owner/repo, private or public, folder, look, the documents, where it will
     be listed) and gets one yes;
  4. runs `new-repo`'s steps through that section;
  5. runs `grow <run> --apply --into <folder>`;
  6. carries out any line it returns (`create-theme` with the source; `bin/holons add …`);
  7. commits and pushes both repositories;
  8. shows the new dashboard with `show-dashboard`.

  If anything fails it says which steps are done, and "grow X" again resumes.

- [ ] **Step 1: Add a test** `test_grow_seed_uses_new_repo_without_asking`: the `grow-seed` text names
      `new-repo` and `grow`, and contains `--plan` and `--apply`. The `new-repo` text contains the heading
      `When another skill has the answers`.
- [ ] **Step 2: Run** `python3 -m unittest tests.test_skills`. It is expected to fail.
- [ ] **Step 3: Write the skill and the `new-repo` section.**
- [ ] **Step 4: Run** `python3 -m unittest discover -s tests -t .`. All tests are expected to pass.
- [ ] **Step 5: Commit** `grow-seed: one yes from a seed to a finished project; new-repo runs for another skill`.

### Task 6: Holons — `bin/holons add`, the `github` map, `Seeds/`

**Repository:** `~/Holons`.

**Files:**
- Modify: `bin/holons` (an `add` subcommand), `holons.json` (the top-level `github` map), `.gitignore`
  (`!/Seeds/` and `!/Seeds/**`)
- Modify: `.claude/skills/clone-repo/SKILL.md` and `.claude/skills/new-imagineering-repo/SKILL.md` (use
  `bin/holons add` instead of hand edits; `new-imagineering-repo` becomes "start a seed, or grow one",
  pointing at `capture-seed` and `grow-seed`)
- Test: `bin/test_holons.py` (new; tracked, because `!/bin/` lets it through)

**Interfaces:**
- Produces:
  - `add_entry(portfolio: dict, remote: str, holon: str, path: str, public: bool, imagineering: bool,
    related: list[str]) -> dict`. It returns the entry and inserts it after the last entry with the same
    `holon`, or at the end. The id is `<owner>-<repo>`, lower case, with dots turned into hyphens. It raises
    `ValueError` when the id exists or the owner isn't one of the two organisations.
  - CLI: `bin/holons add <Owner>/<repo> --holon "<holon>" --path "<path>" [--public] [--related <id>]`. It
    reads `imagineering` from `<path>/.imagineering/data/holon.js`, writes `portfolio.json` with
    `indent=2, ensure_ascii=False` and a trailing newline (matching the file today), then runs `doctor`.
- The `github` map: `{"The Coherence Company": "TheCoherenceCompany", "*": "Vorski-Imagineering"}`.

- [ ] **Step 1: Write the failing tests** with `unittest`, importing `bin/holons` with
      `importlib.machinery.SourceFileLoader`:
  - `test_entry_shape_matches_the_skills`: the keys are `id, name, remote, holon, tags, plugins, related,
    checkouts`, and `checkouts == [{"path": p, "type": "primary", "profiles": ["full"]}]`.
  - `test_inserted_after_its_holon`
  - `test_refuses_duplicate_id`
  - `test_refuses_other_owner`
  - `test_public_tag_and_imagineering_plugin`
- [ ] **Step 2: Run** `python3 -m unittest bin/test_holons.py` from `~/Holons`. It is expected to fail.
- [ ] **Step 3: Implement** `add_entry` and the `add` subcommand. Then edit `holons.json`, `.gitignore` and
      the two skills.
- [ ] **Step 4: Run** the tests, then `bin/holons doctor` and `git check-ignore Seeds/x/brief.md`. The
      tests are expected to pass, `doctor` to be clean, and `check-ignore` to print nothing (not ignored).
- [ ] **Step 5: Commit and push Holons** `Seeds folder, github map and bin/holons add`.

### Task 7: Release and a live check

**Files:**
- Modify: `CHANGELOG.md`: a dated entry "a Seed journey, from an idea to a finished project", saying that it
  needs no data migration.

- [ ] **Step 1: Run** `python3 -m unittest discover -s tests -t .`. All tests are expected to pass.
- [ ] **Step 2: Do a live check in a scratch parent project** (`local` lane in `.agents/dev-process.md`),
      with the plugin loaded through `--plugin-dir`:
  - start a seed;
  - park it, then bring it back;
  - run `grow --plan`;
  - make a local bare repository as the remote instead of GitHub;
  - run `grow --apply`.

  Confirm:
  - the look was copied;
  - the documents carry the origin line;
  - the sub-project is listed;
  - the seed flow reads `grew into …`.

  Never in a real project.
- [ ] **Step 3: Commit, then open the pull request and squash-merge it** (merging to `main` is the release),
      as `AGENTS.md` says. Then pull the plugin update into Holons (`claude plugin update
      imagineering@vorski-imagineering`) and run `python3 .imagineering/holon upgrade` there, so Holons has
      the journey.

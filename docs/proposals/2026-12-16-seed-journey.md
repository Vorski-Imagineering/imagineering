# Proposal: the Seed journey, from an idea to a finished project

*Status: design, 16 December 2026, checked by a reviewer, approved by Victor 16 December 2026. It comes from a conversation about making it
seamless to add a new project to Holons. Victor's words on what was clumsy: "setting up the repo, setting up and
starting up the plugin, creating the theme, it should all be more seamless". And on where ideas start: "maybe
there needs to be a lighter place where we start before we set up a whole repository… Usually it starts with a
ChatGPT thread exploration." His decisions: a seed is a flow ("we have all of this functionality in
Imagineering, let's reuse that"), and the journey belongs in the plugin.*

## In one paragraph

A new journey, **Seed an idea** (`seed`), run in a parent project (Holons, an organisation, a programme). Each
idea is one flow. The flow collects what the idea started from (ChatGPT threads, notes, links), develops it into
a short concept, can be shared as a PDF or Google Doc, and ends with a decision: **grow**, **park** or **drop**.
**Grow** turns the seed into a finished sub-project in one step, after one yes:
- a GitHub repository, cloned in the right place, already an Imagineering project;
- the person as a member;
- the parent's look;
- the seed's documents carried in;
- the new project recorded as a sub-project of the parent (in Holons, in `portfolio.json`).

Nothing is left for the person to remember to do afterwards.

## Why

- **Starting a project takes three or four separate conversations.** `new-repo` asks its questions and makes
  the repository. Adding yourself as a member and `whoami` come after. `create-theme` is only *offered*
  ("the default theme is fine to start"), and then asks for a website or brand guide. In Holons the portfolio
  entry is a hand edit. Each step asks again what an earlier one knew, and steps get skipped, which leaves
  projects half set up.
- **Ideas have no home before they are projects.** A repository is a commitment: it is visible to the
  organisation, has members, a dashboard and a portfolio entry. Most ideas never get that far, so they sit as
  loose folders outside Git that never reach another computer.
- **The plugin already has everything a seed needs:** flows, documents, decisions, the Flows page, `my-part`
  and `next-step` nudges, research, meetings and questionnaires that one journey can start from another.

## Goals

- "New idea: X" starts a seed in seconds. There is no repository, theme or set-up.
- The parent project's Flows page is the board of ideas: what is being developed, what is parked, what grew.
- "Grow X" takes a seed to a finished project with one confirmation. The repository, plugin, member, look,
  documents and sub-project entry are all done, and both repositories are committed and pushed.
- Grow asks nothing the seed already says: the name, the sentence on what it is, the why, the owner and the
  look come from the seed's brief.

## Non-goals

- Others working inside a seed. Seeds are mostly the starter's. They are shared by sending a PDF or a Google
  Doc, not by giving people the parent repository.
- Turning the loose idea folders that already exist into seeds. That can come later, starting each as a seed
  by hand.
- Changing how an *existing* repository joins (`start-project`, Holons' `clone-repo`).
- A new theme from nothing for every project. The default is the parent's look (below).

## Anti-goals (failure even if it works)

- A GitHub repository made without the person's yes.
- A grow that stops halfway and leaves a repository with no project, or a project with no sub-project entry,
  without saying exactly what is done and what is left.
- A second copy of the "make a repository" sequence that drifts from `new-repo`.
- Seeds that are harder to start than opening a ChatGPT thread.
- Anything from a seed shared by default.

## Constraints

- The plugin is public. The journey, its skills and templates must make sense for any parent project, not
  only Holons. What is particular to Holons comes in through the switch the sub-projects page already uses:
  when the parent's folder holds a holon-control `portfolio.json`, that is its list of sub-projects.
- `holon.py` is the only thing that writes the data files. Every change is logged with a `--why`. Python
  standard library only.
- Projects run from the installed plugin. A new journey reaches projects through `sync`, the registry and a
  release (`CHANGELOG.md`, `migrations.json` if any data changes shape).
- With people, use METIS's words (journey, flow, members, Lead, document). The data keeps process, run and
  artifact.

## Approaches considered

1. **Holons commands and thin skills.** `bin/holons seed` makes a folder, and `bin/holons grow` makes the
   repository and runs `init`, the theme copy and the portfolio entry. Seamless and fast, but seeds would be a
   new kind of thing outside Imagineering, and Holons would hold its own copy of the repository sequence.
2. **A Holons skill that chains the existing skills** (`new-repo`, `start-project`, `create-theme`, the
   portfolio edit). The least new code, but it is today's process in a row: many turns, and steps can still be
   skipped.
3. **A Seed journey in the plugin, reusing flows (picked).** A seed is a flow, and its documents, decisions and
   board come from what the plugin already has. Grow is the journey's last step and reuses `new-repo`'s own
   steps. Any parent project can grow sub-projects this way, and Holons' particulars come in through the
   existing portfolio switch. It costs more care than a Holons-only change, because it ships to every project.

Victor picked 3: first "the seed should be like a flow", then "in the plugin".

## The journey

`processes/seed/`: `PROCESS.md`, `process.js`, `templates/seed-brief.md`, and its skills. Like `research`, the
flow's Lead is the person who starts it (`who: starter`) unless they name someone else.

| Step | Gives | Makes | Skill |
|---|---|---|---|
| 0. **Capture** | what the idea started from | `document` (each source), `document` (the brief, from the template) | `capture-seed` |
| 1. **Develop** | the concept | `document` (the concept); may start research, meeting, questionnaire, workshop | `develop-seed` |
| 2. **Share** (optional) | the concept in a form others can read | a PDF or Google Doc, linked from the concept | `develop-seed` |
| 3. **Decide** | grow, park or drop | `decision` | `develop-seed` |
| 4. **Grow** | the new project | the sub-project; the flow is finished with a link to it | `grow-seed` |

- **Capture.** "New idea: X", "start a seed for …", "here's a ChatGPT thread about …".
  - Starts the flow with `start-run seed`.
  - Brings in the sources as the flow's documents: an exported ChatGPT thread (using
    `export-chatgpt-as-markdown`), pasted text, files, links.
  - Writes a first **seed brief** from them. It has a few lines each on: what it is, why now, who it is for, a
    working name, where it probably belongs (the parent, or in Holons the holon), and any website or brand the
    look could come from. Anything not known stays blank: the brief fills in over time, and nothing is asked up
    front beyond the idea itself.
- **Develop.** Rounds of writing the concept with the person. It is the same kind of work as a concept page
  (`doc-page` can make it a styled page). The journey's `may_trigger` lists `research`, `meeting`,
  `questionnaire` and `workshop`, so deeper work is its own flow with `--parent` pointing at the seed.
- **Share.** Only when asked. Makes a PDF of the concept (through `doc-page` and the PDF route the plugin
  already uses), or a Google Doc where that connector is available. It is recorded on the concept, so it is
  clear what was shared, when and with whom. Nothing goes out without a yes.
- **Decide.** A `decision` with one of three outcomes:
  - *grow*: the flow moves on to Grow.
  - *park*: the flow is finished with the state `parked: <what would bring it back>`. There is no new band,
    so the data format doesn't change and the "still going?" nudges stop. "Bring X back" reopens the Decide
    step (`step … --band active`). The Flows page shows parked seeds among the finished ones, by their
    state.
  - *drop*: the flow is finished, with the reason. Its documents stay findable.
- **Grow.** Below.

**Where a seed's files live:** in the parent project, one folder per seed (`Seeds/<slug>/` at the
project's root), so they are versioned and on every computer with the parent. In Holons this means
letting `/Seeds/` through its `.gitignore`, which today lets through only a short list (see Holons below).

## Grow

One skill, `grow-seed`, for the conversation, plus one tool command for the parts that must not vary.

1. **Gather from the seed, ask only what is missing.** Everything `new-repo` asks: name, owner, repository
   name, private or public (private by default), folder, kind, short name, parent, sentence, why. Each is
   read from the brief, the parent and the defaults below. The person is asked only for what none of these
   give.
2. **Check** exactly as `new-repo` step 2 does, plus: the sub-project isn't already listed in the parent.
3. **Show the plan and wait for one yes.** It names the owner, repository, private or public, folder, look,
   the documents that will be carried in, and where it will be listed. This is the only question that
   always comes.
4. **Make the repository and the project**, by running `new-repo`'s steps 4 to 7 with the answers filled in.
   `new-repo` is restructured so these steps can be run by another skill without asking again. That is how the
   sequence stays in one place.
5. **Add the person** as a member and set `whoami` in the new project. `new-repo`'s step 5 already does this.
   Grow fills in its answers from the parent's people record, so nothing is asked.
6. **Give it the look:**
   - If the brief names a website or brand guide, run `create-theme` with it.
   - Otherwise **copy the parent's look**: its `.imagineering/viewer/theme.css` and `theme/`, with a line in
     `theme/SOURCES.md` saying where it was copied from and when.
   - If the parent has no theme of its own, keep the default.
7. **Carry the documents in.** Copy the seed's own documents (its sources, the brief and the concept) into
   the new project's document folder and record them as its documents. The origin goes in each record's
   existing text, for example "From the seed X in Holons, captured 16 Dec 2026 from a ChatGPT thread". There
   is no new field and no reference across projects, so `check` stays clean. Documents made by flows started
   from the seed (research, meetings) stay in the parent, and the concept links to them. The originals stay in
   the parent too: the seed's history stays where it happened.
8. **List it as a sub-project** of the parent (`holon.py sub-projects add`). In holon-control, `add` refuses
   by design, so the entry is written to `portfolio.json` instead, by a `bin/holons add` command (see Holons,
   below), never by hand.
9. **Commit and push both.** The new project's first push is part of step 4. The parent's commit holds the
   finished flow, the grow decision and the sub-project entry.
10. **Finish the seed flow** with a link to the new project, and show the new project's dashboard
    (`show-dashboard`).

**If a step fails:** grow stops and says which steps are done and which are left. Running "grow X" again picks
up from the first step not done. It reads what exists (the repository on GitHub, the clone, `holon.js`, the
member, the theme, the entry) and never makes a thing twice.

**The tool command:** `holon.py grow <run> --plan` prints the filled-in plan and anything missing, as JSON for
the skill. `holon.py grow <run> --apply --why "…"` does steps 5 to 8 and 10 on a project that step 4 has made.
GitHub and `git push` stay in the skill, where `new-repo` already does them.

## Holons

- **Seeds run in Holons.** All ideas go on one board, the Holons dashboard's Flows page. Holons' `.gitignore` gets
  `!/Seeds/` and `!/Seeds/**`. Holons is private, so seeds, ChatGPT exports included, are seen only by
  people with access to it. *(Assistant's call: Victor left it to the assistant. The alternative, seeds in a
  holon's own project, spreads ideas over several boards and only works for holons that are projects.)*
- **Owner.** `holons.json` gets an optional top-level map, `"github": {"The Coherence Company":
  "TheCoherenceCompany", "*": "Vorski-Imagineering"}`. The existing `holons` map of descriptions keeps its
  shape, so `bin/holons` is unaffected. Only these two organisations are ever used (`CLAUDE.md`).
- **Folder.** `<holon>[/<project>]/<Full Name>`, as `new-imagineering-repo` already says.
- **Look and parent.** Some holon folders are Imagineering projects themselves (Vorski Imagineering,
  Slavonice), with their own theme.
  - When the seed's holon has such a project, the new project copies **its** look and names it as
    `--parent`.
  - Otherwise it copies the most recently themed Imagineering project in the same holon, with no parent.
  - Otherwise it keeps the default.

  No `look` field is needed. *(Assistant's call.)*
- **One list.** The new project is recorded in `portfolio.json` only, never also in a holon project's
  record.
- **`bin/holons add`** writes a repository entry to `portfolio.json`: id, name, remote, holon, tags,
  plugins, related and `checkouts`, next to the others in its holon, in the file's indentation. It then runs
  `doctor`. `clone-repo` and `new-imagineering-repo` use it too, instead of their hand edits.
- **`new-imagineering-repo`** becomes "start a seed, or grow one". For a project with no seed, it starts and
  grows a seed in one go, with the brief made from what the person said.

## Hard Stops this touches

- **What sync puts into projects:** a new journey and a `holon.py grow` command reach every project.
  Approving this design approves that.
- **The data format:** untouched. Park is a state, not a band, and a document's origin goes in its text.
  No migration.

## What the builder decides

- The exact wording of `PROCESS.md`, the brief template and the skills, in the house style of the other
  journeys.
- How `new-repo` is split so its steps 4 to 7 run without questions (a section other skills follow, or a
  `holon.py` helper), as long as there is one sequence.
- The PDF route for Share, using what `doc-page` and the State of the Nation's publishing already do.
- The release number, the changelog lines and whether a migration is needed (none is expected: it is a new
  journey, and `holons.json` is Holons' own file).
- The tests, in `tests/`, alongside the existing ones for `start-run`, `sub-projects` and `init`.

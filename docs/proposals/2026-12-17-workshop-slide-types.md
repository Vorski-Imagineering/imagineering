# Workshop slides come in types

*Proposal, 17 December 2026, at Victor Vorski's request. Written while preparing the Fractal marketing
workshop of 18 December, which needed a slide the template didn't have. Builds on #95 (document mode and the
reflection rule), which it assumes is merged. Design only: nothing is built until it is approved.*

## The problem

A workshop page is a row of slides, and the slides already come in kinds: the brief, a question on written
answers, a document to review and endorse, the readback, open questions, the celebration. State of the Nation
adds "Our year in short". #95 adds a document slide (read a document in a frame, then choose), and
`plan-workshop` already asks for a proposal slide (the room strikes out, corrects and chooses) that no template
shows how to build.

None of these types is written down as a type. Each is a section of one template,
`processes/workshop/templates/workshop.html`, copied a second time, with differences, into
`state-of-the-nation/workshop.html`. The rest of the plugin works out each slide's type from its markup:

- `workshopready.slide_check` treats a slide as a question slide when its heading starts "We answered:", and
  as a slide with steps when it finds `ws-step`;
- `review_check` finds every `ws-doc` frame, wherever it is;
- `order_check` checks any slide that has both `ws-order` and `ws-answer`;
- `workshop-live.js` finds the celebration by `ws-celebrate`, the readback and open questions by their ids,
  and a framed document by `.ws-doc`.

So adding a type means editing the shared template, the guidance in `plan-workshop`, and often a check, and
the assistant fills the page by hand-editing HTML. On 17 December the document slide had no template at all,
and the assistant wrote throwaway Python to produce its HTML. #95 then added document mode by editing the one
template again.

## The design

### 1. A slide type is a folder

```
processes/workshop/slides/
  _page.html            the page around the slides: head, header, icons, the live script
  _parts/               pieces every type shares: step.html, answer.html (with its Said today slot)
  question/
    slide.html          the fragment
    TYPE.md             when to use it, what the room does, the rules for its steps, typical minutes
    check.py            what workshop-ready requires of a slide of this type
    example.json        one slide of this type, as a spec entry (below)
  document/
  ...
```

- **`slide.html`** is the `<section>` for one slide, with `{{field}}` for each value and `{{{steps}}}`,
  `{{{answers}}}` or `{{{items}}}` where a shared part repeats. The fragment is also the type's schema: its
  placeholders are the fields a slide of this type takes, and the build refuses a missing or unknown field.
  New types use `ws-` classes only. The types moved from today's template keep the classes they have now
  (`card`, `list`, `muted`, `workshop-answers`), so `workshop.css` and existing pages don't change.
- **`TYPE.md`** has fixed headings: *When to use it*, *What the room does*, *Its steps* (the rules for them,
  for example the reflection rule for a document slide), *Minutes*, *Fields* (one line each), *Check* (what
  `check.py` refuses, in words), and *Live* (what `workshop-live.js` does for it, or "nothing special"). Each
  type's preparation rules move here from `plan-workshop`.
- **`check.py`** has one function, `check(slide) -> [problem, ...]`. `slide` gives the section's id, its
  markup, and the page's folder. It is loaded from the plugin's own folder, never from a project. The checks
  every slide gets (a focusable `h2`, nothing left to fill, no guidance showing, the slide fits the screen)
  stay in `workshopready.py`.
- **`example.json`** is a filled spec entry for the type. The tests build it and run its check on the result,
  and `plan-workshop` copies from it.
- **Live behaviour** stays in the one `workshop-live.js`, in a table keyed by type (`TYPES.celebrate` for
  the confetti, `TYPES.review` and `TYPES.document` for swapping only the steps and reloading the frame).
  It doesn't get a file per folder: a separate script per type would mean a new file in every project's
  viewer for each type and a new script tag on every page. A type's *Live* heading names its entry. If that
  table grows large, splitting it is a later step.
- **Styles** stay in `pages/workshop.css`.

### 2. Every slide declares its type

The build writes `data-slide-type="<type>"` on every `<section>`. `workshop-ready` runs the shared checks on
every slide, then the type's `check.py` on it. `workshop-live.js` selects by
`section[data-slide-type="celebrate"]` instead of `.ws-celebrate`, `#readback` and `#open-questions`.

A slide without the attribute is from a hand-built page made before this change. `workshop-ready` runs
today's checks on it exactly as now, and `workshop-live.js` keeps today's selectors as a fallback. Every page
that passes today still passes, and a hand-built page is never refused for lacking types.

### 3. The page is built from a spec

Beside the page, `<folder>/<slug>.workshop.json` lists the slides in order:

```json
{
  "title": "Marketing",
  "date": "2026-12-18",
  "people": {"victor": "Victor", "petra": "Petra", "jan": "Jan"},
  "footer": "Built from the marketing flow's questionnaire and the research in this folder.",
  "slides": [
    {"type": "brief", "id": "brief", "minutes": 2,
     "outcome": "A chosen audience and offer for the first campaign", "decide": "We decide here",
     "who": "...", "if_not": "...", "constraints": "...", "out_of_scope": "Pricing", "roles": "..."},
    {"type": "question", "id": "audience", "minutes": 10,
     "question": "Who do we sell to first?",
     "round": "Your own view first, about 2 minutes each, no replies yet",
     "answers": {"victor": {"written": "2026-12-15", "gist": "...", "full": "..."}, "jan": null},
     "steps": [{"kind": "decide", "q": "Which one segment do we go after first?"}],
     "notes": "Victor and Petra both name regional sales; Jan hasn't written. Ask Jan first."},
    {"type": "document", "id": "personas", "minutes": 12,
     "document": "01-personas.md", "section": 2,
     "heading": "Persona 2: the regional sales lead",
     "round": "Read it first, quietly, about 5 minutes; then we choose what matters most",
     "steps": [{"kind": "decide", "q": "Which of her problems do we lead with?"}],
     "feeds": ["offer"]},
    {"type": "readback", "id": "readback", "minutes": 10},
    {"type": "open-questions", "id": "open-questions"}
  ]
}
```

`holon workshop build <run id>` (or `--page <file>`) reads the spec, fills each type's fragment, wraps the
slides in `_page.html`, points the viewer links at the viewer from where the page sits (as `holon template`
does), and writes the page. The build does some of the filling the assistant does by hand today:

- **Speaking order.** Where a slide gives no `order`, people without a written answer speak first. The other
  written answers get `data-after` so they wait for them, and otherwise the first speaker rotates from slide
  to slide. `order_check` then mostly confirms what the build did.
- **Icons and labels.** Each step's icon and label follow its `kind`.
- **Facilitator notes.** `notes` goes into the slide's comment, with any `--` escaped, so guidance can't
  spill onto the screen.
- **Document slides.** `document` names the `.md`. The build runs `doc-page` on it when its page is missing or
  older than the `.md`, and frames `<doc>.html#s<section>`. Pointing a frame at raw Markdown is no longer
  possible.
- **Minutes.** The build prints each slide's minutes and their total. Nothing on screen shows them.
- **The stamp.** The page ends with `<!-- made by holon workshop build: <hash> -->`, as `doc-page` stamps its
  pages. `workshop-ready` gets one more line: whether the page is what the spec builds. "Edited by hand since
  the build" and "the spec changed since the build" are TODOs that say what to do.

The assistant edits the spec and rebuilds. It never edits the page. The spec is a file in the flow's folder,
like the page, not project data. It is listed second in the workshop record's `files`, and the page stays
first because `workshop-ready` and `holon workshop` read the page from there. The record's format doesn't
change.

**Rebuilding while the workshop is live.** The room's state lives in `<page>.live.json`. It is keyed by slide
id, then by step number on the slide, with each person's Said today keyed by person id. So a rebuild keeps the
state as long as those keys still point at the same things:

- slide ids come from the spec, are required and unique, and never change once the workshop has started;
- each step carries `data-step="<key>"` (its `id` in the spec, or its kind and position), so the build can
  see whether a step moved;
- before writing, the build compares the new page with the old one against `live.json`. It refuses when a
  slide that has state is gone, when a step that has state would change its number, or when a person who has
  spoken would lose their place on a slide. The refusal names the slide and step and says to add the new step
  after it, or to ask it in the room with `workshop ask`;
- it refuses outright once the workshop is closed (`close` has written the state into the page, and the page
  is the record);
- while `holon workshop serve` runs, the page already swaps changed slides in place. A slide added by a
  rebuild appears when the host reloads the page, and the state survives the reload because it is in
  `live.json`.

Step numbers stay as they are in `live.json`. Keying steps by id there would change the live-state format,
the log (`<page>.log.jsonl`) and `workshop summary`, which the first cut doesn't need: refusing a rebuild that moves a step is
enough to make it safe.

### 4. A kind's agenda names slide types

Each kind's `## Agenda` table gets a **Type** column, and `## Page` says to start from the kind's starter spec
and build, not to copy an HTML template. The kinds test checks that every type named exists in
`processes/workshop/slides/`.

### 5. A test holds the shape

`tests/test_slide_types.py`, for every folder in `slides/` except those starting with `_`:

- it has `slide.html`, `TYPE.md` with every heading, `check.py` with `check`, and `example.json`;
- the fragment uses only `ws-` classes, plus the listed classes the moved types already use;
- its `example.json` builds, and the built slide passes its own check and the shared checks;
- a type whose *Live* heading names behaviour has that entry in `workshop-live.js`'s `TYPES`;
- every type a kind's agenda names exists.

## The types

**First cut: today's types in folders, and the proposal slide.**

| Type | What the room does | From |
|---|---|---|
| `brief` | hears the brief read out: outcome, decide or inform, who's here, if we don't get there, constraints, out of scope, roles | both templates |
| `read-out` | hears a few lines read out, with no discussion (State of the Nation's "Our year in short") | State of the Nation template |
| `question` | written answers on the left with Said today slots; the steps on the right; the round instruction; never re-asks the written question | both templates |
| `document` | reads a document in a frame (a page `doc-page` made from a `.md`, at a section), then makes a choice or sets a priority that later slides carry forward; Said today cards under the steps (#95) | #95 |
| `proposal` | judges a proposal the assistant prepared: options and a recommendation, each marked for how solid it is; strike out, correct, choose | `plan-workshop`'s rule of 17 December, never templated |
| `review` | reads the whole document, gives feedback in rounds, endorses by name; parked points at the bottom | both templates |
| `celebrate` | celebrates: Congratulations, one line on what was achieved, the team's framing, What we built; confetti; nothing to check off | both templates |
| `readback` | hears each agreed direction, decision and to-do read back and confirms it | Workshop template |
| `open-questions` | sees only the questions it put there itself | Workshop template |

`proposal` is the only one with no markup today. It goes in the first cut because the rule exists and the
Fractal workshop needed it. It reuses the `question` layout: the options take the place of the written
answers (one card each, with its solidity tag and the recommendation marked), and each person's Said today
card sits under the steps, as on a document slide. A proposal too long for cards is a `document` slide.

**Likely next, not designed here:**

- **`vote` or `score`**: each person scores or ranks options on screen, with the tally drawn live. It needs
  a new `holon workshop` action and a place for it in `live.json`, so it is a change to the live state and
  gets its own proposal.
- **`break`**: a timer and what happens during the break (State of the Nation rewrites report v1). It's
  only markup and a countdown in `TYPES`, and it could come next.
- **A project's own types**, in `.imagineering/project/processes/workshop/slides/<type>/`, with
  `slide.html` and `TYPE.md` but no `check.py`, since the plugin never runs a project's code. Later, once the
  plugin's own types have settled.

## What stays in `plan-workshop` and `run-workshop`

**`plan-workshop`** keeps everything before the page and everything after it: the kind, framing, readiness,
designing the questions backwards from the output, judging prepared proposals, the walkthrough at the served
address, and the approval. Stage 4 gets shorter. The assistant says which slide types it will build, in
order, and waits for a yes. Then it copies the kind's starter spec with `holon template`, fills each slide
following that type's `TYPE.md` (copying from its `example.json`), runs `holon workshop build`, and serves the
page. The markup rules leave the skill (the Said today slot's markup, `ws-round`, `data-after`, icon badges),
because the build now writes that markup. The content rules move into the types: the round instruction into
`question`, the reflection rule and writing for a screen into `document`, strike out / correct / choose into
`proposal`. The rules that cross types stay in the skill: designing questions backwards from the output,
nobody writing from scratch in the room, the gates.

**`run-workshop`** keeps how each type is held in the room, in one place, because the assistant reads one
skill during a live workshop: the question-slide loop, reviewing a document in rounds, document mode,
endorsement, celebration. One rule changes: a change to a slide's text during the room is made in the spec and
rebuilt, never in the page. A document's `.md` is edited and `doc-page` rerun, as #95 says. A question to the
room still goes on screen with `workshop ask`. Each type's `TYPE.md` covers preparing the slide, and
`run-workshop` covers holding it. Neither repeats the other.

## How existing pages and projects move

- **Pages already built stay as they are.** They have no `data-slide-type` and no stamp, so `workshop-ready`
  checks them as today and `workshop-live.js` keeps its fallback selectors. Nothing rewrites them, and their
  `live.json` and logs are untouched. Tomorrow's Fractal page is hand-built and isn't affected.
- **Templates reach projects with the plugin update.** `holon template` reads from the plugin, and a project
  only keeps a template of its own under `.imagineering/project/processes/`. `workshop-live.js` and
  `workshop.css` reach a project's viewer with `holon sync`. The build, the type folders and the checks run
  from the plugin. There is no data migration and no `migrations.json` entry.
- **The Workshop kind** gets a starter spec, `workshop/workshop.workshop.json` (brief, two question slides,
  readback, open questions), and `templates/workshop.html` goes once `plan-workshop` builds from specs.
- **State of the Nation** loses its own page template. Its kind ships
  `state-of-the-nation/workshop.workshop.json` (brief, read-out, five questions, review with endorsement,
  celebrate) with the slide ids it has today (`question-1` to `question-5`, `endorse`, `celebrate`), so
  `sotn-ready` and the run-workshop steps that name them don't change.
- **The example pages** (`state-of-the-nation/workshop-example.html`) stay as hand-built examples and keep
  passing through the fallback. Rebuilding them from a spec comes later.
- **A project that overrode `workshop.html`** under `.imagineering/project/processes/workshop/templates/`
  can keep copying it by hand. `workshop-ready` checks that page through the fallback. `doctor` says once
  that pages are now built from specs.

## Order of work

Each step is one PR, with the full test suite passing.

1. **Types in folders, checks split, nothing else visible.** Create `slides/` with the nine folders. Make
   the fragments from today's template sections and #95's document slide, write `TYPE.md`s from today's
   `plan-workshop` text, and move `slide_check`, `review_check` and `order_check` into the types' `check.py`.
   `workshop-ready` dispatches on `data-slide-type` and falls back to today's checks without it. Add the
   shape test. The templates still work. The skills don't change yet.
2. **The build.** `holon workshop build`: spec, fragments, `_page.html`, the stamp, `doc-page` for
   documents, speaking order, the live-state guard. `workshop-ready` gets the line saying whether the page
   matches its spec. Add tests that build every `example.json`, rebuild under a live state (the refusals and
   a rebuild that keeps the state), and refuse after close.
3. **`workshop-live.js` by type.** Add the `TYPES` table and `data-slide-type` selectors, keeping the old
   selectors as the fallback. This is the one change `sync` takes into projects.
4. **Kinds and skills.** Starter specs for both kinds, the Type column in their agendas, `plan-workshop`
   stage 4 and `run-workshop`'s one rule. Run the conflict check across the skills, `KINDS.md`, the templates,
   the tools' messages and `CHANGELOG.md`, and add a test that the old markup instructions are gone from
   `plan-workshop`.
5. **Retire the HTML templates.** Delete `workshop/workshop.html` and `state-of-the-nation/workshop.html`,
   point their tests at built pages, and add the `doctor` line.

Steps 1 and 2 carry most of the work. After step 2, a new type is a folder: a fragment, its rules, its check
and an example, and the test says what is missing.

## Hard Stops

- **What sync puts into projects:** step 3 changes `workshop-live.js`, which sync copies into every project's
  viewer. Steps 4 and 5 change templates that every project reads through `holon template`. Each needs a yes
  before it merges.
- **Who writes project data:** unchanged. `holon workshop build` writes the page, as `holon template` copies
  it today. The page and the spec are files in the flow's folder, and every record is still written through
  `holon.py`.
- **The data format:** unchanged. The workshop record lists one more file in `files`, which it already
  allows. `live.json` keeps its format.

## Choices to confirm

1. **The spec is JSON**, because the plugin uses the standard library only. The assistant writes it easily,
   and the build's refusals name the slide and the field.
2. **Checks are `check.py` in the type's folder**, loaded from the plugin only, rather than one module per
   type under `tools/holonlib/`. This keeps everything about a type in one place.
3. **Live behaviour stays in the one `workshop-live.js`**, keyed by type, instead of a script per folder.
4. **`proposal` and `read-out` are in the first cut**, alongside the types moved from today's templates.
   `vote`/`score`, `break` and project types come later.
5. **Step numbers stay the live-state key**, and the build refuses a rebuild that would move a step that
   holds the room's words, rather than re-keying `live.json` by step id.

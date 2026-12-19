---
name: plan-workshop
description: The way into every workshop - read the journey's workshop kind and its worked example, walk the lead through framing, readiness, questions, page, walkthrough and approval, and have the page approved the evening before; on the day, or for an endorsement afterwards, hand on to the skill that holds it. Use for any journey's workshop step (the Workshop journey's "Prepare the workshop", the State of the Nation "Workshop"), or when someone says "let's prepare a workshop", "prepare the workshop for tomorrow", "make this agenda a live workshop", "a slide per step", "run the workshop".
---

# Plan the workshop

Every workshop starts here, whatever its kind. A journey with a workshop step hands it to this skill, never
straight to `run-workshop`. One page is both the slides and the record. If there is no flow yet for a
standalone workshop, start one with `start-run` (process `workshop`) when the person says yes.

A page built in five minutes, with nobody doing the framing, the walkthrough or the approval, is how a
workshop drifts: the room doesn't know what each slide is for, and written and spoken answers get mixed.
And an assistant that followed only a journey's own skill once spent an evening writing a final report when
the lead wanted the workshop prepared. So this is a path with gates. Don't skip a stage, don't build the page
before the framing is confirmed, and don't build anything big before saying what it will be.

## What the page is for: a workshop live in Claude

Build the page for how the workshop runs, by default for every question workshop (the State of the Nation's
included): the host serves the page with `holon workshop serve` and shares it on screen; for each discussion the host presses
record in Claude, and the talk arrives in the chat; the assistant puts each person's words into their
**Said today** slot and a proposed answer into the step's slot with `holon workshop`, and asks for the yes on
screen; the host checks
the step off, and the next one lights up. The server pushes each change at once, with no reload. Every page
takes its design from the shared viewer files (`workshop.css`, `workshop-live.js`): never write styles or
scripts into a page, so every workshop looks the same and takes each improvement.
`run-workshop` holds it.

So every question slide has, as the template builds it:

- **one heading**, the question we answered, word for word: "We answered: <question>", large, in full ink,
  the full width;
- **on the left, the written answers**, one card per person, each with an empty Said today slot;
- **on the right, the steps**, in a panel that stays in view: one or two short questions that
  each ask one thing, so nobody rambles, designed backwards from what the output needs (stage 3); before them, the open
  discussion ("Discuss what you agree, what you differ, what comes to mind.") goes first **only where it
  adds something**: where the short questions differ from the question we answered. Where they restate it,
  drop the open prompt and go straight to the short questions: answering them with everyone's answers on
  screen is the discussion. Each step has its question as an `h3`, its icon (a question mark with a badge
  for its kind: `discuss`, `report` or `decide`), the speaking order, an empty answer slot and a check
  button.

Every slide has one focusable `h2`, its title (`id="<slide>-title"`, `tabindex="-1"`): the slide script
moves to it, and breaks on a slide without one. On a question slide it is "We answered: ...".

Where the workshop produces a written document (the State of the Nation's report), the question slides are
followed by **a break**, in which you write the document with the agreed answers as the backbone and the
answers log and the transcript for the words (`run-workshop` keeps both), and then a **review slide**: the
document itself on the left, live in a frame, and the steps on the right: Read (quietly, about five
minutes), "Feedback, round 1" ("What must change?", in rounds), and "Ready to publish?". Parked points sit at
its bottom, settled in the feedback round. The document must not reload itself (take out its reload
line): the workshop page reloads the frame when the file changes. Where there is no such document, delete the
template's review slide, unless slides in **document mode** (stage 4) are built from it.

Above every slide one compact header stays in view: the logo, the organisation's name, the title ("<flow
title> · Workshop") and the date on the left, and on the right "Slide n of m", a progress bar and the arrow
buttons. The workshop's purpose goes on slide 1 ("Why we're here"), not in the header.

Nothing on screen is for the facilitator alone: your notes go in the slide's comment. The look comes from
the project's theme (its colours, fonts and logo); never restyle the page for one project, and keep its
class names, which start with `ws-` so no theme's own classes reach it.

## Where are we

`python3 .imagineering/holon workshop-ready <run id>` (reads only) says whether the flow has a workshop page,
whether it's approved, and what's missing. Then:

- **no page, or not approved:** the path below, from the first stage not yet done;
- **approved, and it's the day:** hand on to `run-workshop`;
- **held:** the kind's **After** (for the Workshop journey, `write-up-workshop`);
- **a member endorsing a written document afterwards** (`my-part` sent them here): `run-workshop`'s
  "Endorsing afterwards".

## 0. The kind

The journey that holds the workshop supplies its **kind**: the step, outcome, inputs, questions, agenda,
page template, readiness check, outputs, what follows, and a worked example that ran well. Read it whole:

```bash
python3 .imagineering/holon template <journey>/workshop-kind.md
```

For a workshop of the Workshop journey, the journey is `workshop` (the general kind); for the State of the
Nation, `state-of-the-nation`. Then **read the kind's example page** (`holon template <journey>/<example>`)
and say in a line what you take from it. If the journey has no kind, use the general one and say so.

The kind decides the agenda; this skill decides how it is prepared. Where they seem to differ, say so to the
lead in a line rather than pick one quietly.

## The path

Open by showing the path as a checklist in chat, and tick each stage off as it's done:

```
[ ] 1 Frame   [ ] 2 Readiness   [ ] 3 Questions   [ ] 4 Page   [ ] 5 Walkthrough   [ ] 6 Approve
```

Say when you start each stage. Preparation should finish **at least a day before** the workshop, and the
lead's walkthrough and approval **the evening before at the latest**, never on the day, so the members can
check what's theirs; if the workshop is sooner, say what that leaves out.

### 1. Frame it

Talk it through with the person **one question at a time**, as `answer-questionnaire` does: ask, wait,
say back what you heard, then the next. Start from what the kind says; the lead confirms or changes it.

1. **Outcome:** what we leave with, in one sentence.
2. **Decide or inform:** does the room decide or inform? Settle it here, or shape something someone else
   decides.
3. **Who is in the room**, and what each brings.
4. **If we don't get there:** what happens if the workshop falls short.
5. **Length and constraints:** **30, 45, 60 or 90 minutes**, never more (on 18 December 2026 a 90-minute
   plan of eight subjects ran to two hours, and the room asked for one hour at most). Choose the length from
   what the outcome needs; more subjects than fit is two workshops, on different days if it can be. Each
   slide gets a share of it, and the readback 10 minutes; a 30-minute workshop has two or three subjects,
   a 45-minute one three or four, a 60-minute one four or five. Then what is already settled.
6. **What is out of scope today?** It becomes the page's scope line and its parking spot: when talk drifts
   there, the facilitator points at it.
7. **Roles:** who facilitates, who takes notes (often the assistant), who keeps time.

If an answer is "we don't know yet", it is a question for a meeting or a questionnaire first; say so.
Then **learn from the last ones**: for each earlier workshop's summary
(`python3 .imagineering/holon find --type summary --text workshop --json`, then `show`), read its
**What we'd do differently** and carry what applies into this design, with the kind's own lessons. Say in a
line what you took. Read the brief back whole and get a yes before going on.

### 2. Readiness

Run the kind's readiness check. If the workshop builds on answers given before the day (a questionnaire in
the flow or its parent), list who has answered and who hasn't
(`python3 .imagineering/holon status <run id> --json`), and the state of the questionnaire's **seal**. If
anyone is missing, the lead chooses from the kind's choices (usually **wait**, an **interview** before the
day, **they answer in the room** and speak first, or **go ahead and say whose view is missing**). Record the
choice on the run, on the step the kind names:

```bash
python3 .imagineering/holon step <run id> <step> --state "readiness: <the choice>" --why "<lead>'s call"
```

**The seal:** while the questionnaire's seal is on, never put members' written answers on a slide, unless
the lead lifts it; record that the same way ("readiness: seal lifted by <lead>").

### 3. Questions

**Start with the flow map, before any page.** Write it in chat as a table, one row per slide, and walk the
lead through it:

| Slide | Takes in (from which earlier steps) | Gives out (to which later slides, or which report section) | Its questions |
|---|---|---|---|
| market-a | nothing: the first slide | "What here matters?" → promise, offer | What here matters for us? |
| promise | market-a step 1, market-b step 1 | → offer, website, report: Positioning | Which promise do we say everywhere? |

The rules of the flow, Victor's of 17 December 2026: "We should only ask questions which meaningfully affect
what happens in following on slides or report", and "not ask humans to remember 6 things".

- **Only ask questions whose answer changes a later slide or the write-up.** A question with nothing in its
  "gives out" column is cut, however interesting.
- **Never put more than three findings in front of the room before asking for feedback.** Split longer
  reading material across slides, each with its own feedback steps.
- **The room sees its earlier answers come back.** Every slide after the first (but the brief, the readback
  and the open questions) takes something in, and the page shows it on the slide. On the page the map becomes
  markup: each step's `data-feeds="<later slide id> ... report"`, which shows "Feeds: <titles>" under it, and
  each later slide's `<div class="ws-carried" data-from="<earlier slide id>:<step number> ..."></div>` right
  under its `ws-round` instruction (in document mode the first thing in the `ws-doc` column, above the frame;
  on a question slide with tight steps, the top of `ws-answers`), which shows those steps' answers, agreed or
  proposed, live, one or two lines each. `workshop-ready` refuses a
  question step with no `data-feeds`, a target that is neither a later slide nor `report`, and a slide after
  the first with nothing carried in.

Bring the questions in **word for word** from the record the kind names (for a questionnaire,
`python3 .imagineering/holon show <questionnaire id> --json`, its `questions`), or from the agenda. Show any
difference in wording or count between them and the slides before going on. A rewording needs the lead's yes,
and goes into the record first. Where there's no questionnaire, shape the questions with the person around
what they're trying to make happen: "What is the minimum viable X we need to make the plan discussed so far
possible?"

**Then design the short questions backwards from the output.** For each slide, name what the output needs
from it (for the State of the Nation, the report template's section it feeds; otherwise whatever the
workshop produces), ask what the written answers plus the discussion will **not** give, and write the
closing questions to fill exactly that gap. Walk the lead through it **one slide at a time, in chat**, not on
the page: what the slide feeds, what the discussion gives, what it won't, and the question you propose. Wait
for their yes on each before the next.

The rules for those questions, Victor's from the State of the Nation of 16 December 2026:

- **Short and pointed.** Don't give people room to ramble.
- **One thing each.** Split "X and Y" into two steps.
- **No ranking or superlatives**: no "proudest", "most important", "#1", "first".
- **Answerable by these members.** Where they are not experts in the subject, ask what they can answer:
  "Does this say what you said?", "A or B?", "Which of these three is closest?", never "Is this the right
  marketing strategy?" of founders who are not marketers (18 December 2026).
- **Never re-ask a written question word for word.** Ask them to choose from what they wrote: "Which bigger
  stories are we part of?" became "Which story do we tell in the report?".
- **The open prompt only where it adds something**: where the short questions differ from the written
  question. Where they restate it, drop it.

**A workshop that decides judges prepared proposals; nobody writes from scratch in the room.** When the
outcome is a decision or a plan (whom to sell to, an offer, an outreach plan, a budget) and there are no
written answers to build on, the assistant does the work before the day: research what each slide needs, then
put on it **a proposal with options and a recommendation**, each marked for how solid it is. The room's steps
are to strike out what is wrong, correct what is half right and choose; the person said it as "You are the AI:
you propose, and humans evaluate and agree" (Victor, preparing a client's sales workshop, 17 December 2026).
Where a choice can't be settled without evidence from outside the room (which customers buy), propose keeping
two or three options to test rather than picking one, and name how and when the test decides.

### 4. Page

**Name each slide for what it is**, in the members' words, not a specialist's: on 18 December 2026 slides
titled "Promise" meant what we say to a persona, a member heard a legal obligation, and the talk went to
liability. "What we say to them" says it. Where a word can be heard two ways, say on the slide which is meant.

**Set the length on the page**: `<main class="page" id="main" data-minutes="45">`, and give each slide's
`ws-round` line its minutes first ("4 min · Read it, then choose..."). `workshop-ready` adds them up (with 10
for the readback) and refuses a plan longer than the workshop; in the room, the timer turns red once a slide
passes its minutes.

**Say what you'll build, then wait for a yes.** Before writing the page, tell the lead in three to five lines:
the kind, the slides in order, what each draws on, and where the file goes. Build nothing until they say yes.

Find the material the kind's **Inputs** name: `python3 .imagineering/holon status <run id> --json` (and the
parent's), the answers, the documents, the summaries, decisions and to-dos it rests on. If an input the kind
says must exist is missing (for State of the Nation, report v1), say what's missing and what to do first,
and stop.

**Where the page goes:** beside its flow's documents, in the project's documents folder, never in
`.imagineering/` (people open the page; `.imagineering/` holds only records and machinery).
`python3 .imagineering/holon documents-folder --run <run id> --make` prints and makes the folder
(`<documents folder>/<flow slug>`, below `<folder>`); for a workshop step inside a larger flow (the State of
the Nation), give that flow's id, so the page sits beside the report. If it says the project has no
documents folder yet, ask the person once where the project keeps its documents and record it with
`documents-folder --set <folder> --why "..."`. Record and copy the page, from the template and to the file
name the kind's **Page** gives, on the step its **Step** gives:

```bash
python3 .imagineering/holon add artifact --type workshop --title "<title>" --slug <slug> \
  --run <run id> --step <step> --set body="<what it should make happen>" \
  --set files='["<folder>/<page>.html"]' --why "workshop planned with <name>"
python3 .imagineering/holon template <journey>/<template>.html <folder>/<page>.html
```

For the Workshop journey that is `--step prepare` and `workshop/workshop.html`; for the State of the Nation,
`--step workshop` and `state-of-the-nation/workshop.html` as `<folder>/workshop.html`.

`holon template` points the page's links to the viewer (its theme, its scripts) at the viewer from wherever
it lands, so the page takes the project's look. Look at it only once it is served (below), never as the
file. Never copy a template by hand, and never write a page of your own instead: the page then loses the
theme, and the template's guidance comment can end up on screen.

Fill every `{{...}}`: the brief on the first slide (with the scope line and the roles), then one slide per
step of the kind's agenda. **For each slide, fill in and show the person:**

- **the question**, word for word, as the slide's heading ("We answered: <question>");
- **the round instruction**, required, one line under the question (`<p class="ws-round">`): what this
  round is and what to do ("Your own view first, about 2 minutes each, no replies yet"; "Now we look for
  what we agree on, one point each"). Without it the room doesn't know what to answer; `workshop-ready`
  refuses a question slide that has none;
- **the written answers**: where someone answered in writing, their answer, or a two-line gist of a long
  one (about 25 words) with the full text folded in `<details>`, marked `Written (date)`. **Each member
  approves their own gist before the day.** Someone who answers in the room has "To say in the room" in
  their place. Under each person, an empty **Said today** slot with their id
  (`<div class="ws-said" data-said="<id>"></div>`), and the cards in the speaking order;
- **the steps**: the short questions agreed in stage 3, each asking one thing, as `h3`, with the open
  discussion before them only where it adds something; each with its kind (`data-kind="report"` or `"decide"`, and the icon's badge to match); the **speaking order** on
  every step: shuffle it from slide to slide, those who answered in writing after those who didn't;
- **your notes in the slide's comment**, never on screen: what the answers share and where they differ, and
  the follow-up worth asking.

**Document mode: a slide built on a big chunk of text.** When the room judges a document rather than gives
its own written answers (a proposal, personas, a brief, a plan the assistant prepared), the text is too big
for a card, so the slide shows the document itself. Victor named it on 17 December 2026: "This is a different
mode for the workshop when there is a big chunk of text." Build it so:

- **Write it to be read on a screen**: proper bullets (nested where the points nest), a table for numbers,
  and under each section's heading one line saying how solid it is (researched, heard, assumed) and which
  slide it feeds.
- **The text stays Markdown, beside the page.** Each document is a `.md` in the page's own folder (the
  workshop server watches only the files beside the page). Make each one a readable page with
  `python3 .imagineering/holon doc-page <folder>/<doc>.md`, which writes `<doc>.html` next to it. Never
  hand-edit that page: change the `.md` and run `doc-page` again (it refuses to overwrite a page edited by hand).
- **One slide per document**, or per section of a long one, built from the template's review slide:
  `ws-grid ws-review`, the `ws-doc` frame on the left showing **the page, never the raw `.md`**
  (`<doc>.html`, with `#s<n>` to open at section n), and on the right the steps, each with its kind and
  speaking order.
- **A reading slide always ends in a reflection, never a clean read-through.** Every document slide asks for
  a choice or a priority taken from it, about the three findings or fewer in front of the room, and named for
  the slide it feeds: over the law and two competitor sites, "Which of these limits what we can promise?"
  (feeds the promise slide), not "Which gap do we go after?" over six findings nobody can hold in mind at once.
  Victor, 17 December 2026: "If there is a slide, then there should be at least reflections, and those
  reflections should be carried forward into future slides", and
  "even if they don't find differences, they should find priorities." No step asks "what's wrong?" of
  research the room can't check; a proposal the room can judge (above) still asks what to strike out. Each
  step's `data-feeds` names the later slides its answer changes, and those slides carry it in
  (`ws-carried`), as the flow map says.
- **The heading** says what the room judges ("Persona 2: the regional sales lead"). **The reading goes in the
  `ws-round` line**, not a step ("Read it first, quietly, about 5 minutes; then we choose what matters most"), so the right column fits 1280x720.
- **Each person's Said today card** (`ws-answer` with its `ws-said` slot, "To say in the room" in place of a
  written answer) goes in the right column, under the steps, in the speaking order.
- Delete what the slide doesn't use: the Parked points and the Endorse step, unless this slide ends in an
  endorsement.

`workshop-ready` checks each frame reaches a page beside the workshop page, and refuses a raw `.md`.

Group related slides with a shared label. **Between parts, a divider**: a title slide saying what comes next and how it runs, with no steps
(Victor, 17 December 2026: "a cut slide explaining what we are going to do next"). Write it as
`<section class="section workshop-slide ws-divider" id="<part>-intro" data-title="..." aria-labelledby="<part>-intro-title">`
with `<p class="ws-divider-kicker">Next · <minutes></p>`, the part's name as a focusable `h2`, one
`<p class="ws-divider-line">` on what we'll leave with, and an `<ol class="ws-divider-how">` of three or four
short lines on how it runs. Put reading material on pages of its own and link it, never as
raw `.md`: make it a page with `holon doc-page` first.
**Specialist slides**, only where a slide needs expertise: copy `workshop/specialist-brief.md` to
`<folder>/<slug>-specialists/<area>.md`
(`python3 .imagineering/holon template workshop/specialist-brief.md <file>`), fill it from the project's
records with source links, name it in the slide's comment, and add it to the record's `files` with
`holon.py set`.

**Build the ending in.** The agenda's **last 10 minutes** are the readback, the **Key points** slide: three
things clearly agreed and three important open questions, then the to-dos, and under Also noted the rest,
each item with its type (decision, direction, announcement, wording, question, to-do). It is built during the
workshop, slide by slide (`run-workshop` says how), and read back and confirmed at the end. The open-questions slide
starts **empty**: nothing goes on it before the room puts it there. **A closing or celebratory workshop** (the State
of the Nation's) **ends on celebration, never planning**: its last slide is the template's celebration
("Congratulations", one line on what was achieved, one of the team's own framing, What we built, and
no step and no checkbox: pure celebration); delete Key points and Open questions. The question
of publishing is the review slide's last step, "Ready to publish?". Its points parked during the day go in the review
slide's Parked points, which start empty ("Nothing parked yet.") and are settled in the feedback round.

**Make its celebration for this workshop**, for a closing or celebratory workshop only, as part of the page:
points that gather into its logo, turn, then burst into a motif from its subject behind the words. Copy the
engine beside the page unchanged, `python3 .imagineering/holon template workshop/celebrate-engine.js
<folder>/celebrate-engine.js`, and the choices, `python3 .imagineering/holon template workshop/celebrate.js
<folder>/celebrate.js`, then fill the choices: the logo (the theme's or the project's picture, copied beside
the page), its colours (the theme's ink and accent, or the logo's own), and a motif drawn from the workshop's
subject: `'spiral'` (golden-angle, for something growing), `'orbits'` (three tilted rings, for people or
parts moving together), or a short settle function of its own, plus a seed of its own. Uncomment the page's
two celebration script lines at its end (take the comment marks off each). Say in one line what you chose ("The celebration: the project's mark
in sage and cream, bursting into a golden-angle spiral, like the spiral in the logo"); the lead can change it
in the walkthrough (reload the page after changing `celebrate.js` or the logo: the live page does not swap
scripts). Never copy another workshop's `celebrate.js`, and never add a library: the engine draws
on a plain canvas and works opened as a file. A workshop that ends on Key points has no celebration.

**Serve it the moment it is filled, and look at it only there.** Start
`python3 .imagineering/holon workshop serve <run id>` in the background straight away, before the walkthrough,
and keep it running until the page is approved. From then on look at the page only at the address it prints
(`http://localhost:8765/<page path>`; if the port is taken by another server, give `--port` a free one, and
never stop a server you didn't start). **Never open the `.html` by `file://` or in a file preview**: the theme
and scripts don't load there, and an unstyled page is easy to mistake for a broken one, by you and by the
lead. If a check or a screenshot shows the page unstyled (plain black text, every slide at once, no
presenter mode), you are looking at the wrong thing: fix the view before going on, and don't judge the
page from it. When `fit` fails, open that slide through the server (its address with `#<slide id>`) at
1280x720 and look at what scrolls.

When the page is filled, `python3 .imagineering/holon workshop-ready <run id>` must show everything but the
approval passing: the questions word for word, nothing left to fill, the theme linked, no guidance showing,
the shared design and live script linked, the speaking order (whoever hasn't written first, the written
answers marked `data-after` them; otherwise rotating), every slide fitting the screen, and on every question
slide a Said today slot for each person and the
steps, none asking the written question again, and a focusable `h2` on every slide.

### 5. Walkthrough

With the lead, **the evening before at the latest**, **slide by slide, at the served address** as the room
will see it (full screen, the shared-screen size). **Show it to them yourself, in your own browser pane**
where the app has one (in the Claude desktop app, `preview_start` with the served `url`, then bring the pane
forward), as `show-dashboard` does for the dashboard. Close or replace any earlier tab that shows the file,
so the unstyled copy isn't the one in front. Only where there is no pane, open the address in their own
browser. Never send it off with `open` and assume they saw it: confirm what is actually on their screen (a
screenshot of the pane, or ask them) before you start. On each slide the lead says what it is for; **anything
nobody can explain is cut.** Ask too: **"Would someone who's never seen this know what to do?"** This is where
the real problems show: on 16 December 2026 Victor found every one of them this way (questions small and
grey, a slide with no point, a report slide that didn't show the report, planning at the end of a
celebration). On the page served since stage 4 (`run-workshop` says how it is held), `workshop propose` a line on
one step and watch it appear at once, where you are, without the page jumping; check a step off and see the
next one light up; then `holon workshop reset <run id>` for an empty screen. Fix what they find on the
page, not in chat.

**Watch the celebration play live**, for a closing workshop: on the served page, go to the slide before the
last and arrive at the celebration by the right arrow, as the room will, and watch it through the burst:
points gather into the logo, it turns, it bursts into the motif, and "Congratulations" and the lines come in
at the burst, not before. Then the left arrow and the right again: it starts again from the beginning.
Frozen `?cele-t` frames are for screenshots only, never the check: they cannot show whether it starts when
the slide is shown.

### 6. Approve

An approval checklist, **one yes per item**, asked one at a time:

1. the **framing** (the brief on slide 1);
2. the **scope line**;
3. the **questions match** the questionnaire or agenda (or the rewording was approved);
4. **readiness**: who has answered, and the lead's choice if anyone hasn't;
5. the **gists approved** by their owners (or none needed);
6. the **roles** named.

Only then record the approval on the page's record, with the lead's id:

```bash
python3 .imagineering/holon set <workshop id> approved=<lead id> state=approved \
  --why "approved by <lead>: framing, scope, questions, readiness, gists, roles"
```

For the Workshop journey, also give the step:
`python3 .imagineering/holon give <run id> prepare --artifact <workshop id> --why "approved: framing, scope, questions, readiness, gists, roles"`.
Then `python3 .imagineering/holon workshop-ready <run id>` (and the kind's own check, such as `sotn-ready`)
must pass. Commit.

## Invite and remind

Offer to invite the members with `remind`: the day and time, the outcome from the brief, **the scope line**,
and anything to read first, linked; to each member who answered in writing, **their own gist to check**.
Invitations go in the person's name, so they are drafts unless their `Auto-send updates` is `yes`.

## Words for agreement

The room **agrees the direction**: record it as "agreed the direction", never as "endorsed". "I'm good" is
not a decision: ask for a clear yes to the words read back. **Endorsement** is each member's yes, or their
changes, to a **written document**: in the room only when that document is the page on screen (as on the
State of the Nation's endorsement slide, with the day's changes in the report); otherwise by a date the lead
sets, after the document is revised.

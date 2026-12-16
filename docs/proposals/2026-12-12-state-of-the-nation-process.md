# Spec: the State of the Nation process, and steps that hold sub-flows

*Status: spec, version 2. Nothing here is built yet. Written 12 December 2026 by Claude at Victor's
request, against the plugin at commit `140de19`. Version 1 (the proposal) was reviewed by Victor the
same day. This version takes in his review and adds the design and the build plan.*

*Replaced in part on 16 December 2026: the workshop (step 4) no longer runs in editorial mode in place of
question rounds. It is prepared with `plan-workshop` from the journey's workshop kind
(`processes/state-of-the-nation/templates/workshop-kind.md`): the answers question by question, then where
report v1 stands, then endorsement. See CHANGELOG, 16 December 2026.*

Source: the ChatGPT thread "End of The Year Update plan" in The Coherence Company project, exported on
12 December 2026 (six messages). A local copy is in `docs/sources/` and isn't committed.

## What changed since version 1

Victor's review:

1. **Start with an invitation that celebrates the year.** The process is a way of wrapping up the year
   and building positive energy for the next one. It isn't another hard process.
2. **The editorial workshop works the way the Coherence Company workshop did.** One person shares their
   screen with the report on it, and everyone speaks into that host's AI, which edits the document
   live.
3. **Endorsement happens in the workshop**, not afterwards on each person's own time.
4. **No runs across projects.** Each team runs the process once, on its own, in its own project.
   (Version 1 meant one place where Victor could follow all six teams. That's not needed, so it's
   dropped.)
5. **Steps that hold sub-flows.** A step can be a collection of sub-flows. This is a general structure
   for processes with more than one stage.
6. **Spec it and build it quickly**, as the last thing designed and built this year.
7. **Vision and dream, not plan.** This is an exercise in communication, inspiration and aspiration,
   not KPI planning. The questions, the report and the editor all stay at the level of vision.

## Part A: the State of the Nation process

### Why

Every Imagineering team tells the outside world, once a year, who it is, where it stands, where it is
heading and how others can take part. This should feel like a celebration of a year of hard work, not
a planning exercise. It produces a public report: an HTML page and a two-page PDF.

### Principles (from the thread)

- **Vision and dream, not plan.** This is communication, inspiration and aspiration. There are no
  KPIs, targets, budgets or roadmaps. If someone offers a number, it can stay as colour, but nobody is
  asked for one.
- **Celebrate and articulate.** Write down the thinking that already exists.
- **Shared public direction, not complete internal alignment.** Publish what everyone is willing to
  say. Park the rest. *Coherence is not unanimity.*
- **Ambitions as ambitions, not promises.**
- **Do not mistake silence for agreement.**
- **Light.** About an hour and a half of each person's time in all.
- **Alone first, together second.** People answer before they see anyone else's answers.

### The process

Process id `state-of-the-nation`. It is a short flow with five steps, all in one project.

| # | Step | Who | Each person's time | Makes |
|---|---|---|---|---|
| 1 | **Invite and prepare** | the lead (the assistant drafts) | none | the invitation, the factual baseline |
| 2 | **Reflect** | everyone, alone | 10 to 15 min | one response each |
| 3 | **Draft the report** | the assistant, checked by the lead | 5 min to read it | report v1, exploration notes |
| 4 | **Editorial workshop** (ends with endorsement) | everyone, live | 60 to 75 min | report v2, endorsed |
| 5 | **Publish** | the lead | none | the HTML report and the two-page PDF |

Calendar: about ten days. Invite on day 1, answers by day 5, the draft goes out on day 6, the workshop
is on day 8 and publication on day 9.

### 1. Invite and prepare

**The invitation.** It is drafted for the lead to send in their own name. The default draft follows,
and the lead changes it freely:

> **Let's celebrate the year, and tell the world where we're heading**
>
> We've done an enormous amount this year. Before the year closes, I'd love us to take a moment to
> look at what we've built together, and to say clearly, to ourselves and to the world, what excites
> us about 2027.
>
> It's light, and I hope it's fun:
>
> - **Ten to fifteen minutes on your own** by [date]: five questions about what excites you, talked
>   through with your AI or written down. There are no wrong answers. We're after your own view.
> - **One hour together** on [date]: we'll read the draft report the AI wrote from all our answers,
>   make it ours, and send it out.
>
> What comes out is our State of the Nation: a short public report on who we are, what we've done and
> where we're going, and an invitation for others to join us.
>
> Thank you for this year. [Name]

The invitation and its reminders are messages in the lead's name. They are drafts unless the lead's
settings allow auto-send (as with `remind` today).

**The factual baseline.** The assistant reads the project's record (home page, documents, decisions,
finished flows, the last chapter's review) and drafts the report's factual sections: who we are, what
we have today, and how we changed in 2026, celebrating what was done. Every claim cites its record.
Gaps are written as questions. The lead corrects it, and it is sent to everyone with the invitation so
they all start from the same facts.

### 2. Reflect

These five questions come with the process. The lead may reword them.

1. **What are we most excited about for 2027?** What do we want to bring into the world?
2. **Imagine it's December 2027 and the year went beautifully. What's different?** In the world, for
   the people we work with, for us. Dream freely: this is a picture, not a target.
3. **Who do we want to work with, and what could we create together?**
4. **Who would we love to attract into our ecosystem**, and what can we offer them?
5. **What should the world understand about us that it perhaps doesn't yet?**

Each person answers in their own session with `answer-questionnaire` in **interviewer mode**. That
means one question at a time and at most two short follow-ups per question, only where an answer is
vague or especially interesting. Answering by voice is welcome. At the end the AI reads back a summary
in the person's own words, and the person approves it before it is recorded.

**Soft seal.** Until a person has given their own answers, the plugin's skills and pages don't show
them anyone else's. Git can't keep the answers secret. The seal is there to stop the first answers
setting the tone for everyone else.

### 3. Draft the report

The assistant writes **report v1** from the baseline and every response, in three categories:

- **Shared direction**: what the team broadly agrees on and is happy to say publicly. This is the
  report's backbone.
- **Emerging possibilities**: ideas that enrich the story without being commitments. In public they
  read as explorations or invitations.
- **For future exploration**: clear disagreements and open strategic questions. These go into the
  internal **exploration notes**. They are never smoothed over in the report.

The voice is vision and invitation: what we dream of and why it matters. It isn't a plan. The
synthesiser turns any target that slips in ("three new clients by June") into an aspiration ("our
work reaching new organisations"), unless the team chooses to keep it in the workshop.

The report's sections, each with a stable id that remarks point to:

1. Who we are and why it matters
2. 2026: what we built (the celebration)
3. Where we stand today: products, services, capabilities
4. 2027: what excites us
5. The future we dream of
6. Who we work with, and what we create together
7. Join us: invitations to customers, partners, collaborators and future team members

The assistant also marks the three to five places in the draft where answers differed or were thin.
These shape the workshop's agenda. The lead checks the draft, and it goes to everyone a day or two
before the workshop.

### 4. The editorial workshop

The design is what worked in the Coherence Company workshop: the host shares their screen, and
everyone speaks into the host's AI.

**Set-up.**

- **The host** shares their screen with two things on it: the report page, opened from their disk,
  and their AI session. The page reloads every few seconds, as the workshop page does today.
- **The host's AI is the editor**, the only AI in the room. Everyone speaks to it. Depending on the
  room, it hears them through the host's dictation, or through people speaking in turn while the host
  passes it on in their own words.
- Nobody else needs a session open, an install or a setup. They just talk.

**The editor's loop**, for the section on screen:

1. **Listen.** People say what they'd change: a correction, an addition, better wording, a concern, a
   question, or "this is a real disagreement, set it aside". The editor notes who said it. If it can't
   tell, it asks.
2. **Edit.** It rewrites the section on the page straight away, keeping the speaker's words where it
   can. Changed words stay highlighted until the next section.
3. **Read back.** In a line or two it says what changed. When two people pulled in different
   directions, it shows both versions for the room to choose. If the room can't choose, the point
   goes into the exploration notes.
4. **Move on** when the host says so.

The editor keeps a short **change log** on the workshop record: what changed in each section and at
whose suggestion. That is the workshop's record. No new kind of project data is needed, because
everything the AI writes goes into the report file, the exploration notes and the existing run.

**Agenda** (60 to 75 minutes):

| Time | Section | Lens |
|---|---|---|
| 0 to 5 | Opening: what we did this year, in two minutes | celebration |
| 5 to 15 | 1 to 3: who we are, 2026, where we stand | **Recognition**: is this us? |
| 15 to 35 | 4 to 6: 2027, the dream, who we work with | **Enrichment**: what would make it richer, bolder or truer? |
| 35 to 45 | 7: join us | **Enrichment**: are the invitations specific and attractive? |
| 45 to 60 | the whole report | **Endorsement** round |
| 60 to 75 | buffer for what endorsement turns up | |

**Endorsement in the room.** The editor calls the round and goes round by name. Each person says
"I endorse it", "I endorse it with this change", or "not section 5". The editor records each answer
as that person's part of the workshop step (`holon give ... --note`). The page shows a grid of people
against sections that fills in live.

- If a section has an objection, the room rewords it there and then. If it can't be agreed, the
  section moves to the exploration notes.
- The five editorial tests are checked once, out loud: **clarity**, **credibility**, **direction**,
  **attractiveness**, **actionability**.
- When every present person has endorsed every remaining section, the editor marks the report
  **approved**.
- Anyone absent endorses afterwards with `my-part`, within 48 hours. If they say nothing, that is not
  agreement: the lead asks them once more, and publishes without their sign-off only if they say so.

### 5. Publish

The approved report goes out as a styled **HTML report** (with `doc-page`) and a **two-page PDF**
(printed from the same page with a two-page A4 print stylesheet by a headless browser). The
**publish check** runs first:

- the guard scan
- no sentence from a response or the exploration notes appears word for word
- every section is endorsed

Publishing is the lead's own act, on an explicit yes.

What it makes:

| Deliverable | Readers | Record |
|---|---|---|
| HTML report and two-page PDF | public | `document`, `readers: public` |
| Exploration notes | the team | `document`, `readers: the team` |
| Responses | the team (soft seal until given) | `response` |
| Change log and endorsements | the team | the workshop step of the run |

## Part B: steps that hold sub-flows

### What I think

Yes, it's the right general structure. Today a step can only *offer* other flows (`may_trigger`), and
the link between them is kept by hand. "A step is a collection of sub-flows" gives a long process a
clear shape:

- `plan-a-chapter`'s "What are we doing" step is a questionnaire and then a workshop.
- A research phase is a research run.
- A future "launch an event" process holds a meeting, a questionnaire and a production run.

The step shows its sub-flows and their states, and it finishes when the ones it needs are finished.

**But State of the Nation doesn't need it.** All five of its steps involve the same people in one
short flow. It reuses the questionnaire and workshop *skills* directly as its steps, which works with
today's engine. Building it flat keeps it shippable this week. Building it on sub-flows would make the
new structure a precondition for the pilot.

So I recommend building both, in this order: State of the Nation first, flat. Then steps with
sub-flows, with `plan-a-chapter` as the first process that uses them. If time runs short before the
holidays, State of the Nation still ships.

### Design

**In the process definition** (`process.js`), a step gains `flows`:

```js
{ "id": "goals", "name": "What are we doing",
  "flows": [
    { "process": "questionnaire", "start": "auto",  "required": true, "preset": "templates/goals-questions.md" },
    { "process": "workshop",      "start": "offer", "required": false }
  ] }
```

- `start: "auto"` starts the sub-flow when the step opens, with the same participants and deadline.
  `start: "offer"` offers it, as `may_trigger` does today.
- `required: true` means the step can't finish until that sub-flow has finished.
- `preset` is a template from the parent process's folder that the sub-flow's first step starts from,
  for example the questions already filled in.
- `may_trigger` keeps working. It is read as flows with `start: "offer"`, `required: false`, so no
  migration is needed.
- People can add any other sub-flow to a step by hand: `start-run <process> --parent <run> --step
  <step>`.

**In the run record:**

- A step gains `runs`: the ids of the sub-flows started under it. This is a new, optional field on the
  step record. Old data stays valid.
- `start_run` takes `--step` alongside `--parent`, and checks that the step exists.
- `step_complete`: a step with required sub-flows is complete when its people's parts are done (if it
  has any) **and** every required sub-flow's run is finished.
- When a sub-flow finishes, `holon.py` refreshes the parent step in the same write, so the parent moves
  on without anyone doing it by hand.

**In the pages:** a run's page lists each step's sub-flows under it, with their states and links. The
About page shows a process's recipe: which steps start which flows.

## New and changed

| Kind | Name | Part |
|---|---|---|
| Journey | `processes/state-of-the-nation/` with `PROCESS.md`, `process.js`, templates (invitation, questions, report outline, exploration notes, report page, print stylesheet) | A |
| Skill (new) | `state-of-the-nation`: steers the flow and does steps 1, 3 and 5 | A |
| Skill (changed) | `run-workshop`: an **editorial mode**, where the host's AI listens, edits the document section by section, keeps the change log and runs the endorsement round | A |
| Skill (changed) | `answer-questionnaire`: **interviewer mode** and the soft seal | A |
| Skill (changed) | `doc-page`: two-page PDF output | A |
| Command (new) | `holon publish-check <document>`: guard, internal-text overlap, endorsements | A |
| Engine | step `flows` in `process.js`, step `runs` in the run record, completion and parent refresh | B |
| Pages | sub-flows on the run page, the recipe on the About page | B |

## Hard Stops this needs a yes on

- **What sync puts into projects:** the new journey, one new skill, three changed skills, one new
  command and page changes. All of it reaches every project on its next update.
- **The data format (Part B only):** a new optional field on step records (`runs`), and `flows` in
  `process.js`. Both are additive, so existing projects need no rewriting and no migration entry.
  Part A adds no new kind of data.
- **The sensitive-information guard:** the publish check *adds* a rule before publication. It
  loosens nothing.
- **Messages for someone:** the invitation, reminders and the workshop invite go in the lead's name,
  as drafts unless their settings allow auto-send. Nothing about when sending is allowed changes.

`holon.py` stays the only writer of project data. The editor changes the report file, which is a
document file, not project data.

## Build plan

These would be tracker issues, worked in order. The first three make the pilot.

| # | Issue | Size | Needs |
|---|---|---|---|
| 1 | `state-of-the-nation` journey: process, templates (invitation, questions, report page with section ids and change highlights, exploration notes) and the steering skill | M | Hard Stop yes (sync) |
| 2 | Editorial workshop: `run-workshop` editorial mode (listen, edit, read back, change log, endorsement round and grid) | M | 1 |
| 3 | `answer-questionnaire` interviewer mode and the soft seal | S | |
| 4 | Publish: `doc-page` two-page PDF and `holon publish-check` | M | 1 |
| 5 | Steps that hold sub-flows: `flows` in process definitions, step `runs`, completion, parent refresh, with tests | M | Hard Stop yes (data format) |
| 6 | Sub-flows in the pages, and `plan-a-chapter` moved onto `flows` | S | 5 |

Before the pilot, issue 2 is rehearsed in a scratch project: a mock report, the editor taking spoken
remarks from several "people" and running the endorsement round. That is the part that has to work in
the room.

**Timing:** issues 1 to 4 take about two days of work, so a pilot team could run the cycle in the
week of 14 December and finish before Christmas. Issues 5 and 6 take about one to two days and can
follow straight after, or run in parallel because they touch different files.

## Open questions

- **The earlier report framework.** The thread builds on an earlier draft of the HTML report and the
  two-page layout. If it exists, the report template should start from it rather than from the
  sections above.
- **The pilot team**, and who hosts its workshop: Victor, or the team's own lead.
- **Where the public report lives once published**: the project's site, the Imagineering site, or
  both.

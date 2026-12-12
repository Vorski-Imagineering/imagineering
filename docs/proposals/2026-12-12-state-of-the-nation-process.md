# Spec: the State of the Nation process, and steps that hold sub-flows

*Status: spec, version 2. Nothing here is built yet. Written 12 December 2026 by Claude at Victor's
request, against the plugin at commit `140de19`. Version 1 (the proposal) was reviewed by Victor the
same day. This version takes in his review and adds the design and the build plan.*

Source: the ChatGPT thread "End of The Year Update plan" in The Coherence Company project, exported on
12 December 2026 (six messages). A local copy is in `docs/sources/` and isn't committed.

## What changed since version 1

Victor's review:

1. **Start with an invitation that celebrates the year.** The process is a way of wrapping up the year
   and building positive energy for the next one. It isn't another hard process.
2. **The editorial workshop works the way the Coherence Company workshop did.** One person shares their
   screen with the report on it. Everyone else speaks into their own AI, and what they say lands in the
   document live.
3. **Endorsement happens in the workshop**, not afterwards on each person's own time.
4. **No runs across projects.** Each team runs the process once, on its own, in its own project.
   (Version 1 meant one place where Victor could follow all six teams. That's not needed, so it's
   dropped.)
5. **Steps that hold sub-flows.** A step can be a collection of sub-flows. This is a general structure
   for processes with more than one stage.
6. **Spec it and build it quickly**, as the last thing designed and built this year.

## Part A: the State of the Nation process

### Why

Every Imagineering team tells the outside world, once a year, who it is, where it stands, where it is
heading and how others can take part. This should feel like a celebration of a year of hard work, not
a planning exercise. It produces a public report: an HTML page and a two-page PDF.

### Principles (from the thread)

- **Celebrate and articulate, don't plan.** Write down the thinking that already exists.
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

1. **What are we most excited about for 2027?**
2. **What would we love to have achieved by the end of 2027?** Three to five outcomes, and what would
   be visibly different.
3. **Who do we want to work with, and what value can we create together?**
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

The report's sections, each with a stable id that remarks point to:

1. Who we are and why it matters
2. 2026: what we built (the celebration)
3. Where we stand today: products, services, capabilities
4. 2027: what excites us
5. What we'd love to achieve
6. Who we work with, and the value we create
7. Join us: invitations to customers, partners, collaborators and future team members

The assistant also marks the three to five places in the draft where answers differed or were thin.
These shape the workshop's agenda. The lead checks the draft, and it goes to everyone a day or two
before the workshop.

### 4. The editorial workshop

The design is what worked in the Coherence Company workshop.

**Set-up.**

- **The host** shares their screen. On it is the report page, opened from their disk. It reloads every
  few seconds, as the workshop page does today. The host's AI is **the editor**: it is the only one
  that changes the report file.
- **Everyone else** has their own AI session open in the project and tells it they are joining the
  workshop (`join-workshop`). From then on, whatever they say to their AI about the report becomes a
  **remark**.
- Everyone is on the call too, talking normally. Remarks are for the words that should change the
  document. Discussion stays human.

**A remark** is one person's point on one section of the report. It is one of:

- a **correction**
- an **addition**
- a **suggested wording**
- a **concern**
- a **question**
- a **park** ("this is a real disagreement; set it aside")
- an **endorsement** (at the end)

The person's AI turns what they said into a remark and shows it back in one line ("Section 6,
addition: 'regional business networks, not just conferences'"). It records the remark with
`holon.py`, then commits and pushes it at once. Nobody waits for a turn, and nobody types unless they
want to.

**The editor's loop.** The host's AI runs a watcher, `holon watch <report id>`, in the background. It
pulls every few seconds and prints new remarks. For the section on screen, the editor works through
the remarks:

- It applies a correction or wording straight away.
- It merges additions into the text.
- When remarks conflict, it shows them side by side for the room to decide.
- It moves a park into the exploration notes.

It marks each remark **applied**, **merged**, **parked** or **declined (with why)**, so every person
sees what happened to theirs. Changed words are highlighted on the page until the next section.

Only the editor writes the report file. Everyone else adds records, and records merge one by one.
That avoids merge conflicts.

**Agenda** (60 to 75 minutes):

| Time | Section | Lens |
|---|---|---|
| 0 to 5 | Opening: what we did this year, in two minutes | celebration |
| 5 to 15 | 1 to 3: who we are, 2026, where we stand | **Recognition**: is this us? |
| 15 to 35 | 4 to 6: 2027, achievements, who we work with | **Enrichment**: what would make it richer or truer? |
| 35 to 45 | 7: join us | **Enrichment**: are the invitations specific and attractive? |
| 45 to 60 | the whole report | **Endorsement** round |
| 60 to 75 | buffer for what endorsement turns up | |

**Endorsement in the room.** The editor calls the round. Each person tells their AI "I endorse it",
or "I endorse it with this change", or "not section 5", and their AI records an endorsement remark.
The page shows a grid of people against sections that fills in live.

- If a section has an objection, the room rewords it there and then. If it can't be agreed, the
  section moves to the exploration notes.
- The five editorial tests are checked once, out loud: **clarity**, **credibility**, **direction**,
  **attractiveness**, **actionability**.
- When every present person has endorsed every remaining section, the editor marks the report
  **approved**.
- Anyone absent endorses afterwards with `my-part`, within 48 hours. If they say nothing, that is not
  agreement: the lead asks them once more, and publishes without their sign-off only if they say so.

**Fallback.** A member with no AI session just speaks, and the editor records the remark for them,
which is how `run-workshop` captures answers today.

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
| Remarks and endorsements | the team | `remark` (new) |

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
| Skill (new) | `join-workshop`: a member's side of a live editorial workshop (speak, get a remark, see what happened to it, endorse) | A |
| Skill (changed) | `run-workshop`: an **editorial mode**, where the editor loop works on a document and its remarks | A |
| Skill (changed) | `answer-questionnaire`: **interviewer mode** and the soft seal | A |
| Skill (changed) | `doc-page`: two-page PDF output | A |
| Type (new) | `remark`, with fields `on` (document id), `section`, `kind`, `text`, `wording`, `by`, `outcome`, `note` | A |
| Command (new) | `holon watch <document>`: pull and print new remarks (read-only) | A |
| Command (new) | `holon publish-check <document>`: guard, internal-text overlap, endorsements | A |
| Engine | step `flows` in `process.js`, step `runs` in the run record, completion and parent refresh | B |
| Pages | sub-flows on the run page, the recipe on the About page | B |

## Hard Stops this needs a yes on

- **What sync puts into projects:** the new journey, two new skills, three changed skills, two new
  commands and page changes. All of it reaches every project on its next update.
- **The data format:** a new record type (`remark`) and a new optional field on step records
  (`runs`). Both are additive, so existing projects need no rewriting and no migration entry. Part B
  also changes what `process.js` may contain.
- **The sensitive-information guard:** the publish check *adds* a rule before publication. It
  loosens nothing.
- **Messages for someone:** the invitation, reminders and the workshop invite go in the lead's name,
  as drafts unless their settings allow auto-send. Nothing about when sending is allowed changes.

`holon.py` stays the only writer. Members' AIs record remarks through it, and the editor changes the
report file, which is a document file, not project data.

## Build plan

These would be tracker issues, worked in order. The first four make the pilot.

| # | Issue | Size | Needs |
|---|---|---|---|
| 1 | `remark` type, `holon watch`, and remark outcomes in `holon.py`, with tests | M | Hard Stop yes (data format) |
| 2 | `state-of-the-nation` journey: process, templates (invitation, questions, report page, exploration notes) and the steering skill | M | Hard Stop yes (sync) |
| 3 | Editorial workshop: `run-workshop` editorial mode, `join-workshop`, the endorsement grid and change highlights on the report page | L | 1 |
| 4 | `answer-questionnaire` interviewer mode and the soft seal | S | |
| 5 | Publish: `doc-page` two-page PDF and `holon publish-check` | M | 1 |
| 6 | Steps that hold sub-flows: `flows` in process definitions, step `runs`, completion, parent refresh, with tests | M | Hard Stop yes (data format) |
| 7 | Sub-flows in the pages, and `plan-a-chapter` moved onto `flows` | S | 6 |

Before the pilot, issue 3 is tried for real in a scratch project with two sessions on one computer: a
host and a member, with remarks pushed and picked up live. That is the one part that has to work in
the room, and it is where a delay between a member's push and the editor's pull would show.

**Timing:** issues 1 to 5 take about two to three days of work, so a pilot team could run the cycle
in the week of 14 December and finish before Christmas. Issues 6 and 7 take about one to two days
and can follow straight after, or start in parallel because they touch different files.

## Open questions

- **The earlier report framework.** The thread builds on an earlier draft of the HTML report and the
  two-page layout. If it exists, the report template should start from it rather than from the
  sections above.
- **The pilot team**, and who hosts its workshop: Victor, or the team's own lead.
- **Where the public report lives once published**: the project's site, the Imagineering site, or
  both.

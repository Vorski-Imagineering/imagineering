<!--
  The State of the Nation workshop, as a workshop kind (the contract is processes/workshop/KINDS.md in the
  plugin). plan-workshop reads this before building the page; run-workshop follows its agenda.
-->

# Workshop kind: State of the Nation

The team meets for 45 to 75 minutes to go through everyone's answers question by question, then reviews
report v1 on screen in rounds of feedback until everyone can stand behind it. The report is written from the
discussion, never instead of it.

## Step

The journey's `workshop` step (named "Workshop"). The page is recorded on that step:
`--run <run id> --step workshop`. Its approval is recorded on the page's record (`approved`); the step itself
is given person by person, by each member's endorsement of the written report.

## Outcome

A direction for the report that everyone can endorse, with the places where we differ named and either
settled or set aside in the exploration notes. The room decides what the report says; publication still
needs each member's endorsement of the written report.

## Inputs

- **The questionnaire** and its five questions: `python3 .imagineering/holon status <run id> --json`, then
  `show <questionnaire id> --json` (its `questions`).
- **Everyone's answers**: the Reflect step's responses (`show <response id>`). Who hasn't answered speaks
  first in the room.
- **The baseline** (`<folder>/baseline.md`): the facts the year-in-short slide is built from.
- **The theme map** (`<folder>/theme-map.md`): where answers share and differ; it shapes each slide's
  analysis line.
- **Report v1** (`<folder>/report.html`) and the places marked to discuss in it and in the exploration
  notes. `python3 .imagineering/holon sotn-ready <run id>` says whether each is there. Without report v1 the
  review slide has nothing to show: write v1 first (step 3 of the `state-of-the-nation`
  skill), and say so to the lead before building the page.

## Questions

The five questions of the flow's questionnaire, **word for word** from its record, one slide each, in their
order. `workshop-ready` checks every one is on the page as recorded. A rewording is the lead's call and goes
into the questionnaire record first.

## Agenda

For three people, about 47 minutes; give each question about 8 minutes and keep the shares equal.

| Slide | Time | What it draws on | What the room does |
|---|---|---|---|
| Why we're here | 2 min | the framing | the brief read out: outcome, decide or inform, who's here, if we don't get there, constraints, out of scope today, roles |
| Our year in short | 2 min | the baseline | the arc in five or six lines, read out; no discussion |
| Question 1 to 5, one slide each | about 8 min each | the answers, the theme map | the written answers on the left; on the right the steps: one or two short questions for the report section it feeds, designed backwards from what that section needs, each asking one thing, never the written question again; before them the open discussion ("what you agree, what you differ, what comes to mind") only where those questions differ from the written one; those who haven't answered in writing speak first; for each step the host records, the assistant writes each person's words into their Said today slot and the agreed answer into the step, reads it back for a yes, and the host checks it off |
| Break | 10 to 15 min | today's slides, the answers log, the transcript | the room steps away; the assistant rewrites report v1 from the members' own words, the answers log (`<page>-answers.md`) and the transcript (`<page>-transcript.md`), with the agreed answers on the slides as the backbone (what to say and what to weigh) |
| Report v1, written in the break from these slides | 15 min | report v1, its to-discuss notes, today's slides | the report itself on the left, live in a frame (its own reload line removed); on the right the steps: read it quietly (about five minutes); feedback, round 1, "What must change?" in the speaking order, while the assistant changes the report as people speak; endorse, by name, "Ready to publish?". If anyone doesn't endorse yet, the assistant adds another feedback round step, live, until everyone does. Parked points sit at the bottom of this slide ("Nothing parked yet." until the room parks one) and are settled in its feedback round: into the report, or into the notes for later |
| Congratulations | last 5 min | the day | the celebration, never planning: the logo, a big "Congratulations", one line on what we achieved, one line of the team's own framing, What we built (filled from the day); no step and no checkbox, only celebration; arriving on it plays the celebration made for this workshop from the shared engine (its logo, its colours, a motif from its subject; `plan-workshop` writes it). No open-questions slide |

Out of scope, every time: planning. No roadmap, no KPIs, no budgets: when talk turns to structure, roles,
sales or money, point at the scope line and park it in the review slide's Parked points, to settle into the notes for the next chapter.

## Page

Held live in Claude (see `run-workshop`): the host serves the page with `holon workshop serve` and records each discussion.
`state-of-the-nation/workshop.html`, copied into the flow's folder as `<folder>/workshop.html`, beside the
report: `python3 .imagineering/holon template state-of-the-nation/workshop.html <folder>/workshop.html`.

## Readiness

- `python3 .imagineering/holon sotn-ready <run id>` the day before and an hour before: answers, the theme
  map, report v1, and the workshop page (recorded, approved, the five questions word for word, the theme
  linked, the shared design and live script linked, a Said today slot for each person and the steps on every question slide). It includes `workshop-ready`.
- **Missing answers.** The lead chooses, before the page is built, and the choice is recorded on the Reflect
  step (`step <run id> reflect --band finished --state "<the choice>" --why "<lead>'s call"`):
  **wait** (move the workshop); **interview them** before the day (the answer prompt, about 15 minutes);
  **they answer in the room** (they speak first on each question; their place on the slide says "to say in
  the room"); or **go on without them** (the report and the notes say whose view is missing).
- **The seal.** Written answers go on the slides only once everyone has given their own, or the lead lifts
  the seal for the room and it is recorded (`step <run id> workshop --state "readiness: seal lifted by
  <lead>" --why "..."`).

## Outputs

- **Answers given in the room** become that person's response on the Reflect step, read back to them and
  approved (`answer-questionnaire`, interviewer mode, from what they said).
- **The agreed changes** to the report: made in the report on its review slide or right after,
  each logged in the exploration notes' change log; real disagreements parked there under "For future
  exploration", each view by name.
- **Endorsement** is each member's yes, or their change, to the **written report**: `give <run id> workshop
  --person <id> --note "endorsed"` (or `"endorsed with a change: <section>, <what>"`). In the room it counts
  only when the report with today's changes is the page on screen; "I'm good" to a direction is "agreed the
  direction", never "endorsed".

## After

The lead's assistant writes the room's changes into the report (v2) the same day, and the lead checks it.
Each member who hasn't endorsed the written report does it by a date the lead sets, with `my-part`, which
hands them to `run-workshop`'s "Endorsing afterwards". Then step 5 of the `state-of-the-nation` skill:
publish. The workshop is written up only in the exploration notes (the change log and what was parked).

## Example

`state-of-the-nation/workshop-example.html`: the page of a State of the Nation workshop as it stood at the
end of the day (a made-up team; the shape is the one that ran well on 15 and 16 December 2026). Read it
before building, and say in a line what you took from it.

What those runs taught, kept in this kind:

- The first page was built in five minutes with no framing, walkthrough or approval, and had its own wording
  of four questions: build from the record, walk it through, get it approved the evening before.
- One discussion per step, and short questions that each ask one thing, so nobody rambles; tag each answer
  "Written (date)" or "Said today".
- Design the short questions backwards from the report: for each slide, what its section needs that the
  answers and the talk won't give. Walk the lead through them one slide at a time, in chat. No ranking or
  superlatives ("proudest", "most important"), and never the written question again: "Which bigger stories
  are we part of?" became "Which story do we tell in the report?".
- The open prompt only where it adds something: where the short questions restate the written one, drop it.
- Questions, then a break in which the assistant writes the report, then the report on screen to review.
- A celebration ends on celebration: no step, no checkbox, no planning on the last slide.
- The lead found every real problem walking through the page slide by slide, served as the room
  would see it, the evening before: small grey questions, a pointless slide, a report slide without the report, planning at
  the end. Whatever slide nobody can explain is cut.
- A page that reloads itself flickers and loses the place: serve it with `holon workshop serve`, which pushes each change.
- The facilitator's notes on the shared screen confuse the room: keep them in comments.
- Show a two-line gist on screen and fold the full answer; each member approves their own gist.
- The agenda drifted into planning: keep the scope line on the first slide and point at it.
- "I'm good" is not endorsement. Endorsement is a yes to the written report.
- An assistant that followed only the journey's own skill wrote the final report instead of preparing the
  workshop. The report comes after the discussion: prepare the page with `plan-workshop` first.

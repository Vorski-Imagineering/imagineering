<!--
  The general workshop kind: a workshop that stands on its own (the Workshop journey). The contract is
  processes/workshop/KINDS.md in the plugin. A journey with a workshop of its own ships its own kind.
-->

# Workshop kind: general

Two or a few people work through questions together, live, on one page shown on screen. Used for a plan to
shape or a choice to make, when the questions need each other's answers.

## Step

The Workshop journey's `prepare` step: the page is recorded on it (`--run <run id> --step prepare`), and the
approval both sets the page's `approved` and gives `prepare`. `run-workshop` then gives `hold`, and
`write-up-workshop` gives `write-up`.

## Outcome

Whatever the framing settles, in one sentence: a direction agreed, a choice made, or a shape for someone else
to decide on.

## Inputs

The flow and its parent (`python3 .imagineering/holon status <run id> --json`): the agenda, the summaries,
decisions and to-dos the workshop rests on, and a questionnaire's answers if one came first. Earlier
workshops' write-ups (`find --type summary --text workshop`) for their "What we'd do differently".

## Questions

From the questionnaire record word for word when there is one, else from the agenda, else shaped with the
person around what they are trying to make happen ("What is the minimum viable X we need to make the plan
discussed so far possible?"). One question per slide.

## Agenda

| Slide | Time | What the room does |
|---|---|---|
| Why we're here | 2 min | the brief read out, with the workshop's length (30, 45, 60 or 90 minutes) |
| One slide per question | an equal share each | the written answers on the left; on the right the steps: one or two short questions that each ask one thing, designed backwards from what the workshop must produce, with the open discussion first only where they differ from the written question; for each, the host records the talk, the assistant writes each person's words into their Said today slot and the agreed answer into the step, reads it back for a yes, and the host checks it off |
| Key points | last 10 min | built slide by slide during the workshop: three things clearly agreed and three important open questions, then the to-dos and what else was noted, each with its type; read back and confirmed |
| Open questions | | only what the room put there |

## Page

Held live in Claude (see `run-workshop`): the host serves the page with `holon workshop serve` and records each discussion.
`workshop/workshop.html`, copied into the flow's folder as `<folder>/<slug>.html`:
`python3 .imagineering/holon template workshop/workshop.html <folder>/<slug>.html`.

## Readiness

`python3 .imagineering/holon workshop-ready <run id>` the day before and an hour before. If the workshop
builds on answers given beforehand, list who has answered; the lead chooses for anyone who hasn't (wait, an
interview that day, or go ahead and say whose view is missing), recorded on the `prepare` step.

## Outputs

Answers, the Key points and open questions on the page; "agreed the direction" for what the room agrees; then
`write-up-workshop` records the summary, led by the key points, and the decisions and to-dos, each confirmed
with its people. Only what the room weighed is a decision; an announcement or wording to polish is recorded
as what it is.

## After

`write-up-workshop`, with its "What we'd do differently", which the next workshop's framing reads.

## Example

`state-of-the-nation/workshop-example.html`: a workshop on a team's written answers, the shape that ran best
so far. Take its brief, its question slides (written answers, Said today, the steps and their answers) and its readback; leave out what belongs to State of the
Nation (the year in short, the report and its endorsement).

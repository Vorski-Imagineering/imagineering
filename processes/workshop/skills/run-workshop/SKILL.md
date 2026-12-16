---
name: run-workshop
description: Hold a workshop live in Claude on its approved page - the host shares the page and records each slide's talk, and the assistant writes what each person said onto the slide, then what the room agrees and where it differs, reads it back for a yes and collects what is still open; review a written document on screen in rounds until everyone endorses it, where the agenda says so. Reached through plan-workshop, which every workshop starts from. Use on the day of any workshop (the Workshop journey's "Hold the workshop", the State of the Nation workshop), or when someone says "start the workshop", "ask us each question and capture our answers", "start at slide 1", "endorse the report".
---

# Run the workshop

Every workshop is prepared with `plan-workshop` from its journey's **kind**, and this skill holds it. If
someone asks to run a workshop that hasn't been through `plan-workshop`, go there first.

## Before it starts

`python3 .imagineering/holon workshop-ready <run id>` (and the kind's own check, such as
`python3 .imagineering/holon sotn-ready <run id>`). **Don't start on a page that isn't approved.** If it
isn't, say so, and go back to `plan-workshop` with the lead: the walkthrough and the approval, one yes per
item, take ten minutes and are recorded like any other approval. There is no starting without it. Fix
anything else the check lists before the room sees the page.

Read the kind (`python3 .imagineering/holon template <journey>/workshop-kind.md`): its agenda is the order of
the day, and its outputs say what is recorded where. The page is the workshop record's first file. Open it
where everyone can see it, read the brief on slide 1 aloud, including the **scope line** and who holds which
**role**.

## How it runs: live in Claude

This is how every question workshop runs, the State of the Nation's included, unless the kind says otherwise.

- **Serve the page over http** from the repository's root, so edits show without a reload: start
  `python3 -m http.server 8765 --bind 127.0.0.1` in **a terminal tab the host keeps open** for the whole
  workshop (an app's preview server can stop when its browser pane resets, and the page vanishes), and give
  the host the localhost address, `http://127.0.0.1:8765/<page path>`, never the file path. The host shares that page on screen and everyone talks on the call.
  Every 2 seconds the page swaps in the slides and styles that changed in the file, with no reload: nothing
  flickers, the place on the slide stays, and the steps checked off stay checked. Opened as a file, the page
  shows but doesn't update.
- **For each discussion, the host presses record in Claude.** When the talk ends, the recording arrives in
  the chat as the host's message: what everyone said, in one transcript. That is your material.
- **You write it onto the page**, on the current slide only, and leave earlier slides as they were.
- **The host checks the steps off** on screen, with the round button on each step. The first step not done
  is highlighted as the current one; the page does that itself, so never set `is-current` or `is-done` in
  the file. What's checked off is kept **in that browser** only: tell the host to run the workshop from the
  browser they will present from.
- **Nothing on screen is for the facilitator alone.** Your notes stay in the page's comments and in chat.

## Question slides

Each question slide has one heading, the question we answered ("We answered: ..."). On the left, everyone's
written answer, each with a **Said today** slot under it. On the right, in a panel that stays in view, the
**steps**: one or two short questions that each ask one thing (for State of the Nation, what the report
section needs), and before them the open discussion ("Discuss what you agree, what you differ, what comes to
mind.") only where the slide has one: where the short questions restate the written question, answering
them with everyone's answers on screen is the discussion. Each step shows its icon (a question mark, with a badge for its kind: discuss, report or
decide), the speaking order, and an answer slot that stays hidden until you write in it.

For each step:

1. **Open it.** Move the page to the slide (its `#id`). Say the step's question in chat and, if voice is
   wanted, read it aloud by playing it yourself (on macOS, `say`); stop speaking when asked. Name who speaks
   first. Then the host records.
2. **Write what each person said** (on the first step). When the recording arrives, write each
   person's words into their own Said today slot, `<div class="ws-said" data-said="<their id>">`, by name and
   in their words: `<span class="ws-source">Said today</span>` and a gist of two lines, the full words folded
   in `<details>` when they are long. Never into the written answer: what was written and what was said stay
   apart. If you can't tell who said what, ask the host before writing it. When talk drifts into what the
   scope line puts out of scope, point at it and park the point: on the open-questions slide, or, where the workshop
   reviews a document, in the review slide's Parked points (`<ul class="ws-parked-list">`).
3. **Write the agreed answer** into the step's slot, `<div class="ws-a">`: on the open discussion, where
   they agree and where they differ (by name); on a short question, the answer the room gives, in a line or
   two. It appears on screen at the next swap.
4. **Read it back** in chat and ask "do we agree that ...?". Agreement is theirs to confirm, with a clear
   yes: "I'm good" is not one. Change the slot to what the room corrects. Record it as "agreed the
   direction", never as "endorsed" (endorsement is a yes to a written document).
5. **The host checks the step off**, and the next one lights up. Go on to it.
6. **Collect** unresolved questions where the kind parks them (the open-questions slide, or the review
   slide's Parked points), each with the slide it came from; remove any now answered.
7. When the slide's steps are done, **wait for "next"**.

**Keep the last 10 minutes** for the readback slide ("What we agreed", or the kind's own ending, such as
the State of the Nation's review and endorsement): watch the time, and when it comes,
move there even if a slide is unfinished (note it as open). Type each direction agreed, decision and to-do
onto its card in the room, read each back, and get the room's yes; say who owns each to-do.

Variations, when the group asks or the slide calls for it:

- **Recommendation first** (for example who or which agents are needed): you propose from what you have heard, then one feedback round.
- **Short on time:** after the open discussion, take only the short question that matters most, and say in its slot what was cut short.
- **A side conversation** interrupts a slide: return to the slide you were on.
- **A shared document** arrives: read it before writing the agreed answer and link it from the slide.
- **Already covered:** use the earlier answer and ask only what is still unanswered.

## Reviewing a document, in rounds, until we agree

Wherever a workshop produces a written document (the State of the Nation's report), after the question
slides and **a break**, never in their place. In the break, write the document from the slides (for the State
of the Nation, report v1 from the agreed answers), so the review slide shows what the room just said. The **review slide** shows the document itself on the left, live in a
frame, and on the right the steps: **Read** (quietly, about five minutes), **Feedback, round 1** ("What must
change?", in the speaking order) and **Endorse** ("Ready to publish?"). The
workshop page checks the document every 2 seconds and, when it changes, reloads only the frame and keeps its
place; so the document must have no reload line of its own (it would flicker in the frame). Everyone talks
on the call, and whatever is meant for the document is said to the host's assistant: you. You are **the editor**, the only one who changes the
document. Discussion stays human; you take the words that should change the page. Read the editor prompt if
the journey has one (for State of the Nation, `python3 .imagineering/holon template
state-of-the-nation/prompts.md`, "Editor"). Ask everyone to start with their name when they speak to you
("Ana: in section 4..."), unless you can tell who it is. Keep to the slide's time box; what doesn't fit is
written into the document after the workshop, from the change log.

For each section the room takes up:

1. **Put it on screen.** Set `data-focus` on the document's `<main>` to the section's id; the frame scrolls
   there when it reloads. Remove the `changed` highlights from the section before. Read out the lens, and the place marked
   to discuss in this section, if there is one.
2. **Listen.** Turn each point meant for the page into one of: a **correction**, an **addition**, a
   **suggested wording**, a **concern**, a **question**, or a **park** ("this is a real disagreement; set it
   aside"). Say it back in one line: "Section 5, addition from Ana: regional business networks, not just
   conferences." Nobody waits for a turn.
3. **Edit.** Apply a correction or a wording at once. Merge an addition into the text rather than tacking it
   on. Wrap what changed in `<mark class="changed">` (or add `changed` to the element) so the room sees it in
   the frame within seconds. Answer a question from the records if you can; otherwise it is a concern for the room.
4. **Two people want different things:** put both versions side by side in the section,
   `<div class="workshop-only versions"><div><span class="who">Ana</span>...</div><div><span class="who">Ben</span>...</div></div>`,
   and let the room choose. Then replace the pair with the choice.
5. **A real disagreement:** park it. Move the passage out of the document into the exploration notes under
   "For future exploration", with each view by name in the speaker's words, and say where it came from. Don't
   let it take over the workshop. Coherence is not unanimity.
6. **Keep the change log** in the exploration notes' "Workshop change log": time, section, who, what changed,
   and the outcome: **applied**, **merged**, **parked**, or **declined** with why. Describe the change; don't
   paste the new wording into the log.
7. **Read back** the changed section in a few lines, and what was parked. Remove the section's
   `to-discuss` note once the room has dealt with it. Write what changed, in a line, into the feedback
   step's slot on the review slide.

**Parked points**, at the bottom of the review slide, are settled in the feedback round: each goes into the
document or into the notes for later; say which, and strike it from the list once it's settled.

**Rounds until we agree.** When the feedback is in, the host checks the round off and the endorsement step
lights up. If anyone doesn't endorse yet, add another step on the review slide, live, before the
endorsement step: "Feedback, round 2", "What must still change?", the same speaking order, an empty slot. The
host checks it off when it's done, and you ask for endorsement again. Edit only the review slide's steps:
the page swaps in the steps and leaves the frame alone.

Keep to the document's level: ambitions, not promises; no plans or KPIs creeping in. Seek an explicit yes
before anything is recorded as agreed.

## The endorsement round

Where the kind's agenda ends with one. Endorsement is a yes to a **written document**: call it by name, one
person at a time, on the document **as it stands on
screen**, with the day's changes in it: "Ready to publish?" Each says "I endorse it",
"I endorse it with this change", or "not section 4, because...". "I'm good" or a nod is not endorsement: ask
again for the words. If the document on screen doesn't yet have the day's changes, what the room gives is
"agreed the direction", and endorsement follows on the revised document by a date the lead sets. The host
records the round like any step: write each answer, by name, into the endorsement step's slot on the review
slide; where the document has an endorsement grid, fill their row: in each
section's cell `data-endorse="yes"`, `"change"`, `"no"`, or `"parked"` when the section has moved to the
notes. Record each endorsement on the flow at once, in their words, on the step the kind names (for State of
the Nation, `workshop`):

```bash
python3 .imagineering/holon give <run id> workshop --person <id> --note "endorsed" --why "endorsed in the workshop"
python3 .imagineering/holon give <run id> workshop --person <id> --note "endorsed with a change: <section>, <what>" --why "..."
```

Giving the step means "endorsed": a part given is a part done. So an objection is **not** given.

- **An objection** to a section ("not section 5"): mark their cell `no`, log it in the change log, and the
  room rewords the section there and then. Ask them again, and give their part when they endorse. If it
  can't be agreed, the section moves to the exploration notes, its cells become `parked`, and endorsement is
  of what remains. If they won't endorse at all, give nothing: their part stays owed, and the lead decides.
- **The editorial tests**, where the journey has them (State of the Nation's five: clarity, credibility,
  direction, attractiveness, actionability), checked once, out loud, as the round closes. Mark each on the
  page (`data-passed="yes"`).
- **Endorsed** when every person present has endorsed every remaining section: say so, and set the
  document's state: `python3 .imagineering/holon set <document id> state="endorsed in the workshop" --why "every member present endorsed it"`.
- **Someone without their voice heard:** ask them by name and record their own answer. Never record an
  endorsement nobody gave. Silence is not agreement.

## The celebration

A closing or celebratory workshop ends on celebration, never planning. On its last slide, write into What we
built what the day showed we built, in a line or two, and read out the line on what we achieved and the
team's own framing. There is no step and nothing to check: the question of publishing was the review slide's
last, "Ready to publish?". Arriving on the slide sets off a short burst of confetti (none for anyone whose
system asks for less motion); a project may add its own animation. Don't open new topics here: anything
still open is already in the review slide's Parked points, settled there or into the notes.

## When the last slide is done

1. Stop the http server. Remove the live-edit script at the end of the workshop page (the
   `<script data-workshop-live>` and its comment) and
   set a document's `data-focus=""`. Leave a document's endorsement grid and other `workshop-only` parts: they come
   off when it is published. Pass each page through the guard:
   `python3 .imagineering/holon guard scan-text < <page>`, and remove contact details and anything else it
   flags.
2. Record what the kind's **Outputs** say. For the Workshop journey, who took part:
   `python3 .imagineering/holon give <run id> hold --person <id> --why "took part in the workshop"` for each.
   For State of the Nation, answers given in the room become those people's responses (read back to them
   and approved), and each endorsement is on the `workshop` step.
3. Commit, push on the host's yes so the absent can see it, say who still owes an endorsement, and go on to
   the kind's **After** (for the Workshop journey, offer `write-up-workshop` now).

## Endorsing afterwards

For someone who didn't endorse the written document in the room (`my-part` hands them here, through
`plan-workshop`). Show them the document, the change log
in the exploration notes, and what was parked. Go through it section by section as far as they want. When
they endorse, record it on the `workshop` step with `give <run id> workshop --person <them> --note
"endorsed"` (or "endorsed with a change: <section>, <what>"). Leave the page alone: the flow's record is what
counts now, and the grid comes off at publication. A change they ask for isn't made here, and an objection
isn't given: they tell the lead, and their part stays owed until
the lead and they settle it. Commit, and push on their yes.

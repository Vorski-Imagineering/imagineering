---
name: run-workshop
description: Hold a workshop live on its approved page - ask each question, capture everyone's answer on the page, analyse, follow up, read back and collect what is still open; change a written document on screen where the agenda says so, and close with an endorsement round when it does. Reached through plan-workshop, which every workshop starts from. Use on the day of any workshop (the Workshop journey's "Hold the workshop", the State of the Nation workshop), or when someone says "start the workshop", "ask us each question and capture our answers", "start at slide 1", "endorse the report".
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

## Question rounds

For each slide:

1. **Ask.** Read the slide's **round line** first, so the room knows what the round is for. Show the question in chat and, if voice is wanted, read it aloud by playing it yourself (on macOS, `say`). Name who goes first. Stop speaking when asked.
2. **Capture.** Write each answer into that person's place, in their words, tagged `Said today`, as a
   two-line gist with the full words folded in `<details>`. Keep written answers (`Written (date)`) apart from
   what's said. Set the speaker timer. When talk drifts into what the scope line puts out of scope, point
   at it and park the point on the open-questions slide.
3. **Analyse.** Once all are in: what they share, where they differ (by name), what to resolve. One or two neutral follow-ups. On a specialist slide, apply its brief.
4. **Second round**, in the order shown.
5. **Read back** what was heard and what remains open. Agreement is theirs to confirm, with a clear yes:
   "I'm good" is not one, so ask "do we agree that ...?" and record it as "agreed the direction", never as
   "endorsed" (endorsement is a yes to a written document).
6. **Collect** unresolved questions on the last slide, each with the slide it came from; remove any now answered.
7. **Wait for "next".**

**Keep the last 10 minutes** for the readback slide ("What we agreed", or the kind's own last slide, such
as the State of the Nation's endorsement round): watch the time, and when it comes,
move there even if a slide is unfinished (note it as open). Type each direction agreed, decision and to-do
onto its card in the room, read each back, and get the room's yes; say who owns each to-do.

The page reloads every few seconds, so edit the file and it appears on screen. Keep each edit to the current slide and leave earlier answers as they were.

Variations, when the group asks or the slide calls for it:

- **Recommendation first** (for example who or which agents are needed): you propose from what you have heard, then one feedback round.
- **Short on time:** skip the second round, go to readback, and note the skip on the slide.
- **A side conversation** interrupts a slide: return to the round you were on.
- **A shared document** arrives: read it before the analysis and link it from the slide.
- **Already covered:** use the earlier answer and ask only what is still unanswered.

## Changing a document on screen

Only where the kind's agenda has a slide for it, such as the State of the Nation's "Where report v1 stands":
the room changes a written document together, after the question rounds, never in their place. The host
shares their screen with the document, opened from disk. Everyone talks on the call, and whatever is meant
for the document is said to the host's assistant: you. You are **the editor**, the only one who changes the
document. Discussion stays human; you take the words that should change the page. Read the editor prompt if
the journey has one (for State of the Nation, `python3 .imagineering/holon template
state-of-the-nation/prompts.md`, "Editor"). Ask everyone to start with their name when they speak to you
("Ana: in section 4..."), unless you can tell who it is. Keep to the slide's time box; what doesn't fit is
written into the document after the workshop, from the change log.

For each section the room takes up:

1. **Put it on screen.** Set `data-focus` on `<main>` to the section's id; the page scrolls there on its next
   reload. Remove the `changed` highlights from the section before. Read out the lens, and the place marked
   to discuss in this section, if there is one.
2. **Listen.** Turn each point meant for the page into one of: a **correction**, an **addition**, a
   **suggested wording**, a **concern**, a **question**, or a **park** ("this is a real disagreement; set it
   aside"). Say it back in one line: "Section 5, addition from Ana: regional business networks, not just
   conferences." Nobody waits for a turn.
3. **Edit.** Apply a correction or a wording at once. Merge an addition into the text rather than tacking it
   on. Wrap what changed in `<mark class="changed">` (or add `changed` to the element) so the room sees it on
   the next reload. Answer a question from the records if you can; otherwise it is a concern for the room.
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
   `to-discuss` note once the room has dealt with it. Wait for "next".

Keep to the document's level: ambitions, not promises; no plans or KPIs creeping in. Seek an explicit yes
before anything is recorded as agreed.

## The endorsement round

Where the kind's agenda ends with one. Endorsement is a yes to a **written document**: call it by name, one
person at a time, on the document **as it stands on
screen**, with the day's changes in it: "Do you endorse the report as it is now?" Each says "I endorse it",
"I endorse it with this change", or "not section 4, because...". "I'm good" or a nod is not endorsement: ask
again for the words. If the document on screen doesn't yet have the day's changes, what the room gives is
"agreed the direction", and endorsement follows on the revised document by a date the lead sets. Type each
answer onto the endorsement slide; where the document has an endorsement grid, fill their row: in each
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

## When the last slide is done

1. Remove the reload line at the end of the workshop page, and of any document changed on screen, and set a
   document's `data-focus=""`. Leave a document's endorsement grid and other `workshop-only` parts: they come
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

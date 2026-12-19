# Workshop kinds: what a journey supplies

Every workshop is prepared with `plan-workshop` and held with `run-workshop`. Those two skills stay the same
for every workshop. What differs from one workshop to the next (State of the Nation, planning a chapter, a
design session, a retro, a decision, a client workshop) is its **kind**, and the journey that holds the
workshop supplies it.

A journey with a workshop step hands that step to `plan-workshop`, never straight to `run-workshop`.
`plan-workshop` reads the kind, builds the page from it, walks the lead through it and gets it approved;
`run-workshop` refuses to start on a page nobody approved.

## Where a kind lives

One file per journey: `processes/<journey>/templates/workshop-kind.md`. An assistant in a project reads it
with `python3 .imagineering/holon template <journey>/workshop-kind.md`. A project can override it with its own
copy in `.imagineering/project/processes/<journey>/templates/`, like any template.

The Workshop journey's own kind (`workshop/workshop-kind.md`) is the general one, for a workshop that stands
on its own.

## What a kind must give

A kind file has these sections, with these headings, in this order. `tests/test_workshop_journey.py` checks
every journey with a workshop step ships one, with every section filled and every file it names present.

1. **`## Step`**: which step of the journey the workshop is: its id, the step the page is recorded on, and
   whether the approval also gives a step (the Workshop journey's `prepare`) or is recorded on the page's
   record only.
2. **`## Outcome`**: what the room leaves with, in one line, and whether it decides or informs. The lead
   still confirms it in the framing.
3. **`## Inputs`**: what the page is built from, with the command to find each: the questionnaire and the
   answers, the documents, the records. Say which inputs must exist before the page can be built, and what
   to do when they don't.
4. **`## Questions`**: where the questions come from (word for word, from which record) and how many. A
   rewording needs the lead's yes.
5. **`## Agenda`**: the slides in order, with their time boxes, and for each slide what it draws on and what
   the room does there. The workshop is 30, 45, 60 or 90 minutes. The last 10 minutes are the readback (Key points: three
   things clearly agreed and three important open questions, built during the workshop); a closing or
   celebratory workshop ends on
   the celebration slide instead (see the gates).
6. **`## Page`**: the page template to copy (`<journey>/<file>.html`, or `workshop/workshop.html`) and the
   file name it gets in the flow's folder.
7. **`## Readiness`**: the check to run the day before and an hour before (always `holon workshop-ready`,
   plus the journey's own if it has one), who must have answered, and the lead's choices when someone
   hasn't.
8. **`## Outputs`**: what is recorded, on which step, when it ends: answers given in the room, the agreed
   direction, decisions, to-dos, endorsements. Say what counts as agreement and what counts as endorsement.
9. **`## After`**: what follows the workshop, and who does it.
10. **`## Example`**: a worked example page that ran well (`<journey>/<file>.html`), and the lessons from
    the runs behind it. The assistant reads the example before building and says in a line what it took
    from it.

## The gates every kind keeps

These come from the workshops that went wrong. No kind may drop them.

- **Say what you'll build before building it.** Before writing a page, a report or anything else that takes
  more than a few minutes, the assistant says in three to five lines what it is about to make (which kind,
  the slides in order, what each draws on, where the file goes) and waits for the lead's yes. On 16 December
  2026 an assistant spent an evening writing a final report when the lead wanted a workshop page: one line
  would have caught it.
- **The lead reviews the page the evening before** at the latest, never on the day: slide by slide, at the
  address `holon workshop serve` prints (served since the page was filled, never the file by `file://`),
  shown to them in the assistant's own browser pane where the app has one, as the room will see it; the lead says what each slide is for, and anything nobody can explain
  is cut. Then the approval, one yes per item.
- **No approval, no workshop.** `run-workshop` runs `holon workshop-ready <run id>` first and stops if the
  page isn't approved.
- **Held live in Claude**, unless the kind says otherwise: the host serves the page with `holon workshop serve`
  and records each discussion in Claude; the assistant puts each person's words into their Said today slot
  and a proposed answer into the step with `holon workshop`, and asks for everyone's yes on screen; the
  host checks the step off. So every question
  slide has "We answered: <question>" as its one heading, the written answers on the left with a Said today
  slot each, and on the right the steps to check off: one or two short questions that each ask one thing,
  designed backwards from what the output needs (the open discussion first only where they differ from the
  written question), each step with its icon, speaking order and answer slot. The server pushes
  each change to the page with no reload, the page takes its design from the shared viewer files, and nothing on screen is for the facilitator alone (notes go in comments). The
  structure is the plugin's; the look is the project's theme. On 16 December 2026 an assistant built a page
  with none of this, and the workshop could not be held as Victor holds them. `workshop-ready` checks the
  slots, the steps, the shared design and live script, the speaking order and that each slide fits the screen.
- **Document mode, where a slide rests on a big chunk of text** (a proposal, personas, a brief the room
  judges, not written answers): the slide uses the review layout, the document on the left as a page made
  with `holon doc-page` from its `.md` beside the workshop page (never the raw `.md`), the decide steps on the
  right with each person's Said today card under them, and the reading in the round instruction
  (`ws-round`). Every such slide ends in a reflection, a choice or a priority taken from the document, carried
  into the later slides it feeds (its steps' `data-feeds`; those slides show it in their `ws-carried` box);
  never a clean read-through, never more than three findings before the room gives feedback, and never
  "what's wrong?" of research the room can't check. The document reads well on a screen: bullets, tables for numbers, and a line per
  section on how solid it is and which slide it feeds. `plan-workshop` says how to build it; `run-workshop` how the document changes during the feedback. From the Fractal
  marketing workshop, 17 December 2026.
- **A celebration ends on celebration, never planning.** A closing or celebratory workshop (the State of
  the Nation's) ends on the celebration slide: the logo, "Congratulations", one line on what was achieved,
  one of the team's own framing, What we built, and no step to check (publishing is asked on the review
  slide, "Ready to publish?"). Its celebration is made for each workshop from the shared engine
  (`celebrate-engine.js`): its logo, its colours, and a motif from its subject, a few lines of choices in its own
  `celebrate.js`, never a copy of another workshop's. No open-questions slide and no
  planning at the end; points parked during the day sit at the bottom of the review slide and are settled
  in its feedback round. Victor, 16 December 2026: "The last slide should be congratulations, celebrate,
  let's publish."
- **Questions word for word**, from the record. `workshop-ready` compares them.
- **The page takes the project's look**: it links the project's theme through `holon template`, and nothing
  of the template's own guidance shows on the page.
- **Agreement and endorsement are different words.** The room agrees a direction; endorsement is each
  person's yes to a written document.

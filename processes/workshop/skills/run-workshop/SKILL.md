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
Learned on 17 December 2026: a question asked only in chat is lost, and three of ten proposals dropped out
that way. **Everything the room reads and reacts to is on the screen**, and the chat is only for the host.

- **Serve the page with the workshop server**, in **a terminal tab the host keeps open** for the whole
  workshop: `python3 .imagineering/holon workshop serve <run id>`. It prints the address to share,
  `http://localhost:8765/<page path>`, never the file path. The host shares that page on screen and
  everyone talks on the call. Every change you make shows on it within a second, pushed by the server:
  nothing reloads, nothing polls, the place on the slide stays.
  **Show the host that address yourself**, in your own browser pane where the app has one (in the Claude
  desktop app, `preview_start` with the served `url`, and bring the pane forward), closing any tab that
  shows the file; only where there is no pane, in their own browser. Don't send it off with `open` and
  assume they saw it: confirm it is on their screen, styled and live. Never look at the page by `file://`
  or in a file preview, where the theme and scripts don't load and it looks broken when it isn't.
  The page opens in presenter mode: no menu or footer, large text, one slide per screen, moved with the
  arrow keys or PgUp/PgDn; a small "Live · updated hh:mm" mark shows the room that it is live. Add `?doc` to
  its address for the record layout (every slide in turn, as a page). A person who hasn't spoken yet shows
  **Up next** in their Said today slot; **No answer** appears only once the workshop is closed. Say each
  round aloud as its instruction line on the slide reads.
- **You change the screen only with `holon workshop`**, never by editing the page. The page's HTML holds
  what is fixed (the slides, the questions, the written answers); what happens in the room goes into the
  workshop's state beside it, through these commands, each logged with its time:

  | In the room | The command |
  | --- | --- |
  | someone spoke | `workshop say <run id> --person <id> --gist "<two lines, their words>" --full "<their words>"` |
  | a proposed answer, for a yes | `workshop propose <run id> "<the answer>" --step <n>` |
  | everyone said yes | `workshop agree <run id> --step <n> --by <id>,<id>` |
  | no agreement | `workshop left-open <run id> --step <n> "<where they differ, by name>"` |
  | a question you put to the room | `workshop ask <run id> "<question>"`, then `workshop answer <run id> "<answer>" --question q1` |
  | off the topic or out of scope | `workshop park <run id> "<the point>"` |
  | the readback, slide by slide | `workshop readback <run id> "<one claim>" --card agreed\|open\|todos\|more --type <type>` |
  | you need the host (who said that? which slide?) | `workshop notice <run id> "<one line>"`; with no text it goes |

  They act on the slide on screen unless you give `--slide`. `agree` is refused while anyone's yes is
  missing: ask them by name.
- **For each discussion, the host presses record in Claude.** When the talk ends, the recording arrives in
  the chat as the host's message: what everyone said, in one transcript. That is your material.
- **Keep the transcript, word for word, from the first recording.** Append each recording's transcript, as
  it arrived, to `<page>-transcript.md` beside the page, under a heading naming the slide and the time
  (`## <slide title>, <HH:MM>`). Never shorten or tidy it: the document written in the break and after the
  workshop takes its wording from it, and a gist of a gist loses the room's strongest lines.
- **The host checks the steps off** on screen, with the round button on each step, and **a check means
  everyone has agreed**: a proposal checked off is recorded as agreed by everyone on the slide, and checked
  back it is proposed again. An agreed step or one left open is checked off by itself.
- **The chat is silent during the workshop.** The host looks at one place, the page (Victor, 18 December
  2026). Every question for the room is a `workshop ask` on the slide; anything you need from the host is a
  `workshop notice`, which shows on the page until the host clicks it away. Your chat reply to each recording
  is one line ("On screen."): never a question, a reading back, a choice or a suggestion the host has to find
  in the chat.
- **A slide whose document is behind says so.** When an answer is agreed, every later slide its `data-feeds`
  names whose frame shows a document older than that agreement shows "Updating from: ..." on screen, and
  `workshop state` lists it under `stale`. Rewrite that document's `.md` and rerun `doc-page` **before the
  room reaches the slide**: the strip goes when the document is newer than the answer. Never let the room
  read a document it has already changed (on 18 December the outreach plan still had five personas after the
  room chose three). The first step not done is highlighted as the current one; the page
  does that itself, so never set `is-current` or `is-done` in the file.
- **Nothing on screen is for the facilitator alone.** Your notes stay in the page's comments and in chat.
- **Speaking order is on each step.** Whoever hasn't answered in writing speaks first, and the others'
  written answers stay hidden on screen until they have spoken; with everyone written, who opens changes
  from slide to slide. As each person speaks, their name in the order gets a tick and the next lights up.
  Name who speaks first, from the screen; never invite the same person first every time.
- **Give people time to think.** A proposal on screen waits for them: read it out, then let the room read it.

## Question slides

Each question slide has one heading, the question we answered ("We answered: ..."). On the left, everyone's
written answer, each with a **Said today** slot under it. On the right, in a panel that stays in view, the
**steps**: one or two short questions that each ask one thing (for State of the Nation, what the report
section needs), and before them the open discussion ("Discuss what you agree, what you differ, what comes to
mind.") only where the slide has one: where the short questions restate the written question, answering
them with everyone's answers on screen is the discussion. Each step shows its icon (a question mark, with a badge for its kind: discuss, report or
decide), the speaking order, and an answer slot that stays hidden until a proposal is put in it.

For each step:

1. **Open it.** The host moves to the slide; the step's question is on screen. If voice is wanted, read it
   aloud by playing it yourself (on macOS, `say`); stop speaking when asked. Nothing goes in the chat. Name who speaks first, as
   the screen shows. Then the host records.
2. **Put what each person said on screen** (on the first step): `workshop say`, once per person, by name and
   in their words: a gist of two lines for the screen, and their full words, which go word for word into the
   answers log beside the page (`<page>-answers.md`) and fold under the gist. Never into the written answer:
   what was written and what was said stay apart. If you can't tell who said what, ask the host with `workshop notice`, on the page. When
   talk drifts into what the scope line puts out of scope, point at it and `workshop park` the point.
3. **Propose the answer on screen**: `workshop propose`, on the open discussion where they agree and where
   they differ (by name); on a short question, the answer the room gives, in a line or two. It shows in the
   step, marked **Proposed · do we agree?** **One claim per proposal**, so a yes is a yes to one thing: on 18
   December 2026 a new tagline one person announced sat in one proposal with the promise line, and the
   room's single yes counted for both. Two things said, two proposals (the second as a `workshop ask`).
4. **Ask for the yes, on screen and by name**, in a question the members can answer. Where they are not
   experts in the subject (18 December 2026: a marketing workshop for founders who are not marketers), ask **"Does this say what you said?"**, or put the choice as **"A or B?"**; otherwise read it
   out, "do we agree that ...?", and wait. Agreement is
   theirs to confirm, with a clear yes from each person: "I'm good" is not one. Correct it with another
   `propose` when the room changes it. Then `workshop agree --by` everyone who said yes, and it reads
   **Agreed**; or `workshop left-open`, and it reads **Open**. It is "agreed the direction", never
   "endorsed" (endorsement is a yes to a written document). Every question you ask the room goes on screen
   the same way (`workshop ask`), never only in chat.
5. **Go on to the next step**; the agreed one is checked off.
6. **Collect** unresolved questions with `workshop park`: they show where the kind parks them (the
   open-questions slide, or the review slide's Parked points), each with the slide it came from. Steps left
   open show on the open-questions slide by themselves.
7. When the slide's steps are done, **wait for "next"**.

**Build the readback as the workshop goes**, never in the last minutes from memory (Victor, after the
workshop of 18 December 2026, where it was built in three minutes and every yes became a "key decision").
After each slide, put what it gave on the readback slide with `workshop readback --card <card> --type <type>`.
Each item is one claim, with its **type**:

- **decision**: the room weighed options and both (or all) spoke;
- **direction**: agreed, without options weighed;
- **announcement**: one person said it, nobody weighed it (a founder's settled "we'll spend €300 on ads");
- **wording**: to polish later (a tagline, a line on a page);
- **question**: still open;
- **todo**: with its owner.

**Key points, not every yes.** The slide leads with **three things clearly agreed** (`--card agreed`, a
decision or a direction) **and three important open questions** (`--card open`), nothing more; the tool
refuses a fourth. To-dos go on `--card todos`; everything else on `--card more` ("Also noted"). Choose the key
points from two signals, never from the yes alone:

- **impact**, your judgement: what changes in the coming weeks if it is wrong (who we sell to, what we
  promise, money, people's time), and is it costly to reverse or does other work wait on it;
- **talk**: how much the members spoke about it. `workshop summary` gives words and turns per slide; a topic
  both spent many words on matters even if nothing was decided, and a line agreed in five seconds rarely does.

**When the room revises the options** (merges two, renames one, widens one), the revision is the key
decision, and the item says so: on 18 December it was "the three **revised** personas", not "three personas".
**When the room hears a word differently** from how the slide meant it (the slides said "promise" for what we
say to a persona; a member heard a legal obligation), put that on screen as an open question
(`workshop ask`, and `--card open`).

**Keep the last 10 minutes** for the readback slide ("Key points", or the kind's own ending, such as the State
of the Nation's review and endorsement): watch the time (the timer turns red past a slide's minutes), and when
it comes, move there even if a slide is unfinished (`workshop left-open` what wasn't settled). Read each key
point back **with its type** ("a decision: ...", "an open question: ..."), get the room's yes to the list, and
say who owns each to-do. What leads the readback leads the write-up and any email after it.

Variations, when the group asks or the slide calls for it:

- **Recommendation first** (for example who or which agents are needed): you propose from what you have heard, then one feedback round.
- **Short on time:** after the open discussion, take only the short question that matters most, and `left-open` the rest, saying it was cut short.
- **A side conversation** interrupts a slide: return to the slide you were on.
- **A shared document** arrives: read it before proposing the answer, and say in the proposal where it comes from.
- **Already covered:** use the earlier answer and ask only what is still unanswered.

## Reviewing a document, in rounds, until we agree

Wherever a workshop produces a written document (the State of the Nation's report), after the question
slides and **a break**, never in their place. In the break, write the document with the agreed answers on the
slides as the backbone (what to say and what to weigh) and the members' own words for the wording: the
answers log (`<page>-answers.md`) and the transcript (`<page>-transcript.md`). For the State of the Nation,
that is report v1 rewritten as pass 3 of its prompts says. So the review slide shows what the room just said,
in their words. The **review slide** shows the document itself on the left, live in a
frame, and on the right the steps: **Read** (quietly, about five minutes), **Feedback, round 1** ("What must
change?", in the speaking order) and **Endorse** ("Ready to publish?"). When
you save the document, the workshop server tells the page, which reloads only the frame and keeps its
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
   `to-discuss` note once the room has dealt with it. Put what changed, in a line, on the feedback step:
   `workshop propose <run id> "<what changed>" --step <n> --slide review`, and `agree` it on the room's yes.

**In document mode** (a slide per document or section, the frame showing a page `holon doc-page` made from a
`.md`; `plan-workshop` builds it), the same loop holds, with three differences. You edit **the `.md`**, never
its page: after the feedback on the slide, write what the room agreed into that `.md`, rerun `holon doc-page`
on it, and wait for the frame to reload with the change before moving on to the next slide. There is no
`data-focus` or `<mark class="changed">` in such a page: the frame opens at the section in its address
(`#s<n>`), and you say back in a line what changed. And each slide's feedback is settled on that slide; the
next document waits until this one is updated on screen.

**Carry the reflection forward.** Each document slide ends in a choice or a priority. Once the room has said
it, write it into what the later slides it feeds put to the room (their document's `.md`, rerun
`doc-page`, or their step's proposal with `workshop propose`), and when such a slide comes up, read back
first what was chosen earlier and how it shaped the proposal. The page shows it too: each step's answer,
proposed or agreed, comes back on the slides its `data-feeds` names, in their carried-in box (`ws-carried`),
the moment it is written; read that box out before the slide's first step. A slide with no choice yet is not done: ask
"Even if nothing differs, what comes first?" before checking it off.

**Parked points**, at the bottom of the review slide, are settled in the feedback round: each goes into the
document or into the notes for later; say which, and say so in the feedback step's proposal.

**Rounds until we agree.** When the feedback is in, the host checks the round off and the endorsement step
lights up. If anyone doesn't endorse yet, add another round on the review slide, live:
`workshop ask <run id> "Feedback, round 2: what must still change?" --slide review`, and `workshop answer` it
when it's done. Then ask for endorsement again.

Keep to the document's level: ambitions, not promises; no plans or KPIs creeping in. Seek an explicit yes
before anything is recorded as agreed.

## The endorsement round

Where the kind's agenda ends with one. Endorsement is a yes to a **written document**: call it by name, one
person at a time, on the document **as it stands on
screen**, with the day's changes in it: "Ready to publish?" Each says "I endorse it",
"I endorse it with this change", or "not section 4, because...". "I'm good" or a nod is not endorsement: ask
again for the words. If the document on screen doesn't yet have the day's changes, what the room gives is
"agreed the direction", and endorsement follows on the revised document by a date the lead sets. The host
records the round like any step: propose "Ready to publish" on the endorsement step and `agree` it with
everyone who endorsed, or `left-open` it with who doesn't yet and why; where the document has an endorsement
grid, fill their row: in each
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
last, "Ready to publish?". Arriving on the slide plays the workshop's own celebration, made for it by
`plan-workshop` (its logo gathering, turning and bursting into its motif, the words coming in at the burst), or
the default confetti when the page has none; none of it moves for anyone whose system asks for less motion,
who see the settled picture and the words at once. Don't open new topics here: anything
still open is already in the review slide's Parked points, settled there or into the notes.

## When the last slide is done

1. `python3 .imagineering/holon workshop close <run id>`: it writes the final state into the page, so it
   stands on its own as the record when opened as a file, and the page is no longer live. Then stop the
   server (Ctrl-C in its tab), and set a document's `data-focus=""`. Leave a document's endorsement grid and other `workshop-only` parts: they come
   off when it is published. Pass each page through the guard:
   `python3 .imagineering/holon guard scan-text < <page>`, and remove contact details and anything else it
   flags.
2. Record what the kind's **Outputs** say. For the Workshop journey, who took part:
   `python3 .imagineering/holon give <run id> hold --person <id> --why "took part in the workshop"` for each.
   For State of the Nation, answers given in the room become those people's responses (read back to them
   and approved), and each endorsement is on the `workshop` step.
3. Commit the page, its state, its log (`<page>.log.jsonl`), the answers log (`<page>-answers.md`) and the
   transcript (`<page>-transcript.md`), push
   on the host's yes so the absent can see it, say who still owes an endorsement, and go on to the kind's
   **After** (for the Workshop journey, offer `write-up-workshop` now). `workshop summary <run id>` gives the
   time on each slide, the words and turns on each slide, who spoke first and what stayed open: the material
   for the workshop's own evaluation.
4. Once it is written up, offer `review-workshop`: how the workshop ran against its plan, and what the next
   one does differently.

## Endorsing afterwards

For someone who didn't endorse the written document in the room (`my-part` hands them here, through
`plan-workshop`). Show them the document, the change log
in the exploration notes, and what was parked. Go through it section by section as far as they want. When
they endorse, record it on the `workshop` step with `give <run id> workshop --person <them> --note
"endorsed"` (or "endorsed with a change: <section>, <what>"). Leave the page alone: the flow's record is what
counts now, and the grid comes off at publication. A change they ask for isn't made here, and an objection
isn't given: they tell the lead, and their part stays owed until
the lead and they settle it. Commit, and push on their yes.

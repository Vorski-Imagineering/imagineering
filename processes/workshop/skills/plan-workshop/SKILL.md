---
name: plan-workshop
description: Build the page for a live workshop, one slide per step with a question for everyone, walking the person through framing, readiness, questions, page, walkthrough and approval, and have it approved before the day. Use for the "Prepare the workshop" step, or when someone says "let's prepare a workshop", "make this agenda a live workshop", "a slide per step".
---

# Plan the workshop

One page is both the slides and the record. If there is no workshop run yet, start one with `start-run` when
the person says yes.

A page built in five minutes, with nobody doing the framing, the walkthrough or the approval, is how a
workshop drifts: the room doesn't know what each round is for, and written and spoken answers get mixed.
So this is a path with gates. Don't skip a stage, and don't build the page before the framing is confirmed.

## 0. Choose the mode first

If the flow centres on a **document** (a State of the Nation report, a report, a proposal), the workshop
edits that document: send it to **editorial mode** in `run-workshop` and say why in a line. If the document
doesn't exist yet, say "write it first" and stop here: for State of the Nation, `holon sotn-ready <run id>`
says what's missing. Slides are only for **question workshops**, where the room answers questions together.

## The path

Open by showing the path as a checklist in chat, and tick each stage off as it's done:

```
[ ] 1 Frame   [ ] 2 Readiness   [ ] 3 Questions   [ ] 4 Page   [ ] 5 Walkthrough   [ ] 6 Approve
```

Say when you start each stage. Preparation should finish **at least a day before** the workshop, so the
members can check what's theirs; if the workshop is sooner, say what that leaves out.

### 1. Frame it

Talk it through with the person **one question at a time**, as `answer-questionnaire` does: ask, wait,
say back what you heard, then the next.

1. **Outcome:** what we leave with, in one sentence.
2. **Decide or inform:** does the room decide or inform? Settle it here, or shape something someone else
   decides.
3. **Who is in the room**, and what each brings.
4. **If we don't get there:** what happens if the workshop falls short.
5. **Constraints:** time, and what is already settled.
6. **What is out of scope today?** It becomes the page's scope line and its parking spot: when talk drifts
   there, the facilitator points at it.
7. **Roles:** who facilitates, who takes notes (often the assistant), who keeps time.

If an answer is "we don't know yet", it is a question for a meeting or a questionnaire first; say so.
Then **learn from the last ones**: for each earlier workshop's summary
(`python3 .imagineering/holon find --type summary --text workshop --json`, then `show`), read its
**What we'd do differently** and carry what applies into this design. Say in a line what you took. Read the brief back
whole and get a yes before going on.

### 2. Readiness

If the workshop builds on answers given before the day (a questionnaire in the flow or its parent), list who
has answered and who hasn't (`python3 .imagineering/holon status <run id> --json`), and the state of the
questionnaire's **seal**. If anyone is missing, the lead chooses: **wait**, an **interview** that day (the
questionnaire's answer prompt, about 15 minutes), or **go ahead and say whose view is missing**. Record the
choice on the run:

```bash
python3 .imagineering/holon step <run id> prepare --state "readiness: <the choice>" --why "<lead>'s call"
```

**The seal:** while the questionnaire's seal is on, never put members' written answers on a slide, unless
the lead lifts it; record that the same way ("readiness: seal lifted by <lead>").

### 3. Questions

Bring the questions in **word for word** from the questionnaire record (`python3 .imagineering/holon show
<questionnaire id> --json`, its `questions`), or from the agenda. Show any difference in wording or count
between them and the slides before going on. A rewording needs the lead's yes. Where there's no
questionnaire, shape the questions with the person around what they're trying to make happen: "What is the
minimum viable X we need to make the plan discussed so far possible?"

### 4. Page

Find the material: `python3 .imagineering/holon status <run id> --json` (and the parent's), the agenda,
and the summaries, decisions and to-dos it rests on.

**Where the page goes:** beside its flow's documents, in the project's documents folder, never in
`.imagineering/` (people open the page; `.imagineering/` holds only records and machinery).
`python3 .imagineering/holon documents-folder --run <run id> --make` prints and makes the folder
(`<documents folder>/<flow slug>`, below `<folder>`); for a workshop step inside a larger flow (the State of
the Nation's editorial workshop), give that flow's id, so the page sits beside the report it edits. If it
says the project has no documents folder yet, ask the person once where the project keeps its documents and
record it with `documents-folder --set <folder> --why "..."`. Record and copy the page:

```bash
python3 .imagineering/holon add artifact --type workshop --title "<title>" --slug <slug> \
  --run <run id> --step prepare --set body="<what it should make happen>" \
  --set files='["<folder>/<slug>.html"]' --why "workshop planned with <name>"
python3 .imagineering/holon template workshop/workshop.html <folder>/<slug>.html
```

`holon template` points the page's links to the viewer (its theme, its scripts) at the viewer from wherever
it lands, so the page looks right opened by double-click.

Fill every `{{...}}`: the brief on the first slide (with the scope line and the roles), then one slide per
step. **For each slide, fill in and show the person:**

- **the question**, word for word;
- **the round line**: what the round is, in one line ("Round 1: your own view, about 2 minutes each, no
  replies yet");
- **the speaking order and time box**: shuffle who speaks first in every round, give each an equal share;
  those who answered in writing speak after those who didn't;
- **the gists**: where someone answered in writing, their answer as a two-line gist (about 25 words), marked
  `Written (date)`, with the full text folded in `<details>`. **Each member approves their own gist before
  the day.** Answers given in the room are marked `Said today`.

Group related slides with a shared label. Put reading material on pages of its own and link it.
**Specialist slides**, only where a slide needs expertise: copy `workshop/specialist-brief.md` to
`<folder>/<slug>-specialists/<area>.md`
(`python3 .imagineering/holon template workshop/specialist-brief.md <file>`), fill it from the project's
records with source links, name it in the slide's analysis part, and add it to the record's `files` with
`holon.py set`.

**Build the ending in.** The agenda's **last 10 minutes** are the readback-and-decisions slide: decisions,
to-dos and open questions typed onto its cards in the room, each read back and confirmed. The open-questions
slide starts **empty**: nothing goes on it before the room puts it there.

### 5. Walkthrough

Open slide 1 in the browser as the room will see it (full screen, the shared-screen size) and ask the person:
**"Would someone who's never seen this know what to do?"** Then go through each slide the same way. Fix what
they find on the page, not in chat.

### 6. Approve

An approval checklist, **one yes per item**, asked one at a time:

1. the **framing** (the brief on slide 1);
2. the **scope line**;
3. the **questions match** the questionnaire or agenda (or the rewording was approved);
4. **readiness**: who has answered, and the lead's choice if anyone hasn't;
5. the **gists approved** by their owners (or none needed);
6. the **roles** named.

Only then give the step:
`python3 .imagineering/holon give <run id> prepare --artifact <workshop id> --why "approved: framing, scope, questions, readiness, gists, roles"`.
Commit.

## Invite and remind

Offer to invite the members with `remind`: the day and time, the outcome from the brief, **the scope line**,
and anything to read first, linked; to each member who answered in writing, **their own gist to check**.
Invitations go in the person's name, so they are drafts unless their `Auto-send updates` is `yes`.

## Words for agreement

In a question workshop the room **agrees the direction**: record it as "agreed the direction", never as
"endorsed". "I'm good" is not a decision: ask for a clear yes to the words read back. **Endorsement** is
each member's yes, or their changes, to a **written document**: in editorial mode it is the endorsement
round on the document on screen; otherwise by a date the lead sets, after the write-up.

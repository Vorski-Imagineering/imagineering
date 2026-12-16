---
name: plan-workshop
description: The way into every workshop - read the journey's workshop kind and its worked example, walk the lead through framing, readiness, questions, page, walkthrough and approval, and have the page approved the evening before; on the day, or for an endorsement afterwards, hand on to the skill that holds it. Use for any journey's workshop step (the Workshop journey's "Prepare the workshop", the State of the Nation "Workshop"), or when someone says "let's prepare a workshop", "prepare the workshop for tomorrow", "make this agenda a live workshop", "a slide per step", "run the workshop".
---

# Plan the workshop

Every workshop starts here, whatever its kind. A journey with a workshop step hands it to this skill, never
straight to `run-workshop`. One page is both the slides and the record. If there is no flow yet for a
standalone workshop, start one with `start-run` (process `workshop`) when the person says yes.

A page built in five minutes, with nobody doing the framing, the walkthrough or the approval, is how a
workshop drifts: the room doesn't know what each round is for, and written and spoken answers get mixed.
And an assistant that followed only a journey's own skill once spent an evening writing a final report when
the lead wanted the workshop prepared. So this is a path with gates. Don't skip a stage, don't build the page
before the framing is confirmed, and don't build anything big before saying what it will be.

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
5. **Constraints:** time, and what is already settled.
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

Bring the questions in **word for word** from the record the kind names (for a questionnaire,
`python3 .imagineering/holon show <questionnaire id> --json`, its `questions`), or from the agenda. Show any
difference in wording or count between them and the slides before going on. A rewording needs the lead's yes,
and goes into the record first. Where there's no questionnaire, shape the questions with the person around
what they're trying to make happen: "What is the minimum viable X we need to make the plan discussed so far
possible?"

### 4. Page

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
it lands, so the page takes the project's look opened by double-click. Never copy a template by hand, and
never write a page of your own instead: the page then loses the theme, and the template's guidance comment
can end up on screen.

Fill every `{{...}}`: the brief on the first slide (with the scope line and the roles), then one slide per
step of the kind's agenda. **For each slide, fill in and show the person:**

- **the question**, word for word;
- **the round line**: what the round is, in one line ("Round 1: your own view, about 2 minutes each, no
  replies yet");
- **the speaking order and time box**: shuffle who speaks first in every round, give each an equal share;
  those who answered in writing speak after those who didn't, and the rows follow the speaking order;
- **the gists**: where someone answered in writing, their answer as a two-line gist (about 25 words), marked
  `Written (date)`, with the full text folded in `<details>`. **Each member approves their own gist before
  the day.** Someone who answers in the room has "To say in the room" in their place; their answer, once
  given, is marked `Said today`.

Group related slides with a shared label. Put reading material on pages of its own and link it.
**Specialist slides**, only where a slide needs expertise: copy `workshop/specialist-brief.md` to
`<folder>/<slug>-specialists/<area>.md`
(`python3 .imagineering/holon template workshop/specialist-brief.md <file>`), fill it from the project's
records with source links, name it in the slide's analysis part, and add it to the record's `files` with
`holon.py set`.

**Build the ending in.** The agenda's **last 10 minutes** are the readback (for State of the Nation, the
endorsement round and what we agreed): decisions, to-dos and open questions typed onto their cards in the
room, each read back and confirmed. The open-questions slide starts **empty**: nothing goes on it before the
room puts it there.

When the page is filled, `python3 .imagineering/holon workshop-ready <run id>` must show everything but the
approval passing: the questions word for word, nothing left to fill, the theme linked, no guidance showing.

### 5. Walkthrough

With the lead, **the evening before at the latest**. Open slide 1 in the browser as the room will see it
(full screen, the shared-screen size) and ask: **"Would someone who's never seen this know what to do?"** Then
go through each slide the same way. Fix what they find on the page, not in chat.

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

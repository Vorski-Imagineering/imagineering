---
name: Transcript summaries
for: summing up a transcript (a meeting, a call, an interview) in the way that fits the kind of meeting it was and the reader it is for
drafted: 7 Dec 2026, at Victor Vorski's request; sectioned summary added 8 Dec 2026; kinds of meeting, labels, our own summaries only and the prompt named in every summary added 14 Dec 2026, at Victor's request
kept: the plugin holds the one copy; a project overrides it only by writing .imagineering/project/prompts/transcript-summary.md itself
---

# Transcript summaries

A summary is two choices:

1. **What kind of meeting was it?** An exploration, a planning meeting, a round of updates, an interview, or
   a long meeting over many topics. The kind decides how every point is labelled. A view said in an
   exploration is not a decision, and the summary must not make it one.
2. **Who is it for?** The whole team, someone who missed it, one person, or someone comparing several calls.
   The reader decides how much is said.

Pick the kind first, then the reader if you need a shorter shape. Paste the prompt in Claude Code or Codex
in the project folder, with the transcript's file (or the recording: it is transcribed first). Each summary
is a draft for the people who were there to check, and **each one says which prompt it followed**.

We always make **our own** summary, from the transcript. A recording service's summary (Fathom's, Zoom's,
Otter's) is never used: not copied, not adapted, not started from, not used as a check.

Summing up is reading. To **record** the meeting (its notes, decisions and to-dos on the project's pages),
ask to *log the meeting*: that confirms each decision and owner with you first.

## By kind of meeting

| Kind | What it sounds like | Summary |
|---|---|---|
| **Exploration** | People think aloud: a strategy talk, a check-in between two or three people, "this is just my view", "I wonder if…", options weighed and left open, or the people who could decide aren't all there. | Exploration summary |
| **Planning** | The people who can decide are there and settle what will be done, by whom, by when: "let's do that", "I'll take it", dates agreed. | Planning summary |
| **Updates** | A round of people saying what they did, what's next and what's in their way; little is decided. | Updates summary |
| **Interview** | One side asks, the other answers: a user call, an expert conversation, research. | Interview notes |
| **Long, many topics** | An hour or more over several topics and documents, of any of the kinds above. | Sectioned summary, with the labels of its kind |

A **workshop** with its own page is written up with the `write-up-workshop` skill, not here.

A meeting that is mostly one kind with a part of another (a planning meeting with an exploratory stretch)
takes the larger part's summary; the other part keeps its own labels. When it isn't clear which kind a
meeting was, the assistant says what it reads it as and why, and asks before writing.

**Exploration summary:**

```
Write an exploration summary of <transcript>: every point labelled decided, proposed, idea, view, report or question, with whose it is. Follow our transcript-summary prompt.
```

**Planning summary:**

```
Write a planning summary of <transcript> for the team: what was decided and what was only proposed, who took on what and by when, and what is still open. Follow our transcript-summary prompt.
```

**Updates summary:**

```
Write an updates summary of <transcript>: for each person, what they did, what's next and what they need, then anything decided. Follow our transcript-summary prompt.
```

**Interview notes:**

```
Sum up <transcript> as interview notes: who it was with, the main things we learned, notable quotes, surprises, and open questions. Follow our transcript-summary prompt.
```

**Sectioned summary** (a long meeting that covered several topics and several documents):

```
Write a sectioned summary of <transcript>: one section per topic, each with its discussion points, its decisions and the documents it touched, then all decisions and actions in one list. Follow our transcript-summary prompt.
```

The assistant uses the `summarise-meeting` skill for every summary by kind. For a long meeting it reads
the whole transcript twice: once for the discussion and once for the decisions and actions. It merges the
two readings, checks them, and keeps the result beside the transcript with its page.

## By reader

Shorter shapes, for a reader who needs less. They use the same labels as the kind of meeting.

**Quick recap** (a few lines, for someone who missed it):

```
Give me a quick recap of <transcript>: what it was about, what was decided and what happens next, in five lines at most. Follow our transcript-summary prompt.
```

**Decisions and actions** (only what was agreed and who does what):

```
List the decisions and actions in <transcript>, each with who and by when, and mark what is agreed and what is only proposed. Follow our transcript-summary prompt.
```

**What's mine** (what the transcript means for one person):

```
What in <transcript> is for me, {name}: what I took on, what I was asked, and what affects my work? Follow our transcript-summary prompt.
```

**Themes across several** (a set of calls or interviews):

```
Read the transcripts in <folder> and sum up the themes across them: where people agree, where they differ, and what only one person raised. Follow our transcript-summary prompt.
```

## For the assistant: rules for every summary

- **Our own summary, from the transcript alone.** Never read, copy, adapt, start from or check against a
  machine summary (Fathom's key takeaways, next steps or action items, or any other service's). They turn
  "I think we should…" into "the team will…". Read the transcript from `## Transcript` to the last line.
  When a transcript is kept in the project, keep its header and the transcript, without the service's
  summary.
- **Name the prompt it followed.** Every summary's header has a line
  `- **Written following:** the transcript-summary prompt, <summary> (<kind of meeting>: <why, in a few words>)`,
  for example `the transcript-summary prompt, Exploration summary (exploration: Victor gives his own views;
  nothing put up for a decision)`. A summary given only in chat says the same in its first line. If the
  project's copy of the prompt was edited, say "the project's own transcript-summary prompt".
- **Pick the kind before writing.** Read the transcript, decide the kind from the table, and say it with the
  reason. When unsure, ask the person.
- **Label every point and say whose it is.** The labels, for every kind:
  - **Decided**: agreed in the meeting by the people who could decide it, in words ("yes", "let's do that")
    or by taking it up. Name who agreed.
  - **Proposed**: put forward for a decision and not yet agreed, or needing someone not in the room. Name
    who proposed it and who it waits on.
  - **Idea**: floated to think about, not put forward for a decision.
  - **View**: a person's own reading or opinion. Where they said it was theirs ("just my view", "my
    perception"), quote it.
  - **Report**: information someone brought (what happened elsewhere, who can or can't come).
  - **Question**: open, with who could answer it.

  Never write an idea or a view as a decision or as what "will" happen, and never merge two people's views
  into one "we". A thing decided earlier and questioned in this meeting is **open again**, not cancelled.
- **Only what was said.** Never add a decision, a task, a number or an opinion that isn't in the transcript.
  Where the transcript is unclear (crosstalk, a name misheard, a question left hanging), say so.
- **Name speakers as the person confirmed them.** If the transcript only has *Speaker 1*, ask who that is
  rather than guessing. Where the content shows a label is wrong, follow the content and say so.
- **Nobody gets a task they didn't take on.** An action someone was asked for but didn't accept is a
  question for them, not their task. A next step said loosely ("let's try Friday") is marked *tentative*.
- **Quote sparingly and exactly,** with who said it. Short quotes only.
- **Plain words,** the project's own (journey, flow, step, lead, document), short sentences, no padding.
- **Keep private things private.** Before keeping or sharing a summary, pass it through the guard
  (`python3 .imagineering/holon guard scan-text < <summary file>`, or
  `echo "<summary>" | python3 .imagineering/holon guard scan-text` for one given only in chat) and leave out
  contact details, money details and anything said in confidence. What people say about their own money, health or private life stays out unless it
  bears on the project, and then only in general words.

## Shapes

Every shape starts with the header: title, the day it was held and its length, who came (and who was
expected and didn't come), where the transcript is, and the **Written following** line.

- **Exploration summary:** one line on what the call explored, and a plain statement of whether anything
  was decided. Then **one section per topic**, in meeting order, with its time range, each point labelled
  and owned. Where the speakers differ, their views stand side by side. Then **Where each person stands** (a
  few lines each, in their own words where possible), **Next steps** (only what someone said they would do,
  *tentative* where it was), **Open questions** (with who could answer each), and **Notes on the transcript**
  (misheard names, crosstalk, gaps, wrong speaker labels).
- **Planning summary:** a few paragraphs on what was discussed; **Decisions** (each in a sentence anyone
  could act on, *decided* with who agreed, or *proposed* with who it waits on, and what earlier decision it
  replaces); **Actions** (who, what, by when, only what someone took on); **Asked, not yet taken on**;
  **Ideas and views** worth keeping, with whose; **Open questions**; **Notes on the transcript**.
- **Updates summary:** one short block per person: **Done**, **Next**, **Needs** (blocked on, or asking
  for); then **Decided** (if anything was), **Actions**, **Open questions**.
- **Interview notes:** who and when; the five or so main things learned, each with the evidence; two or
  three quotes; surprises; open questions and who could answer them. What the interviewee said is a
  **report** or a **view**, said as theirs.
- **Sectioned summary:** **Topics at a glance** (one line per section, in the order they came up); then
  **one section per topic**, in meeting order, each with: the time range, **Documents** (each one
  discussed, linked to its file in the repository, or marked *not found in the repository*), **Discussion
  points** (labelled, with whose), **Decisions** (decided / proposed, each with who it waits on), **Open
  questions**. Then **All decisions** (numbered, each pointing to its section), **Actions** (who, what, by
  when, only what someone took on), **Documents discussed** (every document across the meeting, with the
  sections that touched it), and **Notes on the transcript**. A section is a topic, not a time slice: a
  topic that returns later stays in its own section with both time ranges. Small talk gets no section. An
  exploratory long meeting adds **Where each person stands** after the sections.
- **Quick recap:** five lines at most. What it was, what was decided (or that nothing was), what's next.
  Its first line names the prompt and the kind of meeting.
- **Decisions and actions:** two lists, nothing else. Each decision in a sentence anyone could act on.
- **What's mine:** what they took on, what they were asked (and haven't yet agreed to), what was decided
  that changes their work, and anything said about their work.
- **Themes across several:** each theme with which conversations raised it; agreements, disagreements, and
  one-offs; then what to ask next. Each conversation keeps the labels of its own kind.

Offer, after any of them, to log the meeting (so its decisions and to-dos are recorded) if it isn't already,
and to keep the summary beside the transcript in `Transcripts/` as `<transcript>.summary.md`.

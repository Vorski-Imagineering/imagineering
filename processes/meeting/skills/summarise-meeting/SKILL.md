---
name: summarise-meeting
description: Sum up a long meeting that covered several topics and documents as a sectioned summary, in two passes over the whole transcript (one for the discussion, topic by topic; one for the decisions and actions, each with a timestamp and a quote), then merged, checked and kept beside the transcript with its page. Use when someone says "sum up this meeting", "sectioned summary of <transcript>", "summarise the call topic by topic", or hands over a transcript of an hour or more that ranged over several things. For a short call, use the transcript-summary prompt's other shapes; to record the decisions and to-dos, hand over to `log-meeting`.
---

# Sum up a long meeting

A long meeting (an hour or more, several topics, several documents) is too much for one reading: topics blur
into each other, and decisions and promises said in passing get lost. So the transcript is read **twice,
independently**: once for what was discussed, topic by topic, and once for what was decided and taken on.
Then the two readings are merged and checked against each other and against the transcript.

Summing up is reading. Nothing is recorded on the project's pages here: that is `log-meeting`'s job, after
the person has confirmed each decision and owner.

Follow the rules in the project's transcript-summary prompt (`.imagineering/project/prompts/transcript-summary.md`,
"For the assistant: rules for every summary") throughout. The shape this skill writes is its **Sectioned
summary**.

## 1. Get the transcript

- A file in `Transcripts/` (a Fathom export, a `transcribe` output, notes), or a recording: transcribe it
  first with the `transcribe` skill.
- Read its header: the title, the day and time it was held, its length, who was invited, where the recording
  is. A Fathom export starts with **Fathom's own summary**, then `## Transcript`. Fathom's summary is a
  machine's reading: never copy it, and never give it to the two passes. It is checked in step 4.
- Confirm who each speaker is if the transcript only has *Speaker 1*, *Speaker 2*: ask, don't guess.

## 2. Run the two passes, each in its own subagent

Start **two subagents at the same time**, each with the brief in this skill's folder and the transcript's
path. Each one reads the **whole transcript** itself, from `## Transcript` to the end; neither sees the
other's output.

- **Discussion pass**: the brief in [discussion-pass.md](discussion-pass.md). It splits the meeting into
  topic sections and, for each, gives the time range, the documents discussed (resolved to paths in the
  repository, or marked *not found in the repository*), the discussion points with who said what, and the
  open questions.
- **Decisions and actions pass**: the brief in [decisions-pass.md](decisions-pass.md). It lists every
  decision (agreed or proposed, and who a proposed one waits on) and every action someone took on, each
  with a timestamp and a short exact quote, keeps what was asked but not accepted in a separate list, and
  flags speaker labels that are wrong.

Give each subagent: the brief's text, the transcript's path, the project folder, who the speakers are, and
the project's words (journey, flow, step, lead, document, and any the project's `CLAUDE.md` or `AGENTS.md`
adds). Ask each to return its result as Markdown in its final report.

Where the assistant can't start subagents (some Codex setups), run the two passes yourself, one after the
other, reading the whole transcript afresh for each and following each brief as written. Never fold them
into one pass: the second reading is the check on the first.

## 3. Merge into the sectioned summary

Write `<transcript>.summary.md` beside the transcript (for `Transcripts/fathom/2026-12-08_tcc_210549372.md`,
that is `Transcripts/fathom/2026-12-08_tcc_210549372.summary.md`), in this shape:

- `# <meeting>, <day held>: sectioned summary`, then the header lines: `- **Held:**` (day, times, length,
  breaks), `- **Who came:**`, `- **Transcript:**` (its path, and the recording's id), `- **Written following:**`
  (the transcript-summary prompt, shape "Sectioned summary"; a draft for the people who were there to check).
- **Topics at a glance**: one numbered line per section, in the order they came up, with the time range.
- **One section per topic** (`## <n>. <topic> (<time range>)`), from the discussion pass: **Documents**,
  **Discussion points**, **Decisions**, **Open questions**. Place each decision from the decisions pass in
  the section where it was made, with its state: *Agreed (who)* or *Proposed (who), waits on <who>*.
- **All decisions**: one numbered table (`#`, decision, state, section).
- **Actions**: a table (who, what, by when), only what someone took on. Under it, **Asked, not yet taken on**
  and **Named, no owner**, from the decisions pass.
- **Documents discussed**: every document across the meeting, with the sections that touched it.
- **Notes on the transcript**: speaker labels that are wrong (with timestamps), gaps and repeats, where
  Fathom's summary is wrong, and anything else a reader needs to trust the summary (amounts given as
  examples, not deals).

Where the two passes disagree:

- A decision or action the decisions pass found that the discussion pass has no section for: find its place
  in the transcript and put it in the right section; if a whole topic was missed, add the section.
- A decision the discussion pass states that the decisions pass doesn't list, or lists as proposed: go back
  to the transcript at that time and settle it from what was said. When it stays unclear, write it as
  *proposed* and say so in the notes.
- Sections that are too fine (a minute or two each, no decision) join the nearest related section; aim for a
  section per topic a reader would name, often 8 to 15 for a two-hour meeting.
- Who said something: the decisions pass's diarization flags win over the label in the transcript; say in
  the notes that attribution follows the content.

The worked example is a sectioned summary of a 2 h 35 min, ten-topic meeting:
`Transcripts/fathom/2026-12-08_tcc_210549372.summary.md` in The Coherence Company's repository.

## 4. Check it

- **Against the transcript.** Every decision, action, quote and timestamp in the summary is in the
  transcript at that time. Open the transcript at each decision's timestamp and read it.
- **Against Fathom's summary**, if there is one. Read it now, after the summary is written. List in the notes
  where it is wrong (a task it gives someone who didn't take it on, a proposal it states as a decision, a
  thing it leaves out). Copy nothing from it.
- **Documents.** Each path in the summary exists (`ls` it). A document not found stays marked *not found in
  the repository*, with where it lives if the meeting said (Google Drive, Miro).
- **Private things.** `python3 .imagineering/holon guard scan-text < <transcript>.summary.md`. Take out
  contact details, money details that aren't examples, and anything said in confidence.
- **Direct language,** the project's own words, and nothing added that wasn't said.

## 5. Keep it and show it

- Write the page: `python3 .imagineering/holon doc-page <transcript>.summary.md --why "page for the sectioned summary of <meeting>"`.
  It writes `<transcript>.summary.html` beside it. Open it and check it reads well.
- Show the person the summary: the topics at a glance, the decisions, the actions, and the notes on the
  transcript. Say that it is a draft for the people who were there to check.
- Commit the summary and its page after the person has looked at them, and offer to push after saying what
  will go.

## 6. Offer to log the meeting

Offer to hand over to `log-meeting` to record the meeting's notes and its decisions and to-dos. The
sectioned summary is its draft: `log-meeting` still confirms every decision, its state and every owner with
the person before recording anything, and records nothing from **Asked, not yet taken on** as a to-do.

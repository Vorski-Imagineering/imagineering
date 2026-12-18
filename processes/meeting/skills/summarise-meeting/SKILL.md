---
name: summarise-meeting
description: Sum up a meeting from its transcript, in the summary that fits the kind of meeting it was (an exploration, a planning meeting, a round of updates, an interview, or a long meeting over many topics), with every point labelled decided, proposed, idea, view, report or question and whose it is. Two independent readings of the whole transcript, merged and checked, never from a recording service's summary, kept beside the transcript with its page and naming the prompt it followed. Use when someone says "sum up this meeting", "summarise the call", "exploration summary of …", "planning summary", "sectioned summary of <transcript>", or hands over a transcript to sum up. To record the decisions and to-dos, hand over to `log-meeting`.
---

# Sum up a meeting

The kind of meeting decides how its points are labelled. In an exploration, most of what is said is a
view or an idea, and the summary must not turn it into a decision. A recording service's summary does
exactly that ("I think we should…" becomes "the team will…"), so we never use one. We make our own from
the transcript.

A transcript is read **twice, independently**: once for what was discussed, topic by topic, and once for
what was decided and taken on, and for what only sounds decided. The two readings are merged and checked
against each other and against the transcript.

Summing up is reading. Nothing is recorded on the project's pages here: that is `log-meeting`'s job, after
the person has confirmed each decision and owner.

Follow the project's transcript-summary prompt (`.imagineering/project/prompts/transcript-summary.md`)
throughout: its kinds of meeting, its labels, its rules and its shapes.

## 1. Get the transcript

- A file in `Transcripts/` (a recording service's export, a `transcribe` output, notes), or a recording:
  transcribe it first with the `transcribe` skill.
- Read its header: the title, the day and time it was held, its length, who was invited, where the recording
  is.
- **A service's summary is not read.** A Fathom export starts with Fathom's own summary (key takeaways,
  topics, next steps), then `## Transcript`. Skip straight to `## Transcript`. Never read, copy or check
  against what comes before it, and never give it to the two readings. When the transcript is kept in the
  project, keep its header and the transcript only: take the service's summary out of the file.
- Confirm who each speaker is if the transcript only has *Speaker 1*, *Speaker 2*: ask, don't guess.

## 2. Pick the kind of meeting and the summary

Read the transcript and decide which kind it was, from the prompt's table: **exploration**, **planning**,
**updates**, **interview**, or **long, many topics** (which keeps the labels of its own kind). If the
person asked for a reader's shape (a quick recap, decisions and actions, what's mine), the kind still
decides the labels.

Tell the person in a line which kind and which summary, and why ("An exploration: Victor says three times
these are his own views, and nothing was put up for a decision. I'll write an exploration summary."). When
it isn't clear, ask before writing. If the person named a summary, use theirs.

## 3. Run the two readings, each in its own subagent

Start **two subagents at the same time**, each with the brief in this skill's folder and the transcript's
path. Each one reads the **whole transcript** itself, from `## Transcript` to the end; neither sees the
other's output.

- **Discussion reading**: the brief in [discussion-pass.md](discussion-pass.md). It splits the meeting into
  topic sections and, for each, gives the time range, the documents discussed (resolved to paths in the
  repository, or marked *not found in the repository*), the discussion points labelled and with whose they
  are, and the open questions.
- **Decisions and actions reading**: the brief in [decisions-pass.md](decisions-pass.md). It lists every
  decision (decided or proposed, and who a proposed one waits on), every action someone took on, and every
  point that **sounds like a decision but isn't one** (an idea, a view, an earlier decision questioned),
  each with a timestamp and a short exact quote. It keeps what was asked but not accepted in a separate
  list, and flags speaker labels that are wrong.

Give each subagent: the brief's text, the transcript's path, the project folder, who the speakers are, the
kind of meeting you picked, the labels and rules from the transcript-summary prompt, and the project's
words (journey, flow, step, lead, document, and any the project's `CLAUDE.md` or `AGENTS.md` adds). Ask each
to return its result as Markdown in its final report.

Where the assistant can't start subagents (some Codex setups), do the two readings yourself, one after the
other, reading the whole transcript afresh for each and following each brief as written. Never fold them
into one: the second reading is the check on the first. A short call (under half an hour, one topic) still
gets both readings; they are quick.

## 4. Merge into the summary

Write `<transcript>.summary.md` beside the transcript (for `Transcripts/fathom/2026-12-08_tcc_210549372.md`,
that is `Transcripts/fathom/2026-12-08_tcc_210549372.summary.md`), in the prompt's shape for the summary you
picked. Its title is `# <meeting>, <day held>: <summary name, lower case>` (for example *exploration
summary*). The header always has:

- `- **Held:**` (day, times, length, breaks), `- **Who came:**` (and who was expected and didn't come),
  `- **Transcript:**` (its path, and the recording's id);
- `- **Written following:** the transcript-summary prompt, <summary> (<kind of meeting>: <why, in a few
  words>)`. If the project overrides the prompt with its own file, write "the project's own transcript-summary
  prompt". This line is never left out: it says how to read every label in the summary.

Where the two readings disagree:

- A decision or action the decisions reading found that the discussion reading has no section for: find its
  place in the transcript and put it in the right section; if a whole topic was missed, add the section.
- A point one reading calls a decision and the other an idea or a view: go back to the transcript at that
  time and settle it from what was said. When it stays unclear, write the weaker label (*proposed* rather
  than *decided*, *idea* rather than *proposed*) and say so in the notes.
- Sections that are too fine (a minute or two each, no decision) join the nearest related section; aim for a
  section per topic a reader would name, often 8 to 15 for a two-hour meeting.
- Who said something: the decisions reading's flags on speaker labels win over the label in the transcript;
  say in the notes that attribution follows the content.

A worked example of a sectioned summary of a 2 h 35 min, ten-topic meeting is
`Transcripts/fathom/2026-12-08_tcc_210549372.summary.md` in The Coherence Company's repository.

## 5. Check it

- **Against the transcript.** Every decision, action, quote and timestamp in the summary is in the
  transcript at that time. Open the transcript at each decision's timestamp and read it.
- **The labels.** Read every point labelled *decided* or *proposed*, and every next step: is it in the
  transcript as that, or is it someone's idea or view? Read every sentence with *will* in it: does it say
  what someone decided or took on, or does it turn an idea into a plan?
- **Documents.** Each path in the summary exists (`ls` it). A document not found stays marked *not found in
  the repository*, with where it lives if the meeting said (Google Drive, Miro).
- **Private things.** `python3 .imagineering/holon guard scan-text < <transcript>.summary.md`. Take out
  contact details, money details that aren't examples, and anything said in confidence.
- **Direct language,** the project's own words, and nothing added that wasn't said.

## 6. Keep it and show it

- Write the page: `python3 .imagineering/holon doc-page <transcript>.summary.md --why "page for the <summary name> of <meeting>"`.
  It writes `<transcript>.summary.html` beside it. Open it and check it reads well.
- Show the person the summary. Start with the kind of meeting and the prompt it followed, then what was
  decided (or that nothing was), the main points with whose they are, the next steps and the notes on the
  transcript. Say that it is a draft for the people who were there to check.
- Commit the summary and its page after the person has looked at them, and offer to push after saying what
  will go.

## 7. Offer to log the meeting

Offer to hand over to `log-meeting` to record the meeting's notes and its decisions and to-dos. The summary
is its draft: `log-meeting` still confirms every decision, its state and every owner with the person before
recording anything. It records nothing from **Asked, not yet taken on** as a to-do, and no idea or view as
a decision. The ideas it lists are what `log-meeting` offers to keep as idea threads.

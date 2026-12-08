---
name: Transcript summaries
for: summing up a transcript (a meeting, a call, an interview, a workshop) in the shape a reader needs
drafted: 7 Dec 2026, at Victor Vorski's request; sectioned summary added 8 Dec 2026, at Victor's request
kept: each project has its own copy in .imagineering/project/prompts/transcript-summary.md, made from this one when the project is set up or upgraded; edit the copy there
---

# Transcript summaries

The same transcript gets summed up in different ways for different readers. Pick the one you need and paste
it in Claude Code or Codex in the project folder, with the transcript's file (or the recording: it is
transcribed first). Each one is a draft for you to check.

Summing up is reading. To **record** the meeting (its notes, decisions and to-dos on the project's pages),
ask to *log the meeting*: that confirms each decision and owner with you first.

## The prompts to paste

**1. Quick recap** (a few lines, for someone who missed it):

```
Give me a quick recap of <transcript>: what it was about, what was decided and what happens next, in five lines at most. Follow our transcript-summary prompt.
```

**2. Meeting summary** (the full account, to share with the team):

```
Write a meeting summary of <transcript> for the team. Follow our transcript-summary prompt.
```

**3. Decisions and actions** (only what was agreed and who does what):

```
List the decisions and actions in <transcript>, each with who and by when, and mark what is agreed and what is only proposed. Follow our transcript-summary prompt.
```

**4. What's mine** (what the transcript means for one person):

```
What in <transcript> is for me, {name}: what I took on, what I was asked, and what affects my work? Follow our transcript-summary prompt.
```

**5. Interview or research notes** (what we learned, for an interview, a user call or an expert conversation):

```
Sum up <transcript> as interview notes: who it was with, the main things we learned, notable quotes, surprises, and open questions. Follow our transcript-summary prompt.
```

**6. Sectioned summary** (a long meeting that covered several topics and several documents):

```
Write a sectioned summary of <transcript>: one section per topic, each with its discussion points, its decisions and the documents it touched, then all decisions and actions in one list. Follow our transcript-summary prompt.
```

The assistant uses the `summarise-meeting` skill for this one: two readings of the whole transcript, one for
the discussion and one for the decisions and actions, merged and checked, kept beside the transcript with its
page.

**7. Themes across several** (a set of calls or interviews):

```
Read the transcripts in <folder> and sum up the themes across them: where people agree, where they differ, and what only one person raised. Follow our transcript-summary prompt.
```

## For the assistant: rules for every summary

- **Only what was said.** Never add a decision, a task, a number or an opinion that isn't in the transcript.
  Where the transcript is unclear (crosstalk, a name misheard, a question left hanging), say so.
- **Name speakers as the person confirmed them.** If the transcript only has *Speaker 1*, ask who that is
  rather than guessing.
- **Agreed or proposed.** A decision is *agreed* only if the people who could decide it did, in the room.
  Otherwise it is *proposed*, with who it waits on.
- **Nobody gets a task they didn't take on.** An action someone was asked for but didn't accept is a
  question for them, not their task.
- **Quote sparingly and exactly,** with who said it. Short quotes only.
- **Plain words,** the project's own (journey, flow, step, lead, document), short sentences, no padding.
- **Keep private things private.** Before keeping or sharing a summary, pass it through the guard
  (`python3 .imagineering/holon guard scan-text`) and leave out contact details, money details and anything
  said in confidence.

## Shapes

- **Quick recap:** five lines at most. What it was, the decisions, what's next.
- **Meeting summary:** title, date held, who came; a few paragraphs on what was discussed; **Decisions**
  (agreed / proposed); **Actions** (who, what, by when); **Open questions**; where the transcript is.
- **Decisions and actions:** two lists, nothing else. Each decision in a sentence anyone could act on.
- **What's mine:** what they took on, what they were asked (and haven't yet agreed to), what was decided that
  changes their work, and anything said about their work.
- **Interview notes:** who and when; the five or so main things learned, each with the evidence; two or
  three quotes; surprises; open questions and who could answer them.
- **Sectioned summary:** a header (title, date held and length, who came, where the transcript and the
  recording are); **Topics at a glance** (one line per section, in the order they came up); then **one section
  per topic**, in meeting order, each with: the time range, **Documents** (each one discussed, linked to its
  file in the repository, or marked *not found in the repository*), **Discussion points** (who said what,
  short), **Decisions** (agreed / proposed, each with who it waits on), **Open questions**. Then **All
  decisions** (numbered, each pointing to its section), **Actions** (who, what, by when, only what someone took
  on), **Documents discussed** (every document across the meeting, with the sections that touched it), and
  **Notes on the transcript** (diarization errors, gaps, where the machine summary is wrong). A section is a
  topic, not a time slice: a topic that returns later in the meeting stays in its own section with both time
  ranges. Small talk gets no section. Check each machine-made summary (Fathom's) against the transcript;
  never copy it. Made with the `summarise-meeting` skill.
- **Themes across several:** each theme with which conversations raised it; agreements, disagreements,
  and one-offs; then what to ask next.

Offer, after any of them, to log the meeting (so its decisions and to-dos are recorded) if it isn't already,
and to keep the summary beside the transcript in `Transcripts/`.

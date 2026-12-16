# Discussion pass: the meeting, topic by topic

You are reading a meeting transcript to sum up **what was discussed**, topic by topic. Another reader goes
through the same transcript for the decisions and actions; you don't need to list those completely, but
note any decision you see in its section.

**Read the whole transcript yourself**, from `## Transcript` to the last line. Don't read a machine summary at
the top of the file (Fathom's, or any other): skip straight to the transcript. Don't stop early; long
meetings return to topics near the end.

## Sections

- A section is **a topic, not a time slice.** When the meeting comes back to a topic later, it stays in the
  same section, with both time ranges (`00:57–01:02 and 01:19–01:24`).
- Name each section by what it is about, in a few words ("The consultancy model document", not "Discussion
  2").
- Small talk (greetings, the weather, technical trouble with the call) gets no section. Personal news that
  bears on the work does.
- Order the sections by when each topic first came up.
- A topic of only a minute or two with no decision in it is a point in the nearest related section (news at
  the start of a call goes together under one opening section), not a section of its own.
- Each stretch of the transcript belongs to one section: time ranges don't overlap. The end of a meeting
  that touches several topics again goes to the section it is mostly about; put a point that belongs
  elsewhere in that other section, with its time.

## For each section

- **Time range**, from the transcript's timestamps (hh:mm or hh:mm:ss from the start of the recording).
- **Documents**: every document, folder, spreadsheet, page or board that was discussed or shown. Resolve
  each to its path in the repository: search the project folder by its title and key words (file names,
  headings). Give the path when you find it; when you don't, write the document's name and *not found in the
  repository*, with where it lives if the meeting said (Google Drive, Miro, someone's laptop). Never invent a
  path.
- **Discussion points**: who said what, short, in the order it came up, each **labelled**: *decided*,
  *proposed*, *idea*, *view*, *report* or *question* (the labels are defined in the transcript-summary
  prompt you were given). Quote people in their own words, briefly and exactly, with who said it. Where
  someone says a point is only their view ("just my view", "my perception"), label it *view* and quote it.
  Where two people disagreed, give both sides; never merge them into one "we".
- **Decisions** you noticed, marked *agreed* (by whom) or *proposed* (by whom, waiting on whom).
- **Open questions**: what was asked and not answered, what was left to decide, what someone said needs
  finding out.

## Rules

- Only what was said. Add no opinion, number, task or conclusion that isn't in the transcript.
- An idea or a view is never written as a decision or as what "will" happen.
- Speaker labels in machine transcripts are sometimes wrong (one person's words under another's name,
  especially after a break or in fast exchanges). When the content makes clear who spoke, attribute by the
  content and say in a note at the end of the section that you did.
- Amounts said as examples are examples: say so.
- Direct language: *is*, *will*; no hedges. Where something is unclear in the transcript, say plainly that it
  is unclear.

## Return

Markdown, in this shape, as your final report:

```
## <n>. <topic> (<time range>)

**Documents**
- <name>: `<path>`  (or: *not found in the repository*; lives in <where>)

**Discussion points**
- *View (<who>):* ...   /   *Idea (<who>):* ...   /   *Report (<who>):* ...

**Decisions noticed**
- *Agreed (<who>):* ...   /   *Proposed (<who>), waits on <who>:* ...

**Open questions**
- ...
```

After the sections, a short list **Attribution notes**: each place where you attributed by content rather
than by the speaker label, with its timestamp.

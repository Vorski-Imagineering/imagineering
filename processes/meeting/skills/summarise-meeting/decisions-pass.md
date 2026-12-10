# Decisions and actions pass

You are reading a meeting transcript to find **every decision and every action**, with evidence. Another
reader goes through the same transcript for the discussion, topic by topic; your list is the check on
theirs, so be complete.

**Read the whole transcript yourself**, from `## Transcript` to the last line. Don't read a machine summary at
the top of the file (Fathom's, or any other): skip straight to the transcript. Decisions are often said in
passing ("let's do that", "OK, so Thursday"), and the last minutes of a long meeting hold many of them.

## Decisions

A decision is something the meeting settled about what will be done or how.

- **Agreed** only if the people who could decide it did, in the meeting, in words ("yes", "agreed", "let's
  do that", or taking it up and acting on it). Name who agreed.
- **Proposed** when someone put it forward and it wasn't taken up, was disagreed with, or needs someone not in
  the room (a board, a client, a member who was absent). Name who proposed it and who it waits on. If
  someone disagreed, say so.
- Each decision in one sentence anyone could act on.

## Sounds like a decision, isn't one

List separately every point a quick reader (or a machine summary) would take for a decision but that the
transcript shows is not one:

- an **idea**: floated to think about ("I wonder if…", "maybe we could…"), not put up for a decision;
- a **view**: someone's own reading ("I think spring is not going"), especially where they said so ("this
  is my personal opinion", "it doesn't need to be true");
- an earlier decision **questioned, not undone**: it is open again, not cancelled.

Give each with whose it is, the timestamp and the quote that shows what it is; for an idea, also what
others added to it. In an exploration this list
is often longer than the decisions, and it may be the only list with anything in it.

## Actions

An action is something **someone took on**: "I'll do X", "I can do that by Friday", or a clear yes to being
asked.

- One owner per action (or the people who took it on together), what, and by when if a date was said.
- **Asked, not taken on**: someone was asked or it was suggested they do something, and they didn't accept
  ("yeah" to an idea is not taking on a task). These go in their own list, never among the actions.
- **Named, no owner**: something the meeting said needs doing, with nobody taking it on.

## Evidence

For every decision and every action: the **timestamp** where it was settled (hh:mm:ss) and a **short exact
quote** (a few words to one sentence) from the transcript, with who said it. Copy the quote exactly as the
transcript has it.

## Speaker labels

Machine transcripts sometimes put one person's words under another's name. Flag every place where the
content shows the label is wrong (someone answering their own question, a person speaking of themselves in
the third person, a known fact about who did what), with its timestamp and who actually spoke. Flag repeated
or missing stretches too.

## Rules

- Only what was said. Never add a decision, task, owner or date that isn't in the transcript.
- A loose next step ("let's try Friday") is an action marked *tentative*.
- Direct language: *is*, *will*; no hedges. Where it is unclear whether something was agreed, say so plainly
  and list it as proposed.

## Return

Markdown, in this shape, as your final report:

```
## Decisions

| # | Decision | State | Who | When | Evidence |
|---|---|---|---|---|---|
| 1 | ... | Agreed / Proposed, waits on <who> | <who agreed or proposed> | hh:mm:ss | <who>: "<quote>" |

## Actions

| Who | What | By when | When said | Evidence |
|---|---|---|---|---|

## Sounds like a decision, isn't one

- Idea / View / Open again (<who>): <the point> (hh:mm:ss, <who>: "<quote>")

## Asked, not taken on

- <who was asked>: <what> (hh:mm:ss, <who>: "<quote>")

## Named, no owner

- <what> (hh:mm:ss)

## Speaker labels and gaps

- hh:mm:ss: labelled <name>, spoken by <name> (why: ...)
```

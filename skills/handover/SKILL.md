---
name: handover
description: Save the state of a working thread (an assistant session) in the project's repository so another person or session can pick it up without the transcript, sorted as a note or a mission (a flow on a journey), for one session or, from a coordinating session, for all of the day's sessions. Use when someone says "hand this over", "save where this thread is", "so someone else can pick it up", "turn this session into a flow", "save today's sessions", "which sessions are worth keeping", or when `wrap-up` finds a thread that continues. To close a session use `wrap-up`; run this first when the thread goes on.
---

# Handover

A session's state lives only in its transcript, on one computer. A handover note puts it in the repository, where the next person or session finds it. Notes go to `Documents/handovers/<YYYY-MM-DD>-<slug>.md`, with an index, and the folder is recorded as one document.

Words: a **journey** is a process, a **flow** is one time a journey is run, a **document** is an artifact (the commands and data call them `process`, `run` and `artifact`).

Two ways to use it. **One session** hands over its own thread. A **coordinator** hands over many sessions: it lists them, triages them in one list, asks each session to write its own note, then records and commits once. Without the Claude desktop session tools (Codex, a plain terminal) there is no list of sessions to read or message: hand over the current session only, and say so.

## When the thread is this session

Do it here: only this session knows the whole thread.

1. **Sort it:** note or mission ("Note or mission" below), then what it becomes ("What the thread becomes"). Say in a line which, and which of the five signals hold. A mission is proposed, never started, until its lead says yes.
2. **Write the note** from the template, at `Documents/handovers/<YYYY-MM-DD>-<slug>.md` (the date the thread started; a short slug). If a note for this thread exists (look in the folder and the index), update it; never write a second one. Add or update its line in `Documents/handovers/index.md`.
3. **Check it:** `python3 .imagineering/holon guard scan-text < <note>`. Take out whatever it flags.
4. **Show the person** the note and the list of records it implies (decisions, to-dos, steps to give, the flow to start). Record only what they confirm, through `holon` with `--why` (see "Recording").
5. **Commit:** run `git status --porcelain` first and add only the note, the index and the files this thread made (`git add <paths>`, never `git add -A`: other sessions leave files). Push only on the person's yes, after saying what a push shares.

## When handing over many sessions (from a coordinating session)

Needs the session tools (`mcp__ccd_session_mgmt__list_sessions`, `list_events`, `send_message`). If they are not there, do "When the thread is this session" and stop.

1. **List them:** the day's sessions for this project (`list_sessions`, filtered to the project's folder and the date). Read each with `list_events`, only to read.
2. **Triage** every session in one list for the person: session, what it did, note or mission (with the signals that hold), which siblings it merges with, which journey or existing flow it belongs to, already saved or not. Trivial ones get a line, not a note. Also read the notes already in `Documents/handovers/`: a thread may only need an update.
3. **On the person's yes, ask each session that needs a note to write its own**, one message per session, to sessions that are still running and to those that are not (`send_message` wakes a stopped session). A note written from another session's transcript is thinner than one the thread writes itself, so ask the thread first. The message says: use the `handover` skill, section "When the thread is this session"; **write the note file only** (`Documents/handovers/<date>-<slug>.md`); no `holon` commands, no index edit, no commit, no push; then report the file name and one line. Many sessions writing records at once collide in the data files and the index.
4. **A session that doesn't answer** (it cannot be woken, or does not reply): write its note here from its transcript, and say so in the note ("written from the transcript by another session").
5. **Check git before the one central commit:** `git status --porcelain`. Sessions leave uncommitted files: the notes you asked for, but also files their threads made. Sort each file: belongs to a note (commit with it), belongs to something else (show the person; leave it), or looks like a stray (ask). Never `git add -A`.
6. **Record and commit from this one session**, one list at a time, after the person confirms it: write the index, run the guard on every note (`python3 .imagineering/holon guard scan-text < <note>`), record the folder, decisions, to-dos and flows ("Recording"), then commit. Push on the person's yes.
7. **Archive a session only after its note is pushed and the person says yes** (`archive_session`). Never before, never on your own.

Never message a session, start a flow or record a decision without the person's say.

## Note or mission

Free-flowing threads stay a **note**. A thread that has grown into a piece of work becomes a **mission**, which is a flow on a journey, with its own folder and documents. There is no separate "mission" record: a mission *is* a flow.

**Look for siblings first.** Before sorting a thread, check whether other threads (today's sessions, and the notes already in `Documents/handovers/`) work on the same question. Siblings become one mission, not several. Say which threads you would merge and why. Merge first, then count the signals on the merged whole.

**It is a mission when at least three of these hold:**
1. **It can be finished.** You can say "done when …" in one line.
2. **It has, or will have, more than one document.**
3. **More than one person has to act on it or agree to it.**
4. **It runs past one session**, or someone will come back to it next week.
5. **A journey fits its shape** (below).

With two or fewer, it stays a note. When unsure, it stays a note. Promoting later costs one command; a flow nobody moves costs attention on every dashboard.

**Which journey.** Take it from this project's catalogue, never from memory: `.imagineering/viewer/about.html` or `.imagineering/catalogue.js` list the journeys, and `python3 .imagineering/holon find --type run` shows the flows already going. Match the mission's shape to one journey's purpose and steps. Rules:

- A mission that belongs under a flow already running is a child flow of it (`--parent <run id>`) or the parent's own step. Never a second flow on the same question.
- If two journeys fit, say so in a sentence each and let the person choose. If none fits, say that no journey fits, keep the note, and mention the gap to the person (`wrap-up` can turn it into a plugin issue). Don't stretch a journey to fit.

**Promoting a note to a mission** happens only on the lead's yes: start the flow with the `start-run` skill, move the thread's documents into the flow's folder or link them with `holon link`, and keep the handover note as the flow's running state, linked with `--run`. Update the note at the end of each session that works on the mission.

## What the thread becomes

| The thread is | It becomes | Where |
|---|---|---|
| A quick question, answered, nothing open | nothing; a line in the day's check-in | none |
| Work on a flow that exists | the flow's note; give the steps done | the note, linked with `--run <flow>` |
| A finished piece of thinking or writing | a document | the file where it belongs, recorded with `files` |
| An open question to investigate, with sources | a flow on the journey that fits (if the catalogue has one), started on the person's yes | the flow's folder; the note is its brief |
| A decision said aloud | a decision, agreed or proposed, with who | `holon add artifact --type decision` |
| A task someone took on | a to-do with its owner | `holon add artifact --type to-do` |
| A way of working to repeat | a prompt, a skill, or a step in a journey | the project's agreed place for it |
| Work in another repository (the plugin, another project) | that repository's issue or pull request | not here; a line in the check-in |

A thread can be several of these. A brainstorm that ended in two decisions and a to-do is a document plus three records.

## The note

```markdown
# Handover: <title>

- **Session:** <session title>, <start date> to <last date>; <who worked in it>
- **Becomes:** <document / flow note / flow / nothing>; flow: <flow id or none>
- **Lead (responsible):** <person>
- **State:** finished / in progress / stalled
- **Written by:** the thread / another session, from the transcript

## What it is about
Two or three sentences. What was asked, in the person's own words.

## Where it stands
What exists now, with links to the files and commits.

## Decided
- <decision>: agreed by <who>, <date> / proposed by <who>, not agreed

## Open
- <question>: who answers it

## Next step
One step, who takes it, and what they need to start.

## To pick it up
What to read first (files, in order), and what not to redo.
```

Rules for the note:
- Quote people in their own words. Mark what is agreed and what is only proposed.
- Link files; don't copy them. Never paste a transcript.
- No contact details, credentials or keys.
- Write directly: *will*, *is*, no hedges.

## The index

`Documents/handovers/index.md` is a table, newest first: date, title (linked to the note), state, lead, flow or none. Only one session edits it at a time (the coordinator, or the single session). Rebuild it from the notes' own first lines if it has drifted.

## Recording

Only `holon` writes project data. The folder is one document, made once and kept (check `python3 .imagineering/holon find --type document --text Handovers` first; if it exists, update it instead):

```
python3 .imagineering/holon add artifact --type document --title "Handovers" \
  --set purpose="where each working thread stands, so someone else can pick it up" --set owner=<lead id> \
  --set files='["Documents/handovers/"]' --why "handover notes of the working sessions"
```

For a note that belongs to a flow, link it: `python3 .imagineering/holon link <document id> --run <run id> --step <step> --role uses --why "…"`.

Decisions, to-dos, files to keep and steps done: the commands in the `wrap-up` skill (`holon add artifact --type decision …`, `--type to-do …`, `holon give <run id> <step> --why "…"`). A flow is started only with `start-run`. Then `python3 .imagineering/holon check`.

## Rules

- The person decides: what is a mission, what is recorded, what is pushed, what is archived.
- Ask the thread to write its own note; write it from a transcript only when the thread cannot answer, and say so in the note.
- Check git status before any central commit; add paths, never everything.
- Many sessions write files only. One session records, commits and pushes.
- Nothing from a transcript that the guard flags goes into a note.

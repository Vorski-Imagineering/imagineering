---
name: log-meeting
description: Log a meeting from its transcript or notes: a short account, the day it was held, who came, the decisions (agreed or proposed, with where they came from and what they replace), the to-dos and the ideas raised, each confirmed with the person before it is recorded. Works for a meeting in a flow and for a past meeting with no flow, one or a whole folder of transcripts. Use for the "Log the meeting" step, or when someone says "log the meeting", "here's the transcript", "log these calls", "write up what we decided".
---

# Log the meeting

Two cases, the same steps:

- **In a flow** (the "Log the meeting" step of a meeting flow): add `--run <run id> --step log` to what you record, and give the parts at the end (step 5).
- **A past meeting with no flow** (a call logged afterwards, an export from a recording service): record the same things without `--run`, `--step` or any `give`; the notes and decisions stand on their own and show on the Conversations and Decisions pages.

1. **Get the material:** for a transcript, our own summary from `summarise-meeting` (`<transcript>.summary.md`) is the draft: make one first if there is none. It says which kind of meeting it was and which prompt it followed; still confirm everything in step 3. Without a transcript: notes, or the person telling you. A recording service's summary (Fathom's key takeaways, next steps, action items) is never used, not even as a list of candidates. Pass it through the guard first: `python3 .imagineering/holon guard scan-text < <file>`. Remove contact details and anything else it flags before keeping it. If the transcript is kept, save it in `Transcripts/<date>-<slug>.md` (or leave it where it already is in `Transcripts/`) and list it in the notes' `files` and `transcript`.
2. **Draft**, and show the person:
   - the day it was **held** (from the transcript's date or the person; not today, unless it was today);
   - a short account (what was talked about, in a few paragraphs), saying what kind of meeting it was and which summary it comes from; in an exploration, the account carries the ideas and views, each with whose it is;
   - who came;
   - each **decision**, in a sentence anyone could act on, with who agreed, and whether it is **agreed** or only **proposed** (put forward, waiting on a board, a vote or someone not in the room). An idea or a view is not a decision, not even a proposed one: it stays in the account. An exploration often has no decisions at all; then record none. If it changes an earlier decision, find that one (`python3 .imagineering/holon find --type decision --text "<words>"`) and say which it replaces;
   - each **to-do**, with one owner and a date if one was said;
   - each **idea** worth keeping (raised, not settled, not taken on), with who raised it. Check the ideas already open (`python3 .imagineering/holon find --type run --text "Idea:"`): one may have been added to rather than raised.
3. **Confirm** every decision, its status and every owner with the person before recording. Nobody gets a task they didn't take on: if unsure, record it as a question, not a to-do. A decision nobody in the room could make is `proposed`, not `agreed`.
4. **Record**, notes first so the decisions can point at them:
   - the notes: `python3 .imagineering/holon add artifact --type meeting-notes --title "<meeting> notes" [--run <run id> --step log] --set held_on=<YYYY-MM-DD> --set attended='["<ids>"]' --set body=- --why "logged the meeting" <<'MD'` … `MD`;
   - each decision: `python3 .imagineering/holon add artifact --type decision --title "<short>" [--run <run id> --step log] --state agreed --set decided_on=<the day it was held> --set by='["<ids>"]' --set source=<notes id> --set body="<the decision and why>" --why "decided at <meeting>"`. Use `--state proposed` for one still awaiting agreement (the band follows the state). For one that changes an earlier decision, add `--set replaces=<old decision id>`: once it is agreed, the old one is marked superseded. When a proposed decision is later agreed: `python3 .imagineering/holon set <id> state=agreed --why "<who agreed, where>"`. A decision that came from a document rather than a meeting takes that document's id (or its file, or web address) as `source`;
   - each to-do: `python3 .imagineering/holon add artifact --type to-do --title "<task>" [--run <run id> --step log] --set owner=<id> --set due=<date> --why "agreed at <meeting>"`;
   - each idea the person wants kept: open a thread, or add to an open one, as in the `idea` skill (`--parent <meeting run id>` when the meeting is a flow). Ideas they don't want kept stay in the notes only;
   - if the meeting served a heading of a chapter being planned, add `--set outline=<heading id>` to its decisions.
5. **In a flow only:**
   - attendance: `python3 .imagineering/holon give <run id> hold --person <id> --why "came to the meeting"` for each person who came;
   - the step: `python3 .imagineering/holon give <run id> log --artifact <notes id> --why "meeting logged"`.
6. Run `python3 .imagineering/holon check`, then say what was recorded in two or three lines. Offer, as questions, any follow-up flow the meeting pointed to. Commit, and offer to push after saying what will go.

## A folder of transcripts (Fathom and the like)

When the person points at a folder of exported calls, such as `Transcripts/fathom/*.md`, log **each file as its own meeting notes**, oldest first, as a past meeting with no flow (unless they say a call belongs to a flow):

- A Fathom export starts with its own summary (key takeaways, topics, **Next steps** or **Action items**) followed by `## Transcript`. Don't use that summary: take `held_on` from the export's date, who came from the speakers (confirm who each is; add anyone new as a person only on the person's say-so), and everything else from our own summary of the transcript (`summarise-meeting`, one per call). Take Fathom's summary out of the file when it is kept in the project.
- Confirm each decision and to-do from our summary exactly as in step 3.
- Point `files` and `transcript` at the export where it is (`Transcripts/fathom/<file>.md`); don't copy it. Skip a call already logged (`python3 .imagineering/holon find --type meeting-notes --text "<title>"`).
- Show the drafts for all the calls together before recording, so the person can confirm the decisions across them and catch one that replaces another.

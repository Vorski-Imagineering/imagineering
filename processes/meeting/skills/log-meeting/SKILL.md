---
name: log-meeting
description: Log a meeting from its transcript or notes: a short account, who came, the decisions and the to-dos (each confirmed with the person before it is recorded). Use for the "Log the meeting" step, or when someone says "log the meeting", "here's the transcript", "write up what we decided".
---

# Log the meeting

1. **Get the material:** a transcript file, notes, or the person telling you. Pass it through the guard first: `python3 .imagineering/guard.py scan-text < <file>`. Remove contact details and anything else it flags before keeping it. If the transcript is kept, save it in `Transcripts/<date>-<slug>.md` and list it in the notes' `files`.
2. **Draft**, and show the person:
   - a short account (what was talked about, in a few paragraphs);
   - who came;
   - each **decision**, in a sentence anyone could act on, with who agreed;
   - each **to-do**, with one owner and a date if one was said.
3. **Confirm** every decision and every owner with the person before recording. Nobody gets a task they didn't take on: if unsure, record it as a question, not a to-do.
4. **Record:**
   - the notes: `python3 .imagineering/holon.py add artifact --type meeting-notes --title "<meeting> notes" --run <run id> --step log --set attended='["<ids>"]' --set body=- --why "logged the meeting" <<'MD'` … `MD`;
   - each decision: `python3 .imagineering/holon.py add artifact --type decision --title "<short>" --run <run id> --step log --set by='["<ids>"]' --set decided_on=<date> --set body="<the decision and why>" --state agreed --band finished --why "decided at <meeting>"`;
   - each to-do: `python3 .imagineering/holon.py add artifact --type to-do --title "<task>" --run <run id> --step log --set owner=<id> --set due=<date> --why "agreed at <meeting>"`;
   - attendance: `python3 .imagineering/holon.py give <run id> hold --person <id> --why "came to the meeting"` for each person who came;
   - the step: `python3 .imagineering/holon.py give <run id> log --artifact <notes id> --why "meeting logged"`.
   If the meeting served a heading of a chapter being planned, add `--set outline=<heading id>` to its decisions.
5. Say what was recorded in two or three lines. Offer, as questions, any follow-up run the meeting pointed to. Commit, and offer to push after saying what will go.

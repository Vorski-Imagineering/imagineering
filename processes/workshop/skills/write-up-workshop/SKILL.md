---
name: write-up-workshop
description: Write up a workshop from its filled page: a summary with the open questions, and the decisions and to-dos, each confirmed with its people before it is recorded. Use for the "Write it up" step, or when someone says "write up the workshop", "what did we decide in the workshop?".
---

# Write up the workshop

1. **Read** the filled page (the workshop document's first file): the answers, readbacks and open questions. Write only from the page, the workshop's own record (`<page>-answers.md` and its log) and the transcript. **Never relay a recording service's summary** (Fathom's, Zoom's or any other): it turns what was said into what was decided, and a stated pay expectation once became a commitment. If a transcript file starts with such a summary, don't read it, and take it out of the file when the file is kept in the project (see `summarise-meeting`).
2. **Draft**, and show the person:
   - a summary: what was shared, where people differed, what is still open;
   - each **decision**, in a sentence anyone could act on, with who agreed;
   - each **to-do**, with one owner and a date if one was said;
   - at most three suggested next actions, marked as proposals, noting overlaps, dependencies and anything missing;
   - a short retro at the end of the summary, under the heading **What we'd do differently**: did the workshop reach the outcome in its brief, which slides and questions worked, which dragged, and what the next design should change. Ask whoever facilitated; keep it to a few lines. `plan-workshop` reads it next time.
3. **Confirm** every decision and every owner with the person before recording. Nobody gets a task they didn't take on: if unsure, it stays an open question.
4. **Record:**
   - the summary: `python3 .imagineering/holon add artifact --type summary --title "<workshop> summary" --run <run id> --step write-up --set from='["<workshop id>"]' --set body=- --why "wrote up the workshop" <<'MD'` … `MD`;
   - each decision: `python3 .imagineering/holon add artifact --type decision --title "<short>" --run <run id> --step write-up --set by='["<ids>"]' --set decided_on=<date> --set body="<the decision and why>" --state agreed --band finished --why "decided in <workshop>"`;
   - each to-do: `python3 .imagineering/holon add artifact --type to-do --title "<task>" --run <run id> --step write-up --set owner=<id> --set due=<date> --why "agreed in <workshop>"`;
   - the step: `python3 .imagineering/holon give <run id> write-up --artifact <summary id> --why "workshop written up"`.
5. Say what was recorded in two or three lines. Offer, as questions, any follow-up run it pointed to. Commit, and offer to push after saying what will go.

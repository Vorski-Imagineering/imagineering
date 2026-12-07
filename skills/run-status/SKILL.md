---
name: run-status
description: 'Say where a flow stands: its lead, its steps, who has and hasn''t given their part, what''s overdue, its documents and the flows it set off. Use when someone asks "where are we with …?", "who hasn''t answered?", "what''s the status of Chapter 3?", "what''s left on the questionnaire?".'
---

# Run status

1. Find the run: `python3 .imagineering/holon find --type run --text "<words>"`. If several match, ask which.
2. `python3 .imagineering/holon status <run id> --json`.
3. Tell it briefly, in this order:
   - one line on where it stands (its state);
   - the step in focus: who has given their part, who still owes it, anything overdue;
   - the other steps only if they matter now (done, or next);
   - artifacts made so far, by title;
   - runs it set off, with their state.
4. Point to the page: `.imagineering/viewer/run.html?id=<run id>`.
5. If something is stuck (overdue, or no change for two weeks), say so once, and offer the obvious next move (a reminder with `remind`, or going on without someone). Don't nag.

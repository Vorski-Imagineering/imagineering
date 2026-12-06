---
name: next-step
description: Look across the whole project and propose the two or three most useful things to do next. Use when someone asks "what should we do next?", "what now?", "where should I put my time?", "what's stuck?", or at the start of a working session when they have no particular plan.
---

# Next step

1. Gather, quietly:
   - `python3 .imagineering/holon.py suggest --json` (overdue parts, runs a finished step could lead to, runs that have gone quiet);
   - `python3 .imagineering/holon.py waiting --json` (who owes what);
   - `python3 .imagineering/holon.py changes --since <a week ago>`;
   - the runs in focus: `python3 .imagineering/holon.py find --type run --band active` and `--band waiting`.
2. Choose **two or three** moves, not more. Prefer, in order: something only the person at the keyboard can do; something that unblocks other people; something that has stalled; a run a finished step suggested.
3. For each: what to do, why now (one line), and the exact first action ("Answer the goals questionnaire: five questions, about fifteen minutes").
4. A suggested run is a question, never an action: "The answers are in. Start a meeting to talk them through?" Start it only on a yes (with `start-run`).

## Rules

- Say it once. If the person moves on, don't repeat it.
- Don't invent urgency: if nothing is pressing, say so.

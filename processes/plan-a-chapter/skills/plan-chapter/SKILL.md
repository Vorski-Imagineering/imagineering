---
name: plan-chapter
description: Steer a "plan a chapter" flow over its weeks: where it stands, which step to open next, which shorter flows each step could set off (offered, never started), and keeping its outline and plan up to date. Use when someone says "let's plan the next chapter", "where are we with Chapter 3?", "what's next for the chapter plan?", or works on one of its steps.
---

# Plan a chapter

A long run. Its steps follow the run's **outline** (the headings the chapter is planned under) and set off shorter runs that people choose to start.

## Starting

Through `start-run` (process `plan-a-chapter`). If the person has their own outline, pass it as the run's outline: a list of `{id, heading, points, step}`, where `step` is the step that heading belongs to (`goals`, `people`, `business-model`, `organisation`, `agree-plan`). A heading with no matching step uses the closest one. Change it later with:

```bash
python3 .imagineering/holon set <run id> outline=- --why "<what changed>" <<'JSON'
[{"id": "what-are-we-doing", "heading": "What are we doing?", "points": ["Goals", "Definition of success"], "step": "goals"}]
JSON
```

## Each time

1. `python3 .imagineering/holon status <run id> --json`: say where it stands in three lines.
2. **The look-back first.** If the `look-back` step has no review yet, offer `look-back`.
3. **Open the step in focus** when the team is ready to work on it: `python3 .imagineering/holon step <run id> <step> --ask <ids> --asked "<what each gives>" --due <date> --why "..."`. Name in `--ask` only the people you are asking now: someone who already gave owes their part again when named. Steps can be worked in any order.
4. **Offer the shorter flows** the step may set off (see the step's `may_trigger` in `.imagineering/catalogue.js`), as questions. For "What are we doing" that is usually a questionnaire on goals and success first, then a meeting to agree. Start one only on a yes: `start-run <process> --parent <run id> ...`.
5. **Record what a step settles** against its heading, so the comparison page shows it: decisions and summaries with `--set outline=<heading id>`; for a heading's written part, a plan document with `sections`.
6. **Give the step** when the team says it is done: `python3 .imagineering/holon give <run id> <step> --person <id> --why "..."` for each person's part, or close it with `step <run id> <step> --band finished --state "<how it ended>" --why "..."`.

## Agreeing the plan

The last step brings the headings together into one `plan-document` with a section per heading, and the decisions behind it. What the plan sets going is offered as runs, one question each.

Point people to `.imagineering/viewer/chapter-comparison.html?run=<run id>` to see the last chapter and this one side by side.

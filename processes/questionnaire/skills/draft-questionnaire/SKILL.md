---
name: draft-questionnaire
description: Draft the questions for a questionnaire with the person who started it, and record them so the members find them waiting. Use for the "Draft the questions" step of a questionnaire run, or when someone says "let's write the questions", "draft the goals questionnaire".
---

# Draft the questions

The person who started the run drafts the questions with you. The members then answer in their own sessions.

1. **Find the run** (`python3 .imagineering/holon.py waiting --person <me> --json`, or the run the person names). Read where it came from: if it has a parent run (a chapter being planned), `python3 .imagineering/holon.py show <parent run id>` and use the step and outline heading it serves.
2. **Draft together.** Propose three to seven questions from what the person wants to learn. Each question:
   - is open (not yes or no) and asks one thing;
   - has a line of help saying what kind of answer is useful ("A sentence or two; name the one thing you'd most regret not doing").
   Add a sentence on why the questions are being asked. Change them until the person is happy. Fewer is better.
3. **Record the questionnaire**, with the questions as JSON on standard input (a quoted heredoc keeps apostrophes and quotes safe):

```bash
python3 .imagineering/holon.py add artifact --type questionnaire --title "<title>" \
  --run <run id> --step draft --set body="<why we're asking>" --set questions=- \
  --why "drafted with <name>" <<'JSON'
[{"id": "q1", "text": "<question>", "help": "<what helps>"},
 {"id": "q2", "text": "<question>", "help": "<what helps>"}]
JSON
```

4. **Give the step:** `python3 .imagineering/holon.py give <run id> draft --artifact <questionnaire id> --why "questions ready"`. The run moves on to everyone answering.
5. Tell the person who it is now waiting on and by when, and that each of them will see it when they open the project ("what's waiting on me?"). Offer to send them a short note with `remind`.
6. Commit: `git add -A && git commit -m "Questions for <run title>"`, and offer to push so the others can see them (say what will go).

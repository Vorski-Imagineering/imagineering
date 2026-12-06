---
name: answer-questionnaire
description: Walk one person through answering a questionnaire, one question at a time, in their own words, and record their answers. Use for the "Everyone answers" step of a questionnaire run, when my-part hands over a questionnaire, or when someone says "let me answer the questionnaire", "I'll do my answers now".
---

# Answer a questionnaire

1. **Who and what.** `python3 .imagineering/holon.py whoami` for the person. Find the questionnaire: `python3 .imagineering/holon.py status <run id> --json` lists the run's artifacts; `python3 .imagineering/holon.py show <questionnaire id>` gives its questions and why they are asked.
2. **Set the scene** in two lines: what it is for, how many questions, and that they can skip any or stop and come back.
3. **One question at a time.** Ask it with its help line. Take their answer as they give it. If it is unclear, ask one follow-up at most. If they want to skip, record the answer as empty. Don't argue, don't steer, don't add your own view.
4. **Read it back** at the end, all answers together. Tidy wording only with their say-so; their words stay theirs.
5. **Check for anything sensitive:** pass the answers through `python3 .imagineering/guard.py scan-text`. If it flags something (a phone number, an email), ask them to leave it out.
6. **Record the response** and give the step:

```bash
python3 .imagineering/holon.py add artifact --type response --title "<Name>'s answers: <questionnaire title>" \
  --run <run id> --step answer --set for=<questionnaire id> --set by=<me> --set answers=- \
  --why "<name> answered" <<'JSON'
[{"question": "q1", "text": "<their answer>"},
 {"question": "q2", "text": ""}]
JSON
python3 .imagineering/holon.py give <run id> answer --artifact <response id> --why "answered"
```

7. Say who it is still waiting on, or that everyone has answered and the answers can be brought together (`summarise-responses`).
8. Commit (`git add -A && git commit -m "<Name>'s answers: <questionnaire title>"`), say what a push would share, and push on their yes, so the others see it. If the push is refused because others pushed first, `git pull` (data files merge record by record), then push again.

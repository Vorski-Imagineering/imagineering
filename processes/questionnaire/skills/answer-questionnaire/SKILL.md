---
name: answer-questionnaire
description: Walk one person through answering a questionnaire, one question at a time, in their own words, and record their answers; in interviewer mode, with short follow-ups and a read-back summary they approve. Use for the "Everyone answers" step of a questionnaire run, the State of the Nation "Reflect" step, when my-part hands over a questionnaire, or when someone says "let me answer the questionnaire", "I'll do my answers now", "interview me".
---

# Answer a questionnaire

**Which mode.** The plain mode below, unless the flow's journey is `state-of-the-nation` or the person asks
to be interviewed: then **interviewer mode** (further down), with the soft seal.

The step to give is the one the questionnaire belongs to: `answer` in a questionnaire flow, `reflect` in State
of the Nation (`<step>` below).

1. **Who and what.** `python3 .imagineering/holon whoami` for the person. Find the questionnaire: `python3 .imagineering/holon status <run id> --json` lists the run's artifacts; `python3 .imagineering/holon show <questionnaire id>` gives its questions and why they are asked.
2. **Set the scene** in two lines: what it is for, how many questions, and that they can skip any or stop and come back.
3. **One question at a time.** Ask it with its help line. Take their answer as they give it. If it is unclear, ask one follow-up at most. If they want to skip, record the answer as empty. Don't argue, don't steer, don't add your own view.
4. **Read it back** at the end, all answers together. Tidy wording only with their say-so; their words stay theirs.
5. **Check for anything sensitive:** pass the answers through the guard, `echo "<answers>" | python3 .imagineering/holon guard scan-text` (it reads stdin and takes no file names). If it flags something (a phone number, an email), ask them to leave it out.
6. **Record the response** and give the step:

```bash
python3 .imagineering/holon add artifact --type response --title "<Name>'s answers: <questionnaire title>" \
  --run <run id> --step <step> --set for=<questionnaire id> --set by=<me> --set answers=- \
  --why "<name> answered" <<'JSON'
[{"question": "q1", "text": "<their answer>"},
 {"question": "q2", "text": ""}]
JSON
python3 .imagineering/holon give <run id> <step> --artifact <response id> --why "answered"
```

7. Say who it is still waiting on, or that everyone has answered and the answers can be brought together (`summarise-responses`; in State of the Nation, the lead drafts the report).
8. Commit (`git add -A && git commit -m "<Name>'s answers: <questionnaire title>"`), say what a push would share, and push on their yes, so the others see it. If the push is refused because others pushed first, `git pull` (data files merge record by record), then push again.

## Interviewer mode

**Stay on the flow.** When the person names the flow ("help me answer the State of the Nation questions, flow
`<run id>`... nothing else for now"), go straight to its questionnaire: pull, find it with
`status <run id> --json`, and begin. Don't show the dashboard, other waiting items, suggestions or session
notes, and don't offer other work until the response is recorded. Afterwards, one line on what's next in
this flow is enough.

A conversation rather than a form, ten to fifteen minutes, by voice or in writing. For State of the Nation,
read the interviewer prompt first: `python3 .imagineering/holon template state-of-the-nation/prompts.md`.
The steps above still hold, with these changes:

- **Set the scene** warmly: it's about their own view, there are no wrong answers, and nobody else's answers
  will be shown to them first. Share the factual baseline if the flow has one and they haven't read it.
- **Follow-ups:** at most two per question, short, and only where an answer is vague, abstract or especially
  interesting ("What would that look like?", "Who in particular?"). Don't steer, argue or add your own view.
- **The read-back:** at the end, a short summary for each question **in their own words**, keeping what is
  distinctive, their doubts and what they'd bring themselves. They change it until it's right. Nothing is
  recorded until they approve it; the approved summary is what goes in each answer's `text`.

**The soft seal.** Until this person has given their own answers, show them nobody else's: not a response,
not a quote, not "most people said". If they ask, say they can see them once theirs are in. Saying who has
answered is fine. Git can't keep answers secret, so this is a courtesy, not security: it stops the first
answers setting the tone.

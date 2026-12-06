---
name: summarise-responses
description: Bring a questionnaire's answers together into a summary: what most people said, where they differ, what nobody mentioned, with credited quotes, naming anyone who didn't answer. Use for the "Bring the answers together" step, or when someone says "summarise the answers", "what did everyone say?", "pull the responses together".
---

# Bring the answers together

1. **Gather.** `python3 .imagineering/holon.py status <run id> --json` for who answered and who didn't; `python3 .imagineering/holon.py show <id>` for the questionnaire and each response.
2. **If someone hasn't answered:** say who. If the deadline has passed or the person wants to go on anyway, close the answering step and open this one (that is their decision, not yours):
   `python3 .imagineering/holon.py step <run id> answer --band finished --state "closed without <names>" --why "<their reason>"` then
   `python3 .imagineering/holon.py step <run id> bring-together --why "going on without <names>"`.
3. **Write the summary** in Markdown, per question:
   - what most people said (say how many: "four of five");
   - where they differ, side by side, without picking a winner;
   - short quotes, each credited to its person;
   - what nobody addressed, if it matters.
   End with two or three lines on what stands out across questions. Don't add conclusions the answers don't support; if you note your own reading, label it as yours.
4. **Where it belongs.** If the run has a parent with an outline (a chapter being planned), set `outline` to the heading this serves, so it shows on the chapter comparison page.
5. **Record and give:**

```bash
python3 .imagineering/holon.py add artifact --type summary --title "Answers brought together: <questionnaire title>" \
  --run <run id> --step bring-together --set from='["<response ids>"]' --set missing='["<ids>"]' \
  [--set outline=<heading id>] --set body=- --why "brought the answers together" <<'MD'
<the summary>
MD
python3 .imagineering/holon.py give <run id> bring-together --artifact <summary id> --why "summary written"
```

6. Show it (`.imagineering/viewer/run.html?id=<run id>`) and offer, as a question, the meeting this could lead to ("Talk these through in a meeting?"). Start it only on a yes (`start-run meeting --parent <run id>`).
7. Commit, and offer to push after saying what will go.

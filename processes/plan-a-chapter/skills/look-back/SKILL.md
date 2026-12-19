---
name: look-back
description: Build the review of the last chapter for a "plan a chapter" flow, organised under the new chapter's outline: what was intended, what happened, what carries forward, each point cited to a source actually opened and labelled with how we know it. Use for the "Look back" step, or when someone says "review the last six months", "what happened last chapter?", "build the look-back".
---

# Look back

The review lets the team read the last chapter and the new one side by side, heading by heading. Its value is honesty: it must never present a guess as a finding.

1. **The outline.** `python3 .imagineering/holon show <run id>`: the review uses the run's outline headings as its sections.
2. **The sources.** Ask what covers the last chapter (a year review, decision and plan registers, meeting notes, a previous plan document), and where. Open each one you use. **Cite only what you opened**, by a path or link someone else can follow (for another repository: `<repo>:<path>`, with its GitHub link if it has one).
3. **For each heading:**
   - **intended:** what the last chapter set out to do here (from its plan or definition, quoted briefly);
   - **happened:** what actually happened, from the sources;
   - **carries forward:** what the new chapter inherits (unfinished work, lessons, commitments);
   - **evidence:** how we know: `reported` (someone said so), `observed` (seen in the records), `assumed`, `simulated`, `validated`, `contradicted`;
   - **sources:** `[{title, url}]`.
   What the sources don't cover stays empty: the page shows it as a question. Don't fill gaps with plausible text.
4. **Check sensitivity:** pass the text through the guard, `python3 .imagineering/holon guard scan-text < <file>` for a file, or `echo "<text>" | python3 .imagineering/holon guard scan-text` (it reads stdin and takes no file names). People's names are fine; their contact details are not.
5. **Record and give:**

```bash
python3 .imagineering/holon add artifact --type review --title "The last chapter: <period>" \
  --run <run id> --step look-back --state "drafted, for the team to check" --set period="<from – to>" \
  --set sections=- --why "look-back drafted from <sources>" <<'JSON'
[{"outline": "<heading id>", "intended": "…", "happened": "…", "carries_forward": "…",
  "evidence": "reported", "sources": [{"title": "…", "url": "…"}]}]
JSON
python3 .imagineering/holon give <run id> look-back --artifact <review id> --why "review ready for the team"
```

6. Show `.imagineering/viewer/chapter-comparison.html?run=<run id>`. Ask the team to check it: corrections are made with `set <review id> sections=-` and logged, never silently. When they agree, `set <review id> state="checked by the team" band=finished`.
7. Commit, and offer to push after saying what will go.

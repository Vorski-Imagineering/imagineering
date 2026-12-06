---
name: run-workshop
description: Facilitate a workshop live: ask each question, capture everyone's answer on the page, analyse, follow up, read back and collect what is still open. Use for the "Hold the workshop" step, or when someone says "run the workshop", "run this workshop with us", "ask us each question and capture our answers", "start at slide 1".
---

# Run the workshop

Find the page: `python3 .imagineering/holon.py status <run id> --json`; it is the workshop document's first file. If there is none yet, prepare it first with `plan-workshop`. Open it where everyone can see it.

For each slide:

1. **Ask.** Show the question in chat and, if voice is wanted, read it aloud by playing it yourself (on macOS, `say`). Name who goes first. Stop speaking when asked.
2. **Capture.** Write each answer into that person's place, in their words. Set the speaker timer.
3. **Analyse.** Once all are in: what they share, where they differ (by name), what to resolve. One or two neutral follow-ups. On a specialist slide, apply its brief.
4. **Second round**, in the order shown.
5. **Read back** what was heard and what remains open. Agreement is theirs to confirm.
6. **Collect** unresolved questions on the last slide, each with the slide it came from; remove any now answered.
7. **Wait for "next".**

The page reloads every few seconds, so edit the file and it appears on screen. Keep each edit to the current slide and leave earlier answers as they were.

Variations, when the group asks or the slide calls for it:

- **Recommendation first** (for example who or which agents are needed): you propose from what you have heard, then one feedback round.
- **Short on time:** skip the second round, go to readback, and note the skip on the slide.
- **A side conversation** interrupts a slide: return to the round you were on.
- **A shared document** arrives: read it before the analysis and link it from the slide.
- **Already covered:** use the earlier answer and ask only what is still unanswered.

## When the last slide is done

1. Remove the reload line at the end of the page. Pass the page through the guard: `python3 .imagineering/guard.py scan-text < <page>`, and remove contact details and anything else it flags.
2. Record who took part: `python3 .imagineering/holon.py give <run id> hold --person <id> --why "took part in the workshop"` for each.
3. Commit, and offer to write it up now with `write-up-workshop`.

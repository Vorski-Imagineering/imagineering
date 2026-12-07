---
name: plan-workshop
description: Build the page for a live workshop, one slide per step with a question for everyone, and have it approved before the day. Use for the "Prepare the workshop" step, or when someone says "let's prepare a workshop", "make this agenda a live workshop", "a slide per step".
---

# Plan the workshop

One page is both the slides and the record. If there is no workshop run yet, start one with `start-run` when the person says yes.

1. **Frame it first**, talking it through with the person, before any slide: the **outcome** (what they leave with, in one sentence), whether they **decide or inform** (settle it in the room, or shape something someone else decides), **who is in the room** and what each brings, **If we don't get there** (what happens if the workshop falls short), and the **constraints** (time, what is already settled, what is out of scope). This is the brief: it fills the page's first slide, and every later slide must serve the outcome. If an answer is "we don't know yet", it is a question for a meeting or a questionnaire first; say so.
2. **Learn from the last ones:** for each earlier workshop's summary (`python3 .imagineering/holon find --type summary --text workshop --json`, then `show`), read its **What we'd do differently** part and carry what applies into this design. Say in a line what you took.
3. **Find the run and its material:** `python3 .imagineering/holon status <run id> --json` (and the parent's), the agenda if there is one, and the summaries, decisions and to-dos it rests on.
4. **Shape the slides** with the person: one per step, each with a time box. Group related ones with a shared label. Phrase each opening question around what they are trying to make happen: "What is the minimum viable X we need to make the plan discussed so far possible?"
5. **Record the page:**

```bash
python3 .imagineering/holon add artifact --type workshop --title "<title>" --slug <slug> \
  --run <run id> --step prepare --set body="<what it should make happen>" \
  --set files='[".imagineering/data/artifacts/workshop/<slug>/workshop.html"]' --why "workshop planned with <name>"
mkdir -p .imagineering/data/artifacts/workshop/<slug>
python3 .imagineering/holon template workshop/workshop.html .imagineering/data/artifacts/workshop/<slug>/
```

6. **Fill the page:** every `{{...}}`: the brief on the first slide, then one section per slide, with the members' names. Shuffle who speaks first in every round, give each an equal share, and write the order into the page. Put reading material on pages of its own and link it.
7. **Specialist slides**, only where a slide needs expertise: copy the `workshop/specialist-brief.md` template to `.imagineering/data/artifacts/workshop/<slug>/specialists/<area>.md` (`python3 .imagineering/holon template workshop/specialist-brief.md <file>`), fill it from the project's records with source links, name it in the slide's analysis part, and add it to the record's `files` with `holon.py set`.
8. **Walk the page** once in a browser with the person and have them approve the questions.
9. **Give the step:** `python3 .imagineering/holon give <run id> prepare --artifact <workshop id> --why "questions approved"`. Commit.
10. **Invite.** Offer to invite the members with `remind`: the day and time, the outcome from the brief, and anything to read or think about first, linked. Invitations go in the person's name, so they are drafts unless their `Auto-send updates` is `yes`.

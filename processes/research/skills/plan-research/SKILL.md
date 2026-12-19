---
name: plan-research
description: Plan a piece of research before any searching and get the plan approved: the questions and who they are for, keywords in each language, sources, prompts for deeper searches, the output formats (case studies, organisation profiles, a briefing) and the phases. Use for the first two steps of a "research" process, or when someone says "research X", "find comparables", "who else is doing this?", "make a research plan", "we need case studies of…".
---

# Plan the research

The plan is the part the person approves. Searching starts only after the approval, so a wrong direction costs a conversation, not a day of work.

## Starting

If no research run exists yet, offer one through `start-run` (process `research`) and start it on a yes. A quick question that a couple of searches answer is not a research run: just answer it.

## Draft the plan

1. **Find what the project already has.** Search the project's sources and research folders (`python3 .imagineering/holon find <words>`), and read what bears on the question. The plan lists it under "What we already have", so nothing is searched twice.
2. **Ask only what changes the plan:** who the research is for and what they will do with it, if that isn't clear. Everything else, propose.
3. **Write the plan** from its template (`python3 .imagineering/holon template research/research-plan.md <file>` copies it) into the project's research folder (for example `research/<topic>-plan.md`):
   - the questions, in plain words;
   - the outputs and their formats: `case-study.md` for a place, `organisation-profile.md` for an organisation the team might talk to, `framework-profile.md` for a governance system or method, `practice-case.md` for what a team tried, or a briefing; first check the plugin's `docs/library/README.md` for what is already known; say which folder each goes in;
   - the searches: keywords in every language that matters (the local language of each country, not only English), sources to try (registers, public banks, trade press, the organisations' own sites), and a prompt for each deeper search;
   - phases small enough for one session each, with an estimate;
   - the project's own rules (from AGENTS.md: claims to keep out of investor material, what must be marked);
   - what is out of scope.
4. **Record it:**

```bash
python3 .imagineering/holon add artifact --type plan-document --title "Research plan: <topic>" \
  --run <run id> --step plan --state "drafted, for approval" --set files='["research/<topic>-plan.md"]' \
  --set purpose="<one sentence>" --why "research plan drafted"
python3 .imagineering/holon give <run id> plan --artifact <plan id> --why "plan ready for approval"
```

5. **Commit and push** to main, and say in a line what went.

## Get it approved

Show the plan in a short message: the questions, the outputs, the phases with estimates, and anything you are unsure of. Ask for approval as one question.

- **Changes:** make them in the plan file, then ask again.
- **Approved:** record it, set the phases as the run's outline, and open the research step:

```bash
python3 .imagineering/holon set <plan id> state="approved" --why "approved by <person> on <date>"
python3 .imagineering/holon give <run id> approve --person <the id the step is owed to, from holon.py status <run id>> --why "plan approved"
python3 .imagineering/holon set <run id> outline=- --why "phases from the approved plan" <<'JSON'
[{"id": "phase-1", "heading": "<phase 1>", "points": ["<what comes out>"], "step": "research"}]
JSON
```

Then offer to start phase 1 with `do-research`.

## Rules

- No searching for the research itself before the approval. A search or two to write a sensible plan is fine.
- The plan is a proposal until approved: mark it so.

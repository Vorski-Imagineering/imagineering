---
name: start-run
description: Start a flow on a journey (a questionnaire, a meeting, a workshop, planning a chapter) when a person asks for one. Use when someone says "let's plan Chapter 3", "send everyone a questionnaire about…", "set up a meeting about…", "start a … flow", "start a … process", "start a … run", or accepts one the assistant suggested.
---

# Start a flow

A flow is one time the team goes through a journey, with its own record: its steps, its lead (responsible), its members, what each person still owes, and the documents it works on. These are METIS's words; the data and this command call a journey a `process` and a flow a `run`. Flows start only because a person asked: never start one on your own.

## Steps

1. **Pick the journey.** Read the catalogue: `python3 .imagineering/holon find --type run` shows the flows already going, and `.imagineering/viewer/about.html` (or `.imagineering/catalogue.js`) lists the journeys. Match what the person asked for to one journey. If two fit, ask which, in a sentence each. If none fits, say so and offer the closest.
2. **Confirm the details** in one short message, filled in with your best guess so they only correct what's wrong:
   - the title ("Chapter 3 goals questionnaire");
   - who leads it (one person, its lead (responsible); by default whoever asked for it);
   - its members (people already in the project; anyone new is added first with `python3 .imagineering/holon add person ...`, name, organisation and role only);
   - a deadline, if any;
   - the flow that suggested this one, if any (it becomes the parent).
3. **Start it:** `python3 .imagineering/holon start-run <process> --title "<title>" --participants <member ids,comma,separated> [--lead <person id>] [--deadline YYYY-MM-DD] [--parent <run id>] --why "<their reason, in their words>"`. For a journey with an outline (plan a chapter), pass the flow's own outline with `--outline '<json>'` if the person has one.
4. **Say what was created** in one line, and where it can be seen: `.imagineering/viewer/run.html?id=<run id>`.
5. **The first step.** If it is the starter's to do (drafting the questions, planning the agenda), offer to do it now with that step's skill. Otherwise say who it is waiting on.
6. Commit: `git add -A && git commit -m "Start <title>"`.

## Rules

- Only start a flow after the person says yes to it.
- One lead per flow. A change of lead is a handover, recorded with `holon.py set <run id> responsible=<person id> --why "<reason>"`. The lead's own steps that are not yet given move to the new lead, and the command lists any step the old lead still owes because someone asked them by name: ask whether to move it.
- Members are told by the people involved, or by `remind`; nothing is sent from here.

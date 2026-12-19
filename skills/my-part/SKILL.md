---
name: my-part
description: Show what is waiting on the person at the keyboard and walk them through giving their part. Use when someone asks "what's waiting on me?", "what do I owe?", "what do I need to do?", "anything for me?", or opens the project after time away, or when the session-start note says something is waiting on them.
---

# My part

## Who is "me"

`python3 .imagineering/holon whoami`. If they have just said who they are ("I'm Pavel"), set it by name: `python3 .imagineering/holon whoami "Pavel"` (it finds them by id, full name, GitHub username or first name, and says if more than one fits). If it doesn't know, ask the person who they are, check they are in the project (`python3 .imagineering/holon find --type person`), add them if not (`python3 .imagineering/holon add person --name ... --organisation ... --role ... --why "joining the project"`), then `python3 .imagineering/holon whoami <id>`.

## The rest of the project, on a first set-up

When someone is being set up ("set me up"), check the project is all here: `python3 .imagineering/holon
sub-projects`. If it lists sub-projects as `[NOT HERE]`, offer once to check them out, by name; on a yes,
follow the `sub-projects` skill's "Check out the missing ones". Then go on.

## What is waiting

`python3 .imagineering/holon waiting --person <me> --json`: their parts in flow steps, and their open to-dos (items with `"kind": "to-do"`, such as ones taken on at a meeting logged with no flow). If the project has sub-projects, add `--sub-projects`: it lists what waits on them in each one too, and to give a part there, work in that sub-project's folder as the `sub-projects` skill says ("Work on a sub-project from here"). Tell them plainly, overdue things first:

> Two things are waiting on you: your answers to the Chapter 3 goals questionnaire (due Friday), and your view on the team in Chapter 3.

If nothing is waiting, say so, and mention anything that changed since they were last here (`python3 .imagineering/holon changes --since <date>`), in two or three lines.

## Giving a part

When they pick one:
1. Look up the step's skill: the run's process in `.imagineering/catalogue.js`, its step's `skill`. Hand over to that skill (for a questionnaire, `answer-questionnaire`). It does the work and records the part.
2. If the step has no skill, do it with them in conversation, keep what they give as an artifact if it is more than a yes (`python3 .imagineering/holon add artifact --type <type> --title ... --run <run> --step <step> --set body="..." --why ...`), then record the part: `python3 .imagineering/holon give <run> <step> --artifact <id> --why "<what they gave>"`.
3. Say in one line what happens next on that run (who it is still waiting on, or what step comes next). When `give` says a step finished and the flow moved (`step "<name>" finished; the flow moved to "<next>"`), tell them so in those words: their part was the last one owed, so the step is done and the flow is on its next step. If the lead meant to keep the step open for others to look at, reopen it with `python3 .imagineering/holon step <run> <step> --band waiting --why "..."`.
4. Commit: `git add -A && git commit -m "<Name>'s <part> for <run title>"`. Offer to push, after saying what will go.

## Rules

- Their words are theirs: tidy only with their say-so.
- Never record a part for someone who hasn't given it.

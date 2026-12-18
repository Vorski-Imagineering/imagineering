---
name: idea
description: Open an idea thread in the project (an "idea" flow), add a thought to one, list the open ones, or decide what one becomes (a decision, a to-do, a document, another flow, or parked). Made for use in meetings. Use when someone says "/idea …", "I have an idea", "what if we…", "let's not lose that idea", "add to the idea about …", "what ideas are open?", "that idea should become a to-do", or "park that idea". For an idea big enough to become a project of its own ("new idea: …" with sources, a concept, a brief), use `capture-seed`. Not for filing a code issue in a tracker.
---

# Idea threads

An idea is a flow (process `idea`): **Raise the idea** → **Build on it** → **Decide what it becomes**. Its
thread is a Markdown file, `Ideas/<slug>.md` (template `idea/thread.md`), recorded as a document, so every
thought is kept with who said it and when. Keep each turn short: in a meeting people are talking.

Work out which of four things the person wants from what they typed after `/idea`:

| They typed | Do |
|---|---|
| a new idea ("/idea a shared tool library for the members") | **Open** |
| words matching an open idea plus a thought ("/idea tool library: start with the garden tools") | **Add** |
| nothing, or "what's open?" | **List** |
| "… becomes a to-do / decision / proposal / questionnaire", "park …" | **Decide** |

Before opening, always look for a match: `python3 .imagineering/holon find --type run --text "Idea:" --json`
and compare titles (and the threads' text) with what was typed. If one is close, ask in one line whether to
add to it or open a new one.

Who is speaking: `python3 .imagineering/holon whoami`. In a meeting the person at the keyboard often types
for others: if they say "Ana's idea" or "Ben says…", use that person (find their id with
`python3 .imagineering/holon find --type person --text "<name>"`). Never invent someone; ask.

Run every bit of text through the guard before writing it:
`echo "<text>" | python3 .imagineering/holon guard scan-text`. If it flags something, ask them to leave it
out.

## Open

1. **Where it came up:** if a meeting flow is under way (look at the active flows, `python3 .imagineering/holon find --type run --band active`, for a meeting held today, or ask which), that run is the parent. Otherwise no parent; ask once whether it belongs to a flow.
2. **Confirm in one line:** the title (a few words), the idea in their words, who raised it. Then record:
   ```bash
   python3 .imagineering/holon start-run idea --title "Idea: <title>" --participants <raiser id>[,<others in the room>] --lead <raiser id> [--parent <meeting run id>] --why "<who> raised it at <where>"
   python3 .imagineering/holon template idea/thread.md Ideas/<slug>.md
   ```
   Fill in the thread file: title, raised by, date, where, the idea in their words; leave the Thread list
   empty if nothing has been added yet (delete the placeholder line).
3. **Record the thread and give the step:**
   ```bash
   python3 .imagineering/holon add artifact --type document --title "Idea: <title>" --run <idea run id> --step raise --set files='["Ideas/<slug>.md"]' --set purpose="The thread of an idea: what it is, what people added, what it became" --set owner=<raiser id> --why "idea raised"
   python3 .imagineering/holon give <idea run id> raise --person <raiser id> --artifact <document id> --why "raised the idea"
   ```
4. Say in one line that the thread is open and how to add to it ("/idea <title words>: <thought>").

## Add

1. Append a line to the thread's **Thread** list: `- <YYYY-MM-DD>, <name>: <the thought, in their words>`.
   Keep their words; don't polish them into something they didn't say.
2. Record who added it (one line, the thought in short):
   ```bash
   python3 .imagineering/holon give <idea run id> build --person <id> --note "<the thought, short>" --why "added to the idea"
   ```
   If `give` says the step hasn't started, open it first: `python3 .imagineering/holon step <idea run id> build`.
   The step finishes with the first thought; later thoughts are still added the same way.
3. Confirm in a few words. Don't summarise the whole thread unless asked.

## List

`python3 .imagineering/holon find --type run --text "Idea:" --json`, then for each one that isn't finished:
its title, who raised it, how many thoughts its thread has, and the last one. Newest first. Offer, as a
question, to decide any that look ready.

## Decide

Read the thread first, and say in a line or two what it adds up to. Then, on the person's say-so (never
decide for the room):

- **A decision:** as in `log-meeting`: `python3 .imagineering/holon add artifact --type decision --title "<short>" --run <idea run id> --step decide --state agreed|proposed --set decided_on=<date> --set by='["<ids>"]' --set source=<thread document id> --set body="<the decision and why>" --why "<idea> decided"`. Confirm who agreed and whether it is agreed or only proposed.
- **A to-do:** only with an owner who said yes: `python3 .imagineering/holon add artifact --type to-do --title "<task>" --run <idea run id> --step decide --set owner=<id> [--set due=<date>] --why "<idea> became a to-do"`. If nobody took it on, it isn't a to-do yet: leave the idea open.
- **A document** (a proposal, a concept): make the file, record it with `add artifact --type document … --run <idea run id> --step decide`, and offer `doc-page` if they want a page of it.
- **A seed**, when it could be a project of its own: start a seed journey with `capture-seed`, passing `--parent <idea run id>` to `start-run`, and the thread file as its first source.
- **Another flow:** start it from here, on the person's say-so, with `--parent <idea run id>` (for example `start-run questionnaire …`; then follow that flow's own skill).
- **Parked:** nothing new is made; take a line on why.

If nobody added to the thread, open the step first: `python3 .imagineering/holon step <idea run id> decide`.

Then close it:

1. Fill in the thread's **What it became** (with the new record's or flow's id) and set its **Status** to
   `decided` or `parked`.
2. Give the step and finish the flow:
   ```bash
   python3 .imagineering/holon give <idea run id> decide [--artifact <new record id>] --note "<what it became>" --why "<who decided, where>"
   python3 .imagineering/holon set <idea run id> band=finished state="became <a decision|a to-do|a document|a flow>: <title>" --why "<who decided, where>"
   ```
   For a parked idea: `state="parked: <why>"`. A parked idea can be picked up again later by setting
   `band=active` and adding to its thread.

## Afterwards

Run `python3 .imagineering/holon check`. Commit the thread files and data with the session's other work
(stage only what this skill touched); don't push in the middle of a meeting unless asked.

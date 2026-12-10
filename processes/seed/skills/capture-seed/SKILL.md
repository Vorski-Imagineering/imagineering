---
name: capture-seed
description: Start a seed journey for a new idea and capture what it started from: make its folder, bring in the sources (an exported ChatGPT thread, pasted text, files, links), write the first seed brief, and record each as a document. Asks nothing beyond the idea. Use for the "Capture the idea" step, or when someone says "new idea: …", "start a seed for …", "here's a ChatGPT thread about …". For an idea raised in a meeting, to think about before it is anything bigger, use `idea`.
---

# Capture a seed

A seed is an idea kept in a journey, so its sources, its concept and its decisions stay together. Capturing is quick: the person gives the idea, you do the rest. Ask nothing beyond the idea itself; what is not known stays blank in the brief.

## Start the journey

If no seed flow exists for this idea yet, start one with `start-run` (process `seed`) on the person's say-so (the idea is the say-so):

```bash
python3 .imagineering/holon start-run seed --title "<working name>" --participants <me> --slug <slug> --why "new idea"
```

The working name is a few words from the idea; the slug is its lowercase form with hyphens. The person at the keyboard is the Lead. Then make the folders at the project's root: `Seeds/<slug>/` and `Seeds/<slug>/sources/`.

## Bring the sources in

Put each source in `Seeds/<slug>/sources/`:

- **A ChatGPT thread** (a link, or "the thread open in my browser"): use `export-chatgpt-as-markdown`, saving into the sources folder.
- **Pasted text:** save it as a Markdown file named for what it is (`notes-2026-12-16.md`), word for word.
- **Files** the person names: copy them in; never move the originals.
- **Links:** save the link and a line on what it is in `links.md`. Fetch a page only if the person asks.

Never rewrite a source. A source is what the idea started from, exactly as it was.

## Write the brief

```bash
python3 .imagineering/holon template seed/seed-brief.md Seeds/<slug>/brief.md
```

Fill in the brief from the sources, in the person's own words where you can:

- the front matter: `name` (the working name), `holon` (where it probably belongs), `look` (any website or brand the look could come from), `public` (leave `no` unless they said otherwise), `sentence` (what it is, one line), `why`;
- a few lines under **What it is**, **Why now** and **Who it is for**.

Leave blank whatever the sources do not say. Do not invent, and do not ask the person to fill the gaps now: the brief fills in as the idea develops.

## Record it

Each source and the brief is one document. A source's `purpose` says what kind of source it is, in a few words: `a ChatGPT thread`, `pasted notes`, `a file`, `a link` (or `links`). When the seed grows, each carried document says it was captured "from <purpose>", so keep it to that one phrase:

```bash
python3 .imagineering/holon add artifact --type document --title "<what it is>" \
  --set folder=Seeds/<slug> --set files='["Seeds/<slug>/sources/<file>"]' --set purpose="a ChatGPT thread" \
  --run <run id> --step capture --why "seed source"
python3 .imagineering/holon add artifact --type document --title "Seed brief: <working name>" \
  --set folder=Seeds/<slug> --set files='["Seeds/<slug>/brief.md"]' \
  --run <run id> --step capture --why "first seed brief"
```

Then give the person's part, naming the brief, and commit and push:

```bash
python3 .imagineering/holon give <run id> capture --artifact <brief id> --why "idea captured"
```

Say in two lines what was captured and offer the next step: developing the concept (`develop-seed`).

## Rules

- Ask nothing beyond the idea. Propose, don't quiz.
- Sources are kept word for word; the brief is the only thing you write here.
- Data changes go through `holon`, never by editing the data files.

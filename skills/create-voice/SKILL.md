---
name: create-voice
description: Build the project's voice (who we are, who we serve, our story this year, how we sound, the words we use and avoid, a checklist) from its website, published writing and vision documents, and record it on the person's yes, so every assistant writing for the project sounds the same. Use when someone says "create our voice", "write a voice guide", "how should we sound?", "make our writing consistent", "update our story for this year", or accepts the offer a writing prompt makes when the project has no voice yet.
---

# Create a voice

A project's voice is `.imagineering/project/prompts/voice.md`. Every writing prompt reads it first (`writing`,
`writing-article`, `writing-report-section`, `writing-one-pager`, `writing-social-post`, `build-in-public`,
`linkedin-article`, `team-update`, `team-emails`), and so do journeys that write, such as the State of the
Nation. Until this skill writes that file the plugin's template (`status: template` in its front matter) is what
`holon prompt voice` prints, and the project has no voice. The voice holds only what is the project's own. The plugin's `writing` prompt has no rules of style
(it says what goes in and what is checked at the end), so how the project sounds is said here, mostly in pairs of
before and after.

Read the template first: `python3 .imagineering/holon prompt voice --plugin`. Keep its headings: the writing
prompts look for them ("Who we serve", "Our story in time", "Our authors").

## 1. Find the sources

Ask once, unless the request already says: "What should the voice come from? Your website, writing you've
published (a blog, LinkedIn articles, newsletters), and any vision or strategy documents in the project. Point
me at them, and tell me which pieces sound most like you."

- **Writing the team is proud of** comes first: it shows the voice at its best. A draft they disliked is
  useful as a "before".
- **The website and published writing.** Open them; read from the pages, not from memory. Three to six pieces,
  by more than one author where there are several.
- **Vision documents** in the project (`python3 .imagineering/holon find vision`, the project's README,
  documents with readers "public"): who we are, who we serve and where we are going.
- **What the person says in this session.** Their corrections outrank every source.

If a source belongs to another organisation, use it only for what the person says applies to this project.

## 2. Draft it

Fill each section of the template from the sources, in the project's own words:

- **Who we are, who we serve, what we are and are not:** short, plain and specific. "Who we serve" is one bold
  line, then what each word in it means.
- **Our story in time:** what this year was for, and what next year is for, as ambitions. Ask the person to
  confirm both; never guess a date or a milestone. Add the line on what must never be claimed too early.
- **How we sound:** three to five qualities. For each, a do, a don't, and a before and after. Take the
  "before" from real writing (the project's own drafts, or a generic sentence of the kind it wants to avoid)
  and write the "after" in the voice. Check every fact in an "after" against the record.
- **Sentences and paragraphs:** only what this project does in its own way, each with a before and after.
- **Craft, our authors, words we use and avoid:** from what the sources show, with a reason for each word to
  avoid and what to say instead. Keep the project's words (journey, flow, members, document).
- **Checklist:** the template's first questions, then the project's own.

Replace the front matter with the project's own: `name: Our voice`, `for:` as in the template,
`status: draft, <date>`, `sources:` (what it was built from) and `kept: the project's own; update the story
each year`. Leave out the template's comment: the voice is the project's own from now on, so the plugin never
changes it. Create `.imagineering/project/prompts/` if it isn't there.

Write nothing yet. Show the draft.

## 3. Show drafts

Show the person the voice, then the same short paragraph about the project written three ways: from the
plugin's `writing` prompt alone, from the new voice, and from one of the project's own published pieces as it
stands. Ask what sounds like them and what doesn't. Revise until they are happy. Ask whether others in the team
should shape it before it is agreed.

## 4. Record it, on their yes

Only on the person's explicit yes:

```bash
python3 .imagineering/holon guard scan-all .imagineering/project/prompts/voice.md
python3 .imagineering/holon add artifact --type document --title "Our voice" --slug our-voice \
  --state "draft" --set purpose="how we sound in everything written for the project; every writing prompt loads it first" \
  --set readers='["the team"]' --set owner=<person id> --set files='[".imagineering/project/prompts/voice.md"]' \
  --why "<person> agreed the project's voice"
git add .imagineering/project/prompts/voice.md
git commit -m "Our voice: who we are, who we serve, our story, how we sound"
```

When the team agrees it, change `status:` to `agreed by <names>, <date>` and the document's state to
`agreed`, with a why. Push as the project's committing rule says.

## 5. Keep it current

- **Each year,** update "Our story in time" (the State of the Nation is a good moment). The writing prompts
  take the story from here, so nothing else changes.
- **When the voice already exists** (no `status: template`), this skill updates it: read it, change only what
  the person asks for or the sources now show, keep a line of what changed under the front matter, and record
  it again with a why.
- **A voice kept elsewhere** (a guide in `Documents/`, an `AGENTS.md` section that points to it): bring its
  content into `voice.md` with the person, then offer to replace the old guide with a one-line pointer to
  `voice.md` and remove the hand-written section from `AGENTS.md`, since the Imagineering block now says the
  same. Change those files only on their yes.

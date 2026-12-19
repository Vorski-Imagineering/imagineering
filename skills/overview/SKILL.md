---
name: overview
description: Fill in or change the project's Overview (its vision, values, goals, customers and how it communicates; people come from the project's records), drafted from the project's own documents and voice, shown to the person, and saved only on their yes as one ordinary document the dashboard's Overview page shows. Use when someone says "fill in the overview", "write our overview", "update the overview", "change our goals", "what's our vision on the dashboard?", or the Overview page says it is not written yet.
---

# The project's Overview

The dashboard's **Overview** page (second in the menu, after Home) shows what the project is, in six parts and
this order: Vision, Values, Goals, People, Customers, How we communicate. Five of them come from one ordinary
document, `<documents folder>/overview.md`; People comes from the people recorded in the project, never from
the document. The page finds the document by that file, so its title can change without emptying the page.

Find the documents folder with `python3 .imagineering/holon documents-folder`. If it says none is recorded,
ask the person once where documents go and record it with `holon documents-folder --set <folder> --why ...`.

## 1. Read the sources

- **The overview as it stands**, when `<documents folder>/overview.md` exists: this is an update (section 4).
- **The project's voice**, `python3 .imagineering/holon prompt voice` (when it is not the template): who we are,
  who we serve and our story. Read it as a source; never copy the overview into it or the other way round.
- **The project's documents**: its README, vision and strategy documents, plans and decisions
  (`python3 .imagineering/holon find --text vision`, and the same with `goal`, `customer` and `channel`), and recent
  meeting notes for goals and channels the team has agreed.
- **What the person says in this session.** Their words outrank every source.

## 2. Draft each part

Write Markdown with exactly these level-2 headings, in this order:

```markdown
# Overview

## Vision

## Values

## Goals

## People

The people in the project are shown from its records.

## Customers

## How we communicate
```

- **Vision:** where the project is going, in two to four sentences.
- **Values:** three to six, each a bold word and one line on what it means in practice.
- **Goals:** a list; each goal short and checkable, with its time frame when the sources give one.
- **People:** leave the one line above. The page lists everyone recorded, with their role and organisation;
  to change that, record or update the person (`holon add person`, `holon set`), not this document.
- **Customers:** who the project serves and what each of them needs from it.
- **How we communicate:** the goals of the project's communication, its funnels (how someone goes from first
  hearing of it to taking part or buying), and its channels (where, how often, who looks after each).

Write only what the sources or the person support. Where nothing does, leave the heading with no text: the page
then says "Not written yet" there. Never invent a goal, a customer or a figure. Other level-2 headings the team
wants (say, Partners) are kept and shown after the six.

Write nothing yet. Show the person the draft, part by part, and say where each part came from.

## 3. Save it, on their explicit yes

Only on the person's explicit yes, write `<documents folder>/overview.md` with the approved text, as approved,
then:

```bash
python3 .imagineering/holon guard scan-all <documents folder>/overview.md
python3 .imagineering/holon add artifact --type document --title "Overview" --slug overview \
  --set purpose="what the project is: vision, values, goals, people, customers and how we communicate" \
  --set readers='["the team"]' --set owner=<person id> --set files='["<documents folder>/overview.md"]' \
  --why "<person> approved the project's overview"
git add <documents folder>/overview.md
git commit -m "Overview: vision, values, goals, customers and how we communicate"
```

If the guard flags something (an email address, a phone number), take it out with the person before saving.
Record the document once. Push as the project's committing rule says. Then ask them to reload Overview.

## 4. Change it later

When the overview exists, change only the parts the person asks about, or the sources now show differently:
show each changed part, before and after, and save only the parts they approve, leaving every other line of the
file as it is. Then run the guard on the file again and record the change on the existing document, with a why:
`python3 .imagineering/holon set <document id> updated=<today> --why "<what changed>"`. Never record a second
Overview document.

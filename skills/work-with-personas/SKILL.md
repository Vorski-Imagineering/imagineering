---
name: work-with-personas
description: Use personas to plan and carry out marketing - outreach, communications and advertising - and to test them: mark how sure each line is, test personas in small equal batches with a keep-or-drop rule set in advance, plan each channel from the persona, and give AI agents prompts that keep the confidence marks and never invent clients, quotes or numbers. Use when someone says "plan outreach for this persona", "what content would attract them?", "make an ad plan per persona", "which persona do we keep?", "update the persona from this week's numbers", "write the persona prompts for our agents", or after a workshop has chosen whom to sell to. To build personas for an idea in the first place, use customer-persona.
---

# Work with personas

A persona earns its place only when it changes what we say, to whom, and where. In a small team with no
customer research yet, every persona starts as a guess: so we write it as hypotheses, test it with real
outreach, and keep, change or drop it from what comes back. Every channel then uses the same persona, so
what one channel learns improves the others.

The full method, with its templates and prompts, is in [method.md](method.md); the research behind it, with
every source and how sure we are of each claim, in the plugin's `docs/research/working-with-personas.md`.
Read the method before planning; this page is the path through it.

## The path

1. **Start from the personas the team chose**, never from new ones you invent. If there are none, build
   them first with `customer-persona`. Two or three at a time, never one, rarely more: more leaves too few
   contacts in each to compare.
2. **Check each persona has the fields that drive marketing** (method §2): the trigger, what they need,
   what they fear, **who stands in between** (who actually buys), what convinces them, what they pay, how
   many there are, the biggest unknown, and a confidence level. Every line is marked: *confirmed* (read on a
   cited source), *reported*, *assumed*, or *tested* (our own results). Add what is missing as an
   assumption, marked; never invent a client, a quote or a number.
3. **Write the test before it starts** (method §3): the hypotheses, equal batches per persona (about 150 to
   200 contacts each), what is measured (first touch, replies, **second touch**, calls, real conversations
   about a date and a budget, the first objection), and the keep-or-drop rule with its date. At these sizes
   call rates of 2% and 4% can't be told apart: decide on replies, objections and real conversations too.
   `estimate-outreach` turns the plan into hours per person, a calendar and the sample size needed to tell
   two personas apart.
4. **Plan each channel from the persona** (method §4):
   - **Outreach:** who to target by title, a first note that asks about interest, not for a meeting, two
     follow-ups, the second touch. Sent by hand: LinkedIn's terms forbid bots and automation tools. Email
     only where the law allows: cold email to individuals needs consent in Spain, Germany and Austria and is
     restricted in Portugal; take legal advice before any email campaign. A privacy notice and an easy way
     to say no in the first message (GDPR).
   - **Communications:** what content attracts them, starting from the project's journal or blog, by
     channel; answer comments, and flag a comment from someone who matters to a person.
   - **Advertising:** search ads by what they type when looking, with negative keywords and a landing page
     for the persona; small capped tests before any spend grows.
5. **Give the agents the prompts** (method §5): ready to use, each carrying the rules above.
6. **Read the results weekly and update the persona** with a dated change log: what moved from assumed to
   tested, what was dropped, and why. On the decision date, keep, change or drop each persona by the rule
   written in step 3, not by feel.

## Output

In an Imagineering project, write persona plans and test logs in the project's documents folder
(`python3 .imagineering/holon documents-folder` prints it), in a folder for the flow or area, never in
`.imagineering/`; the `doc-page` skill makes them a page or a PDF to send. Research done for it is saved as a
research report with its sources. Use the templates in [method.md](method.md) §6: one persona page, one
test log per test.

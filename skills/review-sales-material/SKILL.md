---
name: review-sales-material
description: Review a website, landing page, pitch deck, one-pager, brochure, sales email, social post or programme/workshop offer for its ability to sell, and write a scored review report with quoted evidence and ranked fixes. Use when someone says "review this website", "how well does this sell?", "critique our landing page / deck / brochure", "is this clear enough for buyers?", "score our marketing", or shares a site, zip or document and asks what to improve for sales.
---

# Review sales material

Judge material by one test: can a specific reader quickly answer **Is this for me? Does it name a problem I have?
What exactly do I get? Why believe it, and why this one? What do I do next, and what is the risk?** Vision, beauty
and emotion help only after those are answered. The rubric, anchors and fixes are in `rubric.md`; the report
shape is in `report-template.md`. Read both before scoring.

## 1. Get the material as the reader sees it

- **Website:** look at it rendered, not only its source. If it is a zip or folder, unpack it into its own empty
  folder in the scratchpad and serve it on a free local port (stop only that server afterwards). Screenshot the
  first screen at desktop (1440×900) and phone (375×812) width before scrolling: that is the cold read. Then read
  every page or view; on a single-page app with content built by script, also read the content data in the script,
  so nothing the visitor can reach is missed. Note what is in `llms.txt`, meta tags or hidden strings but not on
  the page: that is often the best copy, unshown.
- **Deck / PDF / brochure:** read slide or page titles alone first (the skim test), then the whole.
- **Email / post:** subject line and first line alone first.

## 2. Fix the frame before scoring

Write down, from the brief or as a stated assumption: the medium; the goal (what action counts as a sale here);
the intended readers (for B2B: the **reader** who finds it, the **decider**, the **blocker**); and what they already
know (unaware, problem-aware, solution-aware, product-aware). Ask the user only if the goal or reader cannot be
guessed at all; otherwise assume and say so in the report.

## 3. Cold read (five-second pass)

From the first screen, page or lines only, write: what is this, who is it for, what would I do next, what do I
feel. Write it before reading further. It is the most valuable finding, because the author can no longer see it.

## 4. Read as each persona

One sentence each: what I want, what I fear, what I already know. Read the whole piece in that role and note the
first place each question arises ("what do I get?", "how much?", "who are you?", "has anyone like me done this?")
and whether it is answered.

## 5. Score the 12 dimensions

Use `rubric.md`. For each: **quote first, score second** (no quote, no score: mark "not assessable"); integer
scores 0–10 against the anchors; what is missing; one fix; confidence. Score each dimension on its own: a strong
vision or beautiful images must not lift the others (halo). Judge against the stated reader and goal, not your
own taste.

## 6. Derived checks

- **Gate cap:** if Audience (1), Practical benefits (4) or Call to action (10) is 4 or below, the overall verdict
  cannot be "ready", whatever the average.
- **Vision gap:** mean(3, 6, 7) minus mean(1, 2, 4) at 2 or more → "inspiring, but the reader can't tell if it's
  for them or what they get". Report the gap even when it falls just under 2. The opposite (clear but flat) is
  mean(1, 2, 4) minus mean(3, 6, 7) at 2 or more.
- **Claims to proof:** list each promise or superlative as supported (number, name, example), asserted, or
  unsupported.

## 7. Fixes and rewrites

Rank fixes by impact on the reader's first answers, then by cost: a headline that fixes the cold read outranks a
redesign. Give the top five, each with a concrete rewrite in the reader's words. Mark anything needing a fact you
don't have as **needs the author's facts**. Never invent proof, clients, numbers or quotes. Put the rest in an
appendix.

## 8. Write the report

Follow `report-template.md`. In the report, always name the dimensions in words; never refer to them by number or number range ("1–3", "mean(3, 6, 7)"), which readers can't decode. Say which recommendations rest on measured findings and which on practitioner
convention, only where it affects the decision; never quote vendor percentages as laws. Separate "pre-launch
gaps" (placeholders, drafts, a form that doesn't send yet) from sales findings, so they don't dilute the review.
In an Imagineering project, save the report in the project's documents folder (`python3 .imagineering/holon
documents-folder` prints it), in a folder for its area, never in `.imagineering/`; the `doc-page` skill makes it
a page to send. A review of a client's material belongs in that client's project, not in a shared or generic
repository; keep it private until the user says otherwise, and say so before mailing it on.

## Background

The rubric and method come from the research report `docs/research/reviewing-sales-communication.md` in this
plugin's repository (frameworks, evidence labels, offer types and media, sources), with the brief its researcher
was given beside it.

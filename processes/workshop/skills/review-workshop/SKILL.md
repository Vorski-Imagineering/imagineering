---
name: review-workshop
description: Review how a workshop ran, after it is held - the time on each slide against its plan, who spoke and how much, what the readback led with and whether it was key, which documents fell behind the room, what worked and what to change - and turn each lesson into a change to the plugin or the next design, on the person's yes. Use when someone says "review the workshop", "how did the workshop go?", "what went wrong in the workshop?", "let's improve our workshops", or after `write-up-workshop`.
---

# Review the workshop

A workshop teaches how to hold the next one, but only if someone looks. This skill looks at a held workshop
from its own record, writes a review document, and turns each lesson into a change the person approves.
Learned after the Spatial Futures marketing workshop of 18 December 2026: the review written by hand that
afternoon found that checked steps never counted as agreed, questions went to the chat, a slide showed five
personas after the room chose three, and the readback put a tagline nobody weighed among the key decisions.

It reads only; it changes nothing in the room's record. It is not the write-up: `write-up-workshop` records
what the room decided; this records how the workshop ran.

## 1. Gather, from the record only

- `python3 .imagineering/holon workshop summary <run id>`: the time on each slide, the words each person
  spoke, the words and turns on each slide, who spoke first, the steps agreed, proposed and left open.
- `python3 .imagineering/holon workshop state <run id>` (JSON): the readback cards and their types, the
  parked points, the questions put to the room, and `stale`, the slides whose document is older than an
  answer agreed for it.
- The page itself: its length (`data-minutes`) and each slide's planned minutes (its `ws-round` line), and
  `python3 .imagineering/holon workshop-ready <run id>` for what its checks say now.
- The log beside the page (`<page>.log.jsonl`) and the answers log (`<page>-answers.md`), the write-up's
  **What we'd do differently**, and what the room said at the close.
- The flow's record: was the page approved before the room started (`workshop-ready`'s approval line)?

Never a recording service's summary. Ask the host what they saw that the record doesn't hold (the chat
during the workshop, what they had to look at twice), one question at a time.

## 2. Write the review

In the flow's documents folder (`python3 .imagineering/holon documents-folder --run <run id> --make`), as
`<page>-review.md`, then `holon doc-page` on it. Sections, in this order:

1. **The timing:** a table, slide by slide: planned minutes, actual minutes, words, turns, and what was cut or
   skipped. The total against the workshop's length.
2. **The key points:** what the readback led with. For each item, its type and whether it passes the two
   signals (impact: what changes if it is wrong, and is it costly to reverse; talk: how much the members
   spoke about it). Name any announcement or wording that was counted as a decision, any bundle of two claims
   in one proposal, and any topic the members talked about at length that the readback left out.
3. **What went wrong, and why:** one subsection each, with what happened (from the record, with times),
   the root cause in the page, the plugin or the way it was held, and the fix.
4. **What worked:** to keep.
5. **The plan:** each fix as a line, with where it goes (this project's next design, or the plugin: which
   skill, template or tool) and how big it is.
6. **Sources:** the files read, with paths.

Mark each claim as **from the record** (the log, the state, the page) or **from the host** (what they told
you). Keep the members' words as theirs; a review that quotes a private session stays in the project.

## 3. Show it, then act on the person's yes

Show the review in a few lines and the plan in full. For each fix, ask whether to make it:

- **for the next workshop of this project**: it goes into the write-up's **What we'd do differently**,
  which `plan-workshop` reads when it frames the next one;
- **in the plugin**: it reaches every project. Make it in the plugin's repository, on a branch, with the
  conflict check its `AGENTS.md` describes (every skill, template, kind and tool message that says otherwise
  is changed too), and a test where a rule can be held.

Record the review as a document on the flow: `python3 .imagineering/holon add artifact --type summary
--title "<workshop> review" --run <run id> --step write-up --set from='["<workshop id>"]'
--set files='["<folder>/<page>-review.md"]' --why "reviewed how the workshop ran"`. Commit, and offer to
push after saying what will go.

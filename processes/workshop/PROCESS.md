---
name: Workshop
maturity: draft
---

# Workshop

**For:** two or a few people working through questions together, with the assistant facilitating live on one page shown on screen. The page fills in as they answer, so the slides become the record.

**Use it when** the people can be in one conversation and the questions need each other's answers: a plan to shape, a choice to make. Use a questionnaire when people are hard to get into one room, and a meeting when the talking happens without a facilitator.

## How it goes

1. **Prepare the workshop** (the person who calls it), at least a day before, as a path with gates: **frame** (the outcome, decide or inform, who is in the room, what happens if it falls short, the constraints, what is out of scope today, the roles), **readiness** (who has answered beforehand, and the lead's choice if anyone hasn't), the **questions** word for word, the **page** (one slide per question: "We answered: <question>" as its one heading, the written answers and their approved gists on the left with a Said today slot under each, and on the right the steps to check off, one or two short questions that each ask one thing, designed backwards from what the workshop must produce, with the open discussion first only where they differ from the written question; a focusable heading on every slide; and a Key points slide for the last 10 minutes; a length of 30, 45, 60 or 90 minutes, with each slide's minutes), for a workshop that decides without written answers, prepared proposals with options and a recommendation that the room judges rather than writes from scratch, a **walkthrough** with the lead as the room will see it (the page served with `holon workshop serve` from the moment it is filled, and shown to the lead in the assistant's own browser pane, never as the file by `file://`), and **approval**, one yes per item, the evening before at the latest. Before building the page the assistant says in a few lines what it will build and waits for a yes. The assistant offers to invite the members.
2. **Hold the workshop** (the members), live in Claude, only on an approved page. The host serves the page with `holon workshop serve`, shares it, and records each discussion in Claude; the assistant puts each person's words into their Said today slot and a proposed answer into the step with `holon workshop`, and asks for everyone's yes on screen; the host checks the step off. The server pushes each change to the page at once, with no reload, and logs it with its time. The group says when to move on.
3. **Write it up** (anyone). A summary led by the key points (three clearly agreed, three important open questions), with the open questions, and the decisions and to-dos, each checked with its people before it is recorded. The summary ends with **What we'd do differently**, which the next workshop's design reads.

**Afterwards** the assistant may suggest a questionnaire, a meeting or another workshop. Nothing starts by itself.

**Workshops in other journeys.** Many journeys hold a workshop (State of the Nation, planning a chapter, a
design session, a retro, a client workshop). Each supplies a workshop **kind**: its step, outcome, inputs,
questions, agenda, page template, readiness check, outputs, what follows and a worked example that ran well
(`templates/workshop-kind.md` in the journey; the contract is `KINDS.md` here). The same two skills prepare
and hold all of them: a journey's workshop step always goes to `plan-workshop` first. This journey's own
kind is the general one.

## What it makes

- a **workshop** page
- a **summary**, **decisions** and **to-dos**

The brief, the invitation and the retro are adapted from the Workshop Pack by 90n, with thanks.

## Skills

`plan-workshop`, `run-workshop`, `write-up-workshop`

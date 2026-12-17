# Research plan, track B: taking people through business design

> **Status:** approved by Victor on 17 December 2026; phases A1, A5/B1 and C1–C2 done on 17 December 2026. Track B of the Business Launch research; the overview is [`plan.md`](plan.md). Track A, [`plan-methods.md`](plan-methods.md), researches the methods themselves; this track researches how to walk a team through them and what to ask.

## What we want to know, and why

A group of people are starting a business together. They have an idea and have made some start. We want to **walk them through a workshop** that borrows from the Lean Canvas but changes the order. It starts with **who the customer is**, then looks at **who else serves that customer**, and ends with **a plan for outreach, partnerships and communication**.

The research answers one practical question: **how do you run this, and what do you ask?** The answers are for us. We'll write the workshop from them, and an assistant will facilitate it from them.

1. **How good launch workshops are run.** The Lean Canvas, the Design Sprint, Startup Weekend, the Lean LaunchPad and I-Corps, Strategyzer workshops and accelerator sessions. For each: the sequence, the timing, the prework, the facilitator's moves, what people leave with, and where groups get stuck.
2. **Customer profile: the questions.** The questions that lead founders from "everyone could use this" to one specific first customer. What to ask first, the follow-ups, how to probe a vague answer, which exercises work in a room, and what a good answer looks like.
3. **Competitors: the questions.** The questions that get founders to see what their customer uses today, including doing nothing, and why they'd switch. What to ask, the exercises, how to handle "we have no competitors", and what can be researched before the session.
4. **Outreach, partnerships and communication: the questions.** The questions that turn what the group now knows about its customer and competitors into concrete next steps: the channels, the partners, the message, and who does what in the first 30 to 90 days.
5. **Facilitating a founding team.** How to keep founders honest about what they know and what they assume. How to handle co-founders who disagree about the customer or the idea. How to keep the energy up, and when to stop and send people out to talk to customers instead of guessing.

## What comes out

| Output | What it is | Where it goes |
| --- | --- | --- |
| **A briefing on how launch workshops are run** | The formats compared in one table (length, prework, sequence, outputs, known problems), and the facilitation moves worth borrowing | `docs/research/business-launch/` |
| **A question bank for each stage**: customer, competitors, outreach and partners and communication | For each stage: the opening question, follow-ups, probes for vague or wishful answers, one or two exercises, what a good answer looks like, and the warning signs. Each question is sourced | same folder |
| **A facilitator's guide** for a founding team | The moves for disagreement, assumptions, low energy and running out of time | same folder |
| **A draft run of the workshop** | The stages in order, with times, the prework and the questions chosen from the banks. This becomes the proposal for the flow, in `docs/proposals/` | same folder |

## What we already have

- **`processes/workshop/` with `plan-workshop` and `run-workshop`**: how the plugin already holds a live workshop, one slide per step with a question for everyone, which the assistant facilitates. The new workshop would run on this.
- **`processes/state-of-the-nation/`**: the model for research done before the session, people answering alone first, then a live workshop.
- **The `customer-persona` and `idea-lens-review` skills** (Victor's own): proto-personas, roles (user, buyer, payer), an anti-persona, evidence tags ([assumed], [heard], [observed], [committed]) and a validation plan. The customer stage builds on these rather than starting over.
- **`docs/research/reviewing-sales-communication.md`**: already covers the Value Proposition Canvas, April Dunford's positioning, jobs to be done and StoryBrand for messaging. The communication stage starts from it.
- **`docs/proposals/2026-12-16-seed-journey.md`**: a newly grown project is a natural team to run this workshop.

## How we search

| Question | Keywords | Sources to try | Prompt for a deeper search |
| --- | --- | --- | --- |
| 1 How launch workshops are run | Lean Canvas workshop facilitation, Lean Canvas order of filling, Design Sprint agenda, Startup Weekend schedule, Lean LaunchPad syllabus, I-Corps curriculum, Strategyzer workshop agenda, business model workshop facilitator guide | Maurya (*Running Lean*, leanstack.com), Knapp (*Sprint*), Blank (steveblank.com), the programmes' published agendas, SessionLab, Gamestorming, Strategyzer | "For each launch workshop format: who it is for, its length, the prework, the order of the sessions and the exact prompts the facilitator uses, what participants leave with, and where groups reportedly get stuck." |
| 2 Customer questions | questions to identify target customer, beachhead market questions, early adopter questions, jobs to be done interview questions, proto-persona workshop, ideal customer profile workshop, Mom Test questions | Aulet (*Disciplined Entrepreneurship*), Fitzpatrick (*The Mom Test*), Moesta (JTBD switch interview), Gothelf (proto-personas), Moore (*Crossing the Chasm*), First Round Review | "What questions and exercises do experienced facilitators and teachers use to make a founding team narrow to one specific first customer, and how do they probe answers that are too broad or wishful?" |
| 3 Competitor questions | competitive alternatives questions, "no competitors" startup, status quo as competitor, positioning workshop exercise, Obviously Awesome positioning exercise, competitor mapping workshop | Dunford (*Obviously Awesome*), Maurya ("existing alternatives"), JTBD forces of progress, positioning workshop guides | "Which questions and exercises get founders to list what customers use today (including doing nothing), why customers would or wouldn't switch, and what makes the founders different? What can be desk-researched beforehand?" |
| 4 Outreach, partners, comms questions | Bullseye framework exercise, traction channels workshop, first customers playbook, partnership mapping exercise, go-to-market workshop questions, communication plan workshop, 90-day launch plan | Weinberg and Mares (*Traction*), Lenny Rachitsky on first customers, First Round Review, NFX, partnership canvases, our `build-in-public` and `linkedin-article` prompts | "What questions and exercises help a founding team choose its first channels and partners and agree a first communication plan with owners and dates, and what do practitioners say goes wrong?" |
| 5 Facilitating founders | facilitating co-founder disagreement, founder workshop facilitation, assumptions vs evidence workshop, assumption mapping, decision making founding team | Strategyzer assumption mapping, Kaner (*Facilitator's Guide to Participatory Decision-Making*), Wasserman (*The Founder's Dilemmas*), our own `docs/research/decision-methods/` | "How do facilitators handle a founding team that disagrees about its customer or direction, mixes assumptions with facts, or wants to skip to the plan, in a one-day or multi-session launch workshop?" |

All searches are in English. If the first teams work in another language, we'd add terms in that language later. That is an open question below.

## Phases

| # | Phase | What comes out | Estimate | Status |
| --- | --- | --- | --- | --- |
| B1 | How launch workshops are run | briefing 1 with the comparison table (searched once, with track A phase A5) | one session | done: [a5-b1-launch-workshops.md](a5-b1-launch-workshops.md) |
| B2 | Customer profile questions | question bank 1 | one session | to start |
| B3 | Competitor questions | question bank 2, with the desk-research sources | one session | to start |
| B4 | Outreach, partnership and communication questions | question bank 3 | one session | to start |
| B5 | Facilitating a founding team | the facilitator's guide | half a session | to start |

Each B phase runs after the A phase on the same stage (B2 after A2, and so on), so the questions rest on the methods. The draft run of the workshop comes in the final phase that brings all three tracks together; see the overview.

## Rules for this research

- Mark every claim: **[evidence]** (a study or a measured outcome), **[practitioner]** (a book's or an expert's argument, experience), **[vendor]** (a tool or programme describing itself) or **[proposed]** (our own suggestion).
- Cite only sources actually opened. Say when a fact comes only from a search summary.
- Summarise and rephrase. Quote a published question only briefly and with its source, and write our own question in our own words. Don't reproduce canvases or book templates.
- No personal contact details.
- This research designs the workshop. It doesn't research any team's own business.

## Not in scope

- Building the flow, its slides or its skills. That comes after the proposal is approved.
- Funding, legal set-up, pricing and financial projections. The Lean Canvas's money boxes come up only to the extent they affect the customer and the outreach.

The open questions are in the overview.

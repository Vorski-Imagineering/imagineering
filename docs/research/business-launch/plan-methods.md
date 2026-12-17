# Research plan, track A: the methods of business design

> **Status:** approved by Victor on 17 December 2026; phases A1, A5/B1 and C1–C2 done on 17 December 2026. Track A of the Business Launch research; the overview is [`plan.md`](plan.md). This is research for the plugin itself, so it has no project run.

## What we want to know, and why

We want to design a **Business Launch workshop**. It is for a group of people starting a business together, who have an idea and have made some start. It borrows from the Lean Canvas but changes the order. It starts with **who the customer is**, then looks at **who else serves that customer**, and ends with a **plan for outreach, partnerships and communication**.

The answers are for us, the people designing the workshop. We will use them to decide:

1. **The Lean Canvas and its relatives.** What the Lean Canvas, the Business Model Canvas, the Value Proposition Canvas, Customer Development and Disciplined Entrepreneurship each ask, in what order, and where practitioners say they fail early teams. What do we keep, and what do we leave out, when the customer comes first?
2. **Customer profile.** Which methods identify a first customer best at this stage? Candidates: proto-personas, jobs to be done, the ideal customer profile, the beachhead market and early-adopter traits. Which of these a group can do in a room, and which need evidence gathered beforehand, such as interviews in the style of *The Mom Test*.
3. **Competitor research.** How to map the alternatives a customer has today: direct competitors, substitutes, and the option of doing nothing. Which positioning methods turn that map into "why us", for example April Dunford's. And what an assistant can find by desk research before the workshop, from which sources.
4. **Outreach, partnerships and communication.** How early teams choose channels, for example the Bullseye framework from *Traction* or "first 100 customers" playbooks. How they find and rank partners, and what a usable first communication plan looks like: its message, audiences, cadence and first 30 to 90 days.
5. **Comparable workshops and programmes.** How existing launch formats are put together: the Design Sprint, Startup Weekend, Strategyzer workshops, the Lean LaunchPad and I-Corps, and accelerator curricula from YC Startup School and Techstars. We want their length, the prework they set, how much happens live and how much between sessions, what participants leave with, and what reportedly goes wrong. *(Searched once, together with track B question 1.)*
6. **What the assistant does.** For each part, what the participants' assistants can research or draft before the session (a baseline, as in State of the Nation), what must come from the people themselves, and what is checked with real customers afterwards. *(Answered in the final phase that brings everything together.)*

## What comes out

| Output | Format | Where it goes |
| --- | --- | --- |
| One briefing per question area (1 to 5): methods compared, what each asks of a team, the evidence for it, what we'd borrow | briefing, claims marked | `docs/research/business-launch/` |
| A comparison table of launch workshops and programmes (question 5) | table inside the phase 5 briefing | same folder |
| **Design notes for the workshop**: the order of the steps, what is prework and what is live, what the assistant researches, the templates the flow needs, and the open questions for Victor | briefing, ending in a proposal | same folder, then a proposal in `docs/proposals/` |

## What we already have

- **`processes/workshop/`**: the live workshop, with one slide per step, the brief and the write-up.
- **`processes/research/`**: the research flow, with templates for case studies and organisation profiles. The organisation profile is a likely base for a competitor profile.
- **`processes/state-of-the-nation/`**: the model for a named flow that chains research done first (the baseline), people answering alone, and a live workshop into one output.
- **`docs/proposals/2026-12-16-seed-journey.md`**: an idea grows into a project. A Business Launch workshop could be what a newly grown project runs next.
- **`docs/research/reviewing-sales-communication.md`**: it already covers the Value Proposition Canvas, Dunford, jobs to be done and StoryBrand for messaging, so phase 4 starts from it and doesn't search the same ground again.
- **The `customer-persona` and `idea-lens-review` skills** (Victor's own): proto-personas, roles (user, buyer, payer), an anti-persona, evidence tags ([assumed], [heard], [observed], [committed]) and a validation plan. Phase 2 checks these against the literature and doesn't rebuild them.

## How we search

| Question | Keywords | Sources to try | Prompt for a deeper search |
| --- | --- | --- | --- |
| 1 Canvases | Lean Canvas, Business Model Canvas, Value Proposition Canvas, Customer Development, Disciplined Entrepreneurship 24 steps, "lean canvas" criticism, "business model canvas" limitations | Maurya (*Running Lean*, leanstack.com), Strategyzer, Blank (*Four Steps to the Epiphany*, steveblank.com), Aulet (MIT, *Disciplined Entrepreneurship*), academic reviews of canvas use | "What order do Lean Canvas, BMC, VPC and Disciplined Entrepreneurship fill their boxes in, what does each say to do first, and what do practitioners and studies report about early-stage teams misusing them?" |
| 2 Customer | ideal customer profile early stage, beachhead market, early adopter characteristics, jobs to be done switch interview, proto-persona, Mom Test customer interviews, customer segmentation for startups | Aulet, Moesta and Christensen (JTBD), Fitzpatrick (*The Mom Test*), Gothelf, Moore (*Crossing the Chasm*), First Round Review, NN/g on personas | "Compare methods for an idea-stage team to choose its first customer segment: what each produces, how long it takes, whether it can be done in a workshop, and what evidence supports it." |
| 3 Competitors | competitive alternatives, substitutes and status quo, competitor analysis for startups, positioning canvas, Obviously Awesome, competitive landscape map, desk research sources for competitors | Dunford, Maurya ("existing alternatives" box), company registers, Crunchbase or Dealroom (where open), G2, Capterra, app stores, review sites, trade press, LinkedIn company pages | "How should a pre-launch team map what its customers use today and turn that into positioning? What public sources can an assistant use to profile competitors, and what can't be found without paying or asking people?" |
| 4 Outreach, partners, comms | Bullseye framework, traction channels, first 100 customers, partnership strategy for startups, partner mapping, go-to-market plan early stage, communication plan template, launch plan 90 days, build in public | Weinberg and Mares (*Traction*), Lenny Rachitsky ("how the biggest consumer and B2B products got their first customers"), a16z, First Round Review, NFX, community-led growth writing, our `build-in-public` and `linkedin-article` prompts | "What do practitioners recommend a team of founders decide in a first outreach, partnership and communication plan, how do they choose channels and partners, and what evidence is there for those choices?" |
| 5 Comparable workshops | Google Ventures Design Sprint, Startup Weekend format, Lean LaunchPad, NSF I-Corps curriculum, Strategyzer workshop agenda, YC Startup School curriculum, Techstars, accelerator workshop agenda, business model workshop facilitation | the programmes' own sites and published agendas, Knapp (*Sprint*), Blank on Lean LaunchPad and I-Corps outcomes, facilitation guides (SessionLab, Gamestorming) | "For each launch workshop or programme: who it is for, its length, the prework, the sequence of sessions, what participants leave with, and any published outcomes or criticism." |

All searches are in English. If the first teams who run it work in another language, we'd add that language's terms in a later phase. That is an open question below.

## Phases

| # | Phase | What comes out | Estimate | Status |
| --- | --- | --- | --- | --- |
| A1 | The canvases and their order | briefing 1 | one session | done: [a1-canvases.md](a1-canvases.md) |
| A2 | Customer profile methods | briefing 2, checked against `customer-persona` | one session | to start |
| A3 | Competitor research and positioning | briefing 3, with a list of desk-research sources and a draft competitor-profile shape | one session | to start |
| A4 | Outreach, partnerships and communication | briefing 4, building on the sales-communication research | one session | to start |
| A5 | Comparable workshops and programmes | briefing 5 with the comparison table (shared with track B, phase B1) | one session | done: [a5-b1-launch-workshops.md](a5-b1-launch-workshops.md) |

The design notes, and the proposal they lead to, come in the final phase that brings all three tracks together. See the overview.

## Rules for this research

- Mark every claim: **[evidence]** (a study or a measured outcome), **[practitioner]** (a book's or an expert's argument, experience), **[vendor]** (a tool or programme describing itself) or **[proposed]** (our own suggestion).
- Cite only sources actually opened. Say when a fact comes only from a search summary.
- Summarise, never copy. Canvases and books are copyrighted, so we describe what they ask and don't reproduce their templates.
- No personal contact details.
- This research designs the workshop. It doesn't research any team's own business. That research happens inside the workshop, when a team runs it.

## Not in scope

- Building the flow, its templates or its skills. That comes after the proposal is approved.
- Funding, legal set-up, pricing models and financial projections. The Lean Canvas's revenue and cost boxes come up only to the extent they affect the customer and the outreach.
- Researching any particular team's market.

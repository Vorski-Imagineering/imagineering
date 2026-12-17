# Responsibility: keeping the story

*Status: draft, 16 December 2026, written by Claude at Victor's request. Every line is **pencil**
(proposed); only a person inks. Nothing here is built.*

Written in the AudaxOS [responsibility template](../../../AudaxOS/templates/responsibility.md), so it
can move into AudaxOS as it stands. It follows from two pieces of work in this repository: the
[agreement methods proposal](2026-12-07-agreement-methods.md) (how a team reaches a decision) and the
[storytelling spine](../../../Imagineering-NAOMs/04-storytelling-spine.md) (why the path matters as
much as the result).

## What the work is

A team's decisions and developed ideas have a path: the proposal, the different views, the concerns and
objections, what changed, how it ended. That path is often the story, and often matters more than the
outcome. This responsibility keeps the path faithfully, and tells it, in the form each reader can use,
to the people, circles and world the speakers chose, and no further.

**Who holds it.** An ability of the team's steward and secretary agent, not a new agent: it fails the
separate-agent test (no new identity, trust boundary or lifecycle). In sociocratic terms it takes the
**secretary's records** duty. The facilitator's judgement on whether an objection is reasoned stays
with a person. Each member's own guide holds the personal half: that member's choices about how far
their words travel, and their interests, kept on their own computer. [pencil, synthesis]

## 1. Goals

| Goal (outcome, for whom) | Mark |
|---|---|
| **G1.** Nothing the team worked out is lost: anyone can follow the path to a decision or an idea, including someone back after a month or joining new. | pencil |
| **G2.** People's words travel only as far as they chose, so people stay free to object and to think aloud. | pencil |
| **G3.** Each reader gets the telling that fits them, with minority views and failures still in it. | pencil |

| id | Measure | Signal | Telemetry | Kind | Who may see it | Shadow, and how we'd notice |
|---|---|---|---|---|---|---|
| `path-kept` (G1) | Share of closed decisions whose record has every member's own answer, each version and how each objection ended | The decision's record at close | Decision and response records | rate | The team | Gaps quietly filled by the agent. A member spot-checks that their own answer is theirs |
| `return-clarity` (G1) | People returning after time away say they could tell what happened and what matters | Their words at the next check-in | A person's own words | words | The team | Summaries get short and smooth, and miss what was hard. Ask what was missing |
| `ring-chosen` (G2) | Share of key ideas and side threads from a conversation that got a ring from the speaker, including "keep for me" and "drop" | The recorded choice on each item | Ring choices | rate | The team | Choosing becomes a click-through chore. Ask how it feels |
| `nothing-strays` (G2) | Items found beyond the ring their speaker chose | A speaker or reviewer reports one | A person's judgement | count (target 0) | The accountable person and the speaker | Zero because nothing is ever shared. Read it with `ring-chosen` and `told-to-someone` |
| `told-to-someone` (G3) | Tellings made and used, by reader kind | A telling is made for a reader | Drafts kept | count | The team | Activity counted instead of use. Read with `fair-view` |
| `fair-view` (G3) | Speakers say their view is fairly in the telling, objections and minority views included | The speaker's reply | People's own words | words | The speaker and the accountable person | Tellings turn into a tidy myth of consensus. Compare against the record |

## 2. Routines and journeys

**Routines**

| When | What happens | Skills used |
|---|---|---|
| After a conversation or meeting (wrap-up, log-meeting) | List the key ideas developed and the side threads. Show them to the people who spoke. Each speaker gives each item a ring (me, circle, project, network, world) or says keep for me or drop. Record the choice with the item. Side threads go back to their owner's own system as to-dos, questions or ideas | `wrap-up`, `log-meeting`, `summarise-meeting` |
| While a decision is being reached (the decide journey, once built) | Keep every answer, every version and how each objection ended. Never give, change or withdraw someone's answer. At close, offer the circle a short account of the path | the decide skills (proposed) |
| When a review date comes | Bring the concerns carried forward to the review, and tell how it turned out | the review flow (proposed) |
| On request, or at a rhythm the team sets | Draft a telling for one reader, only from what that reader may see, in what they care about. Mark each point decided, proposed, idea, view or question; keep objections and minority views in | `team-update`, `build-in-public` prompts, `summarise-meeting` |
| Before anything leaves the project | Check it against the rings and names, run the guard, show the draft. The author sends it; this work never does | `build-in-public` prompt, `holon guard scan-text` |

**Journeys.** It moves things along the journeys that make decisions: the meeting, the workshop,
planning a chapter, the State of the Nation, and the decide journey in the agreement-methods proposal.
It adds no journey of its own.

## 3. Needs and tools

| Need | Kind of tool |
|---|---|
| Decisions, answers and versions: read | the project's records, through `holon` |
| Meeting notes and transcripts: read | the project's records and files |
| A person's ring choice on an item: read, write | the project's records, written only through `holon`, on that person's confirmation |
| A person's interests: read | that person's private settings on their own computer, never in the shared repository |
| Drafts: write | files in the project, never sent |
| Posting or sending anywhere: none | |

**Consent.** Each speaker, for their own words. The circle, for the path of its own decisions. Anyone
named, before a thing becomes public. Media made by an agent is always marked.

**Limits (it never does these, wherever it is held).**

- Gives, changes or withdraws a person's answer, or reads one into silence.
- Widens a ring by itself, or treats an old choice as covering a new use.
- Posts or sends anything.
- Shows a proposed thing as decided, or makes up a turning point.
- Puts into the shared repository what a person wanted kept private. A label inside a repository hides
  nothing from anyone who can open it.

**Held decisions** (a person decides, every time): widening a ring beyond the speaker's own choice;
publishing; naming someone publicly; changing what a ring means.

**Rule of two.** Untrusted input: 1 (transcripts and pasted text from outside). Sensitive data: 1
(people's words and objections). Acts outside: 0 (draft only). Two of three, so no split is needed,
and the third stays off by design.

**Stage:** idea.

## How it would be held (assignment sketch)

| | |
|---|---|
| Holder | The project's assistant, as the team's steward and secretary |
| Answers to | A named person. **Gap:** the team names them |
| Starts at | Draft only. Recording a speaker's ring choice with their confirmation is the highest it reaches. A permanent cap: nothing that leaves the project, or touches someone's reputation, goes beyond approval |
| Checker | The speaker, for their own words |
| Review | Every chapter, by the accountable person with the team: the measures and their shadows, and people's own words |

## Folding it in

1. **AudaxOS.** Add this as `examples/responsibilities/story-keeping.md`, and point to it from the
   secretary row in [03 §4.3](../../../Imagineering-NAOMs/03-agents-all-the-way-down.md) and from the
   sharing part of 04 (§4.5).
2. **The plugin: no new machinery to start.** The routines run through skills that exist. The two
   things they need come from the agreement-methods stage 1 spec: keep the whole path, and record how
   far each person's words may travel. That second one is a data field, which is a Hard Stop here and
   needs approval before it is built.
3. **First test.** Run it on the decision to adopt sociocracy. Tell that story to yourself, a
   teammate and the public, and see what was missing.

## Open

- [OPEN QUESTION: Who answers for it? It touches everyone's words, so the team should name a person
  rather than leave it to whoever started it.]
- [OPEN QUESTION: Are five rings right, or do the circles of the sociocracy stage 2 become the rings?
  Proposed: they become the same thing once circles exist.]
- [OPEN QUESTION: Where does a person keep words they want held back from a shared repository?
  Proposed: their own computer's settings or a repository only they can read, never this one.]

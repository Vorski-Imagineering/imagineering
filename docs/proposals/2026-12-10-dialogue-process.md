# Proposal: a dialogue process

*Status: proposed. Nothing here is built. Written 10 December 2026 by Claude at Victor's request,
against the plugin at commit `2ae0adb`; check it against the current code before building.*

Research behind it: [unresolvable disagreements](../research/decision-methods/disagreement-and-deadlock.md)
and [frameworks compared](../research/decision-methods/frameworks-compared.md). Where a claim comes
from that research it says so. Everything else is design: the writer's proposal, not something a
source said.

It builds on the [agreement methods](2026-12-07-agreement-methods.md) proposal, and can be built
without it. [Guided conversations and the person's own picture](2026-12-18-guided-conversations.md)
treats a dialogue as one kind of guided conversation, and says what of it may reach a person's own
picture (only what they choose to keep, in their words).

## Why

People in a project will sometimes see something differently and stay stuck. Today the plugin has
nothing for that:

1. **Decisions can stall with no way forward.** The agreement-methods proposal adds a "Work in the
   objections" step, but nothing for when an objection can't be worked in. The research found that
   without an agreed way out, the person who gains from things staying as they are has little reason
   to move (legal practice on deadlock clauses).
2. **Friction between people has nowhere to go.** A broken promise or a misunderstanding that keeps
   coming back doesn't fit a meeting, a questionnaire or a workshop. Each of those keeps a record that
   every member reads, and that's the wrong place for it.

## What the research says (summary)

From the deadlock research, which cites its sources:

- Almost every system climbs a **ladder, softest step first**: the people talk directly, then a
  colleague both trust mediates, then a panel or an outside neutral, then a final step.
- Mediators and panels **don't impose** a solution; they help the people find their own.
  **Confidentiality** is expected, and people are discouraged from building factions (conflict
  ladders in self-managing organisations).
- **The final step is decided in advance.** Systems differ most here: the status quo holds, a person
  gains authority for a while (Holacracy's process breakdown, Reddico's arbitrator), a binding outside
  decision, or the partnership changes.
- **Things keep running while it's resolved**: the last agreed budget or policy stands.
- Consent and **"good enough for now, safe enough to try"**, with a review date, make true deadlock
  rarer (Sociocracy, S3). S3 adds that "there's always an iterative next step of some kind".

The research also assumes something that matters here: a team of three has no circle above it, so
any step beyond the people themselves has to be an outside person or a rule agreed in advance.

## The idea in one paragraph

A **Dialogue** is a flow for two or more people who see something differently and want to get past
it. The person who raises it first talks it through alone with the assistant. Each person involved
then gives their own view, privately, and decides what of it may be shared. The assistant draws a
**map** of the common ground, the real differences and the misunderstandings, and each person checks
it before the others see it. The people then talk it through, with the assistant facilitating if they
want. If they're still stuck, they can bring in a mediator they both trust, and after that the
project's **final step, agreed in advance**. Only what everyone agrees to record is kept: the
agreement, the to-dos and a date to review it. Until then, things stay as they were.

## Principles

1. **Nobody is judged.** The assistant never says who is right, never weighs one view against
   another, and never takes a side, even when asked to.
2. **Each person owns their own words.** Nothing one person says reaches another without their yes,
   and then only in the form they approved.
3. **Nothing is sent in anyone's name without a draft.** The invitation, the map and any message go
   out only after the person has seen them (Hard Stop: messages for someone).
4. **The record keeps outcomes, not the path.** What was said along the way is never committed. What
   is committed is what everyone agreed to keep.
5. **Softest step first, and nobody is pushed up the ladder.** The assistant can say the next step
   exists, but it never suggests a step is needed.
6. **Things stand while it runs.** The last agreed decision stays in force. A dispute doesn't decide
   anything by default.
7. **Good enough for now.** The aim is an agreement people can live with and review, not a final
   settlement.

## Two kinds

The first step asks which kind this is, because the two need different handling.

| | About a decision | About working together |
|---|---|---|
| Example | An objection that can't be worked in; two proposals that can't both happen | A broken promise; friction; a misunderstanding that keeps coming back |
| Starts from | A `decision` in the project, usually `proposed` | Nothing in the project, or a to-do or flow |
| Who's involved | The people holding the different positions | The people in it, usually two |
| What's private | Little: positions on a decision are usually fine for the team to see | Most of it |
| Outcome | The decision amended, replaced, withdrawn or passed to the final step | An agreement between the people, and perhaps to-dos |
| Final step | The project's agreed rule (below) | Only ever what the people themselves choose; no rule decides a relationship |

## How it goes

A new journey, **Dialogue** (`process` id `dialogue`), at `processes/dialogue/`.

1. **Name it** (the person who raises it, alone with the assistant). skill: `open-dialogue`
   - What it's about, and which kind.
   - What happened as they see it, kept apart from how they read it.
   - What matters to them; what they could live with; what they'd ask of the other person.
   - Who else is involved. A neutral title, agreed later with the others, since it may end up in the
     record.
   - The assistant drafts an invitation to the others. It says only that this person would like to
     talk something through, and what about, in words the person approved. Nothing goes out until
     they've seen the draft.
2. **Each side's view** (each person involved, separately). skill: `give-view`
   - The same questions as in step 1, so nobody answers a different set.
   - At the end, the person marks what may be shared with the others, what may be summarised, and
     what stays with them.
   - A person can decline. The flow then stops, and the assistant says so to the person who raised
     it, without reasons unless the declining person gave some to pass on.
3. **The map** (the assistant, checked by each person). skill: `map-dialogue`
   - From what each person allowed to be shared: where they agree, where they really differ, and what
     looks like a misunderstanding (the same words meaning different things, or a fact one person
     didn't have).
   - Each person checks how their own side is shown before anyone else sees the map. They can
     correct it or take something out.
4. **Talk it through** (the people involved). skill: `hold-dialogue`
   - Either a facilitated session, a page like the workshop's with one slide for each difference on
     the map, or a plain conversation with the map in front of them.
   - The aim for each difference is a next step people can live with, "good enough for now, safe
     enough to try", with a date to review it.
   - When they reach one, the assistant reads it back and each person says yes.
5. **If it's still stuck** (optional, only if every person involved wants to go on). skill: `escalate-dialogue`
   - **A mediator**: someone they all trust, inside or outside the project. The assistant prepares a
     brief for them from the map, with the same permissions. The mediator doesn't decide.
   - **The final step**, for a dispute about a decision only: the project's agreed rule (below).
6. **Record it** (all of them). skill: `close-dialogue`
   - Only what everyone agrees to keep: the agreement, as a `decision` (agreed, `by` everyone
     involved), its review date, and any to-dos, each with one owner who took it on.
   - For a dispute about a decision, the decision it was about is amended, replaced or withdrawn the
     usual way, through `holon`.
   - The flow closes. Its record carries the neutral title and the outcome, and nothing from steps 1
     to 5.

**Afterwards** the assistant suggests a check-in on the review date. Nothing starts by itself.

## The final step, agreed in advance

The first time anyone in a project starts a Dialogue about a decision, and the project has no rule
yet, the assistant offers to agree one first, as an ordinary decision ("How we settle a decision we're
stuck on"). The choices come from the research:

- **The status quo holds.** Nothing changes until people agree. This is simple, but it favours
  whoever is happy with how things are.
- **A named person decides**, for a time or for one kind of matter. This could be the Lead of the
  flow or a person named for that kind of matter, like Holacracy's facilitator after a process
  breakdown.
- **An outside tiebreaker**, named in advance and willing to serve. This could be split by kind of
  matter, for example an accountant for money and an agreed expert for the work (legal practice).
- **A time-limited trial.** Each side's option is tried for a set time, then reviewed.

The rule also says **which matters can reach the final step at all**. Legal practice limits deadlock
to a short list of major matters. Most decisions should end at step 4 or with the status quo.

That rule is the project's own decision, not something the plugin ships. The plugin only offers the
choices and records the one the project picks.

## Where private things live

This is the hardest part. Today every record in a project is in Git, and every member can read the
whole repository. A Dialogue needs things only one person sees, and things only the people involved
see.

Proposed:

- **What one person says privately** (steps 1 and 2 before sharing, and anything they keep back)
  stays on their own computer, in `.imagineering/private/dialogue/<id>/`, which is kept out of Git
  like `.imagineering/settings/`. `tools/guard.py` and the pre-commit hook refuse it the same way.
- **What a person allows to be shared** has to reach the others, who are on other computers. There
  are three ways:
  - (a) **Pasted into the other person's session.** Each person sends their shared part to the others
    themselves, using a draft the assistant made, over whatever channel they already use. Nothing
    goes through the repository.
  - (b) **A branch only the people involved fetch.** This is simple, but anyone with access to the
    repository can fetch it. It isn't really private.
  - (c) **Encrypted in the repository**, to the people involved. This is private, but it needs keys,
    which the plugin doesn't have.

  Proposed: (a) now, because it keeps every message in the person's own hands. Revisit (c) if
  Dialogues get used.
- **The flow record itself** (a `run` with `process: dialogue`) is in Git, so it carries only the
  neutral title, the people involved, the step states and the outcome. For a dispute about working
  together, the people can choose to keep no flow record at all until step 6, and only the agreement
  is then recorded.

## What the assistant says and doesn't

- It asks the same questions of everyone, in the same order.
- It separates what happened from how it was read, gently, without correcting anyone.
- It never repeats one person's words to another unless that person approved it.
- It never guesses at someone's motives, in the map or anywhere else.
- If someone describes harm, a safety risk or something unlawful, it says plainly that this process
  isn't the right place, and suggests finding someone qualified. It doesn't try to mediate it.
- At any step, any person can stop. The others are told only that the Dialogue has stopped.

## Where it connects

- **Agreement methods**: when "Work in the objections" fails, the Lead can suggest a Dialogue about
  that decision. In the meantime the decision stays `proposed` (or in the state that proposal calls
  `objected`).
- **Meeting and workshop**: their write-ups may suggest a Dialogue when a disagreement came up and
  wasn't settled. They never start one.
- **`my-part`** lists a Dialogue step that's waiting on a person, by its neutral title only.
- **The library**: once a team has used it, a practice case (with the team's agreement and no names)
  says what worked.

## New and changed

- **Journey**: `processes/dialogue/` (`PROCESS.md`, `process.js`, templates for the view, the map and
  the agreement).
- **Skills**: `open-dialogue`, `give-view`, `map-dialogue`, `hold-dialogue`, `escalate-dialogue`,
  `close-dialogue`.
- **Steps that only some people see**: steps 2 and 3 are owed by each person but done privately. The
  flow engine already has `who: everyone`, and `holon give` records that the part was given. It
  should not hold the content.
- **Optional steps**: step 5 needs the `optional` flag that the agreement-methods proposal adds.
- **`.imagineering/private/`**: a new local-only folder, with its `.gitignore` line and a guard rule.

## Hard Stops this touches

Building this needs a yes on each:

- **What sync puts into projects**: a new journey, its skills, and a new `.gitignore` line.
- **The sensitive-information guard**: a new path it must refuse.
- **Personal settings**: a second folder kept out of Git, beside `.imagineering/settings/`.
- **Messages for someone**: the invitation and the shared views are sent in a person's name, always
  as drafts first.
- **The data format**, only if the run record needs a new field (for example, "keep no record until
  the end"). Proposed: avoid that by not starting the run until step 6 in that case.

## Open questions

- [OPEN QUESTION: The name. "Dialogue" is gentle, but says little on its own. "Disagreement" says
  what it's for. "Working it out" is plain. Proposed: Dialogue, with a "For:" line that names
  disagreement.]
- [OPEN QUESTION: Build both kinds at once, or only disputes about a decision first? Proposed:
  decisions first. They need less privacy, they fit the agreement-methods work, and they let us test
  the ladder before trusting it with friction between people.]
- [OPEN QUESTION: How shared views reach the others: by hand (a), a branch (b), or encrypted (c).
  Proposed: (a).]
- [OPEN QUESTION: Should a group of more than two be allowed for disputes about working together, or
  should those be split into pairs?]
- [OPEN QUESTION: Should the assistant facilitate step 4 at all for disputes about working together,
  or only prepare the map and leave the talking to the people?]
- [OPEN QUESTION: Does a project need its final-step rule before anyone can start a Dialogue about a
  decision, or can it be agreed the first time it's needed? Agreeing it mid-dispute is harder.
  Proposed: offer it at `start-project`, and insist on it at the first Dialogue.]
- [ASSUMPTION: The people using this are peers in a small team, not manager and report. Where one
  person has power over another, the ladder and the final step need rethinking.]

## Not in this spec

- Arbitration with legal force, buy-sell clauses and anything else that belongs in a founders'
  agreement.
- Harm, harassment or safety matters. The process says plainly that it isn't for these.
- Sending anything automatically.
- Changing the plugin. This is a proposal, to be taken up in this repository when agreed.

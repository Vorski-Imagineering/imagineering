# Proposal: agreement methods

*Status: proposed. Nothing here is built. Written 7 December 2026 by Claude at Victor's request,
against the plugin at commit `fa1efe4`; check it against the current code before building.*

Research behind it: [decision methods](../research/decision-methods/README.md). Claims about how a
method works carry that research's source tags, such as [S7]. Everything else is design: the writer's
proposal, not something a source said.

## Why

Two gaps show when a team tries to agree something by consent:

1. **One person can only speak for themself.** The plugin records a decision as `proposed` or
   `agreed` with a `by` list, but it has no record of each member's own answer. `by` says who
   agreed; it can't say who objected, who had a concern, or who hasn't answered yet.
2. **There is no journey for reaching agreement.** Members are asked for their part only through
   flows. A questionnaire works as a stopgap, but it collects free text, has no idea of an objection,
   and can't tell when a decision stands.

The plugin should support several ways of reaching agreement, with sociocratic consent first.

## What the plugin does today

From the plugin at commit `fa1efe4` (Imagineering 1.0.17):

- A **decision** is a document (`artifact` of type `decision`) with `state` one of `proposed`,
  `agreed`, `superseded`; and `body`, `decided_on`, `by`, `source`, `replaces`, `outline`.
  When a decision that `replaces` others is agreed, `holon` marks those `superseded`
  (`tools/holonlib/decisions.py`).
- Agreement is recorded by one person: `holon set <id> state=agreed --why "..."`.
- Decisions are made by `log-meeting`, `write-up-workshop` and `plan-chapter`; there is no journey
  whose purpose is to decide.
- A **flow** (`run`) has steps; each step has `who` (`person`, `role`, `everyone`, `any`), and
  each member owes a **part** (`person`, `asked`, `due`, `done`, `given`, `artifact`, `note`).
  A step is complete when `complete.when` is met: `all`, `any`, or a number
  (`tools/holonlib/runs.py`). "A deadline passing never completes a step: people decide what
  happens next."
- `my-part` lists what is waiting on a person (`holon waiting`) and hands over to the step's skill;
  `holon give <run> <step> [--artifact <id>]` records the part. `remind` drafts reminders from
  `holon status`. Nothing starts and nothing is sent by itself.
- The Decisions page shows each decision's state, `decided_on`, `by`, `source`, and "replaces" /
  "replaced by".

The spec keeps all of this. It adds a way of agreeing to each decision, a record of each member's
response, and a journey that gathers the responses.

## The idea in one paragraph

A project chooses an **agreement method**. Any decision can name
a different method. To reach agreement, someone starts a **"Reach a decision"** flow on a proposed
decision. The flow asks each member the method's question ("Are there any objections?") through
`my-part`, and keeps each answer as that member's own **response** record: for consent, no
objection, a concern, or an objection with reasons (other methods add abstain, stand aside, block or
a vote). The plugin works out from the responses and the method's rule whether
the decision stands, but a person (the flow's Lead (responsible)) records the outcome. Objections go
to an integration step that amends the proposal and asks again. Agreed decisions carry a review
date, and when it comes the plugin suggests a review. The Decisions page shows, for each decision,
its method, who has answered what, what is still owed, and when it is due for review.

## Principles

These follow from the research and from keeping people in charge of their own answers.

1. **Each person speaks for themself.** A response is recorded only from the member it belongs to,
   in their own session or confirmed by them. Their agent may explain the proposal, draft their
   wording or ask clarifying questions for them; it never gives their response. (Design; this
   extends the existing `my-part` rule "Never record a part for someone who hasn't given it".)
2. **Silence is never turned into a response by itself.** Whether silence counts, and as what, is
   the method's rule, agreed beforehand, and shown to members when they are asked. When silence
   does count, the record says "did not answer by the deadline", not "consented". (Design. The
   sources differ: Apache and Rust treat silence by a deadline as consent [S36][S38][S40]; Holacracy
   doesn't, unless the circle has set a time limit in advance [S7].)
3. **A person closes the decision.** The plugin says whether the method's rule is met; the Lead
   (responsible) records the outcome. This keeps "A deadline passing never completes a step".
4. **Visible, not surveillance.** Every member of the flow can see every response and its reasons.
   No ranking of who is slow. (Design: visibility, not surveillance.)
5. **Decisions are revisitable.** Each agreed decision can carry a review date. "Good enough for now,
   safe enough to try" [S1][S9] only works if "for now" has an end; S3 and Loomio put the review date
   in the proposal itself [S1][S16].
6. **Methods are data.** A method is a small definition file, like a journey, so a project can add
   its own without code.

## 1. Choosing a method

### Methods the plugin ships

| id | People see | The question each member is asked | A member can say | It stands when |
|---|---|---|---|---|
| `consent` | Consent (sociocracy) | "Are there any objections?" | no objection · no objection, with a concern · objection (with reasons) | every member asked has answered, and no objection is open [S1][S8] |
| `consensus` | Consensus | "What is your position on this proposal?" [S15] | agree · reservations · stand aside · block (with reasons) [S29] | everyone has answered and there is no block [S29]; optionally, a fallback threshold [S24][S29] |
| `advice` | Advice process | "What advice should the decision maker consider?" [S15] | advice (text) · no advice [S18] | the decider has sought advice from those affected and those with expertise, and records the decision and how the advice shaped it [S18][S33] |
| `lazy-consensus` | Agreed unless someone objects by a date | "Any objection before <date>?" | objection (with a reason) · support · (no answer) | the deadline passes with no open objection [S36][S38][S40] |
| `vote` | Vote (majority or more) | "Yes, no, or abstain?" | yes · no · abstain | the quorum is reached and yes is above the threshold of votes cast: more than half by default, two thirds for a supermajority [S44] |
| `lead` | The Lead (responsible) decides | "Anything I should know before I decide?" (optional) | input (text) · nothing to add | the Lead records the decision and publishes it [S45][S46] |
| `integrative` | Integrative (Holacracy) | no fixed question: members "may raise concerns about adopting the Proposal" [S7] | no objection · objection (with reasons), then tested for validity [S7] | each member has confirmed no objection, or every objection has been integrated or found not valid [S7] |

The method rules summarise the research; the briefing and the sourced notes have the variants.
Two choices here are design, not the sources:

- **Concern** in `consent` comes from Sociocracy 3.0, where a concern is recorded but doesn't stop a
  proposal [S1][S2]. Classic sociocracy has only "objection" and "no objection" [S8].
- **No abstain or stand-aside in `consent`.** SoFA's co-founder says sociocracy avoids stand-asides
  because whoever stands aside doesn't share responsibility for the decision [S11]. A member who
  can't take part says so to the Lead, who can leave them out of the flow (see open questions).

Consent and integrative decision-making are close: Holacracy adds explicit tests for whether an
objection is valid [S7], and S3 has its own three questions [S2]. The plugin could ship
`integrative` later as consent plus an objection-testing step.

### Where the method is set

- **Per project:** a new field on the project (holon) record, `agreement`:

  ```json
  "agreement": {
    "method": "consent",
    "respond_within_days": 7,
    "review_after_months": 6,
    "silence": "ask-again"
  }
  ```

  Set with a new command, recorded and logged like any other change:
  `holon agreement set method=consent respond_within_days=7 --why "..."`.
  Choosing or changing the project's method is itself a decision, made by the project's current
  method (the first one by everyone's consent). The decision to adopt a method is
  that first one.

- **Per decision:** a decision may carry its own `method` (and `silence`, `respond_by`,
  `threshold`). If it doesn't, the project's applies. Examples: a reversible tooling choice uses
  `lazy-consensus` with a three-day window; a choice inside one person's area uses `lead`; the
  project's method itself uses `consent`.

- **When no method is set** the plugin behaves as today: a decision is agreed by whoever sets it.
  This keeps every existing project working.

### Method definitions

Each method is a folder in the plugin, `methods/<id>/`, beside `processes/` and `types/`, with a
`METHOD.md` for people and a `method.js` for the tools. A project can add its own under
`.imagineering/project/methods/`, as it can a journey. Sketch for consent:

```js
HOLON.data("method", [
{
  "id": "consent",
  "name": "Consent",
  "question": "Are there any objections?",
  "explain": "Consent means you can live with it and it is safe enough to try. Object only if you see a reason it would cause harm or move us backwards; a preference or a worry is a concern.",
  "responses": [
    {"id": "consent", "label": "No objection", "reasons": "optional"},
    {"id": "concern", "label": "No objection, with a concern", "reasons": "required", "blocks": false},
    {"id": "objection", "label": "Objection", "reasons": "required", "blocks": true}
  ],
  "stands": {"needs": "all-answered", "unless": "open-blocking"},
  "rounds": ["clarify", "react", "respond"],
  "silence": ["ask-again", "consent-after-deadline"],
  "review": "required",
  "integrate": true
},
]);
```

`stands` is one of a few rules the tool knows: `all-answered` with no open blocking response
(consent, consensus); `deadline` with no open blocking response (lazy consensus); `threshold` with
`quorum` (vote); `decider` (advice, lead). New rules need code; new methods built from these don't.

## 2. Asking each member for their part

### A new journey: "Reach a decision" (`process` id `decide`)

```text
1. Put the proposal       (the proposer)          gives: the proposal          skill: propose-decision
2. Questions and reactions (everyone, optional)    gives: questions, reactions  skill: respond-to-decision
3. Everyone responds      (everyone)              gives: their response        skill: respond-to-decision
4. Work in the objections (the Lead, with objectors) gives: an amended proposal skill: integrate-objections
5. Record the outcome     (the Lead)              gives: the outcome           skill: close-decision
```

Sketch of `processes/decide/process.js`:

```js
{
  "id": "decide",
  "name": "Reach a decision",
  "purpose": "Put a proposal to the members and reach agreement by the project's way of agreeing",
  "length": "short",
  "steps": [
    {"id": "propose", "name": "Put the proposal", "who": {"kind": "person", "ref": "starter"},
     "gives": "the proposal", "makes": ["decision"], "skill": "propose-decision"},
    {"id": "clarify", "name": "Questions and reactions", "who": {"kind": "everyone", "ref": "participants"},
     "gives": "questions or reactions, if any", "complete": {"when": "any", "or_deadline": true},
     "optional": true, "skill": "respond-to-decision"},
    {"id": "respond", "name": "Everyone responds", "who": {"kind": "everyone", "ref": "participants"},
     "gives": "your response", "makes": ["position"], "complete": {"when": "method"},
     "skill": "respond-to-decision"},
    {"id": "integrate", "name": "Work in the objections", "who": {"kind": "person", "ref": "responsible"},
     "gives": "an amended proposal", "uses": ["position"], "optional": true, "skill": "integrate-objections"},
    {"id": "close", "name": "Record the outcome", "who": {"kind": "person", "ref": "responsible"},
     "gives": "the outcome", "uses": ["position"], "skill": "close-decision"}
  ],
  "may_trigger": ["decide", "meeting"]
}
```

Two small engine changes make this work:

- `complete.when: "method"`: the step is complete when the decision's method says it stands (or is
  blocked), computed by `holonlib/agreement.py` from the responses.
- `optional: true` steps, which the Lead can skip with a reason (`holon skip <run> <step> --why`).
  For consent, the clarify step is the asynchronous form of the clarifying and reaction rounds
  [S1][S8]; for `lead` and `lazy-consensus` it is usually skipped.

The decision and the flow point at each other: the flow's first artifact is the decision (`runs`
link `starts`), and the decision's new field `flow` names the current flow.

### Starting one

- **From a proposal:** "let's decide whether …" or "put this to the team" → `start-run` with
  `decide`, which hands over to `propose-decision`.
- **From an existing proposed decision:** `holon decide <decision id> --participants ... --respond-by
  <date> --why ...` starts the flow with the decision already in place. This serves a project that has a
  proposed decision waiting.
- **From a meeting:** `log-meeting` records in-room responses (below), and offers a "Reach a decision"
  flow for any decision still waiting on members who weren't there.

### What a member sees

`holon waiting` lists the part like any other ("your response to *Adopt consent-based
decision-making*, due 14 Dec"). `my-part` hands over to `respond-to-decision`, which:

1. shows the proposal in full, its method, who proposed it, its review date and what it replaces;
2. shows what others have said so far, with reasons (consent is given in the open in a round, so
   this matches the method [S8]; a project can choose `hidden_until_close` for
   votes, see open questions);
3. asks the method's question in its own words ("Are there any objections?") and explains the
   difference between an objection and a concern;
4. if the member objects, asks for the reason in their own words, and asks what would make it
   safe enough for them (this becomes input to integration; objections "contain very valuable information" [S12]);
5. reads the response back and records it only on their yes.

### The member's agent

A member's agent (their Claude Code or Codex session, or a chat assistant) can:

- tell them a response is waiting, explain the proposal and the method, and help phrase reasons;
- ask the proposer a clarifying question for them, recorded in the clarify step as theirs;
- remind them before the deadline, within the `remind` rules.

It can't give, change or withdraw the response, and it can't consent by default or by inference
from earlier answers. A response given through a chat assistant or by email is recorded with `via` and a
pointer to the message, and only when the member's words are unambiguous. Agents of different
members may summarise for each other, but no agent-to-agent exchange counts as anyone's response.
(Design: no agent holds authority nobody can see.)

## 3. Recording each person's response

### A new type: `position` (people see "response")

The questionnaire already has a `response` type, so the record is called `position`, and the pages
call it "response".

Fields: `for`, the decision id; `by`, the person; `say`, one of the method's response ids
(`consent`, `concern`, `objection`, `reservations`, `stand-aside`, `block`, `abstain`, `yes`, `no`,
`advice`, `input`); `reasons`, in their words; `would_help`, for an objection, what would resolve it;
`on_version`, the version of the proposal they answered; `given_on`, the date; `via`, `person` or
the channel it came through with a pointer (`telegram:<message>`, `email`, `meeting:<notes id>`);
`resolved`, for an objection or concern, how it was dealt with (`integrated in v2`, `withdrawn by
<person>`, `found not valid`, `carried to review`).

A position belongs to the flow's `respond` step, and is the `artifact` of that member's part
(`holon give <run> respond --artifact <position id>`). The command that records one:

```bash
holon respond <decision id> objection --reasons "..." --would-help "..." --why "Ben's response"
```

It refuses when the person at the keyboard isn't the member (unless `--via` names a channel and a
message), when the response isn't one the method allows, and when reasons are missing where
required.

A member may change their response until the decision is closed. The old position is kept and
marked `replaced` (as decisions are), so the history shows "objected on 9 Dec, consented to v2 on 11
Dec".

### Changes to `decision`

New fields, all optional so existing decisions stay valid:

| field | what it holds |
|---|---|
| `method` | the agreement method, if not the project's |
| `proposed_by` | who put it forward (`by` keeps meaning "who agreed") |
| `respond_by` | the date responses are due |
| `version` | starts at 1; each amendment after objections adds one |
| `review_on` | when it should be looked at again |
| `term_ends` | for a time-limited decision, when it stops applying unless renewed |
| `flow` | the "Reach a decision" flow working on it |
| `outcome` | a sentence on how it was reached ("consent of all three, one concern noted") |
| `concerns` | ids of concern positions carried forward, for the review |

New states (each with its band):

| state | band | means |
|---|---|---|
| `proposed` | active | put forward; responses being gathered |
| `objected` | waiting | at least one open objection or block; waiting on integration |
| `agreed` | finished | stands |
| `not agreed` | finished | closed without agreement (vote lost, block held, proposal withdrawn) |
| `superseded` | finished | replaced by a later decision |
| `lapsed` | finished | its term ended without renewal |

`by` is filled by the tool on close from the positions (everyone who consented, agreed or voted yes),
so it can't drift from the record.

### Decisions made in a meeting

When a meeting reaches consent in a round, `log-meeting` records a position for each person the
transcript shows answering, with `via: meeting:<notes id>`, and confirms each one with the person at
the keyboard as it does decisions now. Members who weren't there, or whose answer the transcript
doesn't show, aren't recorded; the decision stays `proposed` and `log-meeting` offers a "Reach a
decision" flow for them. This covers a transcript that shows a proposal accepted in the room
but not each member's own answer.

## 4. Working out when a decision stands

A new module, `holonlib/agreement.py`, computes a **tally** from the decision's current positions
(the latest one per member, on the current version):

```json
{"method": "consent", "version": 2, "asked": ["ana","ben","chris"],
 "answered": {"ana": "consent", "ben": "concern"}, "owed": ["chris"],
 "open_blocking": [], "deadline": "2026-12-14", "rule": "all-answered, no open objection",
 "verdict": "waiting", "says": "Waiting on Chris. No objections so far; Ben has a concern."}
```

`verdict` is one of `waiting`, `stands`, `blocked`, `not agreed`. `holon tally <decision>` prints it;
`holon status <run>` and the pages use it.

Rules, per `stands`:

- `all-answered` (consent, consensus): `stands` when every member asked has a position on the
  current version and none is blocking (objection, block) and unresolved; `blocked` when one is; for
  consensus, a project may add a fallback threshold, as some groups do with 75% or 90% [S29], or Loomio's
  vote-share requirement [S24].
- `deadline` (lazy consensus): `stands` once the deadline has passed with no open objection;
  `blocked` as soon as an objection is recorded.
- `threshold` (vote): needs a quorum of positions; `stands` when yes is above the threshold of those
  voting (abstentions don't count either way by default); `not agreed` otherwise at the deadline;
  early result only when the remaining votes can't change it.
- `decider` (advice, lead): `stands` when the decider records it. For advice, the tally also lists
  whom the decider asked and whether those affected were included, and warns if no one was asked
  [S25][S33].

When the verdict is `stands`, the plugin says so to the Lead in `my-part` ("Everyone has answered;
no objections. Record it as agreed?"). On their yes, `close-decision` runs:
`holon close <decision> --outcome "..." --why "..."`, which sets `state=agreed`, `decided_on`,
`by`, `review_on`, finishes the step and the flow, and supersedes what it replaces, as today.

### Objections

When an objection is recorded, the decision moves to `objected` and the `integrate` step opens for
the Lead. `integrate-objections`:

1. reads the objection and its `would_help` with the Lead, and if the objector is present, with
   them;
2. for `integrative`, applies the method's validity tests first [S7];
3. drafts an amendment, or a time-limit or review date that makes it safe enough to try
   [S1][S3];
4. records the new version (`version` +1, the old text kept in the decision's history) and marks
   the objection `resolved: integrated in v2`;
5. asks everyone again. Members who consented to the previous version see what changed and confirm
   in one step; their earlier position is not carried over automatically (see open questions).

An objector may also withdraw an objection, or turn it into a concern; the Lead can't do that for
them. (Rust's rfcbot works the same way: only the person who raised a concern can resolve it [S41].
Holacracy's facilitator tests whether an objection is reasoned, not whether it is right [S7].)

Any member may ask to take the proposal to a meeting instead, as Holacracy allows [S7]; the flow then
waits on a meeting flow, and `log-meeting` records the positions given there.

## 5. Deadlines and silence

- A decision flow has a `respond_by` (default: the project's `respond_within_days`). It is shown to
  members when they are asked, with the rule for silence.
- **Before the deadline**, `remind` drafts reminders as now, with wording from the method ("Any
  objection to … by Friday?"). One reminder per person per few days, as today. `holon waiting`
  shows the Lead who hasn't answered a day or two before the deadline, as Loomio reminds non-voters
  24 hours before a poll closes [S14].
- **When the deadline passes**, nothing happens by itself. `holon waiting` shows the Lead an overdue
  decision and the choices the method allows:
  - `ask-again` (default for consent and consensus): extend the deadline, or ask the member
    directly, or close as `not agreed`. A missing answer is never consent. This is Holacracy's
    default for written proposals [S7].
  - `consent-after-deadline` (allowed for consent only when the project or the decision says so in
    advance, as Holacracy allows a circle to set "a time limit for raising Objections" [S7]; the norm
    for lazy consensus [S38]): the Lead may close; the positions list the member as
    "didn't answer by <date>", the outcome says so, and `by` doesn't include them.
  - vote: close with the votes given if the quorum was reached; otherwise extend or close as
    `not agreed`. Loomio doesn't extend a poll that misses its quorum by itself either [S20].
- A member can mark themself **away** until a date, so the deadline for them moves or the Lead is
  told (Rust's design lets members declare a vacation [S42]).
- An answer that arrives after closing is still recorded and shown; if it is an objection, the
  plugin suggests a review rather than reopening the decision.

## 6. Review dates

- Under `consent` a review date is required at close (default: `review_after_months` from the
  project's settings); other methods make it optional. A time-limited decision sets `term_ends`.
- `holon waiting` shows the Lead "review due" from two weeks before `review_on`; `next-step` lists
  reviews due across the project; the Decisions page marks them.
- A review is a "Reach a decision" flow with the question "Keep, change or end this decision?":
  - **keep**: closed with a new `review_on`; the decision is not replaced, the review is logged;
  - **change**: a new decision that `replaces` the old one, gathered and closed as usual;
  - **end**: a new decision recording that it ends, which supersedes it.
- Concerns recorded at agreement are listed at the start of the review, so they are looked at.
- When `term_ends` passes without renewal, the plugin suggests a review; it marks the decision
  `lapsed` only when the Lead says so.
- Nothing starts by itself: the plugin suggests the review; a person starts it.

## 7. The Decisions page

Additions to `pages/decisions.html`, using the tally:

- **Filters:** method; "waiting on me"; "objections to work in"; "review due"; state (adds
  `objected`, `not agreed`, `lapsed`).
- **Each decision shows:** its method as a small label; respond-by date while open; review date
  once agreed; a row of member chips with their response: consent ✓, concern ⚠, objection ✋,
  stand aside or abstain – (other methods), not answered … (with a "late" mark after the deadline); the verdict in a sentence
  (`says` from the tally).
- **Opening a decision** shows: the proposal and each version with what changed; every position with
  its reasons, date and channel; how each objection and concern was resolved; the outcome; the flow
  with a link to `run.html`; "replaces" and "replaced by" as now.
- **The project's method** heads the page ("This project decides by consent; responses within
  7 days; reviews after 6 months"), linking to the decision that set it.

## 8. New and changed skills, journeys and tools

**New journeys**

- `decide`, "Reach a decision" (above).
- Later: `select-for-role`, "Choose someone for a role", the sociocratic selection process: describe
  the role and term; each member nominates privately with a reason; nominations are shown with
  reasons; members may change their nomination; the Lead proposes a person; consent round, the
  nominee answering last [S4][S8]. It reuses `position`.

**New skills** (in `processes/decide/skills/`)

- `propose-decision`: shape a proposal with the proposer (one decision in a sentence anyone could act
  on, why, what it replaces, the review date or term), choose the method and deadline, start the flow.
- `respond-to-decision`: walk one member through the clarify or respond step (above).
- `integrate-objections`: work objections into an amended proposal with the Lead.
- `close-decision`: check the tally with the Lead and record the outcome and review date.

**Changed skills**

- `log-meeting`: record in-room responses as positions with `via: meeting`; for a decision still
  owed by absent members, offer a "Reach a decision" flow; record a meeting's decision as `agreed`
  only when the tally says it stands under the project's method (or the method is `lead`).
- `start-run`: know `decide`; ask for the method only if it differs from the project's.
- `my-part`: list responses owed (overdue first), outcomes the Lead can record, objections to work
  in, and reviews due; hand over to the skills above.
- `remind`: method wording; say the rule for silence; never say "silence means yes" unless it does.
- `run-status`: show the tally for a decision flow.
- `next-step`: suggest closing decisions that stand, working in objections and starting reviews.
- `questionnaire`: no change. It stays for open questions; the stopgap use for consent goes away.
- `write-up-workshop` and `plan-chapter`: their decisions are proposed under the project's method
  and offered a "Reach a decision" flow, as in `log-meeting`.

**Tools (`holon`)**

- `holon agreement show|set` for the project's method.
- `holon decide <decision>` to start a `decide` flow on an existing decision.
- `holon respond <decision> <say> [--reasons] [--would-help] [--via]`.
- `holon tally <decision> [--json]`.
- `holon close <decision> --outcome --review-on [--term-ends] --why`.
- `holon skip <run> <step> --why` for optional steps.
- `holon check`: positions point at decisions; `say` is allowed by the method; a decision's `by`
  matches its positions; `agreed` consent decisions have a review date.

**A migration** adds `agreement` to the project record only when a person sets it, and adds nothing to
existing decisions; they keep working with no method.

## Open questions

- [OPEN QUESTION: Should a member who consented to version 1 have to confirm version 2, or does their
  consent carry over when the amendment only answers someone else's objection? Asking again is safer;
  carrying over is faster. Proposed: ask again, in one step, with the change shown.]
- [OPEN QUESTION: Should `consent` allow "abstain"? The task as given listed abstain among the
  responses, but sociocracy avoids stand-asides [S11] and classic consent has only objection or no
  objection [S8]. Proposed: no abstain under consent; a member who can't take part is left out of the
  flow by the Lead, with a reason, and the outcome says so.]
- [OPEN QUESTION: Who counts as "the members" of a decision: everyone in the project, the members of
  the flow, or those affected? Sociocracy decides in the circle that holds the domain; the plugin has
  no circles yet. Proposed: the flow's members, chosen when it starts, defaulting to everyone.]
- [OPEN QUESTION: Should votes be secret until the deadline? Open responses suit consent; a vote may
  want `hidden_until_close`. Proposed: open by default; hidden only for `vote` when asked for.]
- [OPEN QUESTION: Is consent required for the plugin's own record-keeping decisions (a detail logged
  from a meeting), or only for decisions someone marks as needing agreement? Proposed: the method
  applies to decisions marked `proposed`; small details stay as they are now.]
- [OPEN QUESTION: Can a response given through a chat assistant be recorded without the member
  opening the repository? It is convenient, but it puts an agent between the person and the record.
  Proposed: yes, with `via` and a pointer to the message, and only for an unambiguous answer.]
- [OPEN QUESTION: Should `objected` be a decision state, or only something the tally says? A state
  shows on every page; a tally keeps states few.]
- [OPEN QUESTION: Is the consent selection of roles worth building before the plugin has roles and
  terms? Proposed: later, after `decide` is in use.]
- [OPEN QUESTION: Does the advice process need a list of "those affected" per decision, and who says
  who is affected?]
- [OPEN QUESTION: Sociocracy For All's own pages (consent, integrating objections, selection, "Lazy
  Consent: Care and Power") couldn't be fetched, so SoFA's view here is second-hand [S11][S12]. Someone
  should read them before the plugin's wording of objection and concern is settled.]
- [ASSUMPTION: The plugin's maintainers want methods as data files beside journeys and types; if not,
  the methods can live in code with the same fields.]

## Not in this spec

- Circles, domains and double linking, the rest of sociocracy's structure.
- Elections with ranked choices, and any voting with weights.
- Sending anything automatically; reminders stay drafts unless a person's settings say otherwise.
- Changing the plugin. This is a proposal for its repository, to be taken up there.

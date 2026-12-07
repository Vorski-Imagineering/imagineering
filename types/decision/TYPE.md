---
name: Decision
purpose: Something the team has settled
maturity: draft
made_by: meeting, plan-a-chapter, workshop
---

# Decision

Something the team has settled. Every decision is listed on the **Decisions** page, the project's decision log, newest first.

Fields: `body` — what was decided and why; `decided_on` — the day it was decided (YYYY-MM-DD; for a meeting, the day it was held); `by` — who agreed (person ids); `replaces` — the id of the decision this one changes (or a list of ids); `source` — where it came from when no flow made it: the id of the meeting notes or document, a file in the repository, or a web address; `outline`.

**Its state is its status**, one of:

| state | band | means |
|---|---|---|
| `agreed` | finished | settled and standing |
| `proposed` | active (or waiting) | put forward, not yet agreed: awaiting a board, a vote or someone's say-so |
| `superseded` | finished | replaced by a later decision; kept so the log shows what changed |

`holon.py add` starts a decision as `proposed` unless `--state` says otherwise, and fills in the band that goes with the state. When a decision that `replaces` another is agreed, `holon.py` marks the old one `superseded` and logs it; the Decisions page shows each one's "replaces" and "replaced by". `holon.py check` reports a decision with another state, a band that doesn't go with its state, a `replaces` or `source` id that doesn't exist, a `by` that isn't a person, and a `decided_on` that isn't a date.

**A good one:** One decision per record, in a sentence anyone could act on, with who agreed, when, and where it came from. A changed decision is a new record that says what it replaces; the old one is never edited to say something else.

Every record also has the common fields: `id`, `type`, `title`, `state`, `band`, `files`, `runs`, `evidence`, `approved`, `created`, `updated`. (`evidence` is how we know something: reported, observed and so on; the place a decision came from goes in `source`.)

---
name: Border
purpose: One thing that has to be somebody's, between two flows, and whether both sides say so
maturity: draft
---

# Border

One piece of work, one hand-over or one decision between two flows, and how settled it is. Someone reads what both sides say, and writes down what they found.

Made and changed with `holon.py border "<what>" <flow> <flow> --state <state> --note "<what is open>"`. The same words between the same two flows change the border that is there.

Fields: `between` — the two flows; `body` — what each side says, or what would settle it.

| state | band | means |
|---|---|---|
| `both` | finished | both sides say the same |
| `one` | waiting | only one side says it, or the other can't do it yet |
| `twice` | waiting | both claim it |
| `nobody` | waiting | it is needed, and nobody has it |
| `unchecked` | not started | nobody has compared the two sides |

**A good one:** names the thing that passes over, not the two flows. "Who writes to old contacts", not "Paid work and Relationships".

Every record also has the common fields: `id`, `type`, `title`, `state`, `band`, `files`, `runs`, `evidence`, `approved`, `created`, `updated`.

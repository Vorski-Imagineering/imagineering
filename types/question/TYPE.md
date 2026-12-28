---
name: Question
purpose: Something a flow needs an answer to
maturity: draft
---

# Question

Something a flow needs an answer to, asked of one person. It belongs to a flow and to one of its steps, and stays with it after it is answered, so anyone can see what was asked and what was said.

Made with `holon.py ask <flow> "<question>" --of <person>`, answered with `holon.py answer <question> "<their words>"`.

Fields: `asked` — the person asked; `asked_on`; `body` — why it matters, and what you would propose; `options`; `holds` — true when the flow can't go on without it; `answer` — in their own words; `answered_by`; `answered_on`.

| state | band | means |
|---|---|---|
| `open` | waiting | nobody has answered yet |
| `answered` | finished | answered, in `answer` |
| `dropped` | finished | no longer needed; `answer` may say why |

**A good one:** One question, answerable in a sentence or two, with a proposal beside it. What only that person can know is said so. An answer is quoted, never tidied into something they didn't say.

Every record also has the common fields: `id`, `type`, `title`, `state`, `band`, `files`, `runs`, `evidence`, `approved`, `created`, `updated`.

---
name: Response
purpose: One person's answers to a questionnaire
maturity: draft
made_by: questionnaire
---

# Response

One person's answers to a questionnaire.

Fields: `for` — the questionnaire's id; `by` — the person; `answers` — a list of `{question, text}` (an empty `text` means skipped).

**A good one:** The person's own words, tidied only with their say-so. Skipped questions are visible as skipped, not silently dropped.

Every record also has the common fields: `id`, `type`, `title`, `state`, `band`, `files`, `runs`, `evidence`, `approved`, `created`, `updated`.

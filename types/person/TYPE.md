---
name: Person
purpose: A team member or key stakeholder
maturity: draft
made_by: start-project
---

# Person

A team member or key stakeholder.

Kept in `people/people.js`, not as an artifact: `{id, name, organisation, role, bio}`. `role` is a short narrative; `bio` points to a bio artifact or is empty.

**A good one:** Name, organisation and a sentence or two on their role. Never contact details: those live only in each person's own git-ignored settings.

Every record also has the common fields: `id`, `type`, `title`, `state`, `band`, `files`, `runs`, `evidence`, `approved`, `created`, `updated`.

---
name: Document
purpose: A file people write and read, with what it is for
maturity: draft
made_by:
document: yes
---

# Document

A file people write and read: a memo, a story, research, a plan kept as a file. The record says
what the file is for and who it is for; the file itself holds the writing.

Fields: `purpose` — one sentence on what it is for; `readers` — person ids or plain words
("advisors", "investors"); `owner` — one person; `files` — paths from the project's root. The
record's `state` and `band` are the document's own stage (drafted, agreed, published…). Its
`runs` list says which processes worked on it and how: `starts`, `drafts`, `reviews`, `revises`
or `uses`.

**A good one:** Its purpose says in one sentence what it is for and for whom; its owner is named;
every process that changed it is linked with what it did.

Every record also has the common fields: `id`, `type`, `title`, `state`, `band`, `files`, `runs`, `evidence`, `approved`, `created`, `updated`.

---
name: Meeting notes
purpose: What was said at a meeting
maturity: draft
made_by: meeting
---

# Meeting notes

What was said at a meeting. Listed on the **Conversations** page, newest meeting first.

Fields: `body`; `held_on` — the day the meeting was held (YYYY-MM-DD); `attended` — person ids; `transcript` — path to a transcript file, if kept; `agenda` — its id.

The Conversations page orders and dates meetings by `held_on`, and falls back to `created` (the day the notes were logged) when it isn't set, so always set it when logging a meeting after the day. The decisions whose `source` is the notes are listed under them.

**A good one:** A short account, with the day it was held, linked to the decisions and to-dos it produced. A transcript is checked for contact details before it is kept.

Every record also has the common fields: `id`, `type`, `title`, `state`, `band`, `files`, `runs`, `evidence`, `approved`, `created`, `updated`.

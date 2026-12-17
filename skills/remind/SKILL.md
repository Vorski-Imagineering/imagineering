---
name: remind
description: Draft (and, if the sender's settings allow, send) short reminders to the people who still owe their part in a flow. Use when someone says "remind them", "chase the people who haven't answered", "nudge Ben about the questionnaire", or accepts a suggestion to send reminders.
---

# Remind

Messages in someone's name are drafts unless that person has said otherwise.

1. Find who owes what: `python3 .imagineering/holon status <run id> --json` (`owed_by`, and each part's `asked` and `due`).
2. For each person, write a short message in the sender's voice: what is asked, by when, how to do it, and a thank-you. For how to do it, use the prompt that names the flow if it has one (a State of the Nation invitation carries an answer prompt with the run id: use it word for word, in a code block, so their assistant goes straight to the questions); otherwise "open the project in your Claude Code or Codex session and ask 'what's waiting on me?'". Three to five lines. No pressure, no guilt.
3. **The address.** Look it up: `python3 .imagineering/holon settings --file contacts get "<person id>"`. If missing, ask the sender for it once and store it there (`python3 .imagineering/holon settings --file contacts set "<person id>" "<email>"`). It stays on this computer; never write an address anywhere in the repository.
4. **Send or draft.** Check `python3 .imagineering/holon settings get "Auto-send updates"`. If unset, ask once ("Shall I send reminders myself in future, or always show you drafts first?") and store `yes` or `no`.
   - `yes` and a mail tool is available: send, then say who was reminded.
   - Otherwise: create a draft in their mail if a mail tool can (Gmail drafts, for example), or show the text to copy. Say which.
5. Log it: `python3 .imagineering/holon set <run id> reminded="<YYYY-MM-DD>: <ids>" --why "reminded <names> about <what>"`.

## Rules

- Never send in someone's name without their own `Auto-send updates: yes`.
- One reminder per person per few days: if the run says someone was reminded recently, say so instead of sending another.

---
name: find
description: Find flows, documents and people in the project by type, state, person, words or recent change. Use when someone asks "where is …?", "find the decision about …", "what has Ana worked on?", "what changed this week?", "show me all the to-dos", "which processes are waiting?", "which runs are waiting?".
---

# Find

`python3 .imagineering/holon.py find` with the filters that fit the question:

| They ask about | Filter |
|---|---|
| a kind of thing (decisions, to-dos, runs, people) | `--type decision` (or `run`, `person`, any artifact type) |
| words in a title, state or text | `--text "<words>"` |
| someone's involvement | `--person <id>` |
| where things stand | `--state "<words>"` or `--band waiting` (`not started`, `active`, `waiting`, `finished`) |
| what changed recently | `--since YYYY-MM-DD`, or `python3 .imagineering/holon.py changes --since YYYY-MM-DD` for the full log |

Add `--json` when you need the fields. Answer with titles, not ids, and link where it helps: flows to `.imagineering/viewer/run.html?id=<id>`. If nothing matches, say so and try one broader search before giving up.

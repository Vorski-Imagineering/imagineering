---
name: plan-agenda
description: Shape a meeting's agenda from where the whole project stands (flows waiting on people, recent answers and decisions, open to-dos and questions), then record it. Use for the "Plan the agenda" step of a meeting run, or when someone says "plan the agenda", "what should we cover on Thursday?".
---

# Plan the agenda

An agenda is shaped each time from the project's state, not from a standing list.

1. **Read the state:**
   - the meeting run and its parent: `python3 .imagineering/holon.py status <run id> --json` (and the parent's);
   - what is waiting on whom: `python3 .imagineering/holon.py waiting --json`;
   - what changed since the last meeting: `python3 .imagineering/holon.py changes --since <date>`;
   - open decisions and to-dos: `python3 .imagineering/holon.py find --type decision --band active`, `--type to-do --band active`;
   - suggestions: `python3 .imagineering/holon.py suggest --json`.
2. **Propose** four to six items, most important first. Each says what it is about (a run or artifact), and what the meeting should leave with (a decision, owners, a list). Include anything waiting on people who will be in the room. Leave out what can be settled without meeting.
3. **Shape it** with the person: they add, cut and reorder.
4. **Record and give:**

```bash
python3 .imagineering/holon.py add artifact --type agenda --title "Agenda: <meeting title>" \
  --run <run id> --step plan-agenda --set items=- --why "agenda planned with <name>" <<'JSON'
[{"text": "<item>", "about": "<run or artifact id>", "leave_with": "<a decision on …>"}]
JSON
python3 .imagineering/holon.py give <run id> plan-agenda --artifact <agenda id> --why "agenda ready"
```

5. Offer to send it to the members with `remind` (drafts by default). Commit.

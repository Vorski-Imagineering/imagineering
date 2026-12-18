---
name: plan-agenda
description: Shape a meeting's agenda from where the whole project stands (flows waiting on people, recent answers and decisions, open to-dos and questions), then record it. Use for the "Plan the agenda" step of a meeting run, or when someone says "plan the agenda", "what should we cover on Thursday?".
---

# Plan the agenda

An agenda is shaped each time from the project's state, not from a standing list.

1. **Read the state:**
   - the meeting run and its parent: `python3 .imagineering/holon status <run id> --json` (and the parent's);
   - what is waiting on whom: `python3 .imagineering/holon waiting --json`;
   - what changed since the last meeting: `python3 .imagineering/holon changes --since <date>`;
   - open decisions and to-dos: `python3 .imagineering/holon find --type decision --band active`, `--type to-do --band active`;
   - open idea threads: `python3 .imagineering/holon find --type run --band active --text "Idea:"` (one with a few thoughts and no decision may be worth an item: "decide what it becomes");
   - suggestions: `python3 .imagineering/holon suggest --json`.
2. **Propose** four to six items, most important first. Each says what it is about (a run or artifact), and what the meeting should leave with (a decision, owners, a list). Include anything waiting on people who will be in the room. Leave out what can be settled without meeting.
3. **Shape it** with the person: they add, cut and reorder.
4. **Record and give:**

```bash
python3 .imagineering/holon add artifact --type agenda --title "Agenda: <meeting title>" \
  --run <run id> --step plan-agenda --set items=- --why "agenda planned with <name>" <<'JSON'
[{"text": "<item>", "about": "<run or artifact id>", "leave_with": "<a decision on …>"}]
JSON
python3 .imagineering/holon give <run id> plan-agenda --artifact <agenda id> --why "agenda ready"
```

5. Offer to send it to the members with `remind` (drafts by default). Commit.

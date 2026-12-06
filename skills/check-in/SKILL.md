---
name: check-in
description: Record a short check-in (what I did, what's next, what I need) at the end of a working session. Use when someone says "check in" or "just the check-in", or as the last step of `wrap-up`. To close a session ("wrap up", "I'm done for today"), use `wrap-up`, which ends with this.
---

# Check-in

Three questions, asked together, answered in a line or two each:
- **What did you do?** Offer a draft from what happened in this session; they correct it.
- **What's next?**
- **What do you need, and from whom?**

Then `python3 .imagineering/holon.py checkin --did "<...>" --next "<...>" --need "<...>"`.

Before writing, run what they typed through the guard: `echo "<text>" | python3 .imagineering/guard.py scan-text`. If it flags something (an email address, a phone number), ask them to leave it out.

Then:
1. If what they need is someone's part in a run, offer `remind`.
2. Commit everything from the session: `git add -A && git commit -m "Check-in: <name>, <date>"`.
3. Say what a push would share (commits since the last push, by title), and push on their yes: `git push`.

Offer the check-in once. If they decline, let it go.

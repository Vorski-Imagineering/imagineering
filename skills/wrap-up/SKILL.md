---
name: wrap-up
description: 'Close a working session in an Imagineering project so nothing is lost: find what was said or made but not recorded, keep what was learned, commit and push, then check in, and say whether it is safe to close. Use when someone says "wrap up", "I''m done for today", "that''s it for now", "let''s stop here", "are we OK to close?", "anything outstanding?", or when the session-start note says their last session ended without a check-in.'
---

# Wrap up

The end of a session, done in one pass. Gather first, show one list, record only what the person confirms, then give one answer: safe to close, or not yet and why.

## 1. Gather what this session left

Who is at the keyboard: `python3 .imagineering/holon whoami`. When the session began: `python3 .imagineering/holon settings get "Session started"`.

Look in three places, all of them:

- **The conversation.** Decisions said but not recorded as a decision; to-dos someone took on but not recorded; a transcript or notes pasted but not logged (`log-meeting`); a step of a flow the person did but didn't give; a reminder drafted but not sent; a document talked about as finished but still marked as a draft.
- **What was recorded:** `python3 .imagineering/holon changes --since <YYYY-MM-DD of Session started> --json`, and what is still waiting on them: `python3 .imagineering/holon waiting --person <me>`. A step they worked on today that is still waiting is worth a question.
- **The folder:** `git status --porcelain` and `git log --oneline @{u}..` (commits not pushed; if there is no upstream, say so). For each new or changed file outside `.imagineering/`, check that a document covers it: `grep -rlF "<path>" .imagineering/data/` (only to read). A file no document covers is a candidate to record.

**A thread that continues.** If this session's work is not finished and someone else (or a later session) will pick it up, offer once to run the `handover` skill before going on: "This thread isn't finished. Shall I save where it stands as a handover note, so anyone can continue it?" On their yes, run `handover` for this session and come back here; on a no, go on. Don't offer it for a thread that is finished or a quick question.

## 2. Ask what was learned

One question, with a draft from the session for them to correct: **"Anything we learned today worth keeping?"** Sort each answer by where it belongs:

| Kind | Where it goes |
|---|---|
| About how this project works (a step that was slow, a template that was missing something, a question that worked) | a document in the project, `--type document`, linked to the flow it came from |
| About the plugin itself (a skill that misfired, a missing command) | an issue on the plugin's repository, on their yes (step 4) |
| About the person (how they like to work) | their settings, with the `settings` skill |

Nothing learned is a fine answer. Don't invent lessons.

## 3. Show one list, then record what they confirm

Show everything found, grouped: **to record**, **to give**, **to send**, **to keep**, **to commit and push**. Each item in a line, with what you would do about it. They tick, change or drop each one. Record nothing they haven't confirmed, and give nobody a task they didn't take on.

Before writing any text they gave, pass it through the guard: `echo "<text>" | python3 .imagineering/holon guard scan-text`, and ask them to leave out whatever it flags.

Then, for each confirmed item:

- a decision: `python3 .imagineering/holon add artifact --type decision --title "<short>" --set by='["<ids>"]' --set decided_on=<date> --set body="<the decision and why>" --state agreed --band finished --why "decided in this session"` (add `--run <run id> --step <step>` when it belongs to a flow);
- a to-do: `python3 .imagineering/holon add artifact --type to-do --title "<task>" --set owner=<id> --why "agreed in this session"`, with `--set due=<date>` if one was said;
- a file to keep: `python3 .imagineering/holon add artifact --type document --title "<title>" --set purpose="<one sentence>" --set owner=<id> --set files='["<path>"]' --why "<why it matters>"`;
- a lesson about the project: `python3 .imagineering/holon add artifact --type document --title "Learned: <short>" --set purpose="what we learned about <what>" --set body="<the lesson>" --why "learned in this session"`;
- a step given: `python3 .imagineering/holon give <run id> <step> --why "<what they did>"`;
- a transcript to log: hand over to `log-meeting`, then come back here;
- a reminder to send: hand over to `remind`, then come back here.

## 4. A lesson about the plugin

Draft an issue for `Vorski-Imagineering/imagineering`: what happened, what was expected, which skill. Keep the project's private material out of it: no names of people outside the team, no quotes from project documents, nothing the guard flags. Show the draft; file it only on their yes (`gh issue create --repo Vorski-Imagineering/imagineering --title "<title>" --body "<body>"`), or give them the text to file themselves. It is filed in their name, so it is theirs to send.

## 5. Check in

Run the `check-in` skill: its three questions, with drafts from what you gathered. It records the check-in, commits everything from the session and, after saying what a push would share, pushes on their yes.

## 6. Say whether it is safe to close

One line:

- **Safe to close.** Everything is recorded, committed and pushed.
- **Not yet, because …** and the items still open: something unrecorded they want kept, a commit not pushed, a step not given. Things they chose to leave are not blockers: say "left for later: …" and close.

Offer the wrap-up once. If they decline, let it go; if they only want the check-in, run `check-in` instead.

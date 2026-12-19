---
name: invite-member
description: Bring a new member into the project - record them with their GitHub username, invite them to the project's GitHub repository on the sender's yes, and draft their welcome email from the project's own state with the standard start and follow-up prompts. Use when someone says "invite Peter", "add Pavel to the project", "bring Christine in", "onboard …", "give … access to the repo", or "write … a welcome email".
---

# Invite a member

Three parts, in order, each confirmed with the sender (the person at the keyboard): **record** the new member, **invite** them to the repository, **draft** their welcome. Several people at once is fine: one record and one invitation each, one email to all of them.

## 1. Record them

Ask, together, what you don't already know: their full name, organisation, role in the project, and GitHub username. If they have no GitHub username yet, go on without it: the welcome asks them for one, and the invitation waits.

Check they aren't already in: `python3 .imagineering/holon find --type person --text "<name>"`. Then:

```sh
python3 .imagineering/holon add person --name "<Full name>" --organisation "<Org>" --role "<role>" --github <username> --why "<sender> is bringing them into the project"
```

For someone already in, add the username with `python3 .imagineering/holon set <id> github=<username> --why "..."`.

Their email address is a contact detail: it goes in `.imagineering/settings/contacts.md` with the `settings` skill, never in the repository. If you don't have it, follow the settings skill's *When an address is missing*.

## 2. Invite them to the repository

The repository: `gh repo view --json nameWithOwner,visibility,url`. Check that the sender is signed in to GitHub with the right to add people (`gh auth status`; an admin of the repository).

Say exactly what will happen and ask: "I'll invite **pavelluksha** to **Vorski-Imagineering/pop-up-village** with write access. GitHub emails them the invitation. Go ahead?" Run it **only on a yes**:

```sh
gh api -X PUT repos/<owner>/<repo>/collaborators/<username> -f permission=push
```

GitHub answers with the invitation (it's sent) or with nothing (they already have access). Say which in a line.
The new member doesn't need to find GitHub's email: the start steps' "Join the project" prompt (the
`join-project` skill) accepts the invitation for them after they sign in. To see who hasn't joined yet:
`gh api repos/<owner>/<repo>/invitations --jq '.[].invitee.login'`. If it refuses (the sender can't add people, or the organisation only allows its own members), say so plainly and who can do it. Never retry with other permissions.

No GitHub username yet: skip this part; the email asks them for one, and you invite them when it comes.

## 3. Draft the welcome email

Read the team-email prompt first and follow it: `python3 .imagineering/holon prompt team-emails` (the project's own version, if it has one). Write the email in the sender's voice, from what is in the project, never from memory:

- **What the project is:** its name and description (read `.imagineering/data/holon.js`; the Help page shows the same), in a line or two.
- **What's in it:** the documents and conversations that matter to them (`python3 .imagineering/holon find --type <type>`; `Documents/INDEX.md` if there is one), in a short bullet list.
- **What has been decided:** `python3 .imagineering/holon find --type decision --state agreed`, and what is proposed and waits for them (`--state proposed`).
- **What's waiting on them:** `python3 .imagineering/holon waiting --person <id>` (their parts in flows and the open to-dos they own). If nothing is waiting, say what you'd love them to look at first, and ask the sender.
- **The shared workspace, explained first:** one short paragraph on the repository and the assistant (works the same in Claude Code and Codex; you paste a prompt, the assistant does the rest), then that this way of working is new and still in development, and that their view of what's awkward or missing is welcome.
- **How to get access:** invited (the "Join the project" step signs them in to GitHub and accepts it; they can also accept from GitHub's email), or "reply with your GitHub username (or make a free account at github.com first)".
- **How to start and follow up:** the standard block, filled in: `python3 .imagineering/holon prompt start --person "<Full name>"`. Put its "Start (once)" part under the workspace explanation, and its "Every time" part at the end, with the work step made specific to what is waiting on them. If `{repository}` is still in it, the project has no GitHub address yet: ask the sender for it. Don't change the prompts' wording otherwise; they are the same in every project so the first run behaves the same.

End with the sender's sign-off: `python3 .imagineering/holon settings get "Email sign-off"` (ask once and save it with the `settings` skill if it is empty).

Show the draft in full after every revision. Correct it with the sender until they are happy. Then keep only the final email (not the drafts) as the team-email prompt says: a copy in the repository (for example `Transcripts/email/<date>_welcome-<who>.md`) and a record:

```sh
python3 .imagineering/holon add artifact --type document --title "Welcome email to <Name>" --set files='["Transcripts/email/<date>_welcome-<who>.md"]' --why "welcome for a new member"
```

Commit: `git add -A && git commit -m "Welcome <Name> to the project"`.

## Rules

- **Nothing is sent from here.** The email is a draft. If the sender says send and their email is connected, confirm the recipient's address (from `.imagineering/settings/contacts.md`) and then send; otherwise they send it themselves.
- **The invitation goes only on the sender's yes**, each time, for each person.
- **No contact details in the repository:** a GitHub username is fine; an email address or phone number is not.
- Never invent what is waiting on them or what was decided: say only what the project's records say.

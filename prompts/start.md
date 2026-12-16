---
name: Start and follow-up prompts
for: the block of prompts a member pastes into Claude Code or Codex, in a welcome email and at the end of team emails
agreed: Victor Vorski, 7 Dec 2026
kept: each project has its own copy in .imagineering/project/prompts/start.md, made from this one when the project is set up or upgraded; edit the copy there
fill: "python3 .imagineering/holon prompt start --person '<Full name>'" fills in {repository}, {project} and {name}
---

## Start (once)

Do this in **Claude Code**, step by step. Not in a claude.ai chat, a Claude Project or Cowork: those can
read the repository but don't have the plugin, so they make up pages instead of showing the real dashboard.
(If you use Codex instead, the same prompts work there.)

**Step 1. Install the Claude desktop app** from [claude.com/download](https://claude.com/download) and sign in.
Claude Code is its **Code** tab. (Or use [Claude Code](https://claude.com/claude-code) in a terminal.)

**Step 2. Open the Code tab** (not Chat, not Cowork) and start a new **local** session in your home folder,
on your own computer, not a cloud one. If Claude offers to connect GitHub, to pick a repository or to
install the Claude GitHub App, skip it: you don't need it, and only an owner of the organisation could
finish it anyway. Step 3 signs you in to GitHub, and that is all you need.

**Step 3. Get the project.** Paste:

```
Clone the GitHub repository {repository} into the folder Documents/Imagineering in my home folder. If I'm not signed in to GitHub with the gh tool yet, help me sign in, in my browser. Then tell me the full path of the project folder.
```

You approve the GitHub sign-in in your browser with a short code; you never type a password into the chat.

**Step 4. Open the project folder.** In the Code tab, start a **new local session** and choose that folder
(in a terminal: `cd` into it and run `claude`). Every session for this project starts in that folder.

**Step 5. Add the Imagineering plugin.** When it asks whether to trust the folder, say yes. It then offers
the Imagineering plugin, which the project uses: say yes, and restart if it asks you to. If it doesn't
offer it, paste:

```
Install the Imagineering plugin from the Vorski-Imagineering/imagineering marketplace, then tell me if I need to restart.
```

**Step 6. Set yourself up.** Paste:

```
I'm {name}. Set me up in this project, show the dashboard, and tell me what's waiting on me.
```

If the project is made of other repositories, it also offers to check them out: say yes.

**Step 7. Check you're in the right place.** Its answer names the project, and the dashboard opens within
seconds, beside the chat or in your browser. If it starts writing a page, "puts it online" or makes an
artifact, you're in the wrong place: go back to Step 4.

From there it takes you through what's yours, one thing at a time, and records your answers.

## Every time

Paste these into Claude Code or Codex in the repository folder, one at a time. You can stop after any of them and pick up later.

**1. Get up to date:**

```
Pull the latest from the repository and show the dashboard.
```

**2. See what's yours:**

```
What's my work?
```

**3. Do the work:**

```
Help me with my work in {project}, one thing at a time, and record what I did.
```

**4. Send an update** (as an email; or say "as a Slack post" or "as a short message" instead):

```
Draft my team update for {project} as an email: what I did and decided, and what is still open. Follow our team-update and team-emails prompts.
```

The assistant drafts it for you to check. Send it yourself, or tell it "send it" if your email or Slack is connected.

**5. Check in, last** (what you did, what's next, what you need; it also saves and shares your work):

```
Check in.
```

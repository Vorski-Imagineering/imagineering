---
name: Start and follow-up prompts
for: the block of prompts a member pastes into Claude Code or Codex, in a welcome email and at the end of team emails
agreed: Victor Vorski, 7 Dec 2026
kept: each project has its own copy in .imagineering/project/prompts/start.md, made from this one when the project is set up or upgraded; edit the copy there
fill: "python3 .imagineering/holon prompt start --person '<Full name>'" fills in {repository}, {project} and {name}
---

## Start (once)

Open Claude Code or Codex, whichever you use (if you have neither yet: [Claude Code](https://claude.com/claude-code) or [Codex](https://openai.com/codex)). First accept the invitation to the repository, from GitHub's email or at github.com/notifications. Then paste:

```
Clone the private GitHub repository {repository} into a folder on my computer. If I'm not signed in to GitHub yet, help me sign in first. Then tell me how to open that folder here.
```

Open the folder as it tells you. When it offers the Imagineering plugin, say yes. If it doesn't offer it, paste:

```
Install the Imagineering plugin from the Vorski-Imagineering/imagineering marketplace, then tell me if I need to restart.
```

Then paste:

```
I'm {name}. Set me up in this project, show the dashboard, and tell me what's waiting on me.
```

It takes you through what's yours, one thing at a time, and records your answers.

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

**4. Send an update:**

```
Draft an update email to the team: what I did and decided, and what is still open. Follow our team-email prompt.
```

The assistant drafts the email for you to check. Send it yourself, or tell it "send it" if your email is connected.

**5. Check in, last** (what you did, what's next, what you need; it also saves and shares your work):

```
Check in.
```

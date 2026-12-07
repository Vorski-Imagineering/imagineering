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

1. **Install the Claude desktop app** from [claude.com/download](https://claude.com/download) and sign in.
   Claude Code is its **Code** tab. (Or use [Claude Code](https://claude.com/claude-code) in a terminal.)
2. **Open the Code tab** (not Chat, not Cowork) and start a new session in your home folder.
3. **Add the Imagineering plugin.** It is public, so this needs no GitHub sign-in. Paste:

   ```
   Install the Imagineering plugin from the Vorski-Imagineering/imagineering marketplace, then tell me if I need to restart.
   ```

   If it says to restart, close the app and open it again.
4. **Join the project.** In a Code session in your home folder, paste:

   ```
   Join the project. Clone the private GitHub repository {repository} into a folder on my computer. If I'm not signed in to GitHub yet, help me sign in first, and accept my invitation.
   ```

   You approve the GitHub sign-in in your browser with a short code; you never type a password into the chat.
   It tells you which folder the project is in.
5. **Open the project folder.** In the Code tab, start a **new session** and choose that folder (in a
   terminal: `cd` into it and run `claude`). If it asks to trust the folder or offers the plugin, say yes.
   Every session for this project starts in that folder.
6. **Set yourself up.** Paste:

   ```
   I'm {name}. Set me up in this project, show the dashboard, and tell me what's waiting on me.
   ```

7. **Check you're in the right place.** Its answer names the project, and the dashboard opens within
   seconds, beside the chat or in your browser. If it starts writing a page, "puts it online" or makes an
   artifact, you're in the wrong place: go back to step 5.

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

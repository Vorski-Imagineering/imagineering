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
finish it anyway. Step 4 signs you in to GitHub, and that is all you need.

**Step 3. Add the Imagineering plugin.** It is public, so this needs no GitHub account. Paste:

```
Install the Imagineering plugin from the Vorski-Imagineering/imagineering marketplace. If this computer doesn't have Git or Python 3 yet, install both first, in one go (on Windows with winget, on a Mac with Apple's command line tools, never Homebrew), and tell me if I need to restart the app.
```

If Windows asks whether to allow an app to make changes, click **Yes**; on a Mac, click **Install** in
Apple's window. If it tells you to restart the app, quit it completely, open it again, start a new local
session in your home folder and paste the same prompt again.

**Step 4. Join the project.** In the same session, paste:

```
Join the project: clone the GitHub repository {repository} into the folder Documents/Imagineering in my home folder. Set this computer up for it first, and if I'm not signed in to GitHub yet, help me sign in, in my browser. Then tell me the full path of the project folder.
```

The join step installs whatever this computer still needs. You approve the GitHub sign-in in your browser;
you never type a password into the chat.

**Step 5. Open the project folder.** In the Code tab, start a **new local session** and choose that folder
(in a terminal: `cd` into it and run `claude`). Every session for this project starts in that folder. When
it asks whether to trust the folder, say yes.

**Step 6. Set yourself up.** Paste:

```
I'm {name}. Set me up in this project, show the dashboard, and tell me what's waiting on me.
```

If the project is made of other repositories, it also offers to check them out: say yes.

**Step 7. Check you're in the right place.** Its answer names the project, and the dashboard opens within
seconds, beside the chat or in your browser. If it starts writing a page, "puts it online" or makes an
artifact, you're in the wrong place: go back to Step 5.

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

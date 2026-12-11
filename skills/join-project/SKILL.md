---
name: join-project
description: Get a person into an Imagineering project they were invited to, with one tested path and no improvising - sign in to GitHub in the browser, accept the invitation, clone the project into a fixed folder, and say exactly which folder to open next. Use when someone says "join {repository}", "join the project", "clone the project", "clone the GitHub repository …", "clone the private GitHub repository …", "I was invited to …", "set me up on this computer", "I can't clone it", "git asks for a username", or pastes the start prompt from a welcome email.
---

# Join a project

The person was invited to a private GitHub repository that is an Imagineering project. Get them from
"invited" to "project folder open with the dashboard showing" in a few minutes, without a terminal of their
own and without detours. Follow these steps in order; don't invent other routes (no Homebrew, no installing
the `claude` command, no editing shell start-up files such as `~/.zprofile`).

Say what each step is for in one plain line as you go. Never ask for or handle their GitHub password: GitHub
sign-in happens in their own browser.

## 1. Which repository

Take it from what they pasted: `owner/name` or a `github.com/owner/name` address. If there's none, ask for it
in one line. The project folder will be `~/Documents/Imagineering/<name>` (on Windows,
`%USERPROFILE%\Documents\Imagineering\<name>`) unless they want another place.

If that folder already holds a clone of this repository, skip to step 6 and say it is already on this
computer.

## 2. Git

`git --version`. On a Mac without it, the command opens Apple's "install the command line developer tools"
window: tell them to click **Install**, wait until it finishes (a few minutes), then go on.

## 3. GitHub sign-in, in the browser

Use the GitHub CLI, `gh`. Look for it on the PATH, then at `~/.local/bin/gh`.

- **Not there:** ask once, "May I download GitHub's own `gh` tool (about 15 MB, from github.com/cli/cli) into
  `~/.local/bin`?" On a yes, fetch the latest release for this system from
  `https://github.com/cli/cli/releases/latest` (macOS: the `macOS_universal.zip`; Linux: the `linux_amd64`
  or `linux_arm64` `.tar.gz`; Windows: suggest `winget install GitHub.cli` instead), unpack it in a new empty
  folder, and copy only the `gh` program to `~/.local/bin/gh`. Call it by that full path from now on. Don't
  add it to the PATH: Git finds it through step 3's set-up, which is all the project needs.
- **Signed in?** `gh auth status`. If it is signed in, say as whom (`gh api user -q .login`) and go on.
- **Not signed in:** run `gh auth login --hostname github.com --git-protocol https --web --skip-ssh-key`
  in the background and read its output. It prints a one-time code and opens
  `https://github.com/login/device`. Tell the person the code in bold and to approve it in the browser
  window, signed in as the GitHub account that was invited. Wait for the command to finish. If it can't run
  without a terminal, ask them to type `! gh auth login --web` in the message box (the `!` runs it as their
  own command) and follow the same browser steps.
- Then `gh auth setup-git`, so Git uses this sign-in for cloning, pulling and pushing.

## 4. The invitation

`gh api user/repository_invitations` lists invitations not yet accepted. If one is for this repository, ask
once, "Accept the invitation to <owner/name> for <GitHub login>?" and on a yes accept it with
`gh api -X PATCH user/repository_invitations/<id>`.

Then check access: `gh repo view <owner/name> --json name`. If it fails, say plainly which GitHub account is
signed in, that it has no invitation to this repository, and that the person who invited them should invite
that account (or that they should sign in with the account that got the email: `gh auth login` again). Stop
there.

## 5. Clone

Make the parent folder and clone: `gh repo clone <owner/name> "<project folder>"`. Say where it went.

## 6. Open the project folder, in a new session

The project's skills, its session-start note and its dashboard work only in a session opened **in the
project folder**. This session isn't, so don't go on setting them up here. Tell them, in this order:

1. In the Claude desktop app's **Code** tab, start a **new local session** (on this computer, not a cloud
   one) and choose the folder `<project folder>` (give the full path). In a terminal: `cd "<project folder>"`
   and run `claude`. If the app offers to connect GitHub, pick a repository or install the Claude GitHub App,
   skip it: that is for cloud sessions, only an owner of the organisation can finish it, and the sign-in from
   step 3 is all the project needs.
2. If it asks whether to trust the folder, or offers the Imagineering plugin, say yes.
3. Paste: `I'm <their name>. Set me up in this project, show the dashboard, and tell me what's waiting on me.`
   If the project is made of other repositories (sub-projects), that session offers to check them out too.

Then stop. If they ask, the dashboard can already be opened by double-clicking `Dashboard.html` in that
folder.

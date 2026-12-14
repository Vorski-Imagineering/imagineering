---
name: join-project
description: Get a person into an Imagineering project they were invited to, with one tested path and no improvising - set up the computer in one batch (Git, Python 3, GitHub sign-in; no Homebrew, one app restart at most), sign in to GitHub in the browser, accept the invitation, clone the project into a fixed folder, and say exactly which folder to open next. Use when someone says "join {repository}", "join the project", "clone the project", "clone the GitHub repository …", "clone the private GitHub repository …", "I was invited to …", "set me up on this computer", "set this computer up", "I can't clone it", "git asks for a username", or pastes the start prompt from a welcome email.
---

# Join a project

The person was invited to a private GitHub repository that is an Imagineering project. Get them from
"invited" to "project folder open with the dashboard showing" in under 15 minutes on a clean Windows or Mac
computer, without a terminal of their own and without detours. Follow these steps in order; don't invent
other routes: never Homebrew, never a password typed into a terminal, no installing the `claude` command,
no editing shell start-up files such as `~/.zprofile`, and no more than one restart of the app.

Say what each step is for in one plain line as you go. Never ask for or handle their GitHub password: GitHub
sign-in happens in their own browser.

## 1. Which repository

Take it from what they pasted: `owner/name` or a `github.com/owner/name` address. If there's none, ask for it
in one line. The project folder will be `~/Documents/Imagineering/<name>` (on Windows,
`%USERPROFILE%\Documents\Imagineering\<name>`) unless they want another place.

If that folder already holds a clone of this repository, skip to step 6 and say it is already on this
computer.

## 2. Set up this computer: one check, one batch

Check everything first, without installing anything and without opening any window:

- **Which system:** `uname -s` (`Darwin` is a Mac); on Windows it fails or says `MINGW`/`MSYS`, or `$env:OS` /
  `%OS%` is `Windows_NT`.
- **Mac:** `xcode-select -p` (Apple's Command Line Tools, which bring both Git and Python 3; don't run `git`
  or `python3` to check, since without the tools each opens Apple's install window), and the GitHub tool
  `gh` on the PATH or at `~/.local/bin/gh`, then `gh auth status` (signed in?).
- **Windows:** `git --version`, then Python: `py -3 --version`, else `python --version`. `python3` doesn't
  count: on Windows it is usually the Microsoft Store's stand-in, which only prints "Python was not found".
  GitHub sign-in on Windows happens when cloning (step 5), so there is nothing to check for it here.

If everything is there, say so in a line and go to step 3. Otherwise say in **one line** everything that is
missing and how long it takes, for example: "This computer needs Git and Python (about 5 minutes, then one
restart of the Claude app) and a GitHub sign-in in your browser (1 minute)." Then install it all at once.

### Windows

Run both installs in one go (each may take a minute or two):

```
winget install --id Git.Git -e --source winget --accept-package-agreements --accept-source-agreements
winget install --id Python.Python.3.12 -e --source winget --accept-package-agreements --accept-source-agreements
```

Before running it, tell them: "Windows will ask up to twice whether to allow an app to make changes: click
**Yes** each time." If `winget` itself is missing (older Windows 10), ask them to install Git from
https://git-scm.com/download/win and Python from https://www.python.org/downloads/ (default choices; on
Python's first screen tick **Add python.exe to PATH**), then go on the same way.

When both are installed, the app has to be restarted once to see them. Tell them, and stop:

1. Quit the Claude app completely (on Windows also from the small icon by the clock, if it is there) and
   open it again.
2. In the **Code** tab, start a new **local** session in your home folder and paste the same "Join the
   project" prompt again. It will find Git and Python and carry on from here.

Don't try to go on in this session: it can't see the new programs.

### Mac

Never Homebrew: it asks for a password in a terminal, and the assistant can't help there.

- **Git and Python 3** (if `xcode-select -p` failed): run `xcode-select --install`. Tell them: "A window
  asks to install Apple's command line developer tools: click **Install** (not "Get Xcode"), agree, and wait
  until it says it's done, usually 5 to 15 minutes. You can keep going here meanwhile." Then wait for it in
  the background: `until xcode-select -p >/dev/null 2>&1; do sleep 15; done` (allow up to 30 minutes).
- **`gh`**, GitHub's own tool, while that installs (if it isn't there). It needs no password: download the
  latest macOS release into `~/.local/bin`, in a new empty folder, and keep only the program:

  ```
  v=$(curl -fsSL https://api.github.com/repos/cli/cli/releases/latest | sed -n 's/.*"tag_name": *"v\([^"]*\)".*/\1/p')
  d=$(mktemp -d) && curl -fsSL -o "$d/gh.zip" "https://github.com/cli/cli/releases/download/v$v/gh_${v}_macOS_universal.zip" \
    && unzip -q "$d/gh.zip" -d "$d" && mkdir -p ~/.local/bin && cp "$d"/gh_*/bin/gh ~/.local/bin/gh && rm -rf "$d"
  ```

  Call it by that full path from now on. Don't add it to the PATH: `gh auth setup-git` points Git at it,
  which is all the project needs.
- **Sign in, in the browser** (if `gh auth status` says not signed in). This needs no developer tools, so
  do it while they install: run `~/.local/bin/gh auth login --hostname github.com --git-protocol https --web
  --skip-ssh-key` in the background and read its output. It prints a one-time code and opens
  `https://github.com/login/device`. Tell the person the code in bold and to approve it in the browser
  window, signed in as the GitHub account that was invited. Wait for the command to finish. If it can't run
  without a terminal, ask them to type `! ~/.local/bin/gh auth login --web` in the message box (the `!` runs
  it as their own command) and follow the same browser steps.
- **Once the developer tools are in,** `gh auth setup-git`, so Git uses this sign-in for cloning, pulling
  and pushing. No restart is needed on a Mac.

## 3. The invitation

- **Mac (with `gh`):** `gh api user/repository_invitations` lists invitations not yet accepted. If one is
  for this repository, ask once, "Accept the invitation to <owner/name> for <GitHub login>?" and on a yes
  accept it with `gh api -X PATCH user/repository_invitations/<id>`. Then check access:
  `gh repo view <owner/name> --json name`. If it fails, say plainly which GitHub account is signed in
  (`gh api user -q .login`), that it has no invitation to this repository, and that the person who invited
  them should invite that account (or that they should sign in with the account that got the email:
  `gh auth login` again). Stop there.
- **Windows (no `gh` needed):** open `https://github.com/<owner>/<name>/invitations` in their browser and
  ask them to click **Accept invitation**, signed in as the account that got the email. If the page says
  there is no invitation, it was already accepted or went to another account: go on, and step 5 will tell.

## 4. Where it goes

Make the parent folder (`~/Documents/Imagineering`, or on Windows `%USERPROFILE%\Documents\Imagineering`).

## 5. Clone

- **Mac:** `gh repo clone <owner/name> "<project folder>"`.
- **Windows:** `git clone https://github.com/<owner>/<name>.git "<project folder>"`. The first time, Git
  opens a "Connect to GitHub" window: tell them to click **Sign in with your browser** and approve it as the
  invited account. Git remembers it from then on. If the clone says "Repository not found", the account
  they approved has no access yet: say which step to go back to (the invitation, or signing in with the
  account that got the email; to switch accounts, run `git credential-manager github logout` and clone
  again).

Say where it went.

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

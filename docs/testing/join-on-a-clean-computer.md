# Test: joining a project from a clean computer

**Goal:** a person who doesn't code, on a clean Windows or Mac computer, gets from the welcome email to the
project's dashboard in **under 15 minutes**, with no Homebrew, no password typed into a terminal and **at
most one restart** of the Claude app.

**Who runs it:** the next new member, with someone watching (in person or on a shared screen) who times it
and takes notes. The tester follows only the welcome email; the watcher doesn't help unless the tester is
stuck for more than two minutes, and writes down every time they did.

## Before you start

- The computer is as clean as you can get it: no Git, no Python (on a Mac, `xcode-select -p` says no
  developer tools; on Windows, Git isn't in the Start menu), no GitHub sign-in in Git.
- The tester has a GitHub account, and the owner has invited it to the project (the `invite-member` skill)
  and sent the welcome email with the start prompts.
- The tester has a Claude account. The desktop app may or may not be installed yet: say which.
- Start a stopwatch when the tester opens the welcome email. Don't stop it until the dashboard shows.

## What the tester does

Follow the welcome email's "Start (once)" steps:

1. Install the Claude desktop app and sign in.
2. Open the **Code** tab, new **local** session in the home folder.
3. Paste the "Add the Imagineering plugin" prompt.
   - Windows: approve the Windows prompts (**Yes**). If it says to restart the app, quit it fully, reopen,
     new local session, paste the same prompt again.
   - Mac: click **Install** in Apple's window (not "Get Xcode") if one appears.
4. Paste the "Join the project" prompt. Approve the GitHub sign-in in the browser (Mac: a code shown in the
   chat; Windows: the "Sign in with your browser" window). Accept the invitation if asked.
5. Open the project folder in a new local session; trust the folder.
6. Paste "I'm <name>. Set me up in this project, …".
7. Check the dashboard is showing and names the project.

## What the watcher records

Write the clock time (mm:ss since the start) at each of these:

| Mark | Time |
|---|---|
| App installed and signed in | |
| Plugin prompt pasted | |
| Missing tools named in one line (what did it say was missing, and how long it said?) | |
| Windows: install prompts approved / Mac: Apple's Install clicked | |
| Tools installed | |
| Windows: app restarted, prompt pasted again | |
| Plugin installed | |
| Join prompt pasted | |
| GitHub sign-in done in the browser | |
| Invitation accepted | |
| Clone finished (path given) | |
| Project session opened | |
| Dashboard showing | |

Also note:

- **Every pause:** where the tester stopped, for how long, and why (didn't know what to click, waiting on a
  download, a window hidden behind another, a question they didn't understand).
- **Every restart** of the app, and who asked for it. More than one is a failure.
- **Any password** typed anywhere other than GitHub's own page in the browser. Any is a failure.
- **Any detour:** the assistant suggesting Homebrew, installing something not in the steps, editing
  start-up files, or improvising with the browser instead of the steps. Copy its words.
- **Any error text,** word for word (a screenshot is best), especially: "Python was not found", "Repository
  not found", "git is not recognized", a 404 on GitHub.
- On Windows: did `python3` fail and did the assistant switch to `py` on its own?

## Afterwards

- Total time, and the three longest waits.
- In one line each: what the tester found confusing, and what they'd tell the next person.
- Send the table and notes to Victor, or say "file this as an issue" in a session in the plugin's
  repository.

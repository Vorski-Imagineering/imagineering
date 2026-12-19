---
name: new-repo
description: Make a brand-new GitHub repository that is an Imagineering project from its first commit, cloned onto this computer and set up so anyone who clones it is offered the plugin. Use when someone says "make a new repo for …", "start a new project on GitHub", "create a repository for this project", "new Imagineering repo". For a repository that already exists, use start-project instead.
---

# New repository

From nothing to a pushed GitHub repository that is already a project: the repository on GitHub, its clone on this computer, the project's records, tools, pages and skills, and settings that offer the plugin to whoever clones it.

Talk about the project, not about files. If another skill or the person has already given an answer below, don't ask it again.

## Where the plugin is

As in start-project: the plugin folder is two levels above this skill's own folder (the `Base directory` you were given, then `../..`) in both Claude Code and Codex. A project's `.imagineering/holon where` also prints the installed folder it finds.

## 1. Ask, in one go

- its **name** (for example "Riverside Commons");
- the **GitHub account or organisation** it goes under, and the **repository name**, exactly as GitHub will have it (suggest one from the name, for example `riverside-commons`);
- **private or public**: private unless they say otherwise;
- **where on this computer** to put it: a folder that doesn't exist yet. When it has a **parent** whose checkout is on this computer, suggest `<the folder holding the parent's folder>/<repository name>`, next to the parent, and say in one line why: a folder inside the parent is kept out of the parent's Git, and the app's file pane then hides it. If they still want it inside the parent, take it. Without a parent here, suggest `<parent folder>/<repository name>`;
- what start-project needs: whether it is a **project**, a **programme** or an **organisation**; a **short name** for ids (lower case, hyphens; suggest one); the **parent** repository's short name, if any; **one sentence** on what it is for, and their words on **why** it is being started.

## 2. Check before anything is made

Stop and say so if any of these fails:
- `gh auth status` shows a signed-in account (if `gh` is missing, say so: it is GitHub's command-line tool);
- `gh repo view <owner>/<repo>` says the repository does **not** exist. If it does, offer start-project on a clone of it instead;
- the folder on this computer does not exist yet.

## 3. Show the plan and wait for a yes

Making a repository on GitHub is seen by others. Show in a few lines what will happen (owner, name, private or public, the folder, kind and short name), ask once, and wait for a yes before anything below. When it has a parent whose checkout is here, add one line: "list it as a sub-project of <parent>, and commit and push that in <parent>" (and, for a folder inside the parent, that the folder is kept out of the parent's Git), so the one yes covers it.

## 4. Make the repository and clone it

```sh
gh repo create <owner>/<repo> --private --description "<sentence>"   # --public if they chose public
git clone https://github.com/<owner>/<repo>.git "<folder>"
git -C "<folder>" symbolic-ref HEAD refs/heads/main
```

Cloning an empty repository warns that it is empty; that is expected. The last line makes the first branch `main`.

## 5. Make it a project

From inside the new folder, follow start-project's "A new project", steps 1 and 2:

```sh
python3 <plugin>/tools/holon.py init --name "<name>" --short <short> --kind <kind> \
  --description "<sentence>" [--parent <parent short>] --plugin <plugin> --why "<their words>"
python3 .imagineering/holon add person --name "<their name>" --organisation "<organisation>" \
  --role "<a sentence on their role>" --why "starting the project"
python3 .imagineering/holon whoami <their id>
python3 .imagineering/holon doctor --fix
```

## 6. Offer the plugin to whoever clones it

`init` already wrote the declarations: `.claude/settings.json` for Claude Code, and
`.agents/plugins/marketplace.json` plus `.codex/config.toml` for Codex. They offer and enable the
plugin when someone opens and trusts the folder. The project keeps no copy of the plugin, so everyone
who works in it installs the plugin once. Check all three files are there; don't add anything to them.

## 7. First commit and push

```sh
git add -A
git commit -m "Start <name> as an Imagineering project"
git push -u origin main
```

The yes in step 3 covers this push to the new, empty repository. The sensitive-information check runs on the commit; if it stops something, say what kind of thing it found and where, never the value.

## 8. Record it in the parent

Only when it has a parent whose checkout is on this computer, and this skill was not started by another skill (see below). `<parent>` is the parent's folder; `<path from the parent>` is the new folder's path from there (`../<repository name>` when it is next to the parent).

1. If the new folder is inside the parent's folder and `git -C "<parent>" check-ignore -q "<folder>"` fails, add the line `/<path from the parent>/` to `<parent>/.git/info/exclude`, so the parent's Git leaves the clone alone without a commit.
2. List it, from wherever you are:
   ```sh
   python3 "<parent>/.imagineering/holon" sub-projects add --root "<parent>" --path "<path from the parent>" \
     --name "<name>" --github <owner>/<repo> --description "<sentence>" --why "<their words>"
   ```
   If it refuses because the parent keeps its list in `portfolio.json`, say so and record it as the sub-projects skill's "Add one" step 4 says.
3. In the parent, stage `.imagineering/` only, never `git add -A` (with the folder inside the parent it would stage the clone as an embedded repository), then commit only that folder, so nothing else already staged in the parent goes with it, and push:
   ```sh
   git -C "<parent>" add .imagineering
   git -C "<parent>" commit -m "List <name> as a sub-project" -- .imagineering
   git -C "<parent>" push
   ```

The yes in step 3 covers this commit and push.

## 9. Close

Say in one or two lines what now exists: the GitHub link and the folder, and, when step 8 ran, that it is listed as a sub-project of the parent. Offer to give the project its own look with create-theme, show `Dashboard.html` (it opens by double-click), and suggest a first process, for example planning the first chapter.

## When another skill has the answers

A skill that grows a project from something else (a seed, for example) gathers the answers in step 1 itself and gets the person's yes in step 3. It then runs this skill's steps without asking again:

- **Skip** step 1 (the caller has the answers) and step 3 (the caller got the one yes, and it named the owner, repository, private or public, and folder).
- **Run** step 2 (the checks), then steps 4 to 7, with the caller's answers. Step 5 is the only place the person is added and `whoami` is set; the caller gives their name, organisation and role from what the parent already records, so nothing is asked.
- Step 8, Record it in the parent, is skipped: the caller does its own listing (and keeps its own folder choice), and listing twice is refused.
- **Return to the caller** instead of step 9: say the GitHub link and the folder, and stop. The caller shows the project when everything is done.
- If a check in step 2 fails, stop and give the caller the reason; do not ask the person to decide something the caller's yes did not cover.

## Rules

- Nothing is made on GitHub before the yes in step 3.
- If something fails after the repository exists on GitHub, say exactly where it stopped and carry on from there when it's fixed. Never delete the GitHub repository; that is the person's decision.
- Never put contact details in the repository. People's emails go in `.imagineering/settings/contacts.md`, which Git ignores.

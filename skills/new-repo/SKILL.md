---
name: new-repo
description: Make a brand-new GitHub repository that is an Imagineering project from its first commit, cloned onto this computer and set up so anyone who clones it is offered the plugin. Use when someone says "make a new repo for …", "start a new project on GitHub", "create a repository for this project", "new Imagineering repo". For a repository that already exists, use start-project instead.
---

# New repository

From nothing to a pushed GitHub repository that is already a project: the repository on GitHub, its clone on this computer, the project's records, tools, pages and skills, and settings that offer the plugin to whoever clones it.

Talk about the project, not about files. If another skill or the person has already given an answer below, don't ask it again.

## Where the plugin is

As in start-project: in Claude Code, the plugin folder is two levels above this skill's own folder (the `Base directory` you were given, then `../..`). In Codex, ask the person where they cloned the plugin.

## 1. Ask, in one go

- its **name** (for example "Riverside Commons");
- the **GitHub account or organisation** it goes under, and the **repository name**, exactly as GitHub will have it (suggest one from the name, for example `riverside-commons`);
- **private or public**: private unless they say otherwise;
- **where on this computer** to put it: a folder that doesn't exist yet (suggest `<parent folder>/<repository name>`);
- what start-project needs: whether it is a **project**, a **programme** or an **organisation**; a **short name** for ids (lower case, hyphens; suggest one); the **parent** repository's short name, if any; **one sentence** on what it is for, and their words on **why** it is being started.

## 2. Check before anything is made

Stop and say so if any of these fails:
- `gh auth status` shows a signed-in account (if `gh` is missing, say so: it is GitHub's command-line tool);
- `gh repo view <owner>/<repo>` says the repository does **not** exist. If it does, offer start-project on a clone of it instead;
- the folder on this computer does not exist yet.

## 3. Show the plan and wait for a yes

Making a repository on GitHub is seen by others. Show in a few lines what will happen (owner, name, private or public, the folder, kind and short name), ask once, and wait for a yes before anything below.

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
python3 .imagineering/holon.py add person --name "<their name>" --organisation "<organisation>" \
  --role "<a sentence on their role>" --why "starting the project"
python3 .imagineering/holon.py whoami <their id>
python3 .imagineering/holon.py doctor --fix
```

## 6. Offer the plugin to whoever clones it

Write `.claude/settings.json` in the new folder:

```json
{
  "extraKnownMarketplaces": {
    "vorski-imagineering": {
      "source": { "source": "github", "repo": "Vorski-Imagineering/imagineering" },
      "autoUpdate": true
    }
  },
  "enabledPlugins": {
    "imagineering@vorski-imagineering": true
  }
}
```

Claude Code then offers the plugin to anyone who opens the project and trusts the folder. Codex works from the copies of the skills in `.agents/skills/` and the instructions in `AGENTS.md`, which init already put there.

## 7. First commit and push

```sh
git add -A
git commit -m "Start <name> as an Imagineering project"
git push -u origin main
```

The yes in step 3 covers this push to the new, empty repository. The sensitive-information check runs on the commit; if it stops something, say what kind of thing it found and where, never the value.

## 8. Close

Say in one or two lines what now exists: the GitHub link and the folder. Offer to give the project its own look with create-theme, show `Dashboard.html` (it opens by double-click), and suggest a first process, for example planning the first chapter.

## Rules

- Nothing is made on GitHub before the yes in step 3.
- If something fails after the repository exists on GitHub, say exactly where it stopped and carry on from there when it's fixed. Never delete the GitHub repository; that is the person's decision.
- Never put contact details in the repository. People's emails go in `.imagineering/settings/contacts.md`, which Git ignores.

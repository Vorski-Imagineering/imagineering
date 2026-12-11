---
name: sub-projects
description: 'The repositories a project is made of: which are checked out on this computer and which are not, adding or removing one, and checking out the missing ones. Use when someone asks "which sub-projects are checked out?", "what''s missing on this computer?", "show the sub-projects", "add salon-app as a sub-project", "this project includes …", "take X off the sub-projects", "check out the missing ones", "get AudaxOS on this computer", or opens a project that is a parent of other repositories (an organisation or programme).'
---

# Sub-projects

A project can be made of other repositories, its **sub-projects**: an organisation with several projects, a
programme, or the Holons workspace. The dashboard's **Sub-projects** page shows a card for each one, grouped
by folder, saying whether it is on this computer. The page appears in the menu (and on Home) once the project
has any.

The list is kept in one place, never two:

- **In the project's record**, written only by `holon sub-projects add` and `remove`.
- **Or in `portfolio.json`**, when the project is holon-control's checkout (Holons). The portfolio *is* the
  list there, kept by `bin/holons` and the `clone-repo` skill; `holon sub-projects add` refuses, and says so.

What is on this computer is looked at by the tools after every change (and by `holon sub-projects`), and kept
in `.imagineering/viewer/sub-projects.js`, which is never committed. Nothing is fetched from the network.

## Which are checked out

1. `python3 .imagineering/holon sub-projects`. It looks again, rewrites the page's file and prints the list:
   how many are listed, how many are here, then each one under its group, marked `[here]`, `[NOT HERE]` or
   `[no place set]`, and last the checkouts found in the folder that aren't listed.
2. Say it in two or three lines: how many of how many are here, the ones that aren't (by name), and any found
   but not listed. Don't read out the whole list unless asked.
3. Offer the page once: `show-dashboard`, then the Sub-projects page (`projects.html`).

## Add one

1. Ask only for what you can't find: where it is checked out (a folder inside this project's folder, or one shared with another project), and,
   if it isn't checked out here, its GitHub address (`owner/name`). The name and the GitHub address are read
   from the checkout when it is here. Our repositories are in Vorski-Imagineering and TheCoherenceCompany.
2. `python3 .imagineering/holon sub-projects add --path "<folder>" [--name "<name>"] [--github owner/name]
   [--description "<one line>"] --why "<why it belongs here>"`.
3. A sub-project **shared** with another project stays in that project's folder: give its path from here,
   going up first (`--path "../Gaia Evolution Foundation/GEF Pop-Up Village"`), or the folder in full. It is
   listed under "Shared with other projects". If it isn't checked out here, add `--github owner/name`. Never
   move a shared checkout to make it fit.
4. If it refuses because the list is in `portfolio.json`, record the repository there instead: in Holons, the
   `clone-repo` skill does it (and checks it out).

## Remove one

`python3 .imagineering/holon sub-projects remove "<path>" --why "<why>"`. It only takes it off the list: the
folder, if it is here, is left alone. Never delete a checkout as part of this.

## Check out the missing ones

This is also what to do when the session-start note says some aren't on this computer, or someone has just
joined and said "set me up": offer it once, by name.

1. List the ones not here (step 1 above) and ask which to check out. Each is a clone into the folder the list
   gives, on the person's yes.
2. Private repositories need the person's GitHub access. If `gh auth status` says they aren't signed in, sign
   them in as the `join-project` skill does (in their browser; never ask for a password). Accept any pending
   invitation to each one first: `gh api user/repository_invitations` lists them, and
   `gh api -X PATCH user/repository_invitations/<id>` accepts one (ask once for all of them).
3. In Holons, use the `clone-repo` skill for each (it records the checkout in the portfolio). Elsewhere:
   `gh repo clone <owner/name> "<path>"` (or `git clone <github address> "<path>"`) from the project's folder,
   making the parent folders first. A shared one's path starts with `../`: it goes beside this project's
   folder, which is right. Never clone over a folder that exists. If access is refused, say which account is
   signed in and that the person who invited them should invite that account.
4. Run `python3 .imagineering/holon sub-projects` again and say what is now here.

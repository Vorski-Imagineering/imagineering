---
name: grow-seed
description: Grow a seed into a finished project with one yes - the GitHub repository, its clone, the project, the person as a member, the parent's look (or one made from a website), the seed's documents carried in, and its place in the parent's list of sub-projects - then commit and push both and show the new dashboard. Asks only for what the seed does not already say. Use for the "Grow it into a project" step, or when someone says "grow X", "make X a project", "turn the seed into a repo", "carry on growing X".
---

# Grow a seed

One question, once: the plan. Everything else comes from the seed, the parent and the defaults. Find the flow with `python3 .imagineering/holon status <run id>`. The decision to grow is already recorded; if it isn't, use develop-seed first.

The tool does the parts that must not vary, and `new-repo` does the GitHub part. Don't make a second copy of either.

## 0. Resuming?

If `gh repo view <owner>/<repo>` shows the repository exists **and** the planned folder is already an Imagineering project (it has `.imagineering/`), an earlier grow got that far. Skip steps 1 to 4 (the plan check, the yes and `new-repo`) and go straight to step 5; `--apply` accepts a resume when the target is this seed's own project. The plan check would only report the existing folder as a blocker, and `new-repo` would stop because the repository exists.

## 1. Read the plan

```bash
python3 .imagineering/holon grow <run id> --plan
```

It prints JSON: `name`, `short`, `repo`, `owner`, `private`, `folder`, `kind`, `parent`, `sentence`, `why`, `look`, `documents`, `listing`, `missing` and `blockers`. It exits cleanly even when something is missing, so read those two lists.

## 2. Ask only for what is missing, stop on blockers

- **`blockers`:** stop. Name each one in the person's words, say what would clear it, and make nothing. Nothing on GitHub is touched.
- **`missing`, brief fields** (name, holon, sentence, why, look): ask for exactly those, in one message, with a suggestion for each. Write the answers into the brief (`Seeds/<slug>/brief.md`) by editing the document's text, then run `--plan` again.
- **`missing`, anything else** (the GitHub owner when the parent has no github.com remote, or when `holons.json` has no `github` map): the person cannot answer it in the brief. Treat it like a blocker: stop, and explain what needs setting up (the parent's remote, or the `github` map in `holons.json`).
- Private unless the brief says public. Never any owner other than the plan's.
- The person's own details (name, organisation, role) come from the parent's people record, so nothing is asked for them.

## 3. Show the plan, get one yes

In a few lines: owner/repository and private or public, the folder, the look (copied from the parent, made from a website, or the default; if `look` has a `note`, say it, since the look then isn't the holon project's own), the documents that will be carried in, and where it will be listed (the parent's sub-projects, or the Holons portfolio). Ask once. Wait for a clear yes before anything on GitHub. A yes to "grow it" earlier is not this yes.

## 4. Make the repository and the project

Run `new-repo`, using its section "When another skill has the answers": give it the plan's owner, repository, visibility, folder, kind, short name, parent, sentence and why, and the person's details from the parent. It runs its checks, makes and clones the repository, makes it a project (adding the person and setting `whoami`), checks the plugin offer and makes the first commit and push, then returns here.

## 5. Finish the project from the seed

From the parent's folder:

```bash
python3 .imagineering/holon grow <run id> --apply --into "<folder>" --why "<the plan's why>"
```

It copies the look, carries the documents in with their origin, lists the sub-project, keeps the new clone out of the parent's Git (outside Holons, through the parent's `.git/info/exclude`), closes Decide with the recorded decision, gives the Lead's part on Grow and finishes the flow as "grew into <owner>/<repo>", and prints plain lines of what it did. If it says the decision was never recorded, record it with develop-seed and run it again. It refuses a seed that was parked or dropped: bring it back and decide grow first. Say them briefly. Running it again is safe: it skips what is done.

## 6. Carry out any line it returns

- **`Run create-theme with <from>`:** in the new project's folder, run `create-theme` with that website or brand guide.
- **`Run: bin/holons add <owner>/<repo> --holon "<holon>" --path "<folder>"`** (with ` --public` when public, and ` --related <id>` when the holon project it belongs to is in the portfolio): in Holons, run that exact line from the Holons root. It lists the project in the portfolio; never edit the portfolio by hand.

## 7. Commit and push both

The new project: commit what step 5 and the theme added, and push.

```bash
git -C "<folder>" add -A
git -C "<folder>" commit -m "Bring in the seed's documents and look"
git -C "<folder>" push
```

The parent: commit the finished flow and the listing, and push. Outside Holons the new clone sits inside the parent's folder, so never `git add -A` here: it would stage the clone as an embedded repository. Stage explicit paths only: the seed's folder `Seeds/<slug>/`, the project's data and generated files under `.imagineering/`, and the Dashboard files if they are tracked. In Holons, stage `portfolio.json`, `Seeds/` and `.imagineering/`. Never the new project's folder.

```bash
git add Seeds/<slug> .imagineering        # Holons: also portfolio.json; add tracked Dashboard files if any
git commit -m "Grow <name> into <owner>/<repo>"
git push
```

If the sensitive-information check stops either commit, say what kind of thing it found and where, never the value.

## 8. Show it

Run `show-dashboard` on the new project, then say in one or two lines what now exists: the GitHub link, the folder, and where it is listed.

## If a step fails

Say which steps are done and which are left, in these words: the repository, the clone and project, the member, the look, the documents, the listing, the pushes. Never delete the repository on GitHub; that is the person's decision. When it is fixed, "grow <name>" again resumes. If the repository exists and the folder is already an Imagineering project, skip the plan check, the yes and `new-repo` and go straight to `grow <run id> --apply --into "<folder>"` (step 0); it skips what is done. If the repository was made but the clone or project was not, say so and ask the person how to carry on, since `new-repo` stops on an existing repository.

## Rules

- One yes, before anything is made on GitHub. Never ask what the seed, the parent or the defaults already answer.
- Private unless the brief says public.
- Data changes go through `holon` (and `bin/holons` in Holons), never by editing data files.
- Nothing from the seed is shared beyond the new project's own repository.

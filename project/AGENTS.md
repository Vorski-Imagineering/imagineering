## Imagineering

This repository is the working home of a project, kept with the Imagineering plugin. Its records are plain data. The plugin itself is installed on each person's computer, not kept here: `.imagineering/holon` finds it and runs its tools, and its skills come with it. If `.imagineering/holon` says the plugin isn't installed, help the person install it (Claude Code: `/plugin`, marketplace `Vorski-Imagineering/imagineering`, plugin `imagineering`; Codex: `codex plugin marketplace add Vorski-Imagineering/imagineering`, then `codex plugin add imagineering@vorski-imagineering` and start a new task).

**On Windows,** `python3` is often only the Microsoft Store's stand-in (it prints "Python was not found"): wherever these instructions or a skill say `python3 .imagineering/holon`, run `py .imagineering/holon` instead (or `python .imagineering/holon` if there is no `py`).

**At the start of a session:** run `python3 .imagineering/holon doctor --fix --quiet`, then `python3 .imagineering/holon waiting --person <me>` (who "me" is: `python3 .imagineering/holon whoami`). Tell the person in a line what is waiting on them, if anything.

**Someone new:** when a person says who they are ("I'm Pavel Luksha. Set me up in this project, show the dashboard, and tell me what's waiting on me."), run `python3 .imagineering/holon doctor --fix --quiet`, then `python3 .imagineering/holon whoami "<their name>"` (it finds them among the project's people by name), open the dashboard (the `show-dashboard` skill) and walk them through what is waiting on them (the `my-part` skill). If they aren't among the people yet, the `my-part` skill adds them. If the project is made of other repositories and `python3 .imagineering/holon sub-projects` shows some `[NOT HERE]`, offer once to check them out (the `sub-projects` skill); clone only on their yes.

**Changing data:** only through `python3 .imagineering/holon`, always with `--why`. A record added by mistake (or a decision that turned out to be only a detail) is taken out with `holon remove <id> --why "..."`; it refuses while anything refers to it, and the log keeps the record. Never edit the `.js` data files by hand unless Python is missing; then run `holon.py check` as soon as it is back.

**Upgrades:** when `doctor` says an Imagineering update is available, tell the person in a line what it brings and ask before upgrading; never upgrade without their say-so. `python3 .imagineering/holon version` shows the release this project needs and the installed plugin's. Upgrade with `python3 .imagineering/holon upgrade --why "..."`; never edit version or migration fields by hand, nor `.imagineering/release.json`.

**Sensitive information** never goes into the repository: no contact details, bank or card numbers, credentials or keys. Contact details go in `.imagineering/settings/contacts.md`, which Git ignores. A pre-commit check refuses commits that contain them.

**Words people see:** use METIS's words, as the pages do (Flows, Documents, History, Help): a process definition is a **journey**, each time one is started (a run) is a **flow**, its participants are **members**, the person who leads it is its **lead (responsible)**, and an artifact is a **document**. The data, the tools and the command names keep `process`, `run`, `participants` and `artifact`.

**Shared prompts:** `python3 .imagineering/holon prompt` lists the plugin's standard prompts (`team-emails`: how we write emails to teammates; `start`: the prompts a member pastes to start and to follow up; `team-update`: a member's update as an email, a Slack post or a short message; `transcript-summary`: the ways to sum up a transcript; `build-in-public`: public posts about the project, with what never goes in them). Read `python3 .imagineering/holon prompt team-emails` before drafting any email to a teammate, `team-update` before any team update, `transcript-summary` before summing up a transcript, and `build-in-public` before drafting anything public. Each lives in this project, in `.imagineering/project/prompts/<name>.md`, copied from the plugin when the project is set up or upgraded; edit it there. When the plugin has a newer version, `doctor` says so; take it only on the person's yes (`python3 .imagineering/holon prompt <name> --update`).

**Sub-projects:** if this project is made of other repositories (`python3 .imagineering/holon sub-projects`), "what's waiting on me" covers them too (`python3 .imagineering/holon waiting --person <me> --sub-projects`). Someone can work on any of them from this session: say which one you are in, run its tools on its own folder (`python3 .imagineering/holon <command> --root "<its path>" ...`), and commit and push in its own repository (the `sub-projects` skill, "Work on a sub-project from here").

**Bringing someone in:** the `invite-member` skill records them, invites them to the GitHub repository on the sender's yes, and drafts their welcome email.

**Nothing starts by itself.** Suggest flows; start one only when a person says so. Messages on someone's behalf are drafts unless their `Auto-send updates` setting is `yes`.

**Committing:** commit after each meaningful change. Push to main after each larger piece of work (a research phase, a set of documents, a round of fixes) and at the end of a session, and say in a line what went.

**At the end of a session:** offer a wrap-up (the `wrap-up` skill): it records what the session left unrecorded, keeps what was learned, commits and pushes, and ends with a check-in.

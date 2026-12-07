## Imagineering

This repository is the working home of a project, kept with the Imagineering plugin. Its records are plain data. The plugin itself is installed on each person's computer, not kept here: `.imagineering/holon` finds it and runs its tools, and its skills come with it. If `.imagineering/holon` says the plugin isn't installed, help the person install it (Claude Code: `/plugin`, marketplace `Vorski-Imagineering/imagineering`, plugin `imagineering`; Codex: `codex plugin marketplace add Vorski-Imagineering/imagineering`, then `codex plugin add imagineering@vorski-imagineering` and start a new task).

**At the start of a session:** run `python3 .imagineering/holon doctor --fix --quiet`, then `python3 .imagineering/holon waiting --person <me>` (who "me" is: `python3 .imagineering/holon whoami`). Tell the person in a line what is waiting on them, if anything.

**Changing data:** only through `python3 .imagineering/holon`, always with `--why`. Never edit the `.js` data files by hand unless Python is missing; then run `holon.py check` as soon as it is back.

**Upgrades:** when `doctor` says an Imagineering update is available, tell the person in a line what it brings and ask before upgrading; never upgrade without their say-so. `python3 .imagineering/holon version` shows the release this project needs and the installed plugin's. Upgrade with `python3 .imagineering/holon upgrade --why "..."`; never edit version or migration fields by hand, nor `.imagineering/release.json`.

**Sensitive information** never goes into the repository: no contact details, bank or card numbers, credentials or keys. Contact details go in `.imagineering/settings/contacts.md`, which Git ignores. A pre-commit check refuses commits that contain them.

**Words people see:** use METIS's words, as the pages do (Flows, Documents, History, About): a process definition is a **journey**, each time one is started (a run) is a **flow**, its participants are **members**, the person who leads it is its **lead (responsible)**, and an artifact is a **document**. The data, the tools and the command names keep `process`, `run`, `participants` and `artifact`.

**Nothing starts by itself.** Suggest flows; start one only when a person says so. Messages on someone's behalf are drafts unless their `Auto-send updates` setting is `yes`.

**Committing:** commit after each meaningful change. Push to main after each larger piece of work (a research phase, a set of documents, a round of fixes) and at the end of a session, and say in a line what went.

**At the end of a session:** offer a wrap-up (the `wrap-up` skill): it records what the session left unrecorded, keeps what was learned, commits and pushes, and ends with a check-in.

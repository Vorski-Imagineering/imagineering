---
name: do-research
description: Carry out an approved research plan one phase at a time, possibly over several days: search, write case studies, organisation profiles or briefings in their templates, mark every claim, update the index and links, push to main, and record what is next; then bring it together. Use when someone says "continue the research", "next phase", "where are we with the research?", "do the case studies", or after a research plan is approved.
---

# Do the research

Each session does one phase, leaves it finished and pushed, and says what comes next, so anyone (or any assistant) can pick up the next phase another day.

## Each phase

1. **Where it stands.** `python3 .imagineering/holon status <run id> --json` and read the approved plan. Say in two lines which phases are done and which one is next. Do the next one unless the person picks another.
2. **Search** with the plan's keywords, sources and prompts. Search in every language the plan names. Open the pages you use. When a fact comes only from a search summary, say so in the source line.
   - **Keeping a page as a source.** Save it as text in the research folder (Markdown, with the URL and the date it was read at the top), with phone numbers, email addresses and embedded keys taken out, and check it with `python3 .imagineering/holon guard scan-text < <file>`. When the original page is worth keeping, put it in `<research folder>/originals/` and add that folder to the project's own `.gitignore`, above the Imagineering block, so it is never committed. The commit check refuses a saved page with contact details in it; this is the way through, not the allow-list.
3. **Write** each item in its template (`python3 .imagineering/holon template research/case-study.md <file>`, `research/organisation-profile.md`, `research/framework-profile.md`, or `research/practice-case.md`), one file per place, organisation, framework or case, in the folder the plan names:
   - mark every claim: *stated* (with the source), *self-reported*, *unverified*, *proposed*;
   - label money: announced, committed, raised, deployed or realised;
   - don't invent dates, owners, amounts or contacts: leave a named gap, "[start year: to confirm]";
   - organisation-level contact routes only, never a person's email or phone;
   - follow the project's own rules in AGENTS.md.
4. **Index and links.** Add each item to the folder's README index. Link case studies and profiles both ways, and point to them from the project's summary documents.
5. **Record it.** One document record for the folder, created once, then kept current:

```bash
python3 .imagineering/holon add artifact --type document --title "<e.g. Comparable case studies>" \
  --run <run id> --step research --state drafted --set files='["<folder>/README.md"]' \
  --set purpose="<one sentence>" --why "phase <n>: <what was done>"
python3 .imagineering/holon check
```

Mark the phase done in the plan file's Phases table.

6. **Check sensitivity:** pipe the new files through the guard, `cat <files> | python3 .imagineering/holon guard scan-text` (it reads text on stdin and takes no file names), or rely on the pre-commit check.
7. **Push.** Commit with a plain message saying what the phase produced, push to main, and say in a line what went. If the push is refused, pull, merge with care, and push again.
8. **Say what is next:** the next phase, the gaps found (weak sources, figures to check), and any new leads. Leads that change the plan go back to the person as a proposal.

## Bring it together

When the phases are done (or the person says enough):

1. Write what the set shows in the index: a short proposed reading, the weakest items, and what to do next.
2. Close the research step: `python3 .imagineering/holon step <run id> research --band finished --state "<how it ended>" --why "..."`. This does not open the next step.
3. Open this step: `python3 .imagineering/holon step <run id> bring-together --why "..."`. Until it is open, handing in the summary is refused ("hasn't started yet").
4. Record what you wrote as a `summary` (`--step bring-together`), and follow-ups as to-dos only when the person agrees to them.
5. Give it: `python3 .imagineering/holon give <run id> bring-together --artifact <summary id> --why "..."`.
6. Push, and offer a check-in.

## Rules

- Never start a phase the plan doesn't have; propose the change first.
- Sources first: cite only what you opened, and say when you didn't.
- No judgements about people; names, roles and organisations only.

---
name: state-of-the-nation
description: Steer a State of the Nation flow, the team's celebration of the year that ends in a short public report, and do its lead's steps - draft the invitation and the factual baseline, write report v1 from everyone's answers, and publish the endorsed report as a page and a two-page PDF. Use when someone says "let's do our State of the Nation", "the end-of-year report", "draft the report from the answers", "publish the report", "where are we with the State of the Nation?".
---

# State of the Nation

A celebration of the year that ends in a short public report: who we are, what we built, where we're
heading and how others can join us. Light, about an hour and a half of each person's time. It is outward
communication at the level of vision and dreams, not a planning exercise: no roadmap, no KPIs.

The prompts for each role are in the journey's templates: `python3 .imagineering/holon template
state-of-the-nation/prompts.md`. Read the part for the step you're doing (researcher, synthesiser, editor).
The invitation and the questions are templates too, so their wording can change without changing this skill.

All the flow's files go in one folder, `.imagineering/data/artifacts/document/<run slug>/` (below, `<folder>`).

## Starting

Through `start-run` (process `state-of-the-nation`), on the lead's yes: the title ("State of the Nation
2026"), the members (everyone in the team, the lead too: they answer like everyone else), and the deadline
for answers. Suggest the calendar: invite on day 1, answers by day 5, the draft out on day 6, the workshop
on day 8, publication on day 9.

## Each time

`python3 .imagineering/holon status <run id> --json`: say where it stands in three lines, then do the
step in focus. Steps 1, 3 and 5 are here; step 2 is `answer-questionnaire`, step 4 is `run-workshop`.

**The soft seal.** Until a member has given their own answers, show them nobody else's: not in a summary,
not in a quote, not as "most people said". This includes the lead. Git can't keep answers secret; the seal
stops the first answers setting the tone.

## 1. Invite and prepare

1. **The baseline.** Read the project's record as the researcher prompt says: its description (the
   Home page), `python3 .imagineering/holon find --type document`, `find --type decision`,
   `find --type summary`, `find --type review` (the last chapter's look-back), and finished flows
   (`find --type run --band finished`). Open what you cite. Copy the template and fill it:
   `python3 .imagineering/holon template state-of-the-nation/baseline.md <folder>/`. Celebrate what was
   done. Every claim cites its record; what the records don't say is a **Gap** line with a question.
2. **The questions.** Copy `state-of-the-nation/questions.md` to the folder and fill in the year and dates.
   The lead may reword them; keep five.
3. **The invitation.** Copy `state-of-the-nation/invitation.md` to the folder and fill it in: the dates, the
   lead's name, the baseline. The lead changes it freely. It is a **draft in the lead's name**: show it to
   copy, or put it in their mail drafts if a mail tool can. Never send it.
4. **Check** each file with `python3 .imagineering/holon guard scan-text < <file>`: no contact details.
5. **Record them**, once the lead has read and corrected them:

```bash
python3 .imagineering/holon add artifact --type document --title "State of the Nation <year>: factual baseline" \
  --run <run id> --step invite-and-prepare --set purpose="the facts we all start from" \
  --set readers='"the team"' --set owner=<lead> --set files='["<folder>/baseline.md"]' --why "baseline checked by <lead>"
python3 .imagineering/holon add artifact --type document --title "State of the Nation <year>: invitation" \
  --run <run id> --step invite-and-prepare --set purpose="the lead's invitation to the team" \
  --set readers='"the team"' --set owner=<lead> --set files='["<folder>/invitation.md"]' --why "invitation drafted"
python3 .imagineering/holon add artifact --type questionnaire --title "State of the Nation <year>: what excites us" \
  --run <run id> --step invite-and-prepare --set body="<why we're asking, from questions.md>" \
  --set files='["<folder>/questions.md"]' --set questions=- --why "the five questions" <<'JSON'
[{"id": "q1", "text": "<question 1>", "help": "<its What helps line>"}, ...]
JSON
```

6. **Give the step** when the lead says they have sent the invitation:
   `python3 .imagineering/holon give <run id> invite-and-prepare --artifact <questionnaire id> --why "invitation sent by <lead>"`.
   The flow moves on to **Reflect**, waiting on everyone. Commit, and push on the lead's yes.

## 2. Reflect (each member, in their own session)

Each person says "what's waiting on me?" and `my-part` hands them to `answer-questionnaire`, which runs in
**interviewer mode** for this journey. While waiting, offer the lead reminders with `remind` (drafts).

If the deadline passes, nothing happens by itself. The lead decides to wait or go on. To go on:
`python3 .imagineering/holon step <run id> reflect --band finished --state "went on without <names>" --why "<lead>'s call"`,
then `python3 .imagineering/holon step <run id> draft-report --why "drafting the report"`.

## 3. Draft the report

1. **Read** the baseline as corrected and every response in the flow (`status <run id> --json` lists them;
   `show <response id>`). Then follow the synthesiser prompt.
2. **Copy the templates**: `python3 .imagineering/holon template state-of-the-nation/report.html <folder>/`,
   the same for `report-print.css` and `exploration-notes.md`.
3. **Write report v1** in the page's seven sections, keeping their ids. Sections 1 to 3 come from the
   baseline; 4 to 7 from the answers. Sort what people said:
   - **shared direction**: plain text, the backbone;
   - **emerging possibilities**: `<p class="possibility">`, written as explorations or invitations;
   - **for future exploration**: not in the report. Into the exploration notes, each view by name, in its
     owner's words.
   Write in the team's voice: no sentence lifted word for word from anyone's answers. Ambitions, not
   promises. Say "we" only for what several people said; one person's idea is a possibility.
4. **Mark the three to five places** where answers differed or were thin: an
   `<aside class="workshop-only to-discuss">` in the section, and the same list under "To discuss in the
   workshop" in the notes. Name anyone who hadn't answered under "Missing voices".
5. **Fill the endorsement grid** with one row per member (`data-person` = their id), cells empty. Set the
   version line to "Report v1".
6. **Check**: `python3 .imagineering/holon guard scan-text < <folder>/report.html`, and
   `python3 .imagineering/holon publish-check <report id>` once recorded. At this stage only the overlap
   matters: it must find no sentence from a response or the notes. Endorsements and workshop parts are
   expected to fail until step 5.
7. **Record them:**

```bash
python3 .imagineering/holon add artifact --type document --title "State of the Nation <year>" --slug state-of-the-nation-<year> \
  --run <run id> --step draft-report --state "v1, drafted" --set purpose="our public report on who we are and where we're heading" \
  --set readers='"public"' --set owner=<lead> --set files='["<folder>/report.html","<folder>/report-print.css"]' --why "report v1 from <n> answers"
python3 .imagineering/holon add artifact --type document --title "State of the Nation <year>: exploration notes" \
  --run <run id> --step draft-report --set purpose="what we set aside for future exploration" \
  --set readers='"the team"' --set owner=<lead> --set files='["<folder>/exploration-notes.md"]' --why "kept, not resolved"
```

8. **The lead reads it** (about five minutes) and corrects it. Then
   `python3 .imagineering/holon give <run id> draft-report --artifact <report id> --why "v1 checked by <lead>"`.
   Draft a short note for the lead to send with it, a day or two before the workshop: the page to read, the
   day, and the places marked to discuss. Commit and push on their yes, so everyone can open the page.

## 4. Editorial workshop

`run-workshop`, in **editorial mode**, run by the host (the lead, or whoever they ask). It ends with the
endorsement round, recorded for each person on the `workshop` step. Anyone absent endorses afterwards with
`my-part`, within about 48 hours. If they say nothing, that is not agreement: offer the lead one more
reminder (a draft). The report is published without someone's endorsement only on the lead's explicit
say-so, and the notes say whose is missing; then close the step:
`python3 .imagineering/holon step <run id> workshop --band finished --state "published without <names>' endorsement, <lead>'s call" --why "..."`.

## 5. Publish

1. **Tidy the page**: remove every `workshop-only` element, every `changed` class, and the reload line at the
   end; set `data-focus=""`. Update the footer's date.
2. **The publish check:** `python3 .imagineering/holon publish-check <report id>`. It runs the guard on the
   page, looks for any sentence from a response or the exploration notes that appears word for word, checks
   every member's endorsement on the `workshop` step, and that no workshop parts are left. Fix what it finds,
   in the page; never weaken the check. If the lead has decided to go on without someone's endorsement, add
   `--without <ids>`.
3. **The PDF:** `python3 .imagineering/holon doc-page --pdf <folder>/report.html --pages 2` writes `report.pdf`
   beside it and says how many pages it has. It must be two: if it runs over, mark longer passages
   `class="web-only"` (they stay in the web report) and print again. Open the PDF and look at it.
4. **On the lead's explicit yes**, and only then:

```bash
python3 .imagineering/holon set <report id> state=published band=finished \
  files='["<folder>/report.html","<folder>/report-print.css","<folder>/report.pdf"]' --why "published on <lead>'s yes"
python3 .imagineering/holon give <run id> publish --artifact <report id> --why "published"
```

   Commit and push on their yes. Where the public copy goes (the project's site, the Imagineering site) is
   the lead's choice: the page and the PDF are what they put there. Nothing is posted from here.
5. **Close**: say in a line what was published, how many members endorsed it, and what the exploration
   notes hold for next year.

## Rules

- Nothing is sent in anyone's name. The invitation, the draft's covering note and reminders are drafts.
- The exploration notes and the answers are the team's. They are never published, and the report never
  quotes them.
- Facts are cited; gaps are questions. Ambitions are ambitions, not promises.
- Silence is not agreement.

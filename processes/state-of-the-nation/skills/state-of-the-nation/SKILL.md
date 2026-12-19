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

All the flow's files go in one folder in the project's documents folder, where people look for them, never
in `.imagineering/` (it holds only records and machinery): the report is public. `python3
.imagineering/holon documents-folder --run <run id> --make` prints and makes it, `<documents folder>/<run
slug>` (below, `<folder>`); if it says the project has no documents folder yet, ask the lead once where the
project keeps its documents and record it with `documents-folder --set <folder> --why "..."`. The workshop's
page goes in the same folder.

**Say what you'll build before you build it.** Before writing anything that takes more than a few minutes
(the baseline, report v0 or v1, the workshop page), say in three to five lines what you are about to make,
from what, and where it goes, and wait for the lead's yes. One line would have caught the evening spent on a
final report when the lead wanted the workshop prepared.

## Starting

Through `start-run` (process `state-of-the-nation`), on the lead's yes: the title ("State of the Nation
2026"), the members (everyone in the team, the lead too: they answer like everyone else), and the deadline
for answers. Suggest the calendar: invite on day 1, answers by day 5, the draft out on day 6, the workshop page approved on the evening of day 7, the workshop
on day 8, publication on day 9.

## Each time

`python3 .imagineering/holon status <run id> --json`: say where it stands in three lines, then do the
step in focus. Steps 1, 3 and 5 are here; step 2 is `answer-questionnaire`; step 4, the workshop, is
prepared with `plan-workshop` and held with `run-workshop` (below).

**The soft seal.** Until a member has given their own answers, show them nobody else's: not in a summary,
not in a quote, not as "most people said". This includes the lead. Git can't keep answers secret; the seal
stops the first answers setting the tone.

## 1. Invite and prepare

1. **Research: what the record already says.** Follow the researcher prompt. Start with the project's own
   record: its description (the Home page), `python3 .imagineering/holon find --type document`,
   `find --type decision` (with the ones that replaced others), `find --type summary`, `find --type review`
   (the last chapter's look-back), finished flows (`find --type run --band finished`), check-ins, meeting
   notes, and the year in numbers: `python3 .imagineering/holon year-stats --year <year> --milestone
   <YYYY-MM-DD>:<turning point> ...` (changes per week in the project and its checked-out sub-projects, and
   the year's documents, meeting notes and finished flows, each with its source). Then, **only on
   the lead's yes**, the lead's team conversations their assistant can reach: the team's shared channels,
   email threads among the team, shared documents, AI conversations in a shared project. Say which sources
   you can reach before asking. Leave out direct messages with people outside the team and anything
   personal. Keep notes from messages and email out of the project's folder: only the baseline is kept.
   Open what you cite.
   - **A team chat export** (Telegram, WhatsApp), when the team's year lives in a group chat and the lead
     has exported it: `python3 .imagineering/holon chat-export <export> --people "<members' names as the
     chat shows them>" --out <a scratch folder outside any repository>/chat.txt`. It keeps only the
     members' messages (a bot's or agent's stay out) and holds back anything that looks like a code, a key
     or a contact detail. Read it in parts (a subagent for a long chat), take themes by month and who,
     paraphrased, leave out anything personal, and delete the text when the research is done.
   - **The team's own agent**, if it has one with the year in its memory: give the lead the **agent
     prompt** from `prompts.md` to send it. Its synthesis is leads, not record: check each point against
     the record or the chat before it goes in, and cite the source you checked, not the agent.
2. **The baseline.** Copy the template and fill it:
   `python3 .imagineering/holon template state-of-the-nation/baseline.md <folder>/`. The arc, the year in
   numbers (from `year-stats`, with public output and the team agent's counts added by hand, each with its
   source), what we built, where we stand, what we learned, who we worked with. Celebrate what was done. Every claim cites its
   source (a message or email only by where and when, never quoted); what the record doesn't say is a
   **Gap** line with a question. **No statements about next year** in it: what the record says about next
   year are the record's points, written into the theme map's first draft
   (`python3 .imagineering/holon template state-of-the-nation/theme-map.md <folder>/`) marked "record", so
   they reach the synthesiser without steering anyone's answers.
   **Fill the theme map now, for all five questions**, not only next year: every point the research found,
   one idea a row, the Who cell `record (where, when; who said it)`, each "emerging" until the answers come.
   Where the record shows people pulling apart, add a row under "From the record: where we've pulled in
   different directions" for the editor. This is what makes drafting fast once the answers are in.
   **Report v0, while people answer.** Copy `report.html`, `report-print.css` and `exploration-notes.md`
   (as in step 3) and write the sections the record carries, usually Who we are, Our year and What we
   learned, from the baseline and the map, each with its `<!-- from: -->` comment. Leave the others'
   placeholders. Nobody is shown v0 before they've answered (the seal): it's for the drafter.
3. **The questions.** Copy `state-of-the-nation/questions.md` to the folder and fill in the year and dates.
   The lead may reword them; keep five, each feeding its part of the report.
4. **The invitation.** Copy `state-of-the-nation/invitation.md` to the folder and fill it in: the dates, the
   lead's name, the baseline, and the **answer prompt** with this flow's run id. That prompt is how each
   member reaches the questions without the rest of the project getting in the way: keep it as it is,
   and never replace it with the project's general start prompt or "what's waiting on me?". The lead changes it freely.
   Fill the dates yourself rather than leave them for the lead: the answers-by date is the flow's deadline
   (`python3 .imagineering/holon status <run id> --json`), and the other days follow the calendar under
   *Starting*, counted from the deadline as its day 5; ask the lead only for what the flow does not give (no
   deadline set, the workshop's time). The lead can still change them. It is a **draft in the lead's name**: show it to
   copy, or put it in their mail drafts if a mail tool can, finding each member's address first by the
   settings skill's *When an address is missing*. Never send it.
5. **Check** each file with `python3 .imagineering/holon guard scan-text < <file>`: no contact details.
6. **Record them**, once the lead has read and corrected them:

```bash
python3 .imagineering/holon add artifact --type document --title "State of the Nation <year>: factual baseline" \
  --run <run id> --step invite-and-prepare --set purpose="the facts we all start from" \
  --set readers='["the team"]' --set owner=<lead> --set files='["<folder>/baseline.md"]' --why "baseline checked by <lead>"
python3 .imagineering/holon add artifact --type document --title "State of the Nation <year>: invitation" \
  --run <run id> --step invite-and-prepare --set purpose="the lead's invitation to the team" \
  --set readers='["the team"]' --set owner=<lead> --set files='["<folder>/invitation.md"]' --why "invitation drafted"
python3 .imagineering/holon add artifact --type questionnaire --title "State of the Nation <year>: our year, and where we're heading" \
  --run <run id> --step invite-and-prepare --set body="<why we're asking, from questions.md>" \
  --set files='["<folder>/questions.md"]' --set questions=- --why "the five questions" <<'JSON'
[{"id": "q1", "text": "<question 1>", "help": "<its What helps line>"}, ...]
JSON
```

7. **Give the step** when the lead says they have sent the invitation:
   `python3 .imagineering/holon give <run id> invite-and-prepare --artifact <questionnaire id> --why "invitation sent by <lead>"`.
   The flow moves on to **Reflect**, waiting on everyone. Commit, and push on the lead's yes.

## 2. Reflect (each member, in their own session)

Each person pastes the answer prompt from the invitation, which names this flow, and `answer-questionnaire`
runs in **interviewer mode** for it. ("What's waiting on me?" also gets there, through `my-part`, but brings
the rest of the project with it.) While waiting, offer the lead reminders with `remind` (drafts); every
reminder carries the same answer prompt, with the run id.

If the deadline passes, nothing happens by itself. The lead decides to wait or go on. To go on:
`python3 .imagineering/holon step <run id> reflect --band finished --state "went on without <names>" --why "<lead>'s call"`,
then `python3 .imagineering/holon step <run id> draft-report --why "drafting the report"`.

## 3. Draft the report

Three passes, each in the synthesiser prompt: points, the theme map, then report v1. The map is what makes
the draft trustworthy: the team can see why each sentence is there. The map is the checklist; the report is
written from the members' own words, their responses read word for word.

Before writing any of the report, load the project's voice and the `writing` and `writing-report-section`
prompts (`python3 .imagineering/holon prompt voice`, and the same for each). If the voice still says
`status: template`, write from the writing prompts alone and offer once to build the voice (the
`create-voice` skill).

1. **Points.** Read the baseline as corrected and every response in the flow (`status <run id> --json` lists
   them; `show <response id>`). Break each answer into points, one idea each, tagged by question and person.
2. **The theme map.** In `<folder>/theme-map.md` (filled in step 1 with the record's points),
   group the points into themes question by question and sort each by the rule: **shared** (two or more
   people, nobody against), **emerging** (one person or only the record, nobody against), **explore**
   (people pull apart), **gap**. Check that every person's points are somewhere; name missing voices.
3. **Report v1, two drafts.** Start from v0 (step 1) if it's there: add what the answers say to the sections
   it wrote and write the rest. Otherwise copy the templates: `python3 .imagineering/holon template
   state-of-the-nation/report.html <folder>/`, the same for `report-print.css` and `exploration-notes.md`.
   Write two drafts with different shapes, in parallel, as pass 3 in `prompts.md` says: shape A in
   `<folder>/report.html`, following the five questions; shape B in `<folder>/report-b.html`, a
   call-to-action arc. Both keep the five sections, their ids and their `data-section` numbers. Write each
   section from the members' own answers to the question that feeds it (the table at the top of
   `prompts.md`), with that question's themes as the checklist of what to cover and how much weight it gets,
   and the baseline's facts:
   - **shared direction**: plain text, the backbone, in the team's "we";
   - **emerging possibilities**: `<p class="possibility">`, written as explorations or invitations;
   - **for future exploration**: not in the report. Into the exploration notes, each view by name, in its
     owner's words.
   Fill each section's `<!-- from: -->` comment with the themes it was built from. About a hundred words a
   section in the short form; richer text in `web-only` paragraphs. Write in the team's voice, with the
   members' own wording where it is strongest, and quote two to five members by name in the whole report:
   a short line each, marked `<q data-by="<person id>">…</q>` with their name beside it. Never quote the
   exploration notes or put one person's words under another's name. While any member still owes their
   answers (they answer in the room, say), quote nobody, unless the lead lifted the seal: v1 goes to everyone before the workshop, and the
   seal holds until they have given theirs. Ambitions, not promises; no numbers or dates nobody chose.
   Section 2 carries four to six number tiles from the baseline's Year in numbers, exact and each with its
   source in the section's `stats:` comment, and the activity chart:
   `python3 .imagineering/holon year-stats --year <year> --milestone ... --chart <folder>/chart.html`,
   pasted in place of the report's `chart:` line; then delete `chart.html`, so no unrecorded file is left.
4. **Mark the three to five places** where answers differed or were thin: an
   `<aside class="workshop-only to-discuss">` in the section, in both drafts, and the same list under "To discuss in the
   workshop" in the notes. Name anyone who hadn't answered under "Missing voices".
5. **Fill the endorsement grid** with one row per member (`data-person` = their id), cells empty, in both
   drafts. Set the version line to "Report v1".
6. **The lead picks a shape**, before anything is recorded: show both drafts side by side (or one after the
   other) and ask which shape to keep; it takes a minute. If they pick B, save `report-b.html` over
   `report.html`. Delete `report-b.html` either way: only the chosen draft is kept and recorded.
7. **Record them:**

```bash
python3 .imagineering/holon add artifact --type document --title "State of the Nation <year>" --slug state-of-the-nation-<year> \
  --run <run id> --step draft-report --state "v1, drafted" --set purpose="our public report on who we are and where we're heading" \
  --set readers='["public"]' --set owner=<lead> --set files='["<folder>/report.html","<folder>/report-print.css"]' --why "report v1 from <n> answers"
python3 .imagineering/holon add artifact --type document --title "State of the Nation <year>: exploration notes" \
  --run <run id> --step draft-report --set purpose="what we set aside for future exploration" \
  --set readers='["the team"]' --set owner=<lead> --set files='["<folder>/exploration-notes.md"]' --why "kept, not resolved"
python3 .imagineering/holon add artifact --type summary --title "State of the Nation <year>: theme map" \
  --run <run id> --step draft-report --set body="<one paragraph: how many themes of each kind, missing voices>" \
  --set from='[<response ids>]' --set missing='[<ids of anyone who didn't answer>]' \
  --set files='["<folder>/theme-map.md"]' --why "the checklist report v1 is written against"
```

8. **Check it:** `python3 .imagineering/holon publish-check <report id> --draft` runs the guard on the page
   and looks for any sentence from a response or the notes that reached it word for word, and for a number
   tile with no source in the `stats:` comment. A member's own
   words pass only inside a quote marked with them (`<q data-by="<their id>">`); anything else it finds,
   reword in the team's voice, or mark it as that member's quote if it is one of the two to five and nobody still owes their answers.
9. **The lead reads it** (about five minutes) and corrects it. Then
   `python3 .imagineering/holon give <run id> draft-report --artifact <report id> --why "v1 checked by <lead>"`.
   Draft a short note for the lead to send with it, a day or two before the workshop: the page to read, the
   day, and the places marked to discuss. Commit and push on their yes, so everyone can open the page.

## 4. Workshop

The team goes through everyone's answers together, question by question, then looks at where report v1
stands, then endorses. The report is rewritten from that discussion: the workshop never edits the report in
place of the discussion, and the report never replaces the workshop.

1. **Prepare it with `plan-workshop`**, as soon as report v1 is checked and at least a day before. It reads
   this journey's workshop kind (`python3 .imagineering/holon template state-of-the-nation/workshop-kind.md`)
   and its worked example (`state-of-the-nation/workshop-example.html`), then frames the workshop with the
   lead, settles readiness (who has answered, the lead's choice for anyone who hasn't), brings the five
   questions in word for word, and builds the page from `state-of-the-nation/workshop.html` into
   `<folder>/workshop.html`: why we're here, our year in short, one slide per question ("We answered:
   <question>" as its heading, everyone's written answers on the left with a Said today slot under each, and
   on the right the steps: one or two short questions for the report section it feeds, designed backwards
   from what that section needs, with the open discussion first only where they differ from the written
   question, those who haven't answered speaking first), then a break in which you rewrite report v1 from the
   members' words (the answers log and the transcript), with the slides' agreed answers as the backbone, then its review (the report itself on the left, live in a frame; on the right: read, feedback in
   rounds, "Ready to publish?"; parked points at its bottom), and the celebration: "Congratulations", with no
   step to check. It ends on celebration, never planning. Before building it,
   say in a few lines what the page will hold and get the lead's yes.
2. **The lead walks through the page and approves it the evening before**, one yes per item, which
   `plan-workshop` records on the page's record.
3. **Check it's ready, the day before and an hour before:** `python3 .imagineering/holon sotn-ready <run id>`.
   It says who has answered, whether the theme map holds the record's points and everyone's answers, whether
   report v1 is written, and whether the workshop page is recorded, approved, carries the five questions
   word for word and takes the project's theme; then what to do next, in order.
4. **On the day, `run-workshop`**, run by the host (the lead, or whoever they ask). It refuses to start on a
   page that isn't approved. It is held live in Claude: the host serves the page with `holon workshop serve` and records each discussion, the
   assistant puts each person's words and a proposed answer on the slide with `holon workshop` and asks for
   the yes there, and the host checks each step off; the server pushes each change with no reload. It follows the kind's agenda: the question slides, a break in which you
   rewrite report v1 from the members' words (the answers log and the transcript) with the agreed answers as the backbone, then its review: the room reads it, gives feedback in rounds while the assistant changes the
   report in the frame, and endorses it by name; another feedback round follows until everyone endorses.
5. **Missing answers** are settled in `plan-workshop`'s readiness stage, not on the day. The lead chooses,
   and the choice is recorded on the Reflect step
   (`step <run id> reflect --band finished --state "<the choice>" --why "<lead>'s call"`): **wait** (move the
   workshop); **interview them** before the day (the answer prompt, about 15 minutes each); **they answer in
   the room** (they speak first on each question, and what they say becomes their response, read back to
   them and approved); or **go on without them** (the report and the notes say whose view is missing).
6. **After the workshop**, the same day: write the room's changes into the report (v2) and the change log in
   the exploration notes, park real disagreements under "For future exploration", and record answers given
   in the room as responses. The lead checks v2.

**Endorsement is of the written report.** A member's yes in the room counts only when the report with the
day's changes was the page on screen; "I'm good" to a direction is "agreed the direction". Record each
endorsement on the `workshop` step (`give <run id> workshop --person <id> --note "endorsed"`). Anyone who
hasn't endorsed the written report does it by a date the lead sets, with `my-part`, within about 48 hours.
If they say nothing, that is not agreement: offer the lead one more reminder (a draft). The report is
published without someone's endorsement only on the lead's explicit say-so, and the notes say whose is
missing; then close the step:
`python3 .imagineering/holon step <run id> workshop --band finished --state "published without <names>' endorsement, <lead>'s call" --why "..."`.

## 5. Publish

1. **Tidy the page**: remove every `workshop-only` element, every `changed` class, every `<!-- from: -->`
   comment, and the template's instruction comments in section 2 (the tiles line and the `chart:` line); set
   `data-focus=""`. Update the footer's date. Keep the `stats:` comment: it names where each
   number comes from.
2. **The publish check:** `python3 .imagineering/holon publish-check <report id>`. It runs the guard on the
   page, looks for any sentence from a response or the exploration notes that appears word for word outside
   a quote marked with the member who said it, that every number tile names its source in the `stats:`
   comment, checks every member's endorsement on the `workshop` step, and that no workshop parts or unfilled `{{...}}` are
   left. Fix what it finds,
   in the page; never weaken the check. If the lead has decided to go on without someone's endorsement, add
   `--without <ids>`, and take that person's quotes out of the report first: their words go public only
   with their own yes.
3. **The PDF:** `python3 .imagineering/holon doc-page --pdf <folder>/report.html --pages 2` writes `report.pdf`
   beside it and says how many pages it has. Two at most: if it runs over, mark longer passages
   `class="web-only"` (they stay in the web report) and print again. Open the PDF and look at it.
4. **On the lead's explicit yes**, and only then:

```bash
python3 .imagineering/holon set <report id> state=published band=finished \
  files='["<folder>/report.html","<folder>/report-print.css","<folder>/report.pdf"]' --why "published on <lead>'s yes"
python3 .imagineering/holon give <run id> publish --artifact <report id> --why "published"
```

   Commit and push on their yes. Where the public copy goes (the project's site, the Imagineering site) is
   the lead's choice: the page and the PDF are what they put there. The page takes its look from the
   project's theme by a link to `.imagineering/viewer/theme.css`: with the public copy goes a copy of that
   `theme.css` (and its `theme/` folder, if it has one), with the link pointed at it. Nothing is posted from
   here.
5. **Close**: say in a line what was published, how many members endorsed it, and what the exploration
   notes hold for next year.

## Rules

- Nothing is sent in anyone's name. The invitation, the draft's covering note and reminders are drafts.
- The exploration notes, the theme map and the answers are the team's. They are never published. The report
  quotes two to five members by name, each in a short line of their own answer, marked with who said it
  (nobody while any member still owes their answers, unless the lead lifted the seal; going on without
  someone takes out only their quotes); it
  never quotes the exploration notes or the theme map. Only a member's endorsement of the report makes their
  quote public.
- Facts are cited; gaps are questions. Ambitions are ambitions, not promises.
- Silence is not agreement.

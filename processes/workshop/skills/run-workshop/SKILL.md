---
name: run-workshop
description: Facilitate a workshop live - ask each question, capture everyone's answer on the page, analyse, follow up, read back and collect what is still open; or, in editorial mode, edit a document live with the room section by section and close with an endorsement round. Use for the "Hold the workshop" step, the State of the Nation "Editorial workshop" step, or when someone says "run the workshop", "ask us each question and capture our answers", "start at slide 1", "let's edit the report together", "endorse the report".
---

# Run the workshop

Two modes. **Question rounds** (below) for a workshop page with slides. **Editorial mode** when the room
works on a document instead, such as the State of the Nation report: see "Editorial mode" further down.

## Question rounds

Find the page: `python3 .imagineering/holon status <run id> --json`; it is the workshop document's first file.
**Don't start until `prepare` has been given**: the step's approval (framing, scope, questions, readiness,
gists, roles) is what the room stands on. If it hasn't, say so and go back to `plan-workshop` with the lead;
if they insist on starting anyway, record that on the run
(`step <run id> prepare --state "started without approval, <lead>'s call" --why "..."`) and say what's
missing. If the flow centres on a document, this is editorial mode, not slides. Open the page where everyone
can see it, read the brief on slide 1 aloud, including the **scope line** and who holds which **role**.

For each slide:

1. **Ask.** Read the slide's **round line** first, so the room knows what the round is for. Show the question in chat and, if voice is wanted, read it aloud by playing it yourself (on macOS, `say`). Name who goes first. Stop speaking when asked.
2. **Capture.** Write each answer into that person's place, in their words, tagged `Said today`, as a
   two-line gist with the full words folded in `<details>`. Keep written answers (`Written (date)`) apart from
   what's said. Set the speaker timer. When talk drifts into what the scope line puts out of scope, point
   at it and park the point on the open-questions slide.
3. **Analyse.** Once all are in: what they share, where they differ (by name), what to resolve. One or two neutral follow-ups. On a specialist slide, apply its brief.
4. **Second round**, in the order shown.
5. **Read back** what was heard and what remains open. Agreement is theirs to confirm, with a clear yes:
   "I'm good" is not one, so ask "do we agree that ...?" and record it as "agreed the direction", never as
   "endorsed" (endorsement is a yes to a written document).
6. **Collect** unresolved questions on the last slide, each with the slide it came from; remove any now answered.
7. **Wait for "next".**

**Keep the last 10 minutes** for the readback slide ("What we agreed"): watch the time, and when it comes,
move there even if a slide is unfinished (note it as open). Type each direction agreed, decision and to-do
onto its card in the room, read each back, and get the room's yes; say who owns each to-do.

The page reloads every few seconds, so edit the file and it appears on screen. Keep each edit to the current slide and leave earlier answers as they were.

Variations, when the group asks or the slide calls for it:

- **Recommendation first** (for example who or which agents are needed): you propose from what you have heard, then one feedback round.
- **Short on time:** skip the second round, go to readback, and note the skip on the slide.
- **A side conversation** interrupts a slide: return to the round you were on.
- **A shared document** arrives: read it before the analysis and link it from the slide.
- **Already covered:** use the earlier answer and ask only what is still unanswered.

### When the last slide is done

1. Remove the reload line at the end of the page. Pass the page through the guard: `python3 .imagineering/holon guard scan-text < <page>`, and remove contact details and anything else it flags.
2. Record who took part: `python3 .imagineering/holon give <run id> hold --person <id> --why "took part in the workshop"` for each.
3. Commit, and offer to write it up now with `write-up-workshop`.

## Editorial mode

The room edits one document together: the State of the Nation report, or any page the team wants to make
its own. The host shares their screen with the page on it, opened from disk. Everyone talks on the call, and
whatever is meant for the document is said to the host's assistant: you. You are **the editor**, the only one
who changes the document. Discussion stays human; you take the words that should change the page.

**Before it starts.** For State of the Nation, run `python3 .imagineering/holon sotn-ready <run id>` first:
the room edits report v1, so if it says v1 isn't there, do what it lists before anything else, and if
answers are missing, the lead picks one of the choices in the state-of-the-nation skill (step 4). Never put
question slides in the report's place. `python3 .imagineering/holon status <run id> --json` gives the
document (for State of the Nation, the report and the exploration notes). Read the editor prompt
(`python3 .imagineering/holon template state-of-the-nation/prompts.md`) and the places marked to discuss.
Check the page still has its reload line at the end, open it, and ask the host to share it. Ask everyone to
start with their name when they speak to you ("Ana: in section 4..."), unless you can tell who it is.

**The agenda** (60 minutes and a 15-minute buffer; the State of the Nation report's five sections):

| Time | Section | Lens |
|---|---|---|
| 0 to 5 | Opening: the year's arc, read in two minutes | celebration |
| 5 to 15 | 1 Who we are and why it matters, 2 Our year | **Recognition**: is this us? |
| 15 to 25 | 3 What we learned | **Recognition**: is it true, and said warmly? |
| 25 to 40 | 4 Where we're heading: the next three to six months, then the bigger goals | **Enrichment**: what would make it richer or truer? Most places marked to discuss are here. |
| 40 to 50 | 5 Join us | **Enrichment**: is the invitation specific and exciting? |
| 50 to 60 | the whole document | **Endorsement** round, then the five editorial tests |
| 60 to 75 | buffer for what endorsement turns up | |

With two or three people, keep the times shorter rather than filling them. For another document, use its own
sections with the same lenses.

**The fallback agenda**, when the lead chose to open with a question round because answers were missing:

| Time | What | How |
|---|---|---|
| 0 to 20 | the five questions, round the room | each person in turn, about 4 minutes a question in all; you record each person's answers as their response in the Reflect step (`answer-questionnaire`, interviewer mode, one person at a time), and say "recorded" |
| 20 to 30 | break | you write report v1 from v0, the theme map and the answers just given (step 3 of the state-of-the-nation skill) |
| 30 to 60 | the editorial pass on v1 | the sections in order, shorter, then the **endorsement** round |

Those who answered in writing before the day speak after those who didn't, so the written answers don't set
the tone.

**For each section:**

1. **Put it on screen.** Set `data-focus` on `<main>` to the section's id; the page scrolls there on its next
   reload. Remove the `changed` highlights from the section before. Read out the lens, and the place marked
   to discuss in this section, if there is one.
2. **Listen.** Turn each point meant for the page into one of: a **correction**, an **addition**, a
   **suggested wording**, a **concern**, a **question**, or a **park** ("this is a real disagreement; set it
   aside"). Say it back in one line: "Section 5, addition from Ana: regional business networks, not just
   conferences." Nobody waits for a turn.
3. **Edit.** Apply a correction or a wording at once. Merge an addition into the text rather than tacking it
   on. Wrap what changed in `<mark class="changed">` (or add `changed` to the element) so the room sees it on
   the next reload. Answer a question from the records if you can; otherwise it is a concern for the room.
4. **Two people want different things:** put both versions side by side in the section,
   `<div class="workshop-only versions"><div><span class="who">Ana</span>...</div><div><span class="who">Ben</span>...</div></div>`,
   and let the room choose. Then replace the pair with the choice.
5. **A real disagreement:** park it. Move the passage out of the document into the exploration notes under
   "For future exploration", with each view by name in the speaker's words, and say where it came from. Don't
   let it take over the workshop. Coherence is not unanimity.
6. **Keep the change log** in the exploration notes' "Workshop change log": time, section, who, what changed,
   and the outcome: **applied**, **merged**, **parked**, or **declined** with why. Describe the change; don't
   paste the new wording into the log.
7. **Read back** the changed section in a few lines, and what was parked. Remove the section's
   `to-discuss` note once the room has dealt with it. Wait for "next".

Keep to the document's level: ambitions, not promises; no plans or KPIs creeping in. Seek an explicit yes
before anything is recorded as agreed.

**The endorsement round.** Call it by name, one person at a time, on the document **as it stands on
screen**: "Do you endorse the report as it is now?" Each says "I endorse it", "I endorse it with this change",
or "not section 4, because...". "I'm good" or a nod is not endorsement: ask again for the words. Fill their row of the endorsement grid as they answer: in
each section's cell `data-endorse="yes"`, `"change"`, `"no"`, or `"parked"` when the section has moved to
the notes. Record each endorsement on the flow at once, in their words:

```bash
python3 .imagineering/holon give <run id> workshop --person <id> --note "endorsed" --why "endorsed in the workshop"
python3 .imagineering/holon give <run id> workshop --person <id> --note "endorsed with a change: <section>, <what>" --why "..."
```

Giving the step means "endorsed": a part given is a part done. So an objection is **not** given.

- **An objection** to a section ("not section 5"): mark their cell `no`, log it in the change log, and the
  room rewords the section there and then. Ask them again, and give their part when they endorse. If it
  can't be agreed, the section moves to the exploration notes, its cells become `parked`, and endorsement is
  of what remains. If they won't endorse at all, give nothing: their part stays owed, and the lead decides.
- **The five editorial tests**, checked once, out loud, as the round closes: clarity, credibility,
  direction, attractiveness, actionability. Mark each on the page (`data-passed="yes"`).
- **Approved** when every person present has endorsed every remaining section: say so, and set the
  document's state: `python3 .imagineering/holon set <document id> state="endorsed in the workshop" --why "every member present endorsed it"`.
- **Someone without their voice heard:** ask them by name and record their own answer. Never record an
  endorsement nobody gave. Silence is not agreement.

**When it ends.** Remove the reload line and set `data-focus=""`. Leave the endorsement grid and the other
`workshop-only` parts: they come off when the report is published. Pass the page through the guard
(`python3 .imagineering/holon guard scan-text < <page>`). Set the version line to the new version. Commit,
and push on the host's yes, so the absent can see it. Say who still owes an endorsement.

### Endorsing afterwards

For someone who missed the workshop (`my-part` hands them here). Show them the report page, the change log
in the exploration notes, and what was parked. Go through it section by section as far as they want. When
they endorse, record it on the `workshop` step with `give <run id> workshop --person <them> --note
"endorsed"` (or "endorsed with a change: <section>, <what>"). Leave the page alone: the flow's record is what
counts now, and the grid comes off at publication. A change they ask for isn't made here, and an objection
isn't given: they tell the lead, and their part stays owed until
the lead and they settle it. Commit, and push on their yes.

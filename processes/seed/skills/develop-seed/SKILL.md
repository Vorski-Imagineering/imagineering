---
name: develop-seed
description: Carry a seed forward from its brief to a decision: rounds of writing the concept, deeper work as its own flow (research, a meeting, a questionnaire, a workshop), sharing the concept when asked, and the decision to grow, park or drop, including bringing a parked seed back. Use for the "Develop", "Share" and "Decide" steps of a seed journey, or when someone says "let's work on the concept", "share the concept", "park this idea", "drop it", "bring X back".
---

# Develop a seed

The seed's files live in `Seeds/<slug>/`: the brief (`brief.md`), the sources (`sources/`) and the concept (`concept.md`). Find the journey with `python3 .imagineering/holon status <run id>` and read the brief and the concept before anything else.

## Develop the concept

1. **Rounds.** Write `Seeds/<slug>/concept.md` with the person in rounds: propose a version from the brief and sources, take their changes, write again. Keep what is unknown marked as unknown.
2. **Record it once**, then keep it current with `set`:

```bash
python3 .imagineering/holon add artifact --type document --title "Concept: <working name>" \
  --set folder=Seeds/<slug> --set files='["Seeds/<slug>/concept.md"]' \
  --run <run id> --step develop --state drafted --why "first round of the concept"
```

3. **Offer a page** when the concept is worth reading beyond the file: `doc-page` makes a styled page from it. Only when they say yes.
4. **Deeper work is its own flow.** When a question needs more than a round (who else does this, a conversation with people, a survey, a workshop), offer the right flow and start it on a yes, linked to this journey:

```bash
python3 .imagineering/holon start-run <research|meeting|questionnaire|workshop> --title "<what for>" \
  --participants <ids> --parent <seed run id> --why "<the question>"
```

What comes back goes into the concept in the next round.

5. When the person says the concept is ready, give their part: `python3 .imagineering/holon give <run id> develop --artifact <concept id> --why "concept ready"`.

## Share (only when asked)

Never offered unprompted, and never sent without a yes. When asked:

- **A PDF:** make the page with `doc-page`, then `python3 .imagineering/holon doc-page --pdf Seeds/<slug>/concept.html`.
- **A Google Doc**, where that connector exists, made from the concept.

Record what was shared in the concept's `body`, with the date and who it went to. Add to the body, never replace it: read it first with `python3 .imagineering/holon show <concept id>`, and set it to what was there followed by the new sentence (each share keeps its own line; a value in double quotes may span lines):

```bash
python3 .imagineering/holon set <concept id> body="<the body as it was>
Shared as a PDF on <D Mon YYYY> with <who>." --why "concept shared"
python3 .imagineering/holon give <run id> share --artifact <concept id> --why "shared"
```

Giving Share opens Decide by itself. If sharing is not needed, close the step plainly, then open Decide (closing a step this way doesn't move the journey on, and a decision can't be given on a step that hasn't started):

```bash
python3 .imagineering/holon step <run id> share --band finished --state "not needed" --why "no sharing needed"
python3 .imagineering/holon step <run id> decide --why "ready to decide"
```

## Decide: grow, park or drop

Ask once, as one question: grow, park or drop? Then record a decision with the outcome, in a sentence anyone could act on, and why:

```bash
python3 .imagineering/holon add artifact --type decision --title "<working name>: grow | park | drop" \
  --run <run id> --step decide --state agreed --set decided_on=<today> --set by='["<ids>"]' \
  --set body="<the decision and why>" --why "seed decision"
python3 .imagineering/holon give <run id> decide --artifact <decision id> --why "decided"
```

- **Grow:** the journey moves on to its last step, `grow` (its own skill, `grow-seed`; offer to run it now).
- **Park:** finish the flow and say what would bring it back:

```bash
python3 .imagineering/holon set <run id> band=finished state="parked: <what would bring it back>" --why "seed parked"
```

- **Drop:** finish it with the reason:

```bash
python3 .imagineering/holon set <run id> band=finished state="dropped: <reason>" --why "seed dropped"
```

Either way the documents stay where they are, findable on the Documents page.

## Bring a parked seed back

When someone says "bring <name> back" or what was waiting has happened, find the finished journey, reopen the decision and say what changed:

```bash
python3 .imagineering/holon find --type run --text "<name>" --band finished
python3 .imagineering/holon step <run id> decide --band active --state "brought back: <what brought it back>" --why "<what brought it back>"
```

Then continue from the concept: another round, or a new decision.

## Rules

- Nothing is shared or sent without a yes, and a share is always recorded with its date and who it went to.
- Park and drop finish the flow; they delete nothing.
- Data changes go through `holon`, never by editing the data files.

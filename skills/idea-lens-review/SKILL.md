---
name: idea-lens-review
description: Put a product, venture or service idea through a set of proven lenses (customer persona, jobs-to-be-done, user/customer journey, lean validation and assumption mapping, go-to-market) and come out with the riskiest assumption and the next cheapest experiment. Use this whenever someone shares a raw idea, a pitch, a concept doc, a voice-note transcript or a "what if we built..." and wants it pressure-tested, developed, critiqued, de-risked or turned into a plan, even if they never name a framework. Also use it to decide which single lens (persona, JTBD, journey, lean validation, GTM) an idea needs next.
---

# Idea Lens Review

An idea is a bundle of guesses about people, their problems, how they'd find you and why they'd pay. Each lens below shows a different subset of those guesses. The point of the review is not to fill in templates. It is to find the guess that, if it's wrong, makes everything else irrelevant, and to name the cheapest way to find out.

## The lenses

| Lens | Question it answers |
|---|---|
| Persona | Who exactly has this problem, and what do we actually know about them? |
| Jobs to be done | What progress are they trying to make, and what pushes or holds them back from switching? |
| Journey | What does their experience look like step by step today and with us, and where does it break? |
| Lean validation | Which assumptions are both critical and unproven, and how do we test them? |
| Go to market | Who do we win first, how do they find us, why us over alternatives, and how does money flow? |

For the persona lens alone, use `customer-persona`. For any other single lens, do only that part of step 2. Use the whole review when it's unclear where to start.

## Process

1. **Restate the idea in one sentence**: "For [who], who [struggle], [idea] helps them [progress], unlike [current alternative]." If you can't fill a slot, that gap is your first finding. Don't invent detail to make it look complete. Mark it as unknown.

2. **Quick pass through each lens.** For each, write 3 to 6 bullets, not a full artefact. Tag every claim with its evidence level (see below). Spend more words on lenses where the idea is thin.
   - *Persona:* the primary user, the buyer if different, and who is excluded.
   - *JTBD:* the core functional job, the emotional and social jobs, the current solution being "fired", and the four forces (push, pull, anxiety, habit).
   - *Journey:* 5 to 7 stages from first trigger to habitual use. Mark the moment of truth and the biggest drop-off risk.
   - *Lean:* a compressed Lean Canvas (problem, segment, unique value proposition, solution, channels, revenue, costs, key metric, unfair advantage).
   - *GTM:* the beachhead segment, positioning against the real alternative (often a spreadsheet, a WhatsApp group or doing nothing), the likely motion (product-led, sales-led, community-led or partner-led) and the first three channels to try.

3. **Assumption map.** Pull the critical assumptions out of the lenses and sort each one as desirability (do they want it?), viability (does it sustain itself?) or feasibility (can we deliver it?). Rank them by *importance* × *lack of evidence*. At the idea stage, desirability usually hides the biggest unknowns. Teams tend to over-test feasibility because building is comfortable.

4. **Pick the riskiest assumption** and design one experiment. Name the assumption as a falsifiable hypothesis, the test, the success threshold set *before* running it, the cost and time, and what you'll do on pass and on fail.

5. **Recommend which lens to go deep on next**, and why.

## Evidence levels

Tag claims so nobody mistakes imagination for evidence:

- `[assumed]`: the team believes it, with no outside data.
- `[heard]`: someone said it (opinions, compliments, "I would use that"). This is weak, because people are polite and bad at predicting their own behaviour.
- `[observed]`: past behaviour seen or reported in specifics (what they did last time, what they pay for now, workarounds they built).
- `[committed]`: they gave up something real, such as time, reputation (an intro, a public endorsement) or money (a pre-order, a deposit, a letter of intent).
- `[repeated]`: ongoing usage or payment.

Interest is not commitment. A like is not a sign-up, and a sign-up is not repeat use. Keep these separate in everything you write.

## Output

Use this structure. Save it as `ideas/<idea-slug>/lens-review.md` in the current project and record it as a document (`python3 .imagineering/holon`, never by editing the data files), unless the user wants it elsewhere or only asked a quick question, in which case reply in chat.

```markdown
# Lens review: <idea name>
*<date> · overall evidence: mostly assumed / some observed / ...*

## The idea in one sentence
## Persona
## Jobs to be done
## Journey
## Lean canvas (compressed)
## Go to market
## Assumption map
| # | Assumption | D/V/F | Importance | Evidence | Risk rank |
## Riskiest assumption & next experiment
## What to explore next
```

## Tone

Be a candid, generous critic. Name weaknesses plainly. Say "the riskiest thing here is X" rather than "you may wish to consider". Also spot what's genuinely promising. Sometimes the honest finding is that the problem is real but software isn't the answer, or that the idea is a feature of something bigger. Say so when it's true.

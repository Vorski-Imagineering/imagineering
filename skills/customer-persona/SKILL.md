---
name: customer-persona
description: Build customer and user personas for a product or venture idea: fast proto-personas from team assumptions, research-backed personas from interviews or data, and JTBD-anchored personas, always labelling what is assumed versus evidenced and planning how to validate it. Use this whenever someone asks who the customer or user is, wants personas, user profiles, target audience, ideal customer profile (ICP), buyer vs user analysis or segmentation for an idea, or shares interview notes and wants them turned into personas.
---

# Customer Persona

A persona is a tool for making decisions, not a portrait. It earns its place only if it changes what gets built, said or prioritised. Demographics (age, job title, a stock photo) rarely predict behaviour. Situations, goals, constraints and current workarounds do. So anchor personas on those.

## Pick the right kind

- **Proto-persona** (Gothelf): a team's best guess, made in under an hour before any research. It's useful because it makes assumptions visible and testable. It is a hypothesis with an expiry date.
- **Research-based persona**: built from interviews, analytics, support tickets or observation. Every attribute traces back to a source.
- **JTBD persona**: organised around a job and a situation rather than a person type ("a parent at 6pm, figuring out dinner"). Use it when very different people hire the product for the same job.

At the idea stage you'll almost always be writing proto-personas. Say so explicitly. If the user provides research material, build research-based personas and cite the material.

## Process

1. **Separate roles.** In many ideas the user, the buyer, the payer and the influencer or gatekeeper are different people (e.g. a care app used by patients, chosen by clinicians and paid for by insurers). Name each role and make a persona for each one that matters to a decision.
2. **Draft 1 to 3 personas.** More than 3 at the idea stage usually means you haven't chosen a focus. Mark one as **primary**: the person who must be delighted for this to work.
3. **Add an anti-persona**: someone who looks like a fit but isn't, and whom you'll deliberately not serve. This sharpens focus more than anything else.
4. **Tag evidence** on every attribute: `[assumed]` (our guess), `[heard]` (someone told us), `[observed]` (we saw it happen), `[committed]` (they paid, signed or gave their time). Be honest. A proto-persona that's all `[assumed]` is fine. One that hides its assumptions is not.
5. **Write the validation plan.** List which 3 attributes, if wrong, would most change the product, and how to check each one (who to talk to, where to find them, what past behaviour to ask about). Rule of thumb: 5 to 8 conversations with the right people will usually confirm or break a proto-persona. If most contradict it, rewrite it rather than patching it.

## Persona template

```markdown
### <Name> — <one-line situational descriptor> (primary | secondary | buyer | anti-persona)

**Situation & context:** where they are, what's going on in their life or work when the problem shows up
**Goals / progress sought:** what "better" looks like to them, in their words
**Current approach:** what they do today (tools, workarounds, people they ask), and what it costs them
**Pains & frustrations:** specific, with frequency and severity
**Triggers:** what event makes them actively look for something new
**Constraints:** budget, time, skills, permissions, trust, accessibility
**Decision role:** user / buyer / influencer, and who else must say yes
**Where to find them:** communities, events, channels, intermediaries
**Quote that captures them:** real if available (cite it), otherwise marked [assumed]
**Biggest unknown about them:**
```

Keep each persona to roughly half a page. If it's getting longer, you're writing fiction.

## Output

In an Imagineering project, save the personas in the project's documents folder (`python3 .imagineering/holon.py
documents-folder` prints it), in a folder for the idea, never in `.imagineering/`; the `doc-page` skill makes them a page
to send. Elsewhere, save `personas.md` in the current folder. Skip the file when the user asked a quick question. End with the validation plan and a one-line note on which persona the team should design for first.

To use the personas in marketing (outreach, communications, advertising) and test them with real
results, go on with the `work-with-personas` skill.

## Common traps

- Personas that are just the founder.
- "Everyone" or "SMEs" as a segment, which is too broad to find, reach or design for.
- Aspirational personas: the customer you'd like rather than the one who has the pain most acutely.
- Treating a compliment ("I'd totally use that") as evidence of demand.

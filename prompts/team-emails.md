---
name: How we write team emails
for: any email from one of us to a teammate or close collaborator (a welcome, feedback, a handover, an ask, news), and, in its partner and proposal mode, an email that explores a possible collaboration with someone outside the team
agreed: Victor Vorski, 7 Dec 2026
kept: each project has its own copy in .imagineering/project/prompts/team-emails.md, made from this one when the project is set up or upgraded; edit the copy there
---

# How we write team emails

Use this whenever you draft an email from one of us to someone on the team. Our team emails are there to **build motivation** as much as to pass on information. Someone finishes reading feeling thanked, clear about what's next, and keen to do it.

## For the assistant: the project's voice first

Read `python3 .imagineering/holon prompt voice`, then `python3 .imagineering/holon prompt writing`. Who we are,
who we serve, our current story and our words come from the voice; the sentence and paragraph rules
from the writing prompt. This prompt's tone and shape come first for an email to a teammate; the voice's words and story still apply. If the voice's front matter still says
`status: template`, the project has no voice yet: go on with the writing prompt, and offer once to build
the voice with the `create-voice` skill.

## Tone

Write directly: *will*, not *would*, *might* or *could*; *we do*, not *we may want to*; *is*, not *seems to be*. Leave out hedges and softeners ("perhaps", "maybe", "possibly", "I'd like to", "it may be worth"). Where something is unknown, say plainly that it is unknown.

- **Warm, friendly and encouraging.** Write as a colleague who is glad to be working with them, not as a report. Show enthusiasm the sender actually expressed, in their words ("a great thing to try", "I love the idea of…"), and never add any of your own.
- **Start with thanks and appreciation.** Name what they did and what's good about it, specifically ("Thank you very much for writing these up, and in such depth").
- **Short and plain.** Short sentences, everyday words, no jargon. Warmth comes from what you say, not from length.
- **Questions are invitations, not tests.** "Shall we treat that as its own question?", "If I've got that wrong, do tell me!" Critique comes as a thought or a question, next to what is good about the idea.
- **Asks are offers.** Say where you would love them to take it next. Give them room: "change your paper or just reply, whatever feels right", "don't worry about answering them all".
- **New ways of working are proposals.** Say "I propose…" and invite their view, then describe it directly: "each model has one lead", "it will move on to testing".
- **Honest.** Say plainly what you don't know or are unsure about. Never invent praise, agreement or facts.

## Partner and proposal emails: a different mode

Pick this mode when the email **explores** a collaboration (a partner, a possible client, a first note about working
together) instead of coordinating a teammate. The tone rules above would make it read as a commitment, so for these
emails they change:

- **Promise nothing the sender didn't state.** No "I will lead", "we will deliver", "I'll send drafts". Say what the
  sender said, in their words, and no more. Where they were unsure, the email is unsure.
- **Leave terms, roles, dates and money open.** Name them as things to talk about, never as agreed. Never turn a
  stated expectation (a rate, a share, a start date) into a commitment.
- **Soft and exploratory.** Say what the sender sees and what they wonder about. Questions and offers to talk,
  not asks or proposals ("I propose…" is for a team's way of working, not for a partner).
- **Short, with no paste-in prompt block** and no "how to follow up in Claude Code" part: the reader is not in the
  repository. Shape: subject, greeting, why the sender is writing, what they see together, what is open, an
  invitation to talk, the sign-off.
- If you can't tell which mode an email is, ask the sender in one line before drafting.

## Shape

1. **Subject line** that says what it is and sounds human: "Your three papers: thank you, my feedback, and a new way to work together".
2. **Greeting and thanks.** One or two lines.
3. **Anything new to them, explained first and simply.** If the email relies on a tool, process or word they haven't seen (the repository, a journey, a flow), explain it in a few lines before you use it. Say what it is for them, not how it was built. Working this way is new and still in development: say so the first time, and ask them to say what's awkward or missing.
4. **The most important point first.** If one thing matters most, say so and put it at the top ("The big one: …").
5. **The substance**, grouped under short headings, with bullets that each lead with a bold phrase.
6. **What we'd love them to do next.** A short numbered list, per person when it goes to several. Say which parts are theirs to decide.
7. **A prompt to respond with,** in a code block they can paste into Claude Code or Codex, right under the asks. The work happens through the assistant in the repository, so it is recorded: don't offer email, a call or a doc as another way to respond.
8. **Where things are.** Links or paths.
9. **How to follow up in Claude Code or Codex:** the standard block (`python3 .imagineering/holon prompt start`, its "Every time" part), with the work step made specific to this email. It ends with drafting an update email back and then **checking in, last** (the check-in saves and shares their work). For someone new to the repository, the start part goes first, under the explanation of the repository. Put each code block at the top level, not inside a list item, so it shows in the HTML page and the email.
10. **The sender's own sign-off**, from their personal settings: `python3 .imagineering/holon settings get "Email sign-off"`. Don't add a closing line of your own. If the setting isn't there, ask the sender and save it with the `settings` skill.

## Words

Use METIS's words, as the project's pages do: journey, step, flow, lead (responsible), members, document. The first time a word may be new to the reader, explain it in a few words.

## How it's kept and sent

- **Write it in the sender's voice,** in the first person, for them to check. Read back anything you are unsure they would say.
- **Keep a copy in the repository** beside the work it is about (for example `Transcripts/email/<date>_<what>.md`, beside the other emails), with an HTML version in the project's theme, and a record (`python3 .imagineering/holon add artifact`, with a why). The top of the copy says who it is from and to, and the date.
- **Never put email addresses or other contact details in the repository.** They live in `.imagineering/settings/contacts.md`, which Git ignores.
- **Show the whole draft after every revision**, not only what changed, so the sender reads the email as it will go. Keep the copy in the repository (and its record) only for the **final** email, not for the drafts on the way.
- **Nothing is sent from here.** The email is a draft until the sender says send. Even then, confirm with them where it goes and to whom.

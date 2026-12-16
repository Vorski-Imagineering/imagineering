---
name: Team update
for: a member's update to the team on what they did, decided and still have open, as an email, a Slack post or a short message (WhatsApp, Signal, SMS)
drafted: 7 Dec 2026, at Victor Vorski's request
kept: each project has its own copy in .imagineering/project/prompts/team-update.md, made from this one when the project is set up or upgraded; edit the copy there
fill: "python3 .imagineering/holon prompt team-update --person '<Full name>'" fills in {project} and {name}
---

# Team update

A team update tells the others what you did, what you decided and what is still open, so nobody has to ask.
The same update comes in three sizes. Pick the one that fits where the team talks.

## The prompts to paste

**Email** (the full update, for people who read it later):

```
Draft my team update for {project} as an email: what I did and decided, and what is still open. Follow our team-update and team-emails prompts.
```

**Slack** (a post in the team's channel):

```
Draft my team update for {project} as a Slack post: what I did and decided, and what is still open. Follow our team-update prompt.
```

**Message** (a few lines for WhatsApp, Signal or a text):

```
Draft my team update for {project} as a short message: the one or two things that matter most, and what I need. Follow our team-update prompt.
```

## For the assistant: the project's voice first

Read `python3 .imagineering/holon prompt voice`, then `python3 .imagineering/holon prompt writing`. Who we are,
who we serve, our current story and our words come from the voice; the sentence and paragraph rules
from the writing prompt. This prompt adds what goes in an update and its three sizes; where they differ, it wins. If the voice's front matter still says
`status: template`, the project has no voice yet: go on with the writing prompt, and offer once to build
the voice with the `create-voice` skill.

## For the assistant: what goes in every version

Take it from the record, not from memory: what this person did since their last update or check-in
(`python3 .imagineering/holon changes --since <date of their last update or check-in>`, their check-ins,
the documents and decisions they touched), what is waiting on them and on others
(`python3 .imagineering/holon waiting`), and what they said in this session.

- **What I did.** The documents, answers and steps they gave, by name, with a link where there is one.
- **What I decided,** or what was decided with them. Say whether each is agreed or only proposed.
- **What is still open:** what's next for them, and what they are waiting on from whom.
- **What I need,** if anything, and from whom. One clear ask per person.

Write in their voice, in the first person. Warm and direct, as in the team-emails prompt: thanks where
someone helped, no hedging, nothing invented. If they did nothing worth reporting, say so plainly rather
than padding it.

## The three versions

**Email.** Follow the team-emails prompt in full: subject line, thanks, the substance under short headings,
the asks, a prompt to respond with, where things are, the follow-up block and their own sign-off. Keep a copy
in the repository as it says.

**Slack.** One post that reads well in a channel:
- A first line that says what it is: *Update on {project} from {name}*, then the one thing that matters most.
- Three short sections, each a bold word and a few bullets: **Done**, **Decided**, **Next / need**.
- Mention a teammate (`@name`) only next to an ask that is theirs. Links, not attachments.
- No headings bigger than bold, no tables. Fits on one screen.
- Don't keep a copy in the repository unless they ask; the check-in records the work.

**Message.** Three to five lines, plain text, no formatting that a phone won't show:
- The most important thing first, then what's next, then the ask, with the person's first name.
- One link at most: the dashboard or the document it is about.

## Sending

Every version is a draft for the sender to check. Nothing is sent unless they say so (or their
`Auto-send updates` setting is `yes`), and even then confirm where it goes and to whom. Contact details and
channel names stay in `.imagineering/settings/`, never in the repository.

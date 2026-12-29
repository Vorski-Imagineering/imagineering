---
name: Writing for the project
for: the base prompt for anything written for the project or in its name; load it after the project's voice and before the prompt for the format
drafted: 16 Dec 2026, at Victor Vorski's request
kept: the plugin holds the one copy; a project overrides it only by writing .imagineering/project/prompts/writing.md itself
---

# Writing for the project

## Load in this order

1. **The project's voice:** `python3 .imagineering/holon prompt voice`. It says who we are, who we serve,
   our current story, how we sound and the words we use. If its front matter still says `status: template`,
   the project has no voice yet: write from this prompt alone, and offer once to build the voice with the
   `create-voice` skill.
2. **This prompt:** what goes in, and what is checked at the end. Every project shares it.
3. **The prompt for the format:** `writing-article`, `writing-report-section`, `writing-one-pager` or
   `writing-social-post`. For a channel, its own prompt: `build-in-public` (and what never goes in a public
   post), `linkedin-article`, `team-update`, `team-emails`.

Where they differ, the more specific one wins: the format prompt over this one, and the project's voice over
both on who we are, our story and our words.

## Before: is enough there?

- **The author's own words, whole:** a voice note, a talk, a chat, notes, a raw draft. Never a summary of them. For
  a text in one person's name, also two or three texts that person wrote; write down what they do every time (how
  they begin, how they end, a joke their readers wait for) and keep it. With none of the author's own words, ask
  for two minutes of them talking about one thing that happened. Don't write "I" for somebody who hasn't spoken.
- **The sources,** in the original. Use only facts from them.
- **The reader:** who, where they meet the text, what they can do or decide when they have read it.

## Write it as well as you can

There are no rules of style here, on purpose. In blind tests (29 December 2026) drafts written under the page of
rules that stood here lost to drafts written without it. How this project sounds is in its voice. How a person
sounds is in that person's own texts, and those win.

- Keep each format's length and what must be in it. Its order is a suggestion.
- Use the project's words (journey, flow, members, document), and explain any of them the reader may not know.
- Use headings only where the author, the format or a long practical text needs them.

## Don't

- Tech-spec detail the reader didn't ask for: where a tool lives, what it stores, how it is wired.
- Hype: revolutionise, game-changing, unlock, leverage, seamless, platform, solution.
- Clients, prospects or money, private conversations, or contact details, unless the voice or the author says
  they are public.

## Before you hand it over

Go through the finished text sentence by sentence, with the sources beside you.

**Put right at once:** a fact no source holds (leave a marked gap, [FACT NEEDED: …]); a number without its date or
rounded up; a plan told as done, or an ambition told as a promise; a quote that isn't word for word; a doubt that got
lost (about, almost, most, I think, in one place). A word that limits a claim stays: cutting it makes the claim false.

**Keep it, and ask:** every belief, feeling, reason, conclusion, promise or piece of advice the author never gave.
Some of these make the text good. Only the author can say whether it is true of them.

**Hand over** the text, and under it:

```
Is this yours? Yes or no:
1. "the sentence, word for word" (without it: the text goes on with "…")
I chose between: facts that didn't agree, and which I took
Facts and where they are from, and every [FACT NEEDED] gap
Whose yes is needed: …
```

Every such sentence is on the list, also the small ones. Nothing goes out before the author has answered it.

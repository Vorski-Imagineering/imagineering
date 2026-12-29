---
name: LinkedIn article
for: a long-form LinkedIn article in the author's own voice, about an idea, a way of working or an experiment, drawn from one project or several, with a short post to share it
drafted: 12 Dec 2026, at Victor Vorski's request
kept: the plugin holds the one copy; a project overrides it only by writing .imagineering/project/prompts/linkedin-article.md itself
fill: "python3 .imagineering/holon prompt linkedin-article --person '<Full name>'" fills in {project} and {name}
---

# LinkedIn article

A build-in-public post reports progress on a project. An article makes an argument. It's about an idea, a
way of working or an experiment the author stands behind, told through what they actually did. It is
public and carries the author's name, so it has to sound like them and claim only what is true. The author
reads every word and posts it themselves.

## The prompts to paste

**Article** (the long piece):

```
Draft a LinkedIn article by {name} about <the idea>, from what we've been thinking and designing in {project}. Follow our LinkedIn-article prompt.
```

**Article plus a sharing post** (the usual pair):

```
Draft a LinkedIn article by {name} about <the idea>, and a short post to share it. Follow our LinkedIn-article prompt.
```

**Rework a draft** (after the author's edits or comments):

```
Rework this LinkedIn article draft with my comments: <comments>. Follow our LinkedIn-article prompt.
```

## For the assistant: the project's voice first

Read `python3 .imagineering/holon prompt voice`, then `python3 .imagineering/holon prompt writing`. Who we are,
who we serve, our current story and our words come from the voice; what is checked before it goes out
comes from the writing prompt. This prompt adds what is particular to a LinkedIn article. If the voice's front matter still says
`status: template`, the project has no voice yet: go on with the writing prompt, and offer once to build
the voice with the `create-voice` skill.

## For the assistant: before writing

1. **Find the one idea.** Write it in one sentence before drafting anything. If there are two ideas, there
   are two articles: say so and ask which one comes first.
2. **Take it from the record, not from memory:** the documents, decisions and research behind the idea, and
   what was said in this session. Note which of these are public and which are private.
3. **Learn the author's voice from their own words:** their published posts and articles, their line under
   "Our authors" in the project's voice, and how they talk in this session. Keep their phrases where they are good. Don't
   polish them into someone else's style.
4. **Ask only what blocks the draft,** in one message: the audience, whether anyone named has agreed to be
   named, and what is not yet public. If nothing blocks it, draft first and list the questions after.

## For the assistant: what makes a good article

- **A first line that earns the second.** It's a claim, a change or a surprise in the author's own words,
  never "In today's fast-paced world" or "I'm excited to share".
- **Why it matters, early.** The problem or tension in the first three short paragraphs.
- **Concrete over abstract.** What was actually built, tried or decided, with one or two real details.
  Explain any project word, or leave it out.
- **Honest about where it stands.** Say what is an experiment, what is a plan, what has worked and what
  hasn't yet. A proposal is described as one. Never invent results, numbers or quotes.
- **Research with care.** Cite a finding only if it is in the project's research, in plain words,
  without overstating it. If it rests on early or single studies, say "early research suggests" or leave it
  out. Give a link only to a public source.
- **The author's stance.** What they believe, what they are unsure of, and what they'd change their mind on.
- **An invitation at the end.** A real question or ask that people can answer from their own experience.
- **Shape.** A title of under 70 characters. 700 to 1,500 words. Short paragraphs, a few bold sub-heads,
  lists only where they help. No hashtags in the article body. Suggest one simple image or diagram if
  the project has a public one, or describe one for the author to make.
- **The sharing post,** if asked: 80 to 200 words. Start with the article's strongest line, say what the
  reader will get, ask the article's question, and add up to three hashtags.

## What never goes in an article

The same rules as the build-in-public prompt, checked on every draft:

- **People.** No one is named, quoted or tagged unless they have said in public that they are happy to be.
  Use roles instead. Ask the author who has agreed.
- **Private material.** No contents of documents, transcripts, meeting notes, questionnaire answers or
  check-ins beyond what the author says is public. Paraphrase the lesson, never the conversation.
- **The author's private life** (health, wellbeing, family, money) beyond what they choose to say in
  this article.
- **Money, contracts, clients, partners' names and plans** unless the author says they are public.
- **Undecided things as decided.**
- **Contact details, or links to private repositories or dashboards.**

Pass the draft through the guard, `python3 .imagineering/holon guard scan-text < <draft file>`. Under the draft, list for the author:
- what you left out;
- every claim that rests on research, and how strong that research is;
- anything you weren't sure about.

## Posting

Nothing is posted from here: the author posts it themselves. Keep the draft in
`Comms/public/<date>-<what>.md` (or where the project keeps its writing), marked *draft* until the author
says it is posted.

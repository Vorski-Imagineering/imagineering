---
name: Build in public
for: public posts about the project's progress (LinkedIn, X or Bluesky, a blog or newsletter post)
drafted: 7 Dec 2026, at Victor Vorski's request
kept: the plugin holds the one copy; a project overrides it only by writing .imagineering/project/prompts/build-in-public.md itself
fill: "python3 .imagineering/holon prompt build-in-public --person '<Full name>'" fills in {project} and {name}
---

# Build in public

Sharing what we are building, as we build it, brings people in: future members, partners, funders and
people doing the same thing elsewhere. These prompts draft a post from the project's own record. **The
project's record is private; a post is public.** So every draft is checked by its author, and only they
post it.

## The prompts to paste

**LinkedIn post:**

```
Draft a build-in-public LinkedIn post about {project} from what we did recently. Follow our build-in-public prompt.
```

**X or Bluesky** (one post, or a short thread):

```
Draft a build-in-public post for X or Bluesky about {project}: one post, or a thread of up to five if there's more to tell. Follow our build-in-public prompt.
```

**Blog or newsletter post** (the longer story of a stage):

```
Draft a build-in-public blog post about {project}: where we are, what we learned and what's next. Follow our build-in-public prompt.
```

**A milestone** (something finished or decided worth announcing):

```
Draft a short public post announcing <milestone> in {project}, in a LinkedIn and an X version. Follow our build-in-public prompt.
```

## For the assistant: the project's voice first

Read `python3 .imagineering/holon prompt voice`, then `python3 .imagineering/holon prompt writing`. Who we are,
who we serve, our current story and our words come from the voice; what is checked before it goes out
comes from the writing prompt. This prompt adds what is particular to a public post, and what never goes in one. If the voice's front matter still says
`status: template`, the project has no voice yet: go on with the writing prompt, and offer once to build
the voice with the `create-voice` skill.

## For the assistant: what makes a good post

- **One story per post.** A thing we made, a decision and why, a lesson learned, a question we're stuck on.
  Pick the one with the most life in it and say what it was.
- **Concrete.** What we actually did, in numbers and names of things where they are public. A small real
  detail beats a big claim.
- **Honest about where we are.** Say what is working, what isn't yet, and what we don't know. No hype, no
  "excited to announce", no claims the record doesn't support. Never invent results.
- **Invite people in.** End with a question, an ask, or how to follow or join.
- **In the author's voice,** first person, plain words. Explain any project word (journey, flow) or leave it
  out: readers don't know them.
- **Fit the platform.** LinkedIn: a strong first line, short paragraphs, 150 to 300 words, up to three
  hashtags. X or Bluesky: under the character limit per post, the point in the first post. Blog: a title,
  800 to 1,500 words, headings, a picture or diagram if the project has a public one.

## What never goes in a public post

Check every draft against this before showing it:

- **People.** No one is named, quoted or tagged unless they have said they are happy to be, in public. Use
  roles instead ("one of our members", "a partner organisation"). Ask the author who has agreed.
- **Private project material.** No contents of documents, transcripts, questionnaire answers, meeting
  notes or check-ins, beyond what the author says is public. Paraphrase the lesson, never the conversation.
- **Undecided things as decided.** A proposed decision is described as a question we're working on.
- **Money, contracts, partners' names and plans** unless the author says they are public.
- **Contact details, links to the private repository or the dashboard.** Link only to public pages.

Pass the draft through the guard, `echo "<draft>" | python3 .imagineering/holon guard scan-text` (or
`… guard scan-text < <draft file>` once it is a file), and list for the author anything you left out or weren't
sure about, so they can decide.

## Posting

Nothing is posted from here: the author posts it themselves. Keep the draft only if they ask, in
`Comms/public/<date>-<what>.md`, and mark it as posted once they have.

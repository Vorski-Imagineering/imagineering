---
name: Writing a social post
for: a short social post (LinkedIn by default) that brings readers to an article or report, or shares one moment from our work
drafted: 16 Dec 2026, at Victor Vorski's request, from EMET's social-post prompt
kept: each project has its own copy in .imagineering/project/prompts/writing-social-post.md, made from this one when the project is set up or upgraded; edit the copy there
---

# Writing a social post

Load the project's voice (`python3 .imagineering/holon prompt voice`) and the `writing` prompt first. A post
is public: the `build-in-public` prompt's "What never goes in a public post" applies to every one.

**Inputs you will be given:** the article or moment it comes from, the author whose voice it is in, the link,
and the platform.

**Shape (LinkedIn: 80 to 150 words):**

- **First line:** the hook. The single most surprising or useful idea, in under 15 words. It must work on its
  own, because it is the only line shown before "see more".
- **Two or three short lines:** one real moment from our work and what it taught us.
- **One line for the reader:** what this means for one of the people we serve.
- **Close:** the link, with a plain invitation ("The full piece:", "We wrote up what we learned:"). Or a real
  question, if we want answers.

**Rules:**

- Written in the author's voice, first person, as something they would say themselves.
- One idea per post. If there are two, write two posts.
- No hashtag walls: two at most, only if they help people find it.
- No emoji chains, no "Excited to announce", no "Thoughts?".
- No hype words, no tech spec, no hedging.
- A post never says more than the article it points to.

> **Before:** Excited to share our latest article on human–AI collaboration! We explore how agents can help
> teams work better. #AI #FutureOfWork #Collaboration #Teams
>
> **After:** Last week we wrote our meeting notes from the recording's automatic summary, and two of us
> caught decisions it had missed. A team only moves fast on a record it trusts, so we now write notes from
> what was said. What we learned: [link]

**Hand over:** the post, one alternative first line, and the source it came from. Nothing is posted from
here: the author posts it.

# Proposal: guided conversations and the person's own picture

*Status: proposed. Nothing here is built. Written 18 December 2026 by Claude at Victor's request,
against the plugin at commit `e016d68`; check it against the current code before building.*

It comes from a conversation about the [dialogue process](2026-12-10-dialogue-process.md), and about
how a dialogue could connect with Coherence Conversations, storytelling, communications, growth and
learning. Victor's question that shaped it: "how does the human dialogue feed the agent's
understanding of the human?"

## What it builds on

Read these first. This proposal tries to add the piece they share, not repeat them.

- **[Dialogue process](2026-12-10-dialogue-process.md).** It gives each side a private view, then a
  map, then a conversation and an agreement.
- **[Keeping the story](2026-12-16-story-keeping-responsibility.md).** It has **rings**: each speaker
  chooses how far an item may travel (me, circle, project, network, world), or keeps it for themself,
  or drops it. A person's interests stay on their own computer.
- **[Agents all the way down](../../../Imagineering-NAOMs/03-agents-all-the-way-down.md).** Everyone
  has a **guide**, a personal agent that belongs to them. Its key line: "personal memories never
  automatically become collective knowledge". An agent's learning is written in a form a person can
  read, compare and undo, and "method travels, context stays".
- **Coherence Conversations** (The Coherence Company, the `coherence.tv` site). Guided one-to-one
  conversations turn into "shared intelligence, relevant connections, and practical next steps". The
  Coherence Journey runs discovery, connection, convergence, seeding and building. **IRIS** publishes
  a consented recording only after "a yes", and "does not make" that decision.
- **The plugin today.** A `person` record has only `id`, `name`, `organisation`, `role` and `bio`
  (`tools/holonlib/model.py`). The workshop's write-up ends with "What we'd do differently", and the
  next workshop reads it. `work-with-personas` plans communications for audiences, not for members.

## Why

1. **Every journey talks to people, and then forgets them.** A questionnaire, a workshop, a meeting
   or a dialogue each draws out what a person cares about, needs and can offer. Today that goes into
   the flow's record and stops there. The next journey asks again, or guesses.
2. **The guide knows too little, or would learn the wrong way.** If a guide learned about a person by
   reading transcripts and drawing its own conclusions, it would hold an opinion of them that they
   never saw. That is surveillance, however kind.
3. **Coherence Conversations needs the same piece.** One conversation is the doorway. The value is
   what many conversations add up to. That only works if each person's contribution is theirs, in
   their words, shared as far as they chose.
4. **Stories, communications and learning all start from the same thing.** That thing is what people
   said and agreed. Each needs its own yes before it travels further.

## The idea in one paragraph

A **guided conversation** is one human conversation, supported by an agent, that ends with a
**readback**. The guide says what it would keep, and the person edits it, gives each item a ring or
drops it. What they approve becomes their **view** of that conversation. Over time their views make up
their **picture**: what they care about, what they are working on, what they need and offer, what
they are learning. The picture lives on their own computer, and only the parts they ringed wider reach
the project. Their own guide reads all of it. Everyone else's agents read only what reached them.
Many views together make a **map** (themes, tensions, matches) for the group. A view can go further
only on its owner's yes: into a story, a publication, a practice case in the library, or a dialogue's
agreement. A dialogue about a conflict is one kind of guided conversation. Event preparation is
another, and so are introductions, a check-in and a retrospective.

## Principles

1. **Known through their own words, never through inference.** A guide keeps only what a person said
   and approved at a readback. It never keeps guesses about someone's motives, personality, mood or
   reliability, and it never keeps another person's account of them.
2. **Nothing is remembered without a readback.** Every conversation ends with "here's what I'd
   keep", as decisions and to-dos already do. Silence keeps nothing.
3. **Rings, chosen item by item.** Each kept item carries the ring its owner chose. An old choice
   doesn't cover a new use (keeping the story, "held decisions").
4. **Dated, sourced and correctable.** Each item says when it was said and in which conversation. The
   person can change or delete it at any time. Old items come up for review rather than standing for
   ever, because people change.
5. **Difference made legible, not flattened.** A map shows tensions and minority views beside the
   themes. A theme is never reported as everyone's view when it isn't.
6. **A conversation, not a form.** The guide asks and listens. The view is drawn from the
   conversation afterwards, so people speak rather than fill fields ("Discovery is not a form. It is a
   conversation.").
7. **More capable, not more dependent.** The guide helps people meet each other and decide for
   themselves. It doesn't become the place relationships live (Agents all the way down).
8. **Each further use is its own yes.** A story, a post, a recording, a library case or a match each
   ask again, even when the ring would allow it.

## 1. The guided conversation

One shape is used for many purposes:

| Use | Who talks | The guide asks about | What it leaves |
|---|---|---|---|
| **Arriving** (a new member, `invite-member`) | The person with their guide, or with a member | Why here, what you're working on, what you hope for | The first view |
| **Before a gathering** (Coherence Conversations Event, a workshop's brief) | Two participants, or a participant with their guide | Intent, what you need, what you offer, who you'd like to meet | A view, and suggested introductions |
| **Introduction** | Two people a match suggested | What each is working on; what they could do together | Each person's view; to-dos if any |
| **Convergence** (a workshop, a questionnaire's summary) | The group, after one-to-ones | Where we agree; where we differ | The map |
| **Dialogue** (a disagreement) | The people in it | What happened, what matters, what you could live with | A private view, then an agreement |
| **Check-in or retrospective** (`check-in`, "What we'd do differently") | One person, or the group | What you did, what you learned, what you'd change | A view; lessons for the project |
| **Looking back** (a chapter, the State of the Nation) | Each person, then the group | What this year meant to you | Views that the story draws on, with permission |

The shape is the same each time:

1. **Invite.** The invitation says why the person is asked, what will be kept, who will see what, and
   how an agent is involved. The Coherence Conversations page lists the same points ("What hosts will
   see", "How they can opt out or correct information"). It is a draft until the sender approves it.
2. **Prepare.** Each person's guide helps them think beforehand, from their own picture only.
3. **Converse.** People talk to people. A guide may facilitate (the workshop page), take notes for one
   person ("with me"), or stay out.
4. **Read back.** For each person, separately: "Here's what I'd keep from this about you." For each
   item they choose a ring, edit it or drop it.
5. **Hand on.** What was ringed to the circle or project goes to the project's records through
   `holon`. The rest stays on the person's computer.

## 2. The view

A **view** is what one person approved from one conversation. It is in their words, and each item
carries its ring.

| Part | For example |
|---|---|
| **Cares about** | "Patients falling through the gap after discharge" |
| **Working on** | "A pilot with two wards in the spring" |
| **Why here** | "To find someone who knows hospital data" |
| **Needs** | "Help with the funding application" |
| **Offers** | "Ten years of ward nursing; introductions to the nursing union" |
| **Questions held** | "Will the hospital share its discharge data?" |
| **Would like to meet** | "Someone who has run a pilot inside the NHS" |
| **Learned** | "I need agreements written down" |
| **Committed to** | Recorded as a to-do, with the person as owner, the usual way |

A view never has a part for what others think of the person. A dialogue's map is the people's
shared document, not part of anyone's view.

## 3. The person's picture

A person's **picture** is all their views together, read as one: what they care about now, how that
has changed, what they still need, what they have learned.

**Two layers:**

- **Their own (ring: me).** Everything they kept, kept on their own computer under
  `.imagineering/private/picture/`, which Git never holds and the guard refuses. Their own guide reads
  it, and nobody else's agent does.
- **Shared (rings: circle, project, network, world).** What they chose to share. It goes into the
  project through `holon`, as new optional parts of the `person` record or as view records linked to
  the person (to decide when building; both are a Hard Stop). Other members, their guides and the
  project's own agent read this layer.

**Growth.** Because each item is dated, the person's guide can show them their picture over time:
"In March you were looking for funding; now you're offering it." That is for the person only, unless
they share it.

**Review and forgetting.** At a rhythm the person chooses (at a check-in, or each chapter), the guide
shows items that are getting old: "Is this still true?" The person keeps, changes or drops each one.
Dropping an item from the shared layer goes through `holon`, so the history shows it was withdrawn,
not what it said.

**Moving between projects.** A person in several projects has one picture. Each item's ring is
chosen per project. "Method travels, context stays": what they learned may travel with them; what one
project told them stays in that project.

## 4. How agents use it

| Agent | Reads | May do |
|---|---|---|
| **The person's guide** | Their whole picture, and what others shared with them | Help them prepare, remind them what they said, suggest people to meet, draft their messages for them to send |
| **The project's agent** (steward and secretary) | The shared layer of every member | Plan agendas (`plan-agenda`), suggest introductions, draw the map, keep the story |
| **Another member's guide** | Only what reached that member's rings | Tell its person about you, within those rings |
| **A host** (an event) | The shared layer of participants who allowed it | The host view: how many took part, themes, questions for the programme, suggested matches |

**Agents talk only within what's shared.** My guide may tell yours what I put in a ring you can
see, and nothing else. An exchange between agents never counts as anyone's answer, agreement or
commitment (agreement methods, "The member's agent").

**A suggestion is not a fact about you.** When an agent suggests a match or an agenda item from
someone's picture, it says why and from which item, so the person can correct it.

## 5. From many views to a shared picture

The **map** is what many views add up to, drawn only from items ringed to the group:

- **Themes:** what several people care about, with how many and in whose words (when they allowed
  their names).
- **Tensions:** where views pull in different directions, shown as plainly as the themes.
- **Matches:** needs that meet offers, and people who would like to meet people like each other.
- **Questions:** what people are holding that nobody has answered.

The map is checked before the group sees it. Each person can see how their own items were used. A
map is a document of the flow that made it (a workshop, an event, a dialogue), recorded through
`holon`.

The map is where a dialogue starts, when a tension needs more than the map can give. It is also
where a decision starts: a theme becomes a proposal in the agreement-methods journey.

## 6. Story, communications, learning, growth

Each one uses views and maps, and each one asks again before it uses them.

| Use | What it takes | The yes it needs |
|---|---|---|
| **Storytelling** | The path: the views, the map, the dialogue, how it ended | Each speaker for their own words; the circle for its own decisions (keeping the story) |
| **Communications** | A telling for an outside reader, in the project's voice ([project voice](2026-12-16-project-voice.md)) | Each person named or quoted, every time; the author sends it |
| **Recordings** (IRIS) | A consented recording of a conversation | Every participant and the host, for each place it goes |
| **Learning, in the project** | Lessons ringed to the project: "What we'd do differently", patterns across dialogues | The people who said them; the pattern is reported without names |
| **Learning, across projects** | A practice case in the [library](../library/README.md) | The team, without names or private details |
| **Growth** | A person's own picture over time | Only the person; it is theirs |

A dialogue's outcome can become a story, but only the agreement and what each person chose to tell,
never the private views.

## 7. Where the dialogue fits

With this in place, the dialogue process becomes a guided conversation with stricter rules:

- Its views default to the ring **me**, and nothing from it widens without a fresh yes.
- Its readback asks one more question: "Is there anything you learned here that you'd like to
  keep?" Only that, in the person's words, joins their picture.
- Its map belongs to the people in it, not to the project.
- Nothing from a dialogue ever feeds a match, a host view or an agent's suggestion about anyone.

The dialogue proposal's "Where private things live" uses the same private folder as the picture.

## 8. The plugin and Coherence Conversations

The plugin is for small teams that keep their records in Git. Coherence Conversations is a hosted
product for gatherings of hundreds. They should share the **model** (conversation, readback, view,
ring, picture, map) so that a person's view from an event can come home to their own picture, and a
team's map can be taken to an event. They don't need to share code.

## Hard Stops this touches

- **Who writes project data.** Views, maps and the shared layer of a picture are written only through
  `holon`. Nothing here writes the data files by hand.
- **The data format.** New optional parts of `person`, or a new `view` type, and a ring on each item.
  Keeping the story needs the same ring field, so they should be designed together.
- **Personal settings.** A new private folder on each person's computer, kept out of Git.
- **The sensitive-information guard.** It must refuse the private folder.
- **What sync puts into projects.** New skills and journey steps, and the `.gitignore` line.
- **Messages for someone.** Invitations and introductions are drafts until the sender approves them.

## Open questions

- [OPEN QUESTION: Are views their own type, or parts of the `person` record? Their own type keeps the
  history and the source of each item. The person record keeps the shared layer easy to read. Proposed:
  a `view` type, with the person page showing the latest of each.]
- [OPEN QUESTION: Is the private folder per project or per person? A person's picture spans projects,
  so a per-person folder outside any project (beside the guide) fits better, but the plugin has no
  such place yet.]
- [OPEN QUESTION: How warm can a guide be? Agents all the way down leaves this open: it wants guides
  warmer than AudaxOS allows, without claiming feelings or flattering. The readback is where this
  shows most.]
- [OPEN QUESTION: Should a host see anything person by person, or only the map? Proposed: only the
  map, unless a participant ringed an item to the host by name.]
- [OPEN QUESTION: How often should review come round? Proposed: the person chooses, with a default of
  once a chapter.]
- [OPEN QUESTION: Where should this be tested first? Proposed: a single team, on arriving members and
  one workshop, before any event or dialogue uses it.]
- [ASSUMPTION: People will do readbacks if they are short. If they become a click-through chore, the
  rings mean nothing. Keeping the story's `ring-chosen` measure would show it.]

## Not in this spec

- Building Coherence Conversations itself, or IRIS.
- Any scoring, ranking or rating of people.
- Inferring anything about a person from what others said about them.
- Sending or publishing anything automatically.
- Changing the plugin. This is a proposal, to be taken up here when agreed.

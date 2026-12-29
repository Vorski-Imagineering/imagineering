# Proposal: one shared picture of a collaboration

*Status: proposed. Nothing here is built. Written 29 December 2026 by Claude at Victor's request, against the
plugin at commit `10c012c`. This is the high-level idea. How it is stored and built comes in a design of its own.*

## What it is

One picture of a collaboration that every person and every agent in the team works from: what we want, what we
promised each other, what we decided, and how it is going. Its purpose is that the team learns.

It answers six questions, each time with its source:

1. Who is waiting on me?
2. What have I promised?
3. What have others promised me?
4. What do we want?
5. What is late?
6. What don't we know?

## An example

*An invented film club: Ana, Ben, Carla, and an agent called Pip.*

Ana says in a meeting that she will send Ben the list of films. Pip notes it as *heard*. Later Pip asks her: "The
film list for Ben, by Friday?" Ana says: "By Sunday." Now it is *promised*, for Sunday. Ben remembers Friday. The
picture shows both days until the two have talked.

A week later, on Monday 18 January, Ana asks the six questions:

| Question | The answer |
|---|---|
| Who is waiting on me? | Ben, for the film list. Carla, for a yes to a new day for the poster, and for an answer about a children's film |
| What have I promised? | The film list, to Ben |
| What have others promised me? | Carla: a first poster by the 20th. She asks for the 25th |
| What do we want? | An evening in June that people still talk about the next day |
| What is late? | The film list. And the town hall's permission for the square, which Ben is looking after |
| What don't we know? | Among other things, which day the list was due: Ben heard Friday, Ana meant Sunday |

Whatever we build should give these answers from the same records.

## What is in it

A team takes the pieces it needs. Goals, commitments and decisions are a good beginning.

| | Piece | What it says | At the film club |
|---|---|---|---|
| **What we want** | Purpose | Why we exist | To show films in the open air that people talk about the next day |
| | Strategy | What is in our way, how we mean to get past it, what we give up | One special evening in June, and none in winter |
| | Hypothesis | What has to be true for that to work, written so that it can turn out false | Neighbours come for the evening, and not for a famous film |
| | Quest | A push towards one outcome, for a stretch of time, carried by one actor | The evening in June. Carla carries it |
| **What we promise** | Invitation | "Would you?" It can be accepted, declined or changed | Carla asks Ana for a short film for children |
| | Offer | "I could." | Ben could ask the café about soup |
| | Commitment | Who promised what to whom, by when | Ana owes Ben the list of films |
| | Mission | A part of a quest that one actor takes on | Ben takes on the square: permission, projector, chairs |
| **What we agree and know** | Agreement | Terms that several actors have accepted | Whoever pays for something is paid back first |
| | Decision | A choice, why, and what would reopen it | Five short films, not one long one |
| | How a group decides | Who decides what, in which way, and what silence means | Ana decides on films. About money, all three |
| | Ground rule | What is allowed or expected, until a day when we look again | Pip may write to us, and not to the town hall |
| | Fact | What is so, whether we agree or not. It needs evidence, and not a yes | The square has no power socket |
| | Perspective | How one actor sees something, kept as theirs | Ben finds the screen too small |
| **What there is between us** | Relationship | What two actors expect of each other and rely on | Ana tells Ben early when something slips. Ben doesn't ask twice |
| | Contribution | What an actor gave, and to what | Ben gave two evenings to repair the projector |
| | Acknowledgement | That somebody has seen what was addressed to them | Ana has heard that the poster may come later |
| **How it moves** | Journey | The steps that things of one kind go through | Asked, seen, yes, delivered |
| | Flow | One thing on its way along a journey | The film list stands at *yes* |

## The rules

1. **Only your own yes binds you.** Nobody promises in another's name, and the tool checks it.
2. **Every entry says where it comes from,** as a decision here already does.
3. **As much as possible is worked out:** whose turn it is, what is late, how sure we are. Nobody fills in labels.
4. **Two memories stand side by side.** An agent never quietly picks one.
5. **What is new replaces what was,** and the old stays readable.
6. **It is about the work, never about the person.** No rankings, and no watching who is busy.

## It is not a memory

A memory is what one person or one agent keeps for themself. The shared picture is what the team holds as so now.
Nothing goes from a memory into the picture without a yes from the person it binds.

## What Imagineering has, and what would be new

| Has today | New |
|---|---|
| Decisions, and what replaced them | Commitments: who owes what to whom, by when, and the yes |
| To-dos with an owner | Who is waiting for it |
| Flows that know whose turn it is | The same for commitments |
| Free text about what the project is for | Goals as records that a commitment can serve |
| A log of every change | A yes that the tool knows is that person's own |

## In which order

1. This design, with the film club as the example.
2. Commitments with a real yes, used in one team for a few weeks.
3. The six questions, on the dashboard and in the chat.
4. The rest, only where a team asks for it.

## Open

- **How does the tool know that a yes is somebody's own?** Today it takes the name it is given.
- **Do people keep answering** once the first weeks are over?
- **What about work that nobody waits for?** Here it would not appear, but teams use to-dos for it today.
- **Private words can't be kept in a project:** Git keeps everything. They need a place of their own.

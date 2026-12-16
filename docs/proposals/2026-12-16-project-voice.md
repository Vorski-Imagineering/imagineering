# Every project has a voice

*Proposal, 16 December 2026, at Victor Vorski's request. Built from the voice guide and prompts one team wrote
by hand on 16 December, which showed that every repository would need the same structure and wiring.*

## The problem

A team that writes for the outside world (articles, reports, one-pagers, social posts, a State of the Nation)
needs every assistant to sound the same and tell the same story. Done by hand, that is a voice guide, a base
prompt, one prompt per format, a section in `AGENTS.md` pointing to them, and edits to every journey that
writes. Each repository would repeat that work, and the shared parts (the rules that keep prose clear and
free of machine-made habits) would drift apart.

## The design

The plugin supplies the structure, the defaults and the wiring; the project supplies who it is.

| Prompt | Owned by | Holds |
|---|---|---|
| `voice` | the project, from a plugin template | who we are, who we serve, what we are and are not, our story this year, how we sound (with before and after), craft, our authors, words we use and avoid, a checklist |
| `writing` | the plugin | the load order, how to write, the sentence and paragraph rules, the hand-over |
| `writing-article`, `writing-report-section`, `writing-one-pager`, `writing-social-post` | the plugin | the shape of each format |

All six are shared prompts: sync copies each into `.imagineering/project/prompts/` when the project has none,
`holon prompt <name>` prints it, and `doctor` says when the plugin's is newer, taken only on the person's yes.
No code changed for this; the existing prompt mechanics carry it.

**The voice is a template until it is filled.** Its front matter says `status: template`. Every writing prompt
reads the voice first; while it is the template, it writes from the plugin's defaults and offers once to build
the voice. The `create-voice` skill (modelled on `create-theme`) reads the project's website, published writing
and vision documents, drafts every section, shows the voice and three sample paragraphs, and records it on the
person's yes as a document. It writes the voice without the `from plugin:` line, so the filled voice is the
project's own: `doctor` never flags it and `prompt voice --update` refuses without `--force`.

**The rules stay in the plugin.** The sentence and paragraph rules (cause-to-effect chain, each paragraph
ending on a point, no redefinitions, no pseudo-profound fragments, no rhetorical parallelism, no fragment
questions, no signposting, no "most X can't Y", concrete over abstract, no noun stacks, no vague quantifiers,
stay in the argument) live in `writing`, so an improvement reaches every project. A project's voice adds only
what it does differently.

**Load order:** voice, then `writing`, then the format or channel prompt. The more specific wins: the format
over `writing`, and the voice over both on who we are, the story and the words.

## Wiring

- `build-in-public`, `linkedin-article`, `team-update` and `team-emails` open their assistant part with "the
  project's voice first". `team-emails` keeps its own tone and shape ahead of the voice; the voice's words and
  story still apply.
- The State of the Nation skill and its prompts load the voice, `writing` and `writing-report-section` before
  report v1 and in the editorial workshop.
- The Imagineering block of `AGENTS.md` lists the new prompts and has a "Writing for the project" paragraph,
  which also covers a project's own journeys that write (a weekly article), so they need no edits of their own.
- **`CLAUDE.md` is a link to `AGENTS.md`** (#69, built separately), so Claude Code reads the same block.

## Choices to confirm

1. **Where the voice lives.** In `.imagineering/project/prompts/voice.md`, like every shared prompt, and
   recorded as a document so it shows on the Documents page. A team that wants it beside its other documents
   can keep a pointer there; the alternative (the prompt pointing into `Documents/`) would make the voice
   invisible to `holon prompt` and to `doctor`.
2. **The template is a shared prompt.** While untouched, a newer template is offered by `doctor` like any prompt.
   Once filled, it is never touched.
3. **Hard Stop:** this changes what sync puts into projects (six new prompts, four changed ones, the `AGENTS.md`
   block). It needs a yes before it is merged.

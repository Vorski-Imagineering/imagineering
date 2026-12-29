# Imagineering history

Releases are named the way gogogo names them: version `1.0.<build>`, where the build is the number
of commits on `main` up to that release, and people see it as `<build> · <sha7>`. Nothing is bumped
by hand except the major number (`[release] major` in `.agents/dev-process.md`). A project's
`.imagineering/release.json` says which release it needs; `holon.py version` shows it next to the
installed plugin's.

This page records what changed for projects, newest first. Entries are dated rather than numbered:
the build of a change is only known once it is on `main`. Each migration names its id and the schema
change it makes, and `migrations.json` lists them in order.

## 29 December 2026: the writing prompts say what goes in and what is checked, not how to write

- `writing` no longer carries the page of rules about sentences and paragraphs of 16 December. Blind readers preferred
  drafts written without them. It now says what has to be there before a draft (the author's own words, whole), and what
  is checked after it: facts, lost doubts, and every sentence the author never said, listed as *Is this yours? Yes or no*.
  Five drafts under these prompts against five under the old ones, six blind readers (agents): 28 to 2 as readers, 27 to 3
  for the author's voice.
- `writing-article` and `writing-social-post` keep their length and what must be in a text, and drop the fixed shape.
- `voice`, `create-voice`, the channel prompts and the State of the Nation prompts say the same.
- Projects need no sync: prompts are read from the plugin. A project that wants rules of style writes them in its voice.

## 29 December 2026: review an idea through five lenses

- New skill `idea-lens-review`: persona, jobs to be done, journey, lean validation and go to market,
  ending with the riskiest assumption and the next cheapest experiment.

## 28 December 2026: the ChatGPT export works with ChatGPT's current page

- `export-chatgpt-as-markdown` found no messages: ChatGPT had changed its page. It now finds them again, scrolls
  the whole conversation itself, and checks the number of messages it saved against what the page holds.
- Each reply now ends with the links behind its citation chips.
- Projects need no sync: the skill runs from the plugin.

## 28 December 2026: the commit guard reads a link that replaces a file, and a file that replaces a submodule (#157)

- When an ordinary file in the project is replaced by a symbolic link, the guard now checks the link's target and
  its name, like any new link. When a submodule is replaced by an ordinary file, it checks the whole new file and
  its name, like any new file. Before, it read neither, so a password or an email address in one was committed
  without a word.
- Nothing the guard refused before passes now. A clean link or file still commits without a message, unless its
  name marks it as holding secrets or settings (such as `.env`), or a converter or diff program set in
  `.gitattributes` fails on it. Both already stop a new link or file.
- Projects need no sync: the guard runs from the plugin.

## 26 December 2026: the commit guard reads a file that replaces a symbolic link (#153)

- When a link in the project (a symbolic link) is replaced by an ordinary file, the guard now checks the whole
  new file, and its name, like any new file. Before, it never read it, so a password or an email address in it
  was committed without a word.
- Nothing the guard refused before passes now. A clean file still replaces a link without a message.
  Only when a converter or diff program set in `.gitattributes` fails on it does the commit stop, as it already
  does for a new file.
- Projects need no sync: the guard runs from the plugin.

## 23 December 2026: commands stay quick in a project with a big single-file dashboard (#149)

- A command that changed nothing `Dashboard (single file).html` is made from leaves the file alone. Before, it
  was built again after every command, and written again each minute. The time in its grey line now says when
  the project (or the plugin) last changed there.
- When the documents' text is over the app preview's 512 KB, finding how much of it fits takes a few short
  tries instead of up to nine full ones. What is left out, in which order, and the notes are as before.
- Projects need no sync: the file is written from the plugin. The first command after the update writes it once.

## 23 December 2026: the commit guard reads what is really being committed (#144)

- Four ways an added line could be hidden from the guard are closed: after an added line starting with `++ `,
  behind a person's own external diff program (`diff.external`), in a text file marked `-diff` or `binary` in
  `.gitattributes`, and behind a converter (`textconv`) that leaves lines out.
- A text file marked that way, such as a minified library or a lock file, can now be refused like any other. If
  what it holds isn't sensitive, add a line to `.imagineering/guard-allow.txt`, as the refusal says.
- Real binary files (a picture, a PDF) commit as before, and what a converter shows is still checked too.
- Projects need no sync: the guard runs from the plugin.

## 23 December 2026: asking someone again on a flow's step owes their part again (#148)

- `holon step <run> <step> --ask <people>` now asks everyone it names, also someone who already gave: they
  owe their part again and the step waits for them. Before, they were skipped, so a reopened step waited on
  nobody and finished itself at the next answer. Name only the people you are asking now. With `--band
  finished` or `--band "not started"` nobody is asked again.
- The step stays open until each person asked again has given, also where one answer is normally enough.
  `--band finished` still closes it, and a later give from someone else leaves it closed.
- On a finished flow, asking someone again needs `--band active` (or `waiting`), which reopens the flow;
  without it the command is refused and nothing changes.
- What they gave before is kept: it stays on their part until they give anew, and the whole earlier part is in
  the log entry for the reopening. A new part starts with no due date unless `--due` gives one, and with no
  note unless they give one, so an earlier "endorsed" never counts for a changed report.
- `holon set <run id> responsible=<person>` leaves a part someone was asked to give again with that person,
  and says it is still owed. The advice it prints says that `--ask` asks the new lead again if they already
  gave.
- No data changes, and projects need no sync.

## 19 December 2026: the commit guard reads every added line and file name right (#123)

- Text after a form feed, vertical tab, a lone carriage return or a Unicode line or paragraph separator in
  an added line is now scanned; before, it was skipped, so a secret written there could be committed. Every
  finding on such a line is reported at the line's own number.
- An allow line in `.imagineering/guard-allow.txt` now matches a file's real name when the name has a space,
  a quote, a backslash or an accent, and when a person's Git sets `diff.mnemonicPrefix` or `diff.noprefix`.
  The refusal names such files plainly, and the hint for a vendored library no longer ends in `\t?`. An
  allow line copied from the old hint for a name with a space still matches; one copied for a name with a
  quote (the `^"b/…"` form) no longer does: write the plain name, as the refusal now shows it.
- Nothing else the guard refuses changed. Projects need no sync: the guard runs from the plugin.

## 19 December 2026: `changes --since` and `find --since` compare a time as a moment (#119)

- `holon changes --since` and `holon find --since` given a time with its offset (2026-12-08T21:00:00+00:00)
  now compare moments, so an action logged at 22:00+02:00 (20:00 UTC) is no longer counted as after 21:00
  UTC. A time with no offset is read in this computer's zone. A plain date keeps its meaning, from that day
  on as each writer's clock showed it. Read-only; no data changes and no sync is needed for pages.

## 19 December 2026: an organisation's folder made into a project, five follow-ups

Skill text only (new-repo's *An existing folder that holds other repositories*, and publish-dashboard);
projects need no sync.

- A `.gitignore` already in the folder keeps its lines **above** the allow-list, so the allow-list wins: the
  folder's own `*.html` no longer hides `Dashboard.html`, nor its own `!` line lets a checkout back in. It is
  no longer among the existing files that stop the run.
- The let-back-in folders (`Research/` and the rest) and any folder the person names are searched for
  checkouts with no depth limit, and before the first commit `git diff --cached --summary` must show no
  `160000` line (a repository staged as a link); that replaces the `git status --short` check.
- An existing `.claude/` folder's entries, other than `settings.local.json` and `worktrees/`, are listed in
  the plan; one the person does not name is kept out of Git with a `/.claude/<name>` line.
- A checkout is left out only for having no `origin` (local only); one hosted outside GitHub is kept, and
  the plan says the same.
- publish-dashboard checks that Git does not ignore `functions/_middleware.js` before committing it, and adds
  `!/functions/` to the project's own `.gitignore` lines when it does.

## 19 December 2026: the State of the Nation report shows the year in numbers

- New read-only command `holon year-stats [--year YYYY] [--repo PATH ...] [--milestone YYYY-MM-DD:label ...]
  [--chart FILE] [--json]`: changes per ISO week (commits by author date, merges left out) from the Git
  history of the project and each sub-project checked out here as a repository of its own, and the year's
  documents, meeting notes and finished flows, each with its source. A sub-project that is not checked out
  is named as "not counted". `--chart` writes the report's activity chart: inline SVG bars stacked by source
  in the theme's colours (four sources in their own colours, a fifth and later summed as "other"), a tooltip per bar, milestone
  pins, a legend, and the numbers behind it in a folded, web-only table. It refuses a chart file inside
  `.imagineering/`.
- The report template's section 2 has four to six number tiles (`class="stat"`, `data-stat`), a line where
  the chart is pasted, and a `stats:` comment naming each tile's source; the page and its print stylesheet
  style them, and the report still prints on two pages. Existing reports already copied into projects are
  unchanged.
- `holon publish-check` has a new check, `stats`, in draft and full mode: a tile with no source in the
  page's `stats:` comment fails it, by name.
- The researcher prompt, the baseline (a new `## Year in numbers` section), the agent prompt and synthesiser
  pass 3 use the counts: exact numbers told as achievements, never rounded; counts that read as unfinished
  business stay in the baseline. "No KPIs" now says that counts of what was done, with their sources, are not
  KPIs; targets still are.
- Projects get it with their next plugin update; reports copied from the template after that carry the block.

## 19 December 2026: the dashboard has an Overview page

- A new standard page, **Overview**, sits in the menu straight after Home (Help follows it and still never
  folds into More). It shows what the project is, in six parts: Vision, Values, Goals, People, Customers and
  How we communicate. Five come from one ordinary document, `<documents folder>/overview.md`, found by that
  file and formatted like any document; People lists everyone recorded in the project, with their role and
  organisation. A part nobody has written says "Not written yet" and to ask the assistant to fill in the
  overview. Headings the team adds beyond the six are shown after them. Home is unchanged.
- A new skill, `overview`, drafts the parts from the project's documents and voice, shows them, and saves the
  document and records it (`holon add artifact`) only on the person's yes; later it changes only the parts the
  person approves.
- Existing projects get the page and the menu link when they update from the plugin (sync). A project that
  already made its own page named `overview.html` keeps it; the doctor says the standard one isn't built.
## 19 December 2026: a missing address is looked for in the sender's sent mail

- **One rule for a missing address**, in the `settings` skill (*When an address is missing*): the address list on
  this computer first; then, when a mail tool for the sender's own mail is already connected, their sent mail to
  that member, shown with the subject and date of the message each address came from; kept in the address list
  only on the sender's yes; and only then the sender is asked, once. Nothing found in the mail is written into the
  repository, and an assistant serving several people (a Who command set) never searches mail.
  `remind`, `invite-member` and the State of the Nation invitation follow it; before, `remind` asked
  the sender straight away and the invitation said nothing about addresses.
- **"Show my contacts"** lists this computer's address list.
- **The State of the Nation invitation** fills its dates itself: the answers-by date from the flow's deadline, the
  other days from the suggested calendar counted from it. The lead is asked only for what the flow does not give
  (no deadline set, the workshop's time), and can still change them.
- No data-format change; projects get this with their next plugin update.

## 19 December 2026: create-theme shows the theme from disk, in the pane and in your browser

- `create-theme` step 5 now refreshes the single-file Dashboard (`build-pages`), looks at it in the app's
  browser pane at three widths (phone, the pane, a wide window) and reads its top line for pictures left
  out, and opens `theme-preview.html` in the person's own web browser, never in the pane, where it shows
  only the "can't read the project's files" banner. It never starts a web server to preview the theme.
- Skill text only; projects get it with their next plugin update, no sync needed.

## 19 December 2026: each closing workshop gets a celebration made for it

- A closing or celebratory workshop's last slide now plays a celebration made for that workshop: points
  gather into its logo, turn once, then burst into a motif from its subject behind "Congratulations", with
  the words held back until the burst. `plan-workshop` builds it at the page stage from two new workshop
  templates: `celebrate-engine.js`, the shared engine (a plain 2D canvas, no library, nothing from the
  network, so it works opened as a file), copied beside the page unchanged, and `celebrate.js`, a few lines
  of choices (the logo, the colours, the motif: `spiral`, `orbits` or a settle function of its own). It says
  in one line what it chose.
- Reduced motion shows one still picture of the settled motif and the words at once. A logo the browser
  will not let the page read gives a ring of points, never a blank slide. `?cele-t=<seconds>` freezes it for
  screenshots.
- The walkthrough now checks the celebration playing live, arriving by the right arrow from the slide
  before, and again after going back; frozen `?cele-t` frames are for screenshots only.
- This replaces "a short burst of confetti; a project may add its own animation" in `run-workshop`, the
  workshop kinds and both workshop templates. A page with no celebration of its own still fires the default
  confetti. Nothing in `pages/` changed and projects need no sync; existing workshop pages keep their own
  scripts.

## 19 December 2026: check the release before copying prompts in from another project

- **Project instructions (`AGENTS.md`):** the **Shared prompts** paragraph now says that before copying prompts,
  skills or templates in from another project, the assistant runs `holon version`; if the project is behind the
  installed plugin, it offers the upgrade first, then checks whether the plugin already carries the work before
  copying anything. Projects get it in their `AGENTS.md` on their next `sync` (or `upgrade`); no data-format
  change.

## 19 December 2026: State of the Nation report v1 is written from the members' own words

- Report v1 is now written from each member's own answers (and, in the workshop's break, from the answers
  log and a word-for-word transcript of the day), with the theme map as the checklist of what to cover and how
  much weight it gets. Before, it was written from the themes, a summary of a summary, and came out flat, with
  the team's strongest lines missing.
- "Quote nobody" is gone: the report quotes two to five members by name, a short line each, marked
  `<q data-by="<person id>">…</q>`. `holon publish-check` lets a member's own sentence through only inside a
  quote marked with them; the same words anywhere else, under someone else's name, or from the exploration
  notes are still caught.
- The synthesiser writes two drafts with different shapes (along the five questions, and a call-to-action
  arc); the lead picks one before anything is recorded, and only that one is kept.
- `run-workshop` keeps `<page>-transcript.md` beside the page from the first recording, word for word, and
  commits it with the page. It is the team's material and is never published.
- No data-format change and no sync needed: prompts, skills and templates are read from the installed plugin.

## 19 December 2026: assistants are told how to write time reports

- **Project instructions (`AGENTS.md`):** a new **Time and activities** paragraph says activities are evidence,
  never hours; a time report is one person's whole day; every write names who and what wrote it (`--by`, `--via`,
  `--by-what`, `--asked-by`, `--writer-version`); never add up `hours` from the files, since a corrected day holds
  two reports, but take every figure from `holon time current`, `time totals` or `time export`; and commit and
  push a time report as soon as it is written. **Committing** now names time reports as the exception to pushing
  after a larger piece of work. Projects get it in their `AGENTS.md` on their next `sync` (or `upgrade`); no
  data-format change.

## 19 December 2026: what waits on you in sub-projects shows on the parent's pages

- A parent project's Home now lists, under "Waiting on you", an "In sub-projects" part: each open flow step
  owed by you in a sub-project checked out on this computer, with the sub-project's name linking to its own
  dashboard, and a line saying when the sub-projects were last looked at. The count includes them. The
  Sub-projects page's card says "<n> waiting on you". You are matched in each sub-project the way
  `holon.py waiting --sub-projects` does it (GitHub username, then id, then name).
- The viewer's `sub-projects.js` (never committed) carries each Imagineering sub-project's people and what
  waits in it. It is rewritten when the parent changes, not when a sub-project does.
- Projects need to sync to get the new pages.

## 19 December 2026: a change of lead moves the lead's own steps

- `holon set <run id> responsible=<person>` now moves the lead's own steps that are not yet given (those the journey gives to the starter, such as research's "Approve the plan") to the new lead, in the same save and log entry, and says so: `Moved to Ana: Approve the plan.` Parts already given stay as they were, and a new lead who was already asked keeps one part, not two. A step the old lead still owes because someone asked them by name is listed, not moved: `Still owed by Victor: …`. An unknown new lead is refused.
- `plan-research` gives the approval for the person the step is owed to, read from the flow's status, not for the starter.
- No data-format change; projects get this with their next plugin update.

## 19 December 2026: research hands in its summary without a refusal; the guard check shows its input

- **`do-research`:** "Bring it together" now closes the research step, opens "Bring it together", records the
  summary and then gives it. Before, it gave the summary to a step that had never been opened, and the tool
  refused it ("hasn't started yet").
- **The text check (`guard scan-text`):** every skill and prompt that asks for it now shows how to feed it,
  `… guard scan-text < <file>` or `echo "<text>" | … guard scan-text`: it reads text on stdin and takes no file
  names, so passing a file name failed. `do-research`, `look-back`, `answer-questionnaire`, `handover` and the build-in-public,
  LinkedIn article and transcript summary prompts changed. What the guard checks is unchanged. Projects get it
  with their next plugin update.

## 19 December 2026: a folder that holds repositories can become their parent project

- `new-repo` now makes an existing folder that already holds checked-out repositories (an organisation's
  folder, say) into a project of its own, as their parent. Before, it stopped because the folder existed and was
  not empty, and the repository, its link to GitHub and an ignore list had to be made by hand. It makes the
  repository on GitHub without cloning, starts Git in the folder, writes an allow-list `.gitignore` before
  `init` (everything at the top of the folder is ignored except the project's own files and any the person
  names), lists each checkout found as a sub-project (leaving out extra worktrees, local-only repositories and
  second copies, and saying why), and checks no checkout is staged before the first commit. A repository cloned
  into the folder later stays out of Git. `start-project`'s "A new project" points to it for this case.
- No data-format change and no sync needed: skills are read from the installed plugin.

## 19 December 2026: `give` says when it finishes a step

- `holon give` now says when the part it records finishes a step, and where the flow moved: `step "Everyone answers" finished; the flow moved to "Bring the answers together" (open: anyone can do this)`, `no step is left` when it was the last, or `the flow stays finished` for a flow already finished (parked, dropped, grown). Before, it printed only the next step's state, so a step could finish and the flow move on without a word.
- A step reopened with `holon step <run> <step> --band active` (or `waiting`) and no `--state` now has its state text worked out again from who still owes a part, instead of still reading "done". With `--band finished` and no `--state` it reads "done". A given `--state` always wins.
- my-part tells the person whenever their part finished a step, in the tool's words.
- No data-format change; projects get this with their next plugin update, with no sync needed.

## 19 December 2026: doc-page keeps hand-made diagrams; saved web pages get a pointer

- **`doc-page`:** a line `<!-- figure: <name> -->` in the Markdown is filled from
  `<document>.figures/<name>.svg` (or `.html`) beside the document, so a diagram or custom gallery is a source the
  build reads and survives every rebuild, with no `--force`. A slot with no file, or with two, stops the build
  and names the file it expected. `place` in `<document>.page.json` may now be a list of place blocks, each in
  its own section, and a block with `"slot"` goes at a `<!-- place: <name> -->` line instead of the top of its
  section; one object works as before. The skill now puts diagrams in figure files rather than in the page.
- **The commit check:** when it refuses a saved web page (`.html`, `.htm`), the refusal adds a line saying to
  keep a text copy with the contact details taken out and the original in a folder Git ignores. What it refuses
  is unchanged. `do-research` says how to keep a page as a source that way, with the original in an
  `originals/` folder the project's `.gitignore` lists. Projects get both with their next plugin update.

## 19 December 2026: activities can say how each person answered the invitation

- An activity may now carry `attendees`, a list of `{"id": <person>, "response": <word>}` saying how some or
  all of its people answered a meeting's invitation: `accepted`, `tentative`, `declined` or `unanswered`.
  Every `id` must be one of the activity's own `who`, once; a person with no entry means the answer is not
  known. `holon activity add` takes `--attendee <person>=<word>` (repeat it for each), and
  `holon activity list` shows the answers after the people. The same checks run in `holon check`.
- The field is optional: existing activities stay valid and need no migration (`migrations.json` is
  unchanged). A teammate on an older plugin sees "fields an activity doesn't have: attendees" from
  `holon check` until they update the plugin. Their tools keep the field when they rewrite a month's file,
  but move it to the end of each record, so `holon check` on either side may also report that file as "not
  in holon.py layout"; once everyone has updated, `holon check --fix` puts it back.
- Capture jobs should send attendees in a stable order, so capturing a meeting again with the same answers
  stays "unchanged" rather than counting as an update.

## 19 December 2026: a finished flow stays finished

- A finished flow (a seed parked, dropped or grown into its own project, an idea decided) now stays finished
  when someone later gives a part or steps one of its steps: its outcome ("parked: …", "grew into …") is kept.
  Before, a later `give` or `step` on a flow finished part-way reopened it and replaced its outcome with the
  step's state. Only `holon step <run> <step> --band active` (or `waiting`) brings a finished flow back, as
  develop-seed does; `set band=…` still sets the band directly.
- develop-seed's Share example now puts each share on its own line of the concept's body.
- No data-format change; projects get this with their next plugin update, with no sync needed (the tools are
  read from the installed plugin).

## 19 December 2026: the commit refusal names vendored libraries

- When the pre-commit sensitive-information check refuses a file that looks like a vendored or minified
  library (a `.min.js`, `.min.mjs` or `.min.css` file; a file under a `vendor`, `vendored`, `third_party`,
  `third-party`, `node_modules` or `*_assets` folder; or a finding on a line over 1000 characters long), the
  refusal now says so and gives the one line to paste into `.imagineering/guard-allow.txt` to skip that file
  only (`^<path>$`), so everything else is still scanned. A file refused by its name (`.env`, keys, settings)
  never gets the line. What is refused is unchanged. Projects get it with their next plugin update.

## 19 December 2026: the action log merges in time order across timezones

- When Git merges two people's action logs, the actions are now ordered by the moment they happened,
  whatever timezone wrote them. Before, the times were compared as text, so an action written at
  22:00+02:00 (20:00 UTC) came after one written at 21:30+00:00, and the Activity page and the home
  page's latest action could show them out of order. Two actions at the same moment written with
  different offsets keep one fixed order on every machine; a time that cannot be read sorts by its
  text, as before.
- Times are never rewritten: the pages still show each time as it was written, with its own offset.
- Projects get this with their next plugin update; no sync is needed, since the merge driver runs the
  plugin's own code.

## 19 December 2026: the unrecorded-files check on a Mac

- The unrecorded-files check (session start, `holon doctor`) now finds records whose folder name differs only in
  capitals on a Mac: a record for `research/…` covers a folder the defaults call `Research`, and its messages
  name the folder as it is spelled on disk. On a file system that tells capitals apart, matching stays exact.

## 18 December 2026: idea threads

- A new flow, **Idea** (`processes/idea/`), keeps an idea raised in a meeting as a thread of its own: **Raise the
  idea** → **Build on it** → **Decide what it becomes**. The thread is a Markdown file, `Ideas/<slug>.md`
  (template `idea/thread.md`), recorded as a document, with each thought dated and named. An idea becomes a
  decision, a to-do, a document or another flow started from it (a seed, a questionnaire, a meeting, a
  workshop, research), or is parked.
- The `idea` skill (`/idea`) is made for meetings: open a thread, add a thought to one, list the open ones, or
  decide what one becomes. An idea raised in a meeting flow has the meeting as its parent. An idea that could
  be a project of its own grows into a **seed**.
- Meetings know about ideas: `log-meeting` offers to open or add to a thread for each idea worth keeping, the
  notes template has **Ideas raised**, `plan-agenda` looks at open threads, and a summary's ideas record what
  others added. A meeting may now lead to an idea flow. No data-format change.

## 18 December 2026: key points, not every yes; workshops of 30, 45, 60 or 90 minutes; and a review of each workshop

Learned from the Spatial Futures marketing workshop and Victor's review of it: the readback's "Agreed" card
was every step both members said yes to, so a tagline one person announced, bundled into one proposal with
the promise line, came out as a key decision and led the email; it was built in three minutes at the end; a
90-minute plan of eight subjects ran to two hours; slides called "Promise" were heard as a legal obligation.

- **Key points:** the readback slide (now "Key points") leads with three things clearly agreed and three
  important open questions, then the to-dos, and under "Also noted" the rest. `workshop readback` takes
  `--card agreed|open|todos|more` and `--type decision|direction|announcement|wording|question|todo`; it
  refuses a fourth key point, and an announcement or wording as a clearly agreed one. `run-workshop` builds
  it slide by slide, one claim per proposal, choosing key points from impact and from how much the members
  talked (`workshop summary` now gives words and turns per slide), and names a revision of the options as
  the decision. `write-up-workshop` leads with the key points. Replaces "each direction agreed, decision and
  to-do on its card" (17 December and before).
- **Lengths:** a workshop is 30, 45, 60 or 90 minutes (`<main data-minutes>`); each `ws-round` line starts
  with its minutes; `workshop-ready` refuses slides that add up to more; the timer turns red past a slide's
  minutes.
- **Questions members can answer:** "Does this say what you said?", "A or B?" where they aren't experts;
  slides named for what they are, in the members' words.
- **New skill `review-workshop`:** how a workshop ran, from its record (timing against plan, talk per slide,
  the key points against the two signals, documents left behind), as a review document, with each fix
  made on the person's yes, in the next design or the plugin.

## 18 December 2026: a check is everyone's yes, the assistant talks to the host on the page, and no slide shows a document the room has changed

Learned holding the Spatial Futures marketing workshop: 12 of 17 answered steps stayed "Proposed" though the
host checked them off; the assistant asked the room questions in the chat, which nobody on the call could see;
the outreach slide still showed five personas after the room chose three; and document slides spent most of
their height on the document's title band and contents.

- **A check is everyone's yes:** checking off a step with a proposal records it as agreed by everyone on the
  slide (`via: check`, logged as `agreed`); checking it back makes it proposed again.
- **`holon workshop notice <run> "<text>"`:** a note from the assistant to the host, shown on the page until the
  host clicks "Got it". `run-workshop`: the chat stays silent during the workshop; questions go on the slide.
- **Documents behind the room:** a slide whose frame shows a document older than an answer agreed for it (by
  `data-feeds`) shows "Updating from: ..." until the document is rebuilt; `workshop state` lists them under
  `stale`. The server pushes the state again whenever a file beside the page changes.
- **Documents in a frame are only their text:** a `doc-page` page shown in a frame drops its title, contents and
  footer, keeps its key facts, and takes the slide's sans type. Rerun `doc-page` on a workshop's documents to
  take it. A carried-in line cut short opens in full when clicked.

## 18 December 2026: working with personas

- **New skill `work-with-personas`** for every project: use the chosen personas to plan outreach, communications and advertising, test them in small equal batches with a keep-or-drop rule written in advance, and give AI agents prompts that keep every line's confidence mark and never invent clients, quotes or numbers. Its method (`skills/work-with-personas/method.md`, with a persona template and a test-log template) and research (`docs/research/working-with-personas.md`) come from a visualisation studio's marketing workshop. `customer-persona` now points to it once personas exist.

## 17 December 2026: a workshop flows, and the room sees its answers come back

Learned the same day, preparing the Fractal marketing workshop: a slide asked "Which gap do we go after?" over
six findings, the room's answers were kept per step but nothing brought them back on the slides after, and what
each question fed lived only in hidden comments. Victor: "We should only ask questions which meaningfully affect
what happens in following on slides or report", and "not ask humans to remember 6 things".

- **Markup:** a step names where its answer goes, `data-feeds="<later slide id> ... report"`, and the page shows
  "Feeds: <titles>" on its label line. A later slide holds `<div class="ws-carried" data-from="<slide>:<step> ...">`,
  which the page fills live with each source step's answer, agreed or proposed, under the source slide's short
  title (`data-title` on its section, else its heading), one or two lines each. It goes under the `ws-round`
  line; in document mode at the top of the `ws-doc` column, above the frame; on a question slide with tight
  steps, at the top of `ws-answers`.
- **`plan-workshop`, stage 3:** starts with a **flow map** (slide, what it takes in, what it gives out, its
  questions) before any page; a question that feeds nothing is cut; never more than three findings in front of
  the room before feedback. The "Which gap do we go after?" example is replaced. This replaces naming what a
  slide feeds in its comment.
- **`workshop-ready`, new check `flow`:** fails a question step (any but the open discussion and Read) with no
  `data-feeds` or a target that is neither a later slide nor `report`, a slide with steps after the first (but
  the brief, readback and open questions) with no `ws-carried`, and a carried-in source that is no earlier step;
  it names each slide.
- **Templates:** both workshop templates and the State of the Nation example carry the markup. The review
  slide's compact layout now applies up to 920px high, so the State of the Nation endorse slide fits 1440x900.
- `workshop-live.js`, `workshop.css` and the templates change, so projects get them on their next `sync`. No data
  migration. Existing pages fail `flow` until their steps and later slides get the markup.

## 17 December 2026: nested lists in doc-page

- **`doc-page`:** an indented list under a list item (2, 3 or 4 spaces, or a tab) is now a nested list, at any
  depth, ordered and unordered mixed. Before, it was glued onto its parent item as text ("Four. - a - b"),
  so a pack of personas and briefs read as run-on lines. Rerun `holon doc-page` on a document to remake its page.
- `.imagineering/holon` changes, so projects get it on their next `sync` or `upgrade`. No data migration.

## 17 December 2026: a workshop page is looked at only through the server

Learned the same day: preparing a workshop page, an assistant opened it by `file://` in the app's browser pane,
where the theme and scripts don't load, and then sent the served address to the lead's own browser with
`open`. The lead saw the unstyled tab in front and took the page and the server for broken.

- **`plan-workshop`, stage 4:** once the page is filled, the assistant starts `holon workshop serve <run id>`
  in the background straight away and from then on looks at the page only at the address it prints, never
  the `.html` by `file://` or in a file preview. An unstyled page in a check or screenshot means the wrong
  view, fixed before going on. When `fit` fails, the slide is looked at through the server at 1280x720.
- **`plan-workshop`, stage 5, and `run-workshop`:** the assistant shows the lead (or the host) the served
  address in its own browser pane where the app has one, closing any tab that shows the file, and the
  person's own browser only where there is no pane; it confirms what is on their screen rather than
  assuming. This replaces the walkthrough "in their own browser" (`KINDS.md`, `PROCESS.md` and the State of
  the Nation kind say the same now).
- **`workshop-ready`:** a slide that doesn't fit now says how to see it: serve the page and open the
  address with `#<slide>` in the browser pane at that size, never the file.
- The skills reach projects with the plugin update; the new `workshop-ready` message with `sync` or `upgrade`. No data migration.

## 17 December 2026: document mode for workshop slides built on a big chunk of text

From the Fractal marketing workshop, built by hand that evening. Victor: "This is a different mode for the
workshop when there is a big chunk of text."

- **`plan-workshop`, `KINDS.md`:** when the room judges a document (a proposal, personas, a brief) rather
  than gives written answers, each slide uses the review layout: the document on the left as a page made
  with `holon doc-page` from its `.md` beside the workshop page (with `#s<n>` for a section), the decide
  steps on the right with each person's Said today card under them, and the reading in the round
  instruction so the column fits 1280x720. Reading material is linked as a page, never as raw `.md`. The
  workshop template's review slide says it is also the pattern for these slides.
- **A reading slide always ends in a reflection, never a clean read-through:** every document slide asks
  for a choice or a priority taken from it ("Which gap do we go after?", "What do we carry into the next
  slides?"), never "what's wrong?" of research the room can't check. Victor: "even if they don't find
  differences, they should find priorities." The document is written for a screen: bullets, tables for
  numbers, and a line per section on how solid it is and which slide it feeds.
- **`run-workshop`:** in document mode the assistant edits the `.md`, reruns `doc-page`, and waits for the
  frame to show the change before the next slide. It carries each slide's choice into the later slides it
  feeds and reads it back there.
- **`workshop-ready`:** a frame address with a section or query (`02-promise-and-offer.html#s3`) is no longer
  reported as "isn't beside the page"; a frame that shows a raw `.md` is refused, with the `doc-page` fix.
- The skills reach projects with the plugin update; the template and `workshop-ready` with `sync` or
  `upgrade`. No data migration.

## 17 December 2026: customer personas

- **New skill `customer-persona`** for every project, moved here from the METIS specs: build customer and user
  personas for an idea (a proto-persona from the team's assumptions, a research-based one from interviews, or
  one anchored on the job to be done), name the user, buyer and gatekeeper separately, add an anti-persona,
  tag every attribute `[assumed]`, `[heard]`, `[observed]` or `[committed]`, and end with a plan to validate
  the three attributes that matter most. It saves to the project's documents folder, not an `ideas/` folder.
- No data migration.

## 17 December 2026: a workshop that decides judges prepared proposals

- **`plan-workshop`:** when a workshop must decide something (whom to sell to, an offer, a plan) and has no
  written answers to build on, the assistant researches before the day and puts a proposal on each slide,
  with options, a recommendation and how solid each is. The room strikes out, corrects and chooses; nobody
  writes from scratch in the room. Where only evidence from outside the room can settle a choice (which
  customers buy), it proposes keeping two or three options to test, and says how and when the test decides.
  The Workshop journey's Prepare step says the same.
- No data migration.

## 17 December 2026: workshop pages say what each round is, and suit a screen in a room

From a live workshop (issues 62 and 63): the room didn't know what to answer, and a person who hadn't spoken
yet looked as if they had given no answer. **Projects need to sync** to get the new design and script.

- **A round instruction on every question slide**: one line under the question, `<p class="ws-round">`, saying
  what the round is and what to do ("Your own view first, about 2 minutes each, no replies yet"). The templates
  carry it, `plan-workshop` requires it, and `workshop-ready` refuses a question slide without it, so a page
  built from an older template needs the line added.
- **Up next, then No answer**: the person whose turn it is shows "Up next" in their Said today slot; an empty
  slot reads "No answer" only once the workshop is closed.
- **Presenter mode is the default**: no menu or footer, larger text (a little larger than before, still
  fitting 1440x900 and 1280x720), one slide per screen, moved with the arrows or PgUp/PgDn. `?doc` on the
  page's address shows the record layout instead: every slide in turn, as a page.
- **"Live · updated hh:mm"** beside the live mark, so the room can see the page is current.
- Already done by the workshop server above: no reload, the place on the slide kept, written answers marked
  `Written (date)` and said ones `Said today`, gists with the full text folded, the speaking order, the seal rule.
- No data migration.

## 17 December 2026: partner emails, and no recording-service summaries in workshop write-ups

- **`team-emails` has a partner and proposal mode**: for an email that explores a collaboration. It promises
  nothing the sender didn't state, leaves terms and roles open, and has no paste-in prompt block. Every email
  draft is shown whole after each revision, and only the final email is kept in the repository.
- **`write-up-workshop` never relays a recording service's summary**; `invite-member` keeps only the final email.
- The workshop template's 5-second auto-reload (also in issue 83) was already removed by the workshop server above.
- No data migration.

## 17 December 2026: review sales material

- **New skill `review-sales-material`** for every project: review a website, landing page, deck, one-pager,
  brochure, sales email or offer for its ability to sell, and write a scored report with quoted evidence and
  the top five fixes, each rewritten in the reader's words. It reads the material as the reader sees it (the
  rendered first screen on desktop and phone, every view, and copy hidden in `llms.txt`), scores twelve
  dimensions (who it's for, their problem, emotional pull, practical benefits, what is offered, what makes it
  different, vision, proof, answering doubts and risk, next step, easy to read, saying one thing everywhere),
  quote first and score second, and caps the verdict when a gate fails. Reports name dimensions in words,
  never by number, and never invent proof. The research behind it is `docs/research/reviewing-sales-communication.md`.
- No data migration.

## 17 December 2026: the workshop server, and one design for every workshop page

In The Coherence Company's State of the Nation workshop the assistant asked for agreement in the chat, not on
the screen, and three of ten proposed answers dropped out unanswered; the same person spoke first in all
eleven rounds; and the same day another project's workshop page came out unstyled, because it was built from
an older template that carried its own design. This puts everything the room reacts to on the screen, through
one tool, and gives every workshop page the same design.

- **`holon workshop serve <run id>`** serves the project on 127.0.0.1 and pushes each change to the workshop
  page over server-sent events: no reload, no polling. It replaces `python3 -m http.server` and the page's
  2-second polling. The host's clicks (a slide, a step checked off) go back to it.
- **The screen changes only through `holon workshop`**: `say`, `propose`, `agree` (refused until every person
  on the slide has said yes), `left-open`, `ask` and `answer`, `park`, `readback`, `close`, `reset`, and
  `summary`. What happens in the room is kept beside the page in `<page>.live.json`; every change is logged
  with its time in `<page>.log.jsonl`, and every person's words go word for word into `<page>-answers.md`.
  `close` writes the final state into the page, which then stands on its own when opened as a file.
- **One design, shared**: the workshop page's styles and script move out of the templates into the viewer
  (`pages/workshop.css`, `pages/workshop-live.js`), which `sync` copies into each project. Every page links
  them, so every workshop looks the same and takes each improvement. Each slide fits the window; the project
  menu is hidden while the workshop is held.
- **Speaking order on screen**: a tick by each person who has spoken and the next name lit; a written answer
  marked `data-after="<id>"` stays hidden until that person has spoken.
- **`workshop-ready` checks more**: `design` (the shared design linked, no styles of its own), `order` (who
  hasn't written speaks first, otherwise the opener rotates), `live` (the shared live script, nothing that
  reloads or polls), and `fit` (with a headless Chrome on the computer, every slide fits 1440x900 and
  1280x720 without scrolling).
- `run-workshop` and `plan-workshop` use the commands; the speaker timer and the localStorage check-offs are
  gone. No change to the data format; a workshop page built from an older template fails `design` and is
  rebuilt from the current one.
## 16 December 2026: a Seed journey, from an idea to a finished project

- **New journey `seed` ("Seed an idea")** for a parent project (Holons, an organisation, a programme). A seed is a
  flow with five steps: capture the idea, develop the concept, share it (only when asked), decide, and grow it.
  Its files live in the parent, one folder per seed: `Seeds/<slug>/` with `brief.md`, `sources/` and
  `concept.md`. Three skills go with it: `capture-seed` ("new idea: …", with sources kept word for word),
  `develop-seed` (the concept in rounds, deeper work as its own flow, and the decision to grow, park or drop,
  or to bring a parked seed back) and `grow-seed`.
- **`grow` makes the project from the seed with one yes.** `holon.py grow <run> --plan` prints what would be made
  (owner, repository, folder, look, documents, where it is listed, and anything missing or blocking) and writes
  nothing. After `new-repo` has made the repository, `holon.py grow <run> --apply --into "<folder>"` copies the
  parent's look, carries the seed's documents in (each with a line saying which seed it came from), lists the
  sub-project in the parent's record (or, in Holons, returns the `bin/holons add …` line to run), keeps the new
  clone out of the parent's Git, and finishes the flow and its Grow step as "grew into <owner>/<repo>". Running it
  again writes nothing.
- **Parking and dropping finish the flow** with a reason ("parked: <what would bring it back>", "dropped:
  <reason>"); bringing a parked seed back reopens the decision step. A parked or dropped seed doesn't grow.
- No data migration: the journey and the command reach every project with `sync` or `upgrade`.

## 16 December 2026: handover

- **New skill `handover`** saves where a working thread stands as a note in `Documents/handovers/`, with an index,
  so another person or session can continue it. It sorts each thread into a note or a mission (a flow on a
  journey from the project's own catalogue, by five signals, siblings merged first). From a coordinating session it
  lists the day's sessions, triages them in one list and asks each to write its own note; one session then records,
  commits and pushes. Without the Claude desktop session tools it hands over the current session only.
- **`wrap-up` offers it** when a thread continues. No change to the data format; nothing for projects to migrate.

## 16 December 2026: every workshop starts from plan-workshop, and each journey supplies its kind

Twice a State of the Nation workshop went wrong the same way: on 15 December (Emet) and while preparing The
Coherence Company's on 16 December, when an assistant followed the State of the Nation skill alone ("run the
editorial workshop on report v1, never question slides"), skipped `plan-workshop`, and spent the evening
writing the final report instead of the workshop page. The workshop the lead actually ran went through
everyone's answers question by question, then where report v1 stood. This makes that the rule, for every
kind of workshop.

- **One way in.** A journey with a workshop step hands it to `plan-workshop`, never straight to
  `run-workshop`. `plan-workshop` starts by asking `workshop-ready` where things stand and routes on: plan,
  hold, write up, or an endorsement afterwards. The State of the Nation's `workshop` step (now named
  "Workshop") points at `plan-workshop`.
- **Workshop kinds.** Each journey supplies its workshop as a kind, `templates/workshop-kind.md`: the step,
  outcome, inputs, questions, agenda, page template, readiness check, outputs, what follows, and a worked
  example that ran well, which the assistant reads before building. The contract is
  `processes/workshop/KINDS.md`. The Workshop journey has the general kind; the State of the Nation has its
  own.
- **The State of the Nation workshop, as it ran:** why we're here, our year in short, one slide per question
  ("We answered: <question>" as its heading, everyone's written answers with a Said today slot under each,
  the steps to check off, those who haven't answered first), where report v1 stands, the endorsement round, open
  questions. New templates: `state-of-the-nation/workshop.html` (the page) and
  `state-of-the-nation/workshop-example.html` (a worked example, a made-up team). The report is rewritten
  from the discussion (v2), and each member endorses the written report. Missing answers are settled before
  the day: wait, interview, they answer in the room and speak first, or go on without them.
- **Held live in Claude, by default for every question workshop.** The host serves the workshop page over
  http (`python3 -m http.server`), shares it, and presses record in Claude for each discussion; the talk
  arrives in the chat, and the assistant writes each person's words into their Said today slot (kept apart
  from the written answers) and the agreed answer into the step's slot, and reads it back for a yes. The host
  checks each step off on screen; the first step not done is highlighted, kept per slide in the browser.
- **The question slide Victor approved.** "We answered: <question>" as its one heading, large, full width.
  On the left the written answers, one card per person. On the right, in a panel that stays in view, the
  steps: the open discussion ("Discuss what you agree, what you differ, what comes to mind.") and then one
  or two short questions that each ask one thing, each with a big question mark whose badge says its kind
  (discuss, report, decide; inline SVG, not emoji), a numbered label, the speaking order and an answer slot
  hidden until written in. The structure is the plugin's, the look each project's theme: colours, fonts and
  logo come from its `theme.css`, with the default theme's where it lacks one, and every class starts with
  `ws-` so no theme's own classes (`.steps`, `.step`, `.quote`) reach it. Nothing on screen is for the
  facilitator alone: the round cards (round lines, analysis, a second round) and What we heard are gone.
- **One compact header** in view above every slide, about 60 pixels high instead of 400: the theme's logo,
  the organisation's name, the title in small serif ("<flow title> · Workshop") and the date on the left;
  "Slide n of m", a progress bar in the accent colour and arrow buttons on the right, with the speaker timer
  when it's on. The lede is gone: the purpose is on slide 1. Below 900 pixels the name and the date hide.
- **A review slide for a written document**, wherever a workshop ends in endorsing one (the State of the
  Nation's report, where it replaces "Where report v1 stands" and the endorsement slide): the document itself
  on the left, live in a frame, and the steps on the right: read (about five minutes), feedback round 1
  ("What must change?"), endorse ("Do you endorse the report as it now stands?"). The assistant changes the
  document as people speak and adds another feedback round, live, while anyone doesn't endorse. The page
  checks the document every 2 seconds and reloads only the frame, keeping its place; the live swap changes
  only that slide's steps, never the frame. The report template no longer reloads itself, and
  `workshop-ready` checks the document is beside the page and has no reload line.
- **A celebration ends on celebration, never planning.** The State of the Nation's last slide, and any
  closing workshop's, is a celebration: the theme's logo, "Congratulations", one line on what was achieved,
  one of the team's own framing, What we built (filled from the day), and one step, Publish ("Shall we
  publish it?"), which sets off a short burst of confetti (none with reduced motion). (Replaced the same
  evening: the celebration has no step, and publishing is asked on the review slide; and on 19 December 2026:
  arriving plays the celebration made for that workshop, the confetti only when the page has none.) The open-questions slide
  is gone from the State of the Nation: points parked during the day sit at the bottom of the review slide
  ("Nothing parked yet." until then) and are settled in its feedback round.
- **The final learnings from the State of the Nation's preparation** (16 December 2026, the evening before):
  - **Questions designed backwards from the output.** `plan-workshop` names, slide by slide, what the
    output needs that the answers and the talk won't give, writes the short questions to fill exactly that,
    and walks the lead through them one slide at a time in chat. Short and pointed, one thing each, no
    ranking or superlatives, never the written question again ("Which story do we tell in the report?",
    not "Which bigger stories are we part of?").
  - **The open prompt only where it adds something.** "Discuss what you agree, what you differ, what
    comes to mind" goes first only where the short questions differ from the written question; this
    replaces "step 1 is always the open discussion", and `workshop-ready` no longer asks for it. It now
    flags a step that repeats the written question word for word.
  - **Questions, a break, then the document.** In the break the assistant writes the document from the
    slides; the review slide ends on "Ready to publish?".
  - **The celebration is pure celebration.** No step and no checkbox: the confetti comes on arriving at
    the slide. This replaces the Publish step on the celebration slide described below. (Replaced 19 December
    2026: arriving plays the celebration made for that workshop; the confetti only when the page has none.)
  - **Every slide has a focusable `h2`** (the slide script moves to it); step questions are `h3`.
    `workshop-ready` flags a slide without one.
  - **Served from a terminal tab the host keeps open**, at the localhost address, never the file path; and
    the steps checked off are kept per browser, so the host runs it from the browser they present from.
  - **The walkthrough is slide by slide, in the lead's own browser**: the lead says what each slide is for,
    and whatever nobody can explain is cut.
- **No reload.** The workshop page no longer reloads itself every 5 seconds (it flickered and lost the
  place): served over http, it swaps in the slides and styles that changed every 2 seconds. Opened as a
  file it shows but doesn't update. `publish-check` refuses a page that still carries the live-edit script.
- **`workshop-ready` checks the slides**: a Said today slot per person, every step with its icon, speaking
  order, answer slot and check button, the open discussion first, no step marked current in the file, no
  round cards, and the live-edit script instead of a reload line.
- **Gates.** Before building anything big the assistant says in a few lines what it will build and waits for
  the lead's yes. The lead walks through and approves the page the evening before; the approval is recorded
  on the page's record (`approved`). `run-workshop` refuses to start without it.
- **`holon.py workshop-ready <run>`** (reads only), for any workshop: a page recorded on the flow, nothing left
  to fill, no template guidance showing, every questionnaire question on the page word for word, the
  project's theme linked, the page live, the lead's approval. **`sotn-ready`** now includes it in place of the
  report's live-page check.
- **Editorial mode is gone as a separate path.** Changing a document on screen is now the review slide in
  `run-workshop`, after the question slides, never in their place.
- **The report template takes the project's theme.** It links `.imagineering/viewer/theme.css` (set by `holon
  template` for where it lands) and uses the theme's colours and fonts, with the default theme's values only
  when a project has none. Its opening comment contained a comment marker, which ended it early and put the
  template's guidance on the page; fixed, and a test now checks every template for it. The publish step says
  to send the theme with the public copy.
- **The workshop page template** is in presenter mode by default (no masthead or footer, bigger text, the full
  width), and says "To say in the room" for answers still to come.
- **Plugin rule:** the conflict check in this repository's `AGENTS.md`: when a learning changes a skill,
  search the whole plugin for every place that says otherwise and change it.
- **A test runs the journey:** `tests/test_workshop_journey.py` starts a State of the Nation flow on a sample
  project, records the answers, copies the report and the workshop page with `holon template`, checks the
  page with `workshop-ready` and `sotn-ready` before and after the lead's approval, renders both pages in a
  headless browser when one is there to check the theme's colours reach them, and fails if any of the old
  workshop rules is left anywhere in the plugin.

No data migration: `approved` is a field every record already has.

## 16 December 2026: documents go where people look for them

- **The rule:** a flow's documents (reports, baselines, invitations, questionnaires, workshop pages, notes) go
  in `<documents folder>/<flow>/`, never in `.imagineering/`, which holds only records and machinery. The
  State of the Nation and `plan-workshop` used to write into `.imagineering/data/artifacts/...`, so a public
  report ended up hidden in the plugin's data folder.
- **The documents folder** is the first of the project's `document_folders` (the field `init` already
  records), else its `Documents/` (or a `docs/` it has). With neither, the assistant asks once.
  **`holon.py documents-folder`** prints it; `--run <run id> --make` prints and makes a flow's folder;
  `--set <folder>` records it. No change to the data format.
- **Workshop pages** go beside their flow's documents (`<folder>/<slug>.html`). `holon.py template` now points
  an HTML template's links to the viewer (theme, scripts) at the viewer from wherever the page lands.
- **`doctor`** says when a record's files are in `.imagineering/data/`, and **`holon.py move-documents`**
  moves them on the person's yes (`--dry-run` first): `git mv`, the records' `files` updated and logged, pages
  relinked; it refuses to overwrite. `sotn-ready` finds a flow's folder from where its report is recorded.
- **`AGENTS.md`** (copied into projects by sync) gains a "Where documents go" rule.

## 16 December 2026: every project has a voice

- **New shared prompts, copied into each project** like the others: `voice` (the project's own voice, from a
  template), `writing` (the rules every piece of writing shares, including the sentence and paragraph rules)
  and one per format: `writing-article`, `writing-report-section`, `writing-one-pager`, `writing-social-post`.
- **The voice is a template until it is filled.** While its front matter says `status: template` the project
  has no voice, and writing prompts offer once to build one. **`create-voice`** builds it from the project's
  website, published writing and vision documents, shows drafts and records it on the person's yes. A filled
  voice carries no `from plugin:` line, so it is the project's own and `doctor` never asks to replace it.
- **Writing loads the voice first:** `build-in-public`, `linkedin-article`, `team-update`, `team-emails`, the
  State of the Nation skill and its prompts, and the Imagineering block of `AGENTS.md`, which now has a
  "Writing for the project" paragraph. Projects whose copies of the four changed prompts are untouched are
  offered the new versions by `doctor`, as usual. No data migration.

## 16 December 2026: CLAUDE.md is a link to AGENTS.md

- **One file for every assistant.** `sync` (and so `init` and `upgrade`) makes `CLAUDE.md` a symlink to
  `AGENTS.md`, so Claude, Codex and Hermes read the same rules, and what Claude writes to `CLAUDE.md` lands
  in `AGENTS.md`. A `CLAUDE.md` that only imports `AGENTS.md` (`@AGENTS.md`), or is a copy of it, becomes the
  link; one with rules of its own is left alone.
- **`doctor` names what drifted:** a missing or replaced link (`--tidy` makes it again), and the lines of a
  `CLAUDE.md` that `AGENTS.md` doesn't have, to be moved into `AGENTS.md` on the person's yes.
- **A clone without symlinks** (Windows without Developer Mode) gets a `CLAUDE.md` that imports `AGENTS.md`
  from `doctor --fix`, kept out of Git's changes.

## 16 December 2026: preparing a workshop is a path with gates

- **`plan-workshop` walks the person through six stages**, shown as a checklist: frame (one question at a
  time, now with what is out of scope today and the roles), readiness (who has answered, the seal, the
  lead's choice recorded on the run), the questions word for word, the page, a walkthrough as the room will
  see it, and an approval with one yes per item. Only then is `prepare` given, at least a day before.
- **Mode first** (replaced the same day: every workshop starts from `plan-workshop` and its kind, see above):
  a workshop on a document goes to editorial mode; if the document isn't written yet, write it
  first.
- **The page** has a scope line and roles on the brief, a round line on every round, gists tagged
  `Written (date)` or `Said today` with the full text folded, a "What we agreed" slide for the last 10
  minutes, and an open-questions slide that starts empty.
- **`run-workshop`** doesn't start before `prepare` is given, reads each round line first, keeps the last
  10 minutes for the readback, and records a question workshop's agreement as "agreed the direction":
  endorsement is a yes to a written document.

## 16 December 2026: State of the Nation preparation, from Emet's first run

- **Research fills the theme map and pre-drafts report v0** in step 1, for all five questions, while people
  answer; drafting v1 then only adds the answers. The theme map has a section for where the record shows
  people pulling apart.
- **`holon chat-export`** reads a team chat export (Telegram HTML or JSON, WhatsApp .txt) into plain text in a
  scratch folder, never inside a repository: only the named members' messages, codes, keys and contact
  details held back.
- **The team agent's synthesis** as a source: an agent prompt in `prompts.md`; its answer is leads, checked
  at the source.
- **`holon sotn-ready <run>`** (reads only): answers, theme map, report v0 or v1, live page, and what to do
  next. `run-workshop` runs it before editorial mode and never puts question slides in the report's place.
  (Replaced the same day: the workshop goes through the answers question by question, then the report.)
- **When answers are missing on the day** the lead chooses (wait, interview, open with a question round, go
  on), recorded on Reflect; `run-workshop` has the fallback agenda.

## 16 December 2026: the dashboard online, behind a shared password

- New skill `publish-dashboard`: puts a project's dashboard on Cloudflare Pages for its team, behind one shared
  password, rebuilt on every push to `main`. The person says yes to exactly what is published first (every
  committed file except a fixed private list: assistant instructions, tooling, personal settings; transcripts
  and documents included), signs in to Cloudflare, approves the GitHub grant and types the password
  themself. It records a decision through `holon.py`. See `docs/proposals/2026-12-09-publish-dashboard.md`.
  Built and proven by hand in The Coherence Company first.
- `holon site build [--out site]` builds the site: every committed file but the private list (one home:
  `holonlib/site.py`), the project's own pages and the documents' text made fresh, a listing page in every
  folder without one, each Markdown file as a page in the theme at the same address with its text beside it as
  `<name>.md.txt`, and `index.html`, `404.html`, `robots.txt` and `_headers`. It fails on a file over 25 MiB,
  over 20,000 files, on anything private in the output, and without the password gate.
- `holon site gate` writes the gate, `functions/_middleware.js`, from the plugin's template (only when asked;
  sync never writes it). Its login page takes its look from the project's theme, which is the one thing served
  before login.
- **`.imagineering/holon` changes (projects get it on their next sync):** on a Cloudflare build (`CF_PAGES=1`),
  or with `IMAGINEERING_FETCH=1`, and no plugin installed, it fetches the release the project pins in
  `release.json` into a temporary folder. On a person's computer it still only says to install the plugin.
- A folder `site build` wrote is never scanned for the project's own pages, so a local build doesn't fill the
  More menu with its copies.
- `show-dashboard` still never makes an improvised hosted copy, and hands a request to put the dashboard
  online over to `publish-dashboard`.

## 14 December 2026: summaries by kind of meeting, always our own

- **A summary fits the kind of meeting.** The `transcript-summary` prompt now starts from what kind of meeting
  it was: an **exploration** (thinking aloud, "just my view"), a **planning** meeting, a round of
  **updates**, an **interview**, or a **long** meeting over many topics (sectioned, with its kind's labels).
  The reader's shapes (quick recap, decisions and actions, what's mine, themes) stay, and use the same labels.
- **Every point is labelled and owned:** decided, proposed, idea, view, report or question, with whose it
  is. An idea or a view is never written as a decision; a decision questioned again is *open again*, not
  cancelled.
- **Every summary names the prompt it followed.** A `Written following` line in its header (in chat, its
  first line) gives the summary, the kind of meeting, and why.
- **Never a recording service's summary.** Fathom's takeaways and action items turned an exploration call's
  views into decisions. `summarise-meeting` and `log-meeting` no longer read them, even as candidates or as a
  check, and a transcript kept in a project keeps only its header and the transcript.
- **`summarise-meeting` sums up any meeting,** not only long ones: it picks the kind (and says why, or asks),
  runs both readings, and its decisions reading now lists what *sounds like a decision but isn't one*.
  `log-meeting` drafts from that summary and records no idea or view as a decision.

  Projects keep their own copy of the prompt; `doctor` says the plugin's is newer, and
  `holon.py prompt transcript-summary --update` takes it on the person's yes.

## 14 December 2026: joining from a clean Windows or Mac computer

- **The plugin comes first, then "Join the project".** The start prompt now adds the plugin (it is public, no
  GitHub account needed) before the project is cloned, so the `join-project` skill is there to do the rest.
  Adding the plugin needs Git, so on a computer without it that step installs Git and Python 3 first.
- **`join-project` sets up the computer in one check and one batch.** It checks Git, Python 3 and the GitHub
  sign-in, says in one line what is missing and how long it takes, then installs it all at once:
  - **Windows:** `winget` installs Git and Python 3.12 together (approve each Windows prompt), then one
    restart of the Claude app. GitHub sign-in is Git's own "Sign in with your browser" window on the first
    clone; `gh` isn't needed, and the invitation is accepted on its GitHub page.
  - **Mac:** never Homebrew. Apple's command line tools bring Git and Python 3; GitHub's `gh` is downloaded
    into `~/.local/bin` with no password, and the browser sign-in happens while the tools install. No restart.
- **`python3` on Windows.** It is often the Microsoft Store's stand-in, not Python. The plugin's session
  hooks, the pre-commit check and the data merge driver now fall back to `py`, then `python`; the project's
  AGENTS.md and the session-start note say to run `py .imagineering/holon` there.

  Sync rewrites each project's pre-commit hook and AGENTS.md section on the next `doctor --fix`; the merge
  driver is set per computer.
- **For testers:** `docs/testing/join-on-a-clean-computer.md` is the script to time a join on a clean
  computer.

## 13 December 2026: a LinkedIn-article prompt

- **New shared prompt, `linkedin-article`.** A long-form article in the author's own voice, about an idea, a way of working or an experiment, with an optional short post to share it. It sets out:
  - how to find the one idea and learn the author's voice from their own words;
  - what makes a good article: honest about where things stand, and careful with research;
  - the same never-in-public rules as `build-in-public`, plus the author's private life;
  - a guard scan, and the author posts it themselves.

  Sync copies it into each project's `.imagineering/project/prompts/` when the project has none of that name.

## 12 December 2026: one frame around every page

- **Every page sits in the same frame.** A dark band holds the menu at the top and the assistant's bar at the
  bottom (the thing that stands out, and questions copied on a click); the page scrolls in a light panel
  between them. Home's panels sit in the same frame. Pages a project draws for itself get it too.
- **Menu labels never break over two lines** ("Sub-projects" did at its hyphen); a label that doesn't fit
  moves into More instead.
- **The menu keeps its labels as long as it can.** When the name and the menu no longer fit side by side, the
  project's name goes small above the menu, which gets the whole width with icons beside their labels; then
  links move into More from the right. Only when fewer than four links would still show that way (a phone)
  does the menu become a tab bar, each icon over a small label, so more fit.
- **The theme preview works in the frame.** Its sample banner was put where the page no longer is, and the
  page showed an error instead.
- **Themed by four colours.** `--frame`, `--frame-ink`, `--frame-soft` and `--frame-accent`; left unset, the
  band is nearly black, tinted with the theme's accent, so every project's existing theme gets a frame that
  suits it. A logo sits on a light badge so a dark logo still shows.

## 12 December 2026: Help replaces About

- **Help, second in the menu and always there.** About is now Help, straight after Home, and it never folds
  into More. The file is still `about.html`, so old links keep working.
- **It starts with a prompt.** The top of Help is the one thing to paste to the assistant, with a copy button
  and three steps to start; opened from disk it also shows the project's folder to open. Then tiles: things
  you can say (each copies itself), what each page shows, and how the work is organised (journey, flow,
  steps, documents). The full lists of skills, journeys and kinds of document are folded away at the bottom;
  a link to a journey from a flow's page opens its list.
## 15 December 2026: the State of the Nation invitation names its flow

- **An answer prompt in the invitation.** It asks each member to paste a short prompt that names the flow
  ("help me answer the State of the Nation 2026 questions (flow …). Nothing else for now."), so their
  assistant goes straight to the questions instead of the dashboard and everything else waiting in the
  project. Reminders from `remind` carry the same prompt.
- **`answer-questionnaire` stays on the flow** when the person names it: no dashboard, other items or
  suggestions until the answers are recorded.

## 15 December 2026: State of the Nation's questions, as the team chose them

- **The five questions:** where did we start the year, and where are we now; what will we focus on in the
  next three to six months, and what bigger goals are we moving towards, even if we don't yet know where
  they'll land; what did we learn this year; who do we need to join us next year, and why would it be
  exciting for them; how do we fit into the bigger narratives in the world, looking back and forward.
- **The report has five sections:** who we are and why it matters, our year, what we learned, where we're
  heading (the next months concretely, the bigger goals as direction), and join us (which now also says who
  we serve).

## 13 December 2026: State of the Nation starts from the year's record

- **Research comes first.** Before anyone is asked anything, the assistant reads what the year's record
  already says: the project's records, its Git history and its sub-projects', meeting notes, and, on the
  lead's yes, the team's shared conversations and email the lead's assistant can reach. The baseline it
  writes holds the arc of the year, what we built, where we stand, what we learned and who we worked with,
  each claim cited. It says nothing about next year, so nobody's answers are steered; what the record says
  about next year goes to the synthesiser instead. Notes from messages and email never enter the project.
- **New questions, each feeding a part of the report:** where we started the year and where we are now;
  what we've learned; what we want to achieve next year; who we want alongside us; how we'd tell our story.
  They ask about the whole journey, not one highlight.
- **Three passes from answers to report:** points (one idea each, tagged by question and person), a **theme
  map** sorted by a rule (shared: two or more people and nobody against; emerging: one person or only the
  record; explore: people pull apart; gaps), then report v1, each section written from its question's
  themes. The theme map is recorded as a summary, for the team only.
- **The report has six sections:** who we are, our year, what we learned, where we're heading, who we're
  for, join us.
- No data format change and no migration.

## 12 December 2026: the State of the Nation journey

- **A new journey, `state-of-the-nation`.** A team celebrates its year and tells the world, in a short public
  report, who it is and where it is heading. Five steps: invite and prepare (the invitation, a draft in the
  lead's name, and a factual baseline cited to the records), reflect (everyone answers five questions
  alone), draft the report (v1 in shared direction, emerging possibilities, and exploration notes for the
  team), an editorial workshop that ends with endorsement by name, and publish (a page and a two-page PDF).
  The steering skill `state-of-the-nation` does the lead's steps; its prompts, questions and invitation are
  templates, so their wording can change without changing the skill.
- **`run-workshop` has an editorial mode** (since 16 December 2026, a slide technique after the question rounds). The host's assistant edits a document live with the room, section
  by section: highlights what changed, shows both versions when two people disagree, parks real
  disagreements in the exploration notes, keeps a change log, and records each endorsement on the flow.
  The question rounds are unchanged.
- **`answer-questionnaire` has an interviewer mode** (at most two follow-ups a question, a read-back in the
  person's words that they approve) **and a soft seal** (nobody is shown others' answers before giving
  their own). Other questionnaires work as before.
- **`holon publish-check <document>`** (reads only): the guard on the document's files, no sentence from a
  response or the exploration notes word for word, every member's endorsement, and no workshop parts or
  unfilled template text left. `--draft` checks only the first two.
- **`holon doc-page --pdf <page>.html`** prints a page with its print stylesheet through a headless Chrome,
  Chromium, Edge or Brave already on the computer, and says how many pages it came to.
- No data format change and no migration. Projects get the journey on their next plugin update.

## 12 December 2026: Home is a dashboard

- **Bars that stay put, panels that scroll.** Home fills the window like a game screen: the menu and a strip
  with the project's name and its counters stay at the top, a bar with the next thing to do and questions to
  ask the assistant (copied on a click) stays at the bottom, and between them four panels scroll on their
  own: Waiting on you, Flows under way (each with a bar for how far along it is), Since your last visit, and
  Next up with the suggested next steps. On a phone or a short window the page scrolls as one column and the
  bottom bar stays.
- **Every theme still applies.** The layout ships in `holon-pages.js`, ahead of the theme, so a project's
  `theme.css` from before it (which sync never rewrites) skins the new frame without a change. New classes
  for a theme to style are in `CLASSES.md` and shown on the theme preview page; an overdue counter is new.
- **The menu keeps to one line.** On every page, menu links that don't fit the window move into More, from
  the right, and come back as it widens.

## 11 December 2026: the start steps stay local and survive email

- **A local session, and no Claude GitHub App.** The start steps (and `join-project`) say to start a **local**
  session in the Code tab, not a cloud one, and to skip any offer to connect GitHub, pick a repository or
  install the Claude GitHub App: that is for cloud sessions and only an organisation owner can finish it. A
  new member got stuck there. The clone step signs in with `gh` only if needed, and no longer calls the
  repository private or asks to accept an invitation.
- **Steps that survive email.** The steps are bold "Step 1." … "Step 7." paragraphs instead of a numbered
  list, whose numbering restarted at 1 after each code block once pasted into an email, so "go back to
  Step 4" points somewhere. Each project's copy of `start.md` is updated on the person's yes
  (`holon prompt start --update`).

## 11 December 2026: work on sub-projects from the parent's session

- **"What's waiting on me" covers the sub-projects.** `holon waiting --person <id> --sub-projects` lists the
  project's own items, then each sub-project's on this computer, with the person matched there by GitHub
  username, id or name (accents aside). The session-start note sums it up per sub-project.
- **Work on a sub-project from here.** The `sub-projects` skill (and, for Codex, the project's `AGENTS.md`)
  says how: name the one you are in, run its tools with `--root "<its path>"` after each command, use its own
  people, records and dashboard, and commit and push in its own repository.

## 11 December 2026: the project brings its sub-projects, and the repository comes first

- **Sub-projects follow the project.** When a session starts in a project whose sub-projects aren't all on
  this computer, the assistant offers once to check them out, by name, and clones them only on a yes, first
  accepting any GitHub invitation to them. "Set me up" (`my-part`) and `join-project` offer the same; in Codex,
  the project's `AGENTS.md` says so. A portfolio's list (Holons) is left out.
- **The start steps put the repository first.** A new member clones the project, opens its folder and says yes
  when Claude Code offers the Imagineering plugin (the project's settings ask for it), then "set me up". The
  separate install step stays only as a fallback. Each project's copy of `start.md` is updated on the
  person's yes (`holon prompt start --update`).

## 11 December 2026: shared sub-projects

- A sub-project can be **shared** with another project: kept in that project's folder and linked from this one
  by a path that goes up first (`../Gaia Evolution Foundation/GEF Pop-Up Village`). `holon sub-projects add
  --path` takes it from the checkout (or a folder named in full); one that isn't checked out needs `--github`.
- On the Sub-projects page shared ones sit together under **Shared with other projects**, marked as kept in
  another project's folder. Inside the Holons workspace, one that has moved is found again by its GitHub
  address in `portfolio.json`.
- The page lists the project's own sub-projects first (its folder, then its subfolders by name) and the shared
  ones last.
- Paths may go up only at the start (`a/../b` is still refused). No data changes: existing lists stay valid.

## 9 December 2026: the Documents page as a file browser

- The **Documents** page shows one line per document, the way a file browser does: its name, where it stands
  and its owner. **ⓘ** opens a panel at the side with what it is for, who it is for, its files and the flows
  that worked on it; Esc closes it. Folders start closed; finding words or **Needs an owner** opens them all.
- A document sits in the folder of the file it opens (its page, else its Markdown), so a PDF kept elsewhere no
  longer pulls it away from its neighbours. A document that is a folder sits beside that folder. Records with
  no file in the repository are kept together under **Not filed yet**.
- New classes `.doc-info` and `.details`; an older project theme gets their layout from the pages script.

## 9 December 2026: sub-projects

- A project made of other repositories (an organisation, a programme, the Holons workspace) gets a
  **Sub-projects** page: a card for each repository, grouped by folder, saying whether it is checked out on this
  computer, with its branch and last commit; for an Imagineering project, its flows under way, open to-dos and
  documents, and a link to its own dashboard. Checkouts found in the folder but not listed are shown last. The
  page is in the menu, and on Home's "At a glance", only once the project has sub-projects. See
  `docs/proposals/2026-12-09-sub-projects-page.md`.
- The list is the project record's `children`, empty in every project until now: one entry a sub-project,
  `{"name", "path", "github", "description"}`, written by `holon sub-projects add` and `remove` and checked by
  `holon check`. In holon-control's checkout, `portfolio.json` is the list instead, so there is only ever one.
  No migration: every project's list was empty.
- What is on this computer is looked at after every change (a third of a second for Holons' 66 repositories,
  read locally, never fetched) and kept in `.imagineering/viewer/sub-projects.js`, which the viewer's
  `.gitignore` lists and the single-file dashboard carries. `holon sub-projects` looks again and prints it.
- New skill `sub-projects`; new theme classes `.cards`, `.checkout`, `.checkout-here`, `.checkout-missing`
  (a project with its own theme is told it doesn't style them yet).

## 8 December 2026: summing up a long meeting, section by section

- New skill `summarise-meeting` (meeting journey): sums up a long, multi-topic meeting as a sectioned summary.
  Two subagents each read the whole transcript: a discussion pass (one section per topic, with its time
  ranges, documents resolved to repository paths or marked not found, who said what, open questions) and a
  decisions and actions pass (every decision agreed or proposed, every action someone took on, each with a
  timestamp and an exact quote; asked-but-not-taken-on kept apart; wrong speaker labels flagged). The main
  assistant merges them, checks Fathom's summary against the transcript without copying it, passes the
  guard, writes `<transcript>.summary.md` and its page with `holon doc-page`, and offers `log-meeting`.
- The transcript-summary prompt has a new shape 6, **Sectioned summary**, which uses the skill; "Themes
  across several" is now 7. Sync never overwrites a project's copy of the prompt: `doctor` says the plugin's
  version has changed, and `holon prompt transcript-summary --update` takes it.
- `log-meeting` takes a sectioned summary as its draft for a long meeting, and still confirms everything.

## 8 December 2026: activities and time reports

- Two new kinds of record, for teams that report the time they give (EMET Trace first). An **activity** is
  dated evidence that someone did something (a meeting, a run of commits, a conversation): many a day, never
  confirmed, never hours. A **time report** is one person's whole day, confirmed only by that person. They live
  in `.imagineering/data/activities/<YYYY-MM>.js` and `.imagineering/data/time/<YYYY>.js`, one record a line,
  and merge record by record (`merge=holon`; `sync` adds the two lines to `.gitattributes`).
- Every record says exactly who and what wrote it, in a `written` block filled by the command: `by`
  (`emet`, `victor-vorski/claude-code`, `victor-vorski`), `via`, `by_what`, `asked_by`, `at` (UTC) and
  `version`. `holon activity add` and `holon time record` refuse a record without them, an agent writing as a
  person, a report confirmed by anyone but its person, and a yes "in-session" written from someone else's
  session.
- Reports are never edited. A correction names what it `replaces`; a withdrawal takes the day back to a gap.
  A second report for a day that already has one is refused unless it replaces it. Which report counts is
  decided by those links alone, never by times, in one function: `holon time current` (each day: reported,
  gap or disputed), `holon time totals` (hours beside days reported; disputed days count nothing) and
  `holon time export` (CSV) all go through it.
- `holon check` runs the same checks over the files, so a record edited by hand is caught.
- A new standard page, **Time** (under More): one person's days, the report that counts or the gap, and the
  activities beneath. No totals or counts per person. Projects get it on their next `sync`.
- No migration: existing data is untouched, and the new files appear only when something is recorded.

## 8 December 2026: icons in the menu

- Every menu item now has a line icon before its name: Home, Flows, Chapters, Documents, Conversations,
  Decisions, To-dos, and More (a grid with an arrow that turns over when the menu opens). Inside More,
  History and About have icons, and so does each page made for the project.
- The icons are small drawings in the page's own text colour, so every theme and dark mode suits them.
  `HP.icon(name)` gives one for a page of the project's own. `.icon` and `.icon-chevron` are new classes in
  `CLASSES.md` that a theme may restyle. Projects get this on their next `sync`.

## 8 December 2026: the dashboard in one file fits the app's preview

- The app's browser pane opens or reloads a local file only up to 512 KB (it refused one byte more), and a
  project with many documents made `Dashboard (single file).html` several times that. When the pack would
  be too big, it now leaves out the text of its longest documents first, keeping as many as fit, then the
  theme's pictures, biggest first. The line at the top of the file says what was left out, and
  `build-pages` prints it. `Dashboard.html` in a real browser still shows everything.
- A document whose text was left out says so on its page and links to its file.
- `create-theme` keeps theme pictures small (about twice their shown size, together under about 50 KB);
  `show-dashboard` says what to tell the person when the note says something was left out.

## 7 December 2026: joining a project, one tested path

- New skill `join-project`: signs the person in to GitHub in their browser (with GitHub's own `gh`, fetched
  on their yes without Homebrew), accepts their invitation on their yes, clones the project into
  `~/Documents/Imagineering/<name>` and says exactly which folder to open in a new session. It names the
  signed-in account when access fails, instead of guessing.
- The start steps (`prompts/start.md`): add the plugin first (it is public), then "Join the project", then a
  new session in the folder it names, then "I'm <name>. Set me up…".
- `show-dashboard`: never shows `Dashboard.html` in the app's pane; without the plugin it still opens
  `Dashboard.html` in the browser (the pages are committed) and points to `join-project`; a session opened
  one folder too high is told which folder to open.
- `invite-member`: the welcome says the join step accepts the invitation; the sender can list who hasn't
  joined yet.

## 7 December 2026: a newcomer's first run changes nothing shared

- `doctor --fix` (run at every session start and when someone new is set up) now fixes only this clone's
  own setup: its Git hooks, the data merge driver and what is built on this computer. It no longer rewrites
  the document index or removes empty-folder placeholders, which are committed files and left a newcomer
  with changes to commit.
- `doctor --tidy` does that tidying, and `upgrade` runs it. The index still rewrites itself on every change
  to the project's records.

## 7 December 2026: the standard pages are committed again, so a fresh clone opens its dashboard

- `sync`, `init` and `upgrade` write the standard pages (`.imagineering/viewer/`) and `.imagineering/catalogue.js`
  to be committed. A fresh clone opens `Dashboard.html` with nothing installed: no plugin needed to look.
- On each computer afterwards, `build-pages` and the session start leave the committed pages alone, so a
  teammate with a newer or older plugin never gets changes to commit. They refresh only what is made there:
  the documents' formatted text, the list of the project's own pages and the dashboard in one file.
- `built.js` no longer records the plugin's folder on whoever built the pages.
- Pulling the upgrade into a clone that built the pages locally works: those files were ignored, and Git
  replaces ignored files.
- Projects not yet upgraded keep building their pages on each computer, as before.

## 7 December 2026: prompts for team updates, transcript summaries and building in public

- Three new shared prompts, copied into each project like `start` and `team-emails` (edit the copy in
  `.imagineering/project/prompts/`):
  - `team-update`: a member's update to the team as an email, a Slack post or a short message (WhatsApp,
    Signal, a text), each a draft for the sender to check.
  - `transcript-summary`: six ways to sum up a transcript: a quick recap, a meeting summary, decisions and
    actions, what's mine, interview notes, and themes across several. Recording still goes through
    `log-meeting`.
  - `build-in-public`: LinkedIn, X or Bluesky, blog and milestone posts about the project, with what never
    goes in a public post (people who haven't agreed, private project material, undecided things). The
    author posts them; nothing is posted from here.
- The `start` prompt's "Send an update" step now uses `team-update`, and offers Slack or a message instead
  of email.
## 7 December 2026: a null release.json heals on the next upgrade

- When `.imagineering/release.json` already says `version: null` and `build: null` (written by an upgrade from
  Claude Code's one-commit copy of the plugin before the fix below), `holon upgrade` and `sync` now count on
  from the newest earlier `release.json` in the project's Git history that names a build, instead of from the
  null one. A project whose history never named a build still needs its release written by hand, or an
  upgrade from a full checkout of the plugin.

## 7 December 2026: documents open formatted; presentation pages are their own source

- A Markdown document opens formatted on a new standard page, `document.html?id=…`: headings, lists, tables,
  quotes, links, pictures (including `.svg` diagrams) and code, with the right characters. The dashboard no
  longer opens the raw `.md` file. Links to other documents open those documents.
- The documents' text is formatted on each computer into `.imagineering/viewer/doc-texts.js` (never committed)
  whenever the pages are built and after every `holon.py` command, and is packed into
  `Dashboard (single file).html`, so documents open in an app's side panel too.
- A document whose files include an HTML page opens as that page: presentation, info and pamphlet pages.
- `doc-page` makes the first version of such a page; after that the page itself is edited, with diagrams as
  inline SVG. It refuses to rebuild a page that was edited since it made it (or made before this release)
  unless given `--force`. (Replaced 19 December 2026: diagrams go in figure files beside the document, so a
  rebuild keeps them; see that entry.)
- Fixed: a line that only looked like the start of a table or block could make `doc-page` loop forever.
## 7 December 2026: an upgrade from Claude Code's copy of the plugin names its release

- `holon upgrade` run from the copy Claude Code installs (a one-commit clone) wrote `version: null` and
  `build: null` into `.imagineering/release.json`. It now counts on from the project's previous release
  along the commits that copy knows, so it writes the real `1.0.<build>`. When it cannot reach the
  previous release it still writes none rather than a guess.

## 7 December 2026: "show me the dashboard" shows it, at once

- `show-dashboard` now shows the real dashboard in seconds: in the app's browser pane (the one-file
  dashboard) and in the person's own browser. It says it is open only when it was shown, never writes its
  own HTML and never publishes the dashboard as an artifact. It starts on many more ways of asking, such
  as "show me a html dashboard of this project".
- At the start of a session the assistant offers to show the dashboard, once.
## 7 December 2026: a team's agent can work in a project

- **Who command** (a personal setting): an assistant that serves several people from one clone, such as
  a team's Hermes agent in a group chat, names whoever sent the message being answered with a command,
  and that person is recorded as making the change. Printing nothing means no one is speaking (a
  scheduled job) and Me is used; a command that fails refuses the change rather than recording it as Me's.
- Changes a Hermes agent makes are logged `via` assistant, not person.
- **`doctor`** accepts a clone whose hooks come from a host's own folder (a team agent's, which names the
  agent in each commit) when that folder's pre-commit hands to `.imagineering/hooks/pre-commit`; the guard
  runs as before. A folder that doesn't call the guard is still reported, and `--fix` still turns it on.

## 7 December 2026: bringing in a repository that already has history

- **Its own folders are used:** `init` uses a repository's own `research/`, `docs/` (or `documents/`,
  `doc/`), `transcripts/` and legacy `plan/`, whatever their case, instead of adding `Research/` or
  `Documents/` beside them, records them in the project's `document_folders`, and says so.
- **`holon.py init --dry-run`** runs init on a copy and lists every file it would add, change or remove
  and the Git settings it would make, without touching the repository.
- **Its own Git hooks keep running:** when hooks move to `.imagineering/hooks`, the repository's earlier
  hooks (an earlier `core.hooksPath`, `.githooks/`, `.husky/` or `.git/hooks/`) are chained: its
  pre-commit from `pre-commit.local` (run after the guard), each other hook from a file of its name. Never
  overwritten once there.
- **`.gitignore`:** the project's own lines are never moved or removed; the plugin's block leaves out a
  rule the project already has.
- **`doctor`** reports five or more unrecorded files in one folder as one line, suggesting one record for
  the folder, and `doctor --fix` removes the empty `.gitkeep` from a document folder that now holds files.
- `init` says when the guard flags something already in the repository, and points to
  `.imagineering/guard-allow.txt`. The `start-project` skill covers all of this, and says to have a
  repository's own copy-and-paste checks skip `.imagineering/**`.

## 7 December 2026: a page for a document

- A new **`doc-page`** skill and `holon.py doc-page <document>.md` command make a styled web page from one of a
  project's Markdown documents (a concept, a proposal, a brief), written beside it. It takes the title,
  the details before the first `---` and every section from the document, shows **Decided**, **Proposed**,
  **Open** and **Gap** as coloured tags, and opens by double-click and in the app's panes with no server.
- Optional `<document>.page.json` settings beside the document add colours, fact cards, a hero photo and a
  place block: OpenStreetMap maps with marked points, distances, and photos from Wikimedia Commons, each
  credited. `--fetch` downloads them once into a media folder beside the page; later builds need no network.
  `holon.py doc-page --example-settings` prints every field. No data change and nothing new is synced.

## 7 December 2026: the dashboard in one file, for app previews

- Building the pages now also writes `Dashboard (single file).html` at the project root: every page,
  the theme and the project's data packed into one file that needs nothing beside it, so it opens in
  an app's file preview or built-in browser, where `Dashboard.html` can't. Links between pages switch
  pages inside the file, and the browser's back button works. It is rewritten after every
  `holon.py` command, so it stays in step with the data; links to the project's files open them
  from the project folder. It is never committed: `sync` adds it to the `.gitignore` block, and it
  is only written once that line is there. No data or migration changes.
- `Dashboard.html` points to it when shown inside an app.

## 7 December 2026: the dashboard says how to open it when shown outside its folder

- `Dashboard.html` no longer says "The pages haven't been built" when it is shown in an app's file
  preview or built-in browser, where the files beside it can't be read. Opened from disk it still
  says the pages aren't built when they aren't; anywhere else it says to open it in a web browser
  from the project folder. The next `sync` or `upgrade` rewrites it in each project.
- The standard pages say the same, instead of showing empty sections or "Couldn't read …" with a
  pointer to `holon check`, when they can't read the project's files because of where they are shown.
  No data or migration changes.

## 7 December 2026: a standard To-dos page; Records no longer mixes in meetings, decisions or to-dos

- A new standard **To-dos** page (in the menu after Decisions): who has taken on what and by when.
  Open to-dos first, the soonest due on top, overdue ones marked; done ones below. It can be filtered
  by status and owner and searched, and each to-do links to where it came from. Home's "open to-dos"
  count now leads there, and a to-do's links go to its place on the page.
- **Records** now holds only what has no page of its own (agendas, summaries, answers). Meeting notes,
  decisions and to-dos are on Conversations, Decisions and To-dos, and no longer repeated there.
  About lists every page in the menu.
- The menu in every project is now: Home, Flows, (Chapters), Documents, Conversations, Decisions,
  To-dos, More (History, About, the project's own pages). Built by `build-pages` like the other pages.
  No data or migration changes.

## 7 December 2026: removing a record, transcripts to log-meeting, and plugin updates that stick

- **`holon.py remove <id> --why "..."`** takes a record out (one added by mistake, or a decision that
  turned out to be only a detail). It refuses while any other record refers to it, and refuses flows
  (finish or stop those instead). The log keeps the whole record in the action's `change`, so it can be
  put back. No data format change.
- **Transcripts:** a file under a `Transcripts` folder, named as a transcript, or a `.vtt`/`.srt` file
  with no record is now pointed to `log-meeting` by `doctor` (and the start-of-session note), not to
  "add it as a document", so calls land on Conversations with their decisions and to-dos.
- **Open to-dos are waiting too:** `holon.py waiting --person <id>` and the start-of-session note now list
  the open to-dos the person owns, as well as their parts in flows. In `--json`, every item has a `kind`:
  `step` (as before) or `to-do`.
- **Plugin updates:** `claude plugin update` updates one scope only. The project's `.imagineering/holon`
  and `version`/`doctor` now use whichever Claude Code install (this project's own or the person's) was
  updated last, and say when this project's own install is behind, with the command
  (`claude plugin update imagineering@vorski-imagineering --scope project`, run in the project).
- **A replaced plugin history:** when the plugin's full history doesn't hold the project's release (as
  after the plugin was made public with a new history), a plugin release made after the project's is
  taken as newer, so `upgrade` runs without `--force`. When the plugin is older, the message says the
  history may have been replaced and gives the exact marketplace and plugin update commands.

## 7 December 2026: the shared prompts live in each project

- `holon.py sync` (run by set-up and upgrade) copies each of the plugin's prompts into the project's
  `.imagineering/project/prompts/` when the project has none of that name. It never overwrites one. The
  copy's front matter carries a `from plugin:` fingerprint of the text it was made from.
- `holon.py doctor` says when the plugin has a newer version of a prompt than the project's copy, and
  whether the copy has been edited here. `holon.py prompt <name> --update` takes the plugin's version
  (refused over changes made in the project, unless `--force`); `--plugin` prints the plugin's version.
  `holon.py prompt` with no name lists each prompt with its state.
- A copy made by hand (no fingerprint) is the project's own: doctor leaves it alone.

## 7 December 2026: bringing a new member in

- A new **`invite-member`** skill brings someone into a project: it records them (with their GitHub
  username), invites them to the project's GitHub repository with write access only on the sender's yes,
  and drafts their welcome email from the project's own state (what's in it, what's decided, what's
  waiting on them), with the standard start and follow-up prompts. Nothing is sent from here.
- **Shared prompts** now come with the plugin: `prompts/team-emails.md` (how we write emails to
  teammates) and `prompts/start.md` (the prompts a member pastes into Claude Code or Codex to clone the
  repository, get set up and follow up, ending with a check-in). `holon.py prompt` lists them;
  `holon.py prompt <name>` prints one, filling in the repository address, the project's name and
  `--person`. A project's own copy in `.imagineering/project/prompts/<name>.md` wins over the plugin's.
- **First run:** "I'm Pavel Luksha. Set me up …" in a fresh clone now works the same in Claude Code and
  Codex. `holon.py whoami` takes a name as well as an id (id, full name, GitHub username, then first
  name; it asks when more than one person fits, and refuses a name nobody has). The session-start note
  and the project's `AGENTS.md` say to set it by name, open the dashboard and walk them through their part.
- New optional person field `github` (`holon.py add person --github <username>`). No migration: older
  records simply don't have it. New personal setting `Email sign-off`.

## 7 December 2026: a decision log, and meetings dated by the day they were held

- A new standard **Decisions** page (in the menu after Conversations) is the project's decision log,
  newest `decided_on` first: each decision with its date, who agreed, its status, what it replaces and
  what replaced it, and the meeting notes, document, file or flow it came from. It can be filtered by
  status and searched. Built by `build-pages` like the other standard pages; opens by double-click.
- A decision's `state` is its status: `agreed`, `proposed` (put forward, awaiting a board or someone's
  say-so) or `superseded`. `holon.py add` starts a decision as `proposed` unless `--state` says
  otherwise, and `add`/`set` fill in the band that goes with the state (finished, active, finished).
- New optional decision fields: `replaces` (the id, or ids, of the decision it changes) and `source`
  (the meeting notes or document id, a file or a web address it came from, for decisions no flow made).
  When a decision that replaces another is agreed, `holon.py` marks the old one superseded and logs it.
- New optional meeting-notes field `held_on`, the day the meeting was held. Conversations orders and
  dates meetings by it (falling back to the day the notes were logged), and lists the decisions whose
  `source` is the notes. Records no flow made link to their place on Conversations or Decisions.
- `holon.py check` now reports a decision whose state isn't one of the three, a band that doesn't go
  with it, a `replaces` or `source` id that doesn't exist, an agreed replacement whose old decision isn't
  superseded, a `by` that isn't a person, and a `decided_on` or `held_on` that isn't a date. `add` and
  `set` refuse the same, but a decision kept under an older state can still be edited.
- `log-meeting` sets `held_on`, records each decision as agreed or proposed with its `source` and any
  `replaces`, works for a past meeting with no flow (no `--run`, `--step` or `give`), and says how to log
  a folder of Fathom exports, one meeting notes record per call.
- `build-pages` never overwrites a page the project made under a standard page's name (such as its own
  `decisions.html`); the doctor names it so it can be renamed.
- No migration: the new fields are optional. A decision recorded with another state (the old default was
  `drafted`) now shows in `check`; `holon.py set <id> state=agreed` (or `proposed`) settles it.

## 7 December 2026: projects run from the installed plugin, with no copy of it

- Migration `2026-12-07-plugin-only-install` (schema 2 to 3), run by `upgrade` with the person's
  say-so. It removes what earlier releases copied into each project: the tools, the templates, the
  skills for Codex (`.agents/skills/`, only those the plugin wrote), `migrations.json`,
  `CHANGELOG.md` and `VERSION`. It stops if any of them has changes Git hasn't recorded.
- A project now commits `.imagineering/holon`, a small file that finds the installed plugin (the
  `Plugin path` setting, Claude Code's install, Codex's) and runs it. Skills, `AGENTS.md`, the
  pre-commit hook and the data merge driver all go through it: `python3 .imagineering/holon <command>`,
  `... holon settings ...`, `... holon guard ...`. Without the plugin it says how to install it, and
  commits are refused rather than left unchecked. `doctor` names any change to it.
- `.imagineering/release.json` is the release the project needs. The tools refuse to change a
  project when the installed plugin is older than that.
- The standard pages, the catalogue and the list of the project's own pages are built on each
  computer from the installed plugin (`holon.py build-pages`, and `doctor --fix` at each session
  start) and ignored by Git. The theme and the project's own pages stay committed. `Dashboard.html`
  says how to build the pages when they aren't there yet.
- New commands: `template` (copy a journey's template or the page template; a project's own
  template wins) and `pre-commit` (the Git hook's check). `sync` refuses a project that still has a
  copy, and tells you to run `upgrade`.
- `sync` writes `.claude/settings.json` so Claude Code offers the plugin to whoever opens the
  project. Other settings there, and any update policy the project chose, are left as they are.
- Codex: the repository is now a Codex plugin and marketplace. Its manifest exposes the core skills
  and all five journey skill folders, and an installation supplies both the skills and the tools.
  `.imagineering/holon` finds the installed copy in Codex's plugin cache, with no `Plugin path`
  setting needed.
- `sync` writes `.agents/plugins/marketplace.json` and enables the plugin in `.codex/config.toml`,
  preserving other marketplace entries and Codex settings. Existing projects need one sync and
  commit to offer Imagineering to Codex users; there is no data migration.

## 6 December 2026: wrap up a session; workshops start from a brief and learn from the last one

- A new `wrap-up` skill closes a session: it finds what was said or made but not recorded
  (decisions, to-dos, documents, steps not given, reminders not sent, commits not pushed), asks what
  was learned and keeps it in the right place (a document in the project, an issue on the plugin on
  the person's yes, or their settings), records only what the person confirms, ends with a check-in,
  and says whether it is safe to close. "Wrap up" and "I'm done for today" now start it; `check-in`
  still runs alone when asked for. The session note and the project's AGENTS block offer it.
- Workshops: `plan-workshop` frames a brief first (outcome, decide or inform, who is in the room,
  what if we don't get there, constraints), shown as the page's first slide; reads what earlier
  workshops said they'd do differently; and offers to invite the members. `write-up-workshop` ends
  the summary with **What we'd do differently**. Adapted from 90n's Workshop Pack. Projects get the
  new page template on their next sync; pages already made are unchanged. No migration.

## 6 December 2026: METIS's words on the pages and in the skills

- People see METIS's words: a process definition is a **journey**, each time one is started (a run)
  is a **flow**, its participants are its **members**, and the person who leads it is its
  **lead (responsible)**. The menu's Processes is now Flows; Home shows "flows under way"; About
  lists the journeys you can start. The data, the tools and the commands keep `process`, `run`,
  `participants` and `artifact`, so no project data changes and no migration is needed.
- Every flow has one lead: `start-run --lead <person>` (by default whoever starts it), stored as the
  run's `responsible` and checked like `started_by`. A flow's page shows its lead and its members.
  Flows started before this show "Who leads this flow?" until someone sets
  `holon.py set <run> responsible=<person>`.
- The session note and the project's AGENTS block name the new words.

## 6 December 2026: a project can add its own pre-commit check

- The pre-commit hook runs the project's own check after the sensitive-information guard, when there is
  an executable `.imagineering/hooks/pre-commit.local`; if it fails, the commit is refused. Sync never
  writes or removes that file, so it survives every update.
- `doctor` says when `pre-commit.local` isn't executable (the hook refuses every commit until it is), and
  points an old `.git/hooks/pre-commit` at `pre-commit.local`.

## 6 December 2026: Conversations, and the project's own pages marked in More

- A standard Conversations page lists the project's meetings (its meeting-notes records), newest
  first, with who came and the transcript. It is in the menu of every project.
- In the More menu, the project's own pages sit under a "Made for this project" heading, below
  History and About. One new theme class, `.nav-more-heading`: the doctor asks a project's theme to
  style it.

## 6 December 2026: one standard dashboard, opened from disk

- `Dashboard.html` always opens the standard Home page. A project's own `dashboard.html` no longer
  replaces it; it shows under More like any other page of the project's own.
- `show-dashboard` opens the dashboard in the person's own browser straight from disk. It replaces
  `open-local-viewer`, and `serve.py` is gone: sync removes `.imagineering/serve.py`. The pages never
  needed a server.
- Home shows "At a glance" (processes under way, open to-dos, documents, decisions) and "Next up"
  (the three soonest open dates). Its totals use four new classes (`.stats`, `.stat`, `.stat-number`,
  `.stat-label`): the doctor asks a project's theme to style them.
- The doctor names theme rules for classes no page uses (left over from a project's own menu or
  page). A theme changes the look only; the pages and the menu are the same in every project.

## 6 December 2026: updates are named, flagged and never go backwards

- Releases are named by build (`1.0.<build>`, shown as `<build> · <sha7>`), and
  `.claude-plugin/plugin.json` carries no version, so Claude Code tracks the plugin by commit and
  offers each new one as an update. (It was stuck at `0.1.0`.)
- Sync writes `.imagineering/release.json`: the version, build and commit the project's tools came from.
- `doctor`, which runs at the start of every session, compares the project with the installed plugin. When
  the plugin is newer it says so, with what is new, and asks the person before upgrading; nothing upgrades
  by itself. When the plugin is older than the project it says to update the plugin first.
- `sync` and `upgrade` refuse to copy from a plugin older than the project, or from another line of
  history, unless given `--force`.
- `upgrade` and `version` find the installed plugin by themselves (the Plugin path setting, else Claude
  Code's install).
- The migration list moved from `plugin.json` to `migrations.json`.

## 6 December 2026: versioned upgrades

- Added a data schema version, an ordered list of migrations and a per-project record of which ones ran.
- Added `holon.py version` and `holon.py upgrade`, so a project can be checked and safely brought up to date.
- This history is copied into every project with the migration list.

## 6 December 2026, build 49: a clear project root (1.0.49)

- Kept project roots clear: human documents stay at the top; generated records, tools, settings and
  viewer files moved under `.imagineering/`.
- Added the stable root `Dashboard.html` launcher and local viewer command.
- Put project-specific pages in the viewer's **More** menu.

Migration: `2026-12-06-compact-layout` (schema 1 → 2).

## 2 December 2026, build 36: first installed release (1.0.36)

Installed by Claude Code under the label `0.1.0`.

- Introduced plain-file project records, processes, documents, people and history.
- Added the first project viewer, skills, data checks, merge driver and sensitive-data guard.

Initial schema: 1.

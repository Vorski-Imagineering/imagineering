# Classes the pages use

A project's look is `.imagineering/viewer/theme.css`. The standard pages, and any page `draw-page` makes, use only the classes below, so a theme that styles them all styles every page. `default-theme.css` in the plugin is the reference; `create-theme` must cover the same list. `theme-preview.html` shows every one of them.

Every page sits in the same frame: a dark band holds the menu at the top and the assistant's bar at the
bottom, and the page scrolls in a light panel between them. A theme colours the band with four custom
properties: `--frame` (the band), `--frame-ink` (its text), `--frame-soft` (quieter text) and `--frame-accent`
(the current page's underline). Left unset, the band is nearly black, tinted with `--accent`.

| Class | What it marks |
|---|---|
| `.framed` | On `<body>`: the page sits in the standard frame (every page that shows the menu) |
| `.frame-body` | The light panel the page scrolls in, between the menu and the assistant's bar |
| `.masthead` | The bar at the top of every page |
| `.masthead-stacked` | The top bar when the window is narrower: the project's name small, above the menu |
| `.masthead-name` | The link home in it: the logo and the project's name |
| `.masthead-logo` | The logo slot, empty and hidden unless the theme gives it a picture |
| `.masthead-text` | The project's name as text |
| `.nav` | The links to the other pages |
| `.nav-compact` | The menu when even the whole width is too narrow (a phone): each icon over a small label |
| `.nav-current` | The link to the page you are on |
| `.nav-more` | The More menu for secondary and project-specific pages |
| `.nav-more-menu` | The links opened by the More menu |
| `.nav-more-heading` | "Made for this project" in the More menu, above the project's own pages |
| `.icon` | A standard line icon (`HP.icon`) before a label in the menu; drawn in the text's colour |
| `.icon-chevron` | The arrow on the More menu, turned over when it is open |
| `.page` | The page's main column |
| `.lede` | The opening sentence or two under a page title |
| `.muted` | Secondary text: dates, ids, small print |
| `.section` | A part of a page |
| `.section-title` | Its heading |
| `.prose` | Running text kept to a readable line length |
| `.footer` | The bottom of a page |
| `.banner` | A problem the page needs to tell you about (a data file it couldn't read) |
| `.yours` | What is waiting on you: the one panel meant to stand out |
| `.stats` | A row of totals (Home's "At a glance") |
| `.stat` | One total: a link to where its items are |
| `.stat-number` | The number in it |
| `.stat-label` | What it counts |
| `.hud` | On `<body>`: the page is a dashboard, with bars top and bottom that stay put and panels that scroll (Home) |
| `.hud-strip` | The line under the menu: the project's name, what it is for, and the counters |
| `.board` | The panels between the bars |
| `.panel` | One panel on the board, with a heading and contents that scroll |
| `.panel-head` | A panel's heading line |
| `.panel-body` | A panel's contents |
| `.panel-sub` | A smaller heading inside a panel |
| `.stat-alert` | A total that needs attention (overdue items) |
| `.meter` | How far along something is: a bar, filled by the span inside it |
| `.meter-waiting` | … for something waiting on someone |
| `.dock` | The bar along the bottom of every page: what to do next and questions to ask the assistant |
| `.dock-say` | The line of text in it |
| `.ask` | The question buttons in it |
| `.prompt` | Help's opening box: the prompt to paste to the assistant |
| `.prompt-text` | The prompt itself |
| `.tiles` | A grid of small tiles (Help's steps, things to say, pages) |
| `.tile` | One tile: a bold line and a short one under it; a link or a button |
| `.say` | A tile that copies something to say to the assistant |
| `.path` | Tiles in order, with an arrow between each |
| `.fold` | A list folded away until opened (Help's full lists) |
| `.list` | A plain list of items |
| `.item` | One item in it |
| `.item-title` | Its title |
| `.item-meta` | The line under the title |
| `.empty` | What a list says when it has nothing in it |
| `.card` | A boxed block of content |
| `.cards` | A grid of cards (the sub-projects) |
| `.checkout` | Whether a sub-project is on this computer, on its card |
| `.checkout-here` | … it is checked out here |
| `.checkout-missing` | … it isn't |
| `.tag` | A small label (a type, a process) |
| `.band` | Where something stands, with a shape and a colour |
| `.band-not-started` | … not started |
| `.band-active` | … under way |
| `.band-waiting` | … waiting on someone |
| `.band-finished` | … done |
| `.gap` | A field nobody has filled in yet, shown as the question it leaves open |
| `.owed` | A part someone still owes |
| `.given` | A part someone has given |
| `.overdue` | Past its date |
| `.table` | A data table |
| `.table-wrap` | Lets a wide table scroll on a small screen |
| `.steps` | A run's steps, in order |
| `.step` | One step |
| `.step-current` | The step in focus |
| `.step-head` | A step's heading line |
| `.step-name` | The step's name |
| `.people` | The people taking part in a step |
| `.part` | One person's part |
| `.answers` | A person's answers to a questionnaire |
| `.question` | A question |
| `.answer` | An answer |
| `.quote` | A quotation |
| `.compare` | The chapter comparison table |
| `.compare-heading` | A heading of the chapter's outline |
| `.compare-new` | The new chapter's column |
| `.cell` | A cell's content |
| `.source` | A link to where something is known from |
| `.evidence` | How we know it (reported, observed, …) |
| `.picker` | "You are …": choosing who is looking |
| `.button` | A button or a link that acts like one |
| `.search` | A box to type words to find |
| `.tree` | A list of folders and documents, nested inside folders |
| `.folder` | A folder that opens and closes |
| `.folder-name` | A folder's name, with how many documents it holds |
| `.doc` | One document on a single line |
| `.doc-meta` | A document's owner on its line, and other small facts about it |
| `.doc-date` | When a document last changed |
| `.doc-info` | The ⓘ button at the end of a document's line, which opens its details |
| `.details` | The panel at the side with a document's details: what it is for, its owner, files and flows |
| `.track` | How far a flow is: a small box for each step, and the step's name |
| `.track-boxes` | The boxes in it |
| `.track-done` | … a step that is done |
| `.track-now` | … the step it is at |
| `.track-next` | … a step still to come |
| `.crumbs` | The flows above this one, at the top of its page |
| `.stages` | A flow's steps in a row, each a link to its place on the flow's page |
| `.stage-done` | … a step that is done |
| `.stage-now` | … the step it is at |
| `.start` | Starting a session on a flow or a question: its buttons, and the prompt to read |
| `.start-buttons` | The buttons in it |
| `.start-text` | The prompt |
| `.ask-open` | On a card: a question nobody has answered yet |
| `.flows` | Flows inside each other, as a list (the Board's tree) |
| `.flow-line` | One flow on its line |
| `.flow-open` | The button that shows what is inside it |
| `.flow-count` | How many questions it has open |
| `.graph` | The Board's picture of what is connected to what |
| `.graph-on` | … the lines of the flow in focus |
| `.graph-off` | … the other lines meanwhile |
| `.glance` | The page At a glance |
| `.rows`, `.row-name`, `.row-go` | Its plain lines: a small name or note, and the link |
| `.far`, `.far-why` | How far each one is, and what holds it up |
| `.dot`, `.dot-done`, `.dot-part` | Not yet, yes, under way |
| `.keys`, `.key` | What the marks mean |
| `.map`, `.map-on`, `.map-off` | How they connect: the one tapped, and the lines that aren't its own |
| `.b-line`, `.b-both`, `.b-one`, `.b-twice`, `.b-core`, `.b-nobody`, `.b-unchecked` | A line, by who has the border |
| `.week`, `.week-say`, `.week-bar`, `.week-taken`, `.week-asked`, `.week-more`, `.week-end`, `.week-mark` | The hours of a week, against those there are |
| `.sums` | Where the hours come from |

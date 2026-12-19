---
name: doc-page
description: Make or change a presentation page (a concept, a proposal, a brief, an info page, a pamphlet) as one styled HTML file, with diagrams, maps of the place and photos, that opens by double-click with no server. Use when someone says "make this document into a nice HTML", "turn the concept into a web page", "make a pamphlet / info page", "add a map and some pictures", "add a diagram", or asks to change such a page.
---

# A page for a document

**Which documents get a page.** Presentation, info and pamphlet pages: things people look at, print or
send. Documents of record (notes, decisions, working drafts) stay Markdown: the dashboard already shows them
formatted, so they need no page.

**The page is the source.** `doc-page` makes the *first version* from a Markdown draft. While the page is still
built from the Markdown, diagrams and other hand-made blocks live in figure files beside it (step 4), so a
rebuild keeps them. Once the page is the source, people and the assistant change the HTML page itself: its
words and layout. Never keep the Markdown and the page both alive as sources: they drift apart.

`python3 .imagineering/holon doc-page <document>.md` writes `<document>.html` beside the document. The page's
look and CSS are inside it, so it opens by double-click in any browser and in the app's panes, and it needs no
server. Its photos and map tiles sit in a media folder beside it (`page-media/` unless the settings say
otherwise): send the folder with the page.

1. **Read the document.** The page takes everything from it: the `# Title` (" — " splits off a subtitle), the
   `- **Key:** value` lines before the first `---`, every `## ` section as a card (numbered when the heading
   is), **Decided** / **Proposed** / **Open** / **Gap** as coloured tags, `high` / `medium` / `low` cells as
   coloured dots, and a table with an empty header row as a key-value table. Never change the document to suit
   the page without asking.
2. **Settings, if the person wants more than the plain page.** They go in `<document>.page.json` beside it, so
   anyone can rebuild the page later. `python3 .imagineering/holon doc-page --example-settings` prints every
   field: a line above the title, a badge, four colours, a `leaves` or `sun` drawing, fact cards from a
   key-value table, a hero photo, and a place block (maps, distances as the crow flies, photos) at the top of a
   named section. `place` may also be a list of place blocks, each with its own `section`, so a gallery of one
   building sits in that building's section and a map in another; a block with `"slot": "<name>"` goes where
   its section has the line `<!-- place: <name> -->` instead of at the top.
3. **Maps and photos.** Photos come only from Wikimedia Commons, by their exact file name ("Slavonice, SZ
   01.jpg"); search Commons and pick ones that show the place, then say which you chose. Maps are
   OpenStreetMap tiles around a point at a zoom (7 for a region, 9 for a coast, 14–15 for a town), with marked
   points; put a label `"side": "left"` when it would run into another. Build once with `--fetch` to download
   them, with each photo's author and licence in `credits.json`; every photo shows its credit and the maps
   say "© OpenStreetMap contributors". Later builds need no network.
4. **Build and look.** Run the command, open the page (the browser pane takes a `file://` address), and check
   the hero text doesn't run over the photo, the maps' labels don't collide and every picture loads. Fix the
   settings and build again (until the page is edited by hand, building again is fine).
   - **Anything the generator cannot express** (a diagram, a custom gallery, a hand-made block) goes in a
     figure file: `<document>.figures/<name>.svg` or `.html` beside the document, and a line
     `<!-- figure: <name> -->` in the Markdown where it goes (names are lowercase letters, digits and `-`).
     Rebuild: the build puts the file in at that line, every time. A slot with no file, or with both an `.svg`
     and an `.html`, stops the build and says which file it expected.
5. **Keep it.** Commit the page, its media folder and its `.figures/` folder. If the document is on record, make the page its file, as
   below, so the dashboard opens the page.

## After the first version

- **Change the page itself.** Edit the HTML: wording, sections, layout. (While it is still built from the
  Markdown, a diagram goes in a figure file instead, step 4, so a rebuild keeps it.) Keep to the classes the page already
  uses, and the project's theme colours, so it doesn't drift into a generic look.
- **Diagrams are inline SVG in a figure file** (`<document>.figures/<name>.svg`, boxes, arrows, a timeline),
  with text as real `<text>`, not pictures of text and not Mermaid, which needs a script from the web to draw
  and fails offline.
- **The record points at the page.** Put the page first in the document's files:
  `python3 .imagineering/holon set <document id> files='["<document>.html","<media>/"]' --why "the page is the document now"`.
  The dashboard then opens the page. Ask before deleting the Markdown draft; if they want to keep it, keep
  it out of the record's files and say it is no longer kept up to date.
- **A PDF of the page** (a two-page summary, a handout): `python3 .imagineering/holon doc-page --pdf <page>.html
  --pages 2` prints the page with its own print stylesheet through a headless browser already on the
  computer (Chrome, Chromium, Edge or Brave; `IMAGINEERING_BROWSER` names another), writes `<page>.pdf` beside
  it, and says how many pages it came to. The print rules go in a stylesheet linked with `media="print"` after
  the page's own style (A4, `@page` margins, what to leave out). If it runs over, leave longer passages out of
  print (`class="web-only"` with a print rule hiding it) rather than shrink the type. Open the PDF and look
  at it. If no browser is found, say so: the person can print from their browser with headers and footers off.
- **Rebuilding from the Markdown** is refused once the page has been edited (or was made before pages were
  stamped), because it would lose those edits. Only with the person's yes, use `--force`. A page made before
  figure files whose diagrams were edited in: move each diagram into a figure file and its slot line once,
  then rebuild with `--force` on the person's yes.

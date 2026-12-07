---
name: doc-page
description: Make a styled web page from one of the project's Markdown documents (a concept, a proposal, a brief), optionally with maps of the place and photos, that opens by double-click with no server. Use when someone says "make this document into a nice HTML", "turn the concept into a web page", "add a map and some pictures", or asks to rebuild a document's page after the document changed.
---

# A page for a document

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
   named section.
3. **Maps and photos.** Photos come only from Wikimedia Commons, by their exact file name ("Slavonice, SZ
   01.jpg"); search Commons and pick ones that show the place, then say which you chose. Maps are
   OpenStreetMap tiles around a point at a zoom (7 for a region, 9 for a coast, 14–15 for a town), with marked
   points; put a label `"side": "left"` when it would run into another. Build once with `--fetch` to download
   them, with each photo's author and licence in `credits.json`; every photo shows its credit and the maps
   say "© OpenStreetMap contributors". Later builds need no network.
4. **Build and look.** Run the command, open the page (the browser pane takes a `file://` address), and check
   the hero text doesn't run over the photo, the maps' labels don't collide and every picture loads. Fix the
   settings and build again.
5. **Keep it.** Commit the document's `.page.json`, the page and its media folder. If the document is on record,
   add the page and the media folder to its files:
   `python3 .imagineering/holon set <document id> files='["<document>.md","<document>.html","<media>/"]' --why "the document's page and its pictures"`.

When the document changes, build again: the page never updates by itself.

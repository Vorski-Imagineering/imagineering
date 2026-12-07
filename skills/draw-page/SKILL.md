---
name: draw-page
description: Make a new page for the project from its data (a team page, a timeline of a flow, a board of to-dos), opening by double-click like the standard pages. Use when someone asks for a page, view, board, list or overview that the standard pages (Home, Processes, Documents, Conversations, Decisions, History, About, chapter comparison) don't give. The decision log is the standard Decisions page; don't make one of the project's own.
---

# Draw a page

Pages are plain HTML files in `.imagineering/viewer/` that read the project's data files with classic script tags, so they open by double-click with nothing installed.

1. Ask what the page is for and who will look at it, in one question, unless the request already says.
2. Start from the template: `python3 .imagineering/holon template page .imagineering/viewer/<name>.html`, then fill it in. Because its `<body data-masthead>` draws the standard menu, the project's name and logo, every page looks and moves the same; never write a menu of your own. Every page:
   - links `theme.css` and loads `holon-pages.js`; to show data, adds `HP.load(function () { ... })` at the end;
   - reads data only through `HP` (`HP.data("runs")`, `HP.artifacts("decision")`, `HP.get(id)`, `HP.person(id)`), never by fetching files;
   - uses only the classes listed in `.imagineering/viewer/CLASSES.md`, so the project's theme styles it (look at `.imagineering/viewer/documents.html` for a worked example);
   - shows an empty field as the question it leaves open (`HP.gap(value, "Who owns this?")`), not as an error;
   - uses classic `<script src>` only: no `type="module"`, no `import`, no `fetch`.
   A page that has to live elsewhere keeps `data-masthead` and points its two links at `.imagineering/viewer/` from where it is.
3. Name it for what it shows (`.imagineering/viewer/team.html`), never with a standard page's name (`decisions.html`, `conversations.html`, …): the doctor reports one that does, because it keeps the standard page from being built. Don't add links to it inside the standard pages: `sync` replaces them. The project's own pages are listed by themselves in the More menu, under "Made for this project", and on Home and About (sync and the doctor keep `.imagineering/pages.js` up to date). A page of the project's own sits beside the standard ones and never replaces them: `Dashboard.html` always opens the standard Home, whatever the project, so a page that would be "our dashboard" becomes one more page under More. Its look comes from the theme alone: never add classes to `theme.css` for it.
4. Open it in a browser and check it shows the data and the console has no errors. Check it with the project's real data and with an empty project. Run `python3 .imagineering/holon doctor --fix`: it lists the page and warns if it skips the theme or the menu.
5. Commit: `git add .imagineering/viewer/<name>.html .imagineering/pages.js && git commit -m "Add the <name> page"`.

Pages copied in by the plugin are refreshed by `sync`; a page made here is the project's own and is left alone.

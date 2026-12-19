---
name: create-theme
description: Give the project's pages their own look, written as one viewer theme, taken from a website or brand guide. Use when someone asks to theme, brand or restyle the project's pages.
---

# Create a theme

A project's look is `.imagineering/viewer/theme.css`. Every page links it. It styles the classes listed in `.imagineering/viewer/CLASSES.md`, so any page, standard or drawn later, picks it up. A theme changes the look only (colours, type, spacing, the logo): every project has the same pages and the same menu, so never style classes outside that list or add a menu, panel or page of your own. The doctor names any rule for a class no page uses.

## 1. Find the source

Ask once, unless the request already says: "Should the pages look like a website (give me the address) or follow a brand guide (point me at the file or folder)?"

- **A website.** Open it in a browser. Read from the page itself, not from memory: the background and text colours, the accent used for links and buttons, any colour used for warnings, the heading and body fonts and how they are loaded, the logo, how much space surrounds text, and whether corners are round or square. Look at two or three pages, not just the front page.
- **A brand guide.** Read it in full. Take the colours with their stated values, the named fonts and their licence terms, the logo files and any rules about using them (minimum size, clear space, backgrounds it may sit on).

If the source is a client's or another organisation's, check that the person asking may use its brand.

## 2. Map the brand onto the theme

Start from the plugin's `default-theme.css` (in the plugin folder; `.imagineering/` only has the tools), which styles every class. Change its custom properties first (`--paper`, `--surface`, `--ink`, `--ink-soft`, `--rule`, `--accent`, `--waiting`, `--finished`, `--idle`, `--danger`, `--serif`, `--sans`), and the frame around every page (`--frame`, `--frame-ink`, `--frame-soft`, `--frame-accent`: a dark band by default, so pick the brand's darkest colour, and check its text against it as below), then individual rules only where the brand needs it.

- **Bands keep their shapes.** Not started, active, waiting and finished are told apart by shape as well as colour. Change their colours, never remove the shapes.
- **Waiting, overdue and gaps must stay visible.** If the brand has no warm or warning colour, choose one that sits well with it and say so in the sources file.
- **Dark mode.** If the brand has a dark version, use it under `@media (prefers-color-scheme: dark)`. If not, derive one from the brand colours, or delete the block so pages stay light. Say which in the sources file.
- **Fonts.** Load a web font from its provider by reference (an `@import` at the top of the theme). Copy font files only when their licence allows it, under `.imagineering/viewer/theme/fonts/`, with the licence beside them. Always end each font stack with system fonts.
- **Logo.** Copy it to `.imagineering/viewer/theme/` (SVG if available). Show it from `theme.css` in the `.masthead-logo` slot, for example with `url("theme/logo.png")`. Size it to the brand's minimum.
- **Keep pictures small.** Every picture the theme uses is packed into `Dashboard (single file).html`, which the app's preview opens only up to 512 KB, along with all the project's data. Prefer SVG. Otherwise scale each picture to about twice the size it is shown at (a logo shown 116 px wide needs 240 px, not 600), save photos as JPEG at quality 70 to 80 and flat artwork as a PNG with few colours, and keep all of them together under about 50 KB. `ls -l .imagineering/viewer/theme` shows their sizes.

## 3. Check contrast

Body text on the background, and on `--surface`, must reach a contrast ratio of at least 4.5:1, in light and in dark. Check the muted text (`--ink-soft`) and links (`--accent`) too. Work the ratio out from the colour values; don't judge it by eye. If a brand colour fails, darken or lighten it until it passes, and note the change.

## 4. Write the sources file

Write `.imagineering/viewer/theme/SOURCES.md`: where each choice came from, what you changed and why, the font licences, and the date. Write it in your own words; don't paste text from the brand guide.

## 5. Show it

Look at the theme in two places, both opened from disk. Never start a web server to preview it (no `python3 -m http.server`): the single-file Dashboard shows the theme with the project's real data without one.

1. **Refresh the single-file Dashboard**, or it still shows the old look: `python3 .imagineering/holon build-pages`.
2. **Inside an app with a browser pane, look at `Dashboard (single file).html` there**, opened the way `show-dashboard` step 3 opens it (its `file://` address from the absolute path). Look at it at three widths: phone (about 375 px), the pane as it is, and a wide window (about 1280 px). Read its top line: if it says the theme's pictures were left out, go back to step 2 and make them smaller, unless they are already under about 50 KB together; then the project's own data is too big for them, so tell the person in one line, as `show-dashboard` does. Tell the person the three widths you checked and what the top line says.
3. **Open `.imagineering/viewer/theme-preview.html` in the person's own web browser**, from disk, the way `show-dashboard` step 4 opens `Dashboard.html`. Never open it in an app's pane: there it shows only the "can't read the project's files" banner. It shows every element the pages use. Look at it in light and dark mode, then open the Dashboard and Flows pages there with the project's real data.

Show the person the theme and ask whether it looks right. Adjust until they are happy.

## 6. Commit

Run the guard first, because brand folders sometimes carry contact details:

```
python3 .imagineering/holon guard scan-all .imagineering/viewer/theme.css .imagineering/viewer/theme
git add .imagineering/viewer/theme.css .imagineering/viewer/theme
git commit -m "Theme the pages from <source>"
```

`sync` never overwrites an existing project theme, so it survives plugin updates. If the plugin later adds a class, its `CLASSES.md` lists it, and the doctor reports any class the theme doesn't style yet.

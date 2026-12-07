---
name: show-dashboard
description: Open the project's dashboard in the person's own web browser, straight from disk with no server. Use when someone says "show me the dashboard", "open the dashboard", "open the viewer", "show the project pages", or "/show-dashboard".
---

# Show the dashboard

The dashboard is `Dashboard.html` at the project root. It sends the browser on to the standard pages in `.imagineering/viewer/`, built there from the installed plugin, whose pages load the project's data with plain `<script src>` tags. That is why it opens by double-click with nothing installed. **Never start a server for it** (no `python3 -m http.server`, no `serve.py`, no dev-server launch config): the pages do not need one.

1. Check that `Dashboard.html` is at the project root. If it is missing, the project has not been set up: offer `start-project` to bring it up to date, and stop.
2. Build the pages on this computer from the installed plugin: `python3 .imagineering/holon build-pages`. The standard pages aren't kept in the repository (Git ignores them), so a fresh clone has none until they are built; `doctor --fix` builds them too.
3. Open it, from the project root, in the person's default browser:

   ```sh
   python3 -c "import pathlib, webbrowser; webbrowser.open(pathlib.Path('Dashboard.html').resolve().as_uri())"
   ```

   This works on macOS, Windows and Linux. It opens a `file://` address, so nothing is served and nothing leaves the computer.
4. Tell the person in one line that the dashboard is open in their browser.

## Where not to show it

Some viewers inside an assistant's app do not behave like a real browser, and the dashboard looks broken in them although it is fine:

- **A file or preview pane** that shows `Dashboard.html` shows only its fallback "Open the project dashboard" link, because it does not follow the page's redirect.
- **A built-in browser pane** may turn a local file into a one-off snapshot, so the data files next to it never load and the page shows empty headings.

So do not show `Dashboard.html` in either. Inside an app, show `Dashboard (single file).html` instead
(at the project root, written whenever the pages are built and after every `holon.py` command): it packs
every page and the data into one file and works there. If it is missing, run `python3 .imagineering/holon
build-pages` and look again. Open it in the person's own browser as above. If that browser has no way to open it (a remote or cloud session with no desktop), give the full path of `Dashboard.html` and ask the person to double-click it on their own computer.

## If it opens but looks empty

The pages need the data under `.imagineering/data/`. If a section is empty that should not be, run `python3 .imagineering/holon check` and report what it finds. Do not start a server to work around it.

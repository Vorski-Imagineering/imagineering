---
name: show-dashboard
description: Show the project's dashboard so the person actually sees it, inside the assistant's app when it has a browser pane and in their own web browser, straight from disk with no server. Use when someone wants to see the project, in any words: "show me the dashboard", "dashboard", "open the dashboard", "where's the dashboard?", "show me the project", "show the pages", "open the viewer", "show me the HTML", "show me a html dashboard of this project", "make a dashboard", "an overview page of the project", "let me see it", "what does it look like?", "show me the home page", "open it in the browser", "I can't see the dashboard", "the dashboard didn't open", "set me up", "show me around", "/show-dashboard", or a yes to the session-start offer to show it. The dashboard already exists: never write a new HTML page, template or improvised hosted copy of it; to put it online for a team, use publish-dashboard.
---

# Show the dashboard

This is the first thing most people see. **Done means the person can see the dashboard**, not that a command
ran. Never answer with a description of the dashboard, its path or its contents in place of showing it, and
never say it is open unless one of the steps below showed it.

**Never use artifacts for it.** Do not publish the dashboard, or a page about it, as an artifact, a
claude.ai page, an inline widget or any other improvised hosted copy (a server, a tunnel, rebuilt HTML). The
person sees the real pages built from the project's data.

**The one deliberate way to host it** is the `publish-dashboard` skill: the whole committed project on
Cloudflare Pages behind a shared password, set up with the person's yes to exactly what is published. If
someone asks to share the dashboard online or give the team a link, hand over to that skill.

There are two files at the project root, both opened from disk. **Never start a server for either** (no
`python3 -m http.server`, no `serve.py`, no dev-server launch config):

- `Dashboard (single file).html`: every page and all the data packed into one file. It works anywhere,
  including an app's browser or file preview. Use it inside an app.
- `Dashboard.html`: sends a real browser on to the pages in `.imagineering/viewer/`, which read the data
  files next to them. It works only in the person's own browser. In an app's file preview or browser pane it
  shows just a note saying how to open it, so never show `Dashboard.html` there.

1. Check that `Dashboard.html` is at the project root. If it is missing, this folder isn't the project, or
   the project has not been set up. If a folder below this one holds a `Dashboard.html`, say in one line that
   the session is open one folder too high and name the project folder to open in a new session; otherwise
   offer `start-project`. Stop.
2. Refresh what this computer makes: `python3 .imagineering/holon build-pages`. It writes
   `Dashboard (single file).html` and the documents' text in a second or so.
   - **If it fails because the Imagineering plugin isn't installed,** don't improvise (no cloning the plugin,
     no installing the `claude` command, no building pages by hand). Go on to step 4: the standard pages are
     committed with the project, so `Dashboard.html` still opens in their browser. Then say in one line that
     the plugin isn't installed here, so the dashboard can't show beside the chat and the assistant can't
     change the project, and that the `join-project` skill sets it up.
   - If it fails for another reason, say what it printed and go on to step 4.
3. **Inside an app with a browser pane, show it there first.** If you have a built-in browser tool that opens a
   URL in a pane beside the chat (in the Claude desktop app, `preview_start` with a `url`), open the
   `file://` address of `Dashboard (single file).html`, from its absolute path with spaces and brackets
   percent-encoded:

   ```sh
   python3 -c "import pathlib; print(pathlib.Path('Dashboard (single file).html').resolve().as_uri())"
   ```

   Only when that file exists. If the tool's result says it opened, the person can see it. **Never open
   `Dashboard.html` in the pane**, not even as a fallback: there it shows only a note on how to open it.
4. **Also open it in their own browser** when this computer has a desktop (skip this in a remote or cloud
   session):

   ```sh
   python3 -c "import pathlib, sys, webbrowser; sys.exit(0 if webbrowser.open(pathlib.Path('Dashboard.html').resolve().as_uri()) else 1)"
   ```

   A non-zero exit means no browser could be started. A zero exit only means the launch was tried, not that
   a window appeared. So if step 3 didn't show it, ask the person in one line whether it opened in their
   browser.
5. Tell the person in one line where they can see it: in the pane beside the chat, in their browser, or
   both. If neither step showed it, say so plainly. Give the full path of `Dashboard.html` to double-click on
   their own computer, and say that `Dashboard (single file).html` opens anywhere, even from a file preview.

## If the note at its top says something was left out

The app's preview opens a file only up to 512 KB. When the project is bigger, `Dashboard (single file).html`
leaves out the text of its longest documents (their pages say so and link to the file), then the theme's
pictures, and says so in its top line. Tell the person in one line, and that `Dashboard.html` in their own
browser shows everything. Never shrink or delete their documents to make it fit.

## If it opens but looks empty

The pages need the data under `.imagineering/data/`. If a section is empty that should not be, run `python3 .imagineering/holon check` and report what it finds. Do not start a server to work around it.

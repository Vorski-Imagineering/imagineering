"""The dashboard as one file: every page in the viewer, its theme and the project's data packed together.

The standard pages read the project's data from files beside them, so they only work opened from the project
folder in a web browser. App previews (a file preview, a built-in browser) show a page on its own, without the
files next to it. This module writes `Dashboard (single file).html` at the project root: one HTML file that
needs nothing beside it. Each page is shown in a frame made from the packed page, theme, library and data;
links between pages switch the frame instead of leaving the file.

The Claude desktop app's browser pane opens and reloads a local file only up to 512 KiB (LIMIT). When the
whole pack would be bigger, the longest documents' text is left out first (their pages say so and link to
the file), then the theme's pictures, and the note at the top of the file says what was left out:
`Dashboard.html` in a real browser still shows everything.

It is built from the project's viewer folder (the pages `build_pages` put there, and the project's own pages
beside them) and its data files, so it can be rewritten cheaply after any change. It is never committed: the
root .gitignore block lists it, and it is only written once that line is there.
"""
from __future__ import annotations

import base64
import json
import mimetypes
import re
from datetime import datetime
from pathlib import Path

from . import datafile, doctext, layout, subprojects

NAME = "Dashboard (single file).html"
IGNORE_LINE = "/" + NAME
SKIP_PAGES = {"registry.html", "theme-preview.html"}  # a redirect stub, and a page for theme work only

LIBRARY_TAG = re.compile(r'<script src="holon-pages\.js"[^>]*>\s*</script>')
THEME_TAG = re.compile(r'<link rel="stylesheet" href="theme\.css"[^>]*>')
# The most the Claude desktop app's browser pane will open or reload from disk: 524,288 bytes opened, one byte
# more did not (measured 8 Dec 2026).
LIMIT = 512 * 1024
TEXT_ORDER = ["id", "path", "missing", "left_out", "html"]
last_left_out = {}  # what the last write() left out to fit: {"documents": n, "pictures": n}

RELATIVE_URL = re.compile(r'url\(\s*(["\']?)(?![a-z][a-z0-9+.-]*:|/|#)([^"\')]+)\1\s*\)', re.I)


def path(root):
    return Path(root) / NAME


def wanted(root):
    """Only a compact project whose .gitignore keeps the file out of Git, with its pages built, gets one."""
    root = Path(root)
    ignore = root / ".gitignore"
    return (layout.compact(root) and (root / layout.viewer(root) / "holon-pages.js").is_file()
            and ignore.is_file() and IGNORE_LINE in ignore.read_text(encoding="utf-8").splitlines())


def _assets(css, folder):
    """The theme's own files its CSS points at, biggest first: {address in the CSS: size}."""
    found = {}
    for match in RELATIVE_URL.finditer(css):
        target = (folder / match.group(2)).resolve()
        if target.is_file():
            found[match.group(2)] = target.stat().st_size
    return dict(sorted(found.items(), key=lambda item: -item[1]))


def _inline_css(css, folder, leave_out=()):
    """Theme assets (the logo, images) go into the CSS as data: addresses; web addresses are left alone."""
    def swap(match):
        target = (folder / match.group(2)).resolve()
        if match.group(2) in leave_out or not target.is_file():
            return 'url("data:,")'  # left out or missing: nothing to show, and nothing looked for beside the file
        kind = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
        return f'url("data:{kind};base64,{base64.b64encode(target.read_bytes()).decode()}")'
    return RELATIVE_URL.sub(swap, css)


TIME_MONTHS = 3  # the Time page's months of activities (pages/time.html), with the years of time reports they cover


def _time_files(root, today=None):
    """The activity and time-report files the Time page shows: the last TIME_MONTHS months and their years."""
    from . import model

    year, month = (int(x) for x in (today or model.today()).split("-")[:2])
    months, years = [], set()
    for _ in range(TIME_MONTHS):
        months.append(f"{year:04d}-{month:02d}")
        years.add(year)
        year, month = (year, month - 1) if month > 1 else (year - 1, 12)
    names = [layout.ACTIVITIES / f"{m}.js" for m in sorted(months)] + [layout.TIME / f"{y}.js" for y in sorted(years)]
    return [n for n in names if (Path(root) / n).is_file()]


def _data(root, texts):
    """Every data file the pages read, as the HOLON.data(...) calls they already are, with these documents' text."""
    root = Path(root)
    files = [layout.HOLON, layout.RUNS, layout.PEOPLE, layout.ACTIONS, layout.IMAGINEERING / "catalogue.js",
             layout.IMAGINEERING / "pages.js", layout.SETTINGS / "me.js"]
    files += sorted(p.relative_to(root) for p in (root / layout.ARTIFACTS).glob("*/records.js"))
    files += _time_files(root)
    files.append(layout.viewer(root) / subprojects.NAME)  # made on this computer, when there are sub-projects
    parts = [(root / name).read_text(encoding="utf-8") for name in files if (root / name).is_file()]
    if texts is not None:
        parts.append(datafile.dumps("doc-texts", texts, order=TEXT_ORDER, compact=True))
    return "\n".join(parts).replace("</script", "<\\/script")


def _texts(root):
    """The documents' formatted text from the viewer's doc-texts.js, or None when it isn't built."""
    target = Path(root) / layout.viewer(root) / doctext.NAME
    if not target.is_file():
        return None
    try:
        return datafile.read(target)[1]
    except datafile.DataFileError:
        return None


def _stub(entry):
    """A document whose text is left out to fit: its page says so and links to the file."""
    return {k: entry[k] for k in ("id", "path") if k in entry} | {"left_out": True}


def _js_string(text):
    """A JSON string literal that is safe inside a <script> element."""
    return json.dumps(text).replace("</", "<\\/").replace("<!--", "<\\!--")


def build(root):
    """The single-file dashboard's HTML, made to fit in LIMIT where it can."""
    return fit(root)[0]


def fit(root):
    """(html, left_out): the dashboard in one file, and what was left out to keep it within LIMIT.

    Everything goes in when it fits. Otherwise every document's text is first left out, then put back,
    shortest first, while there is room: the most documents stay readable. Only if it still doesn't fit
    without any document's text are the theme's pictures left out, biggest first. A file that still doesn't
    fit is written whole anyway: a real browser opens it."""
    root = Path(root).resolve()
    parts = _parts(root)
    texts = _texts(root)
    html = _assemble(parts, texts)
    if _size(html) <= LIMIT or not texts and not parts["assets"]:
        return html, {}
    texts = texts or []
    long = [e for e in texts if e.get("html")]
    stubs = [_stub(e) if e.get("html") else e for e in texts]
    base = _assemble(parts, stubs if texts else None)
    room = LIMIT - _size(base) - 1024  # a little room for the note that says what was left out
    cost = {e["id"]: len(_js_string(datafile.dumps("x", [e], order=TEXT_ORDER, compact=True)))
            - len(_js_string(datafile.dumps("x", [_stub(e)], order=TEXT_ORDER, compact=True))) for e in long}
    keep = []
    for entry in sorted(long, key=lambda e: cost[e["id"]]):
        if cost[entry["id"]] > room:
            break
        keep.append(entry["id"])
        room -= cost[entry["id"]]
    pictures = []
    while True:
        kept = set(keep)
        chosen = [e if not e.get("html") or e["id"] in kept else _stub(e) for e in texts]
        left = {"documents": len(long) - len(kept), "pictures": len(pictures)}
        html = _assemble(parts, chosen if texts else None, pictures, left)
        if _size(html) <= LIMIT:
            return html, left
        if keep:
            keep.pop()  # the longest one still in
            continue
        more = [a for a in parts["assets"] if a not in pictures]
        if not more:
            return html, left
        pictures.append(more[0])


def _size(html):
    return len(html.encode("utf-8"))


def _parts(root):
    """What every version of the file shares: the pages, the theme, the library, the title and the time."""
    viewer = root / layout.viewer(root)
    pages = {}
    for page in sorted(viewer.glob("*.html")):
        if page.name in SKIP_PAGES:
            continue
        text = page.read_text(encoding="utf-8")
        if not LIBRARY_TAG.search(text):
            continue  # not a page that reads the project's data the standard way
        pages[page.name] = text
    theme = viewer / "theme.css"
    css = theme.read_text(encoding="utf-8") if theme.is_file() else ""
    match = re.search(r'"name":\s*("(?:[^"\\]|\\.)*")', (root / layout.HOLON).read_text(encoding="utf-8"))
    now = datetime.now()
    return {
        "root": root, "viewer": viewer, "pages": pages, "css": css, "assets": _assets(css, viewer),
        "library": (viewer / "holon-pages.js").read_text(encoding="utf-8"),
        "title": (json.loads(match.group(1)) if match else "Project") + ": dashboard",
        "made": f"{now.day} {now:%b %Y, %H:%M}",
    }


def _left_note(left):
    if not left or not (left.get("documents") or left.get("pictures")):
        return ""
    what = []
    if left.get("documents"):
        n = left["documents"]
        what.append(f"the text of its {n} longest document{'s' if n != 1 else ''}")
    if left.get("pictures"):
        what.append("the theme's pictures")
    return (" To fit the app's preview it leaves out " + " and ".join(what) +
            "; Dashboard.html, opened in your own browser, shows everything.")


def _assemble(parts, texts, pictures=(), left=None):
    root = parts["root"]
    payload = {
        "pages": parts["pages"],
        "css": _inline_css(parts["css"], parts["viewer"], pictures),
        "library": parts["library"],
        "data": _data(root, texts),
        "base": root.as_uri() + "/",
        "viewer": parts["viewer"].as_uri() + "/",
    }
    script = "var HOLON_PACK = {" + ",".join(
        f"{json.dumps(k)}:{_js_string(v) if isinstance(v, str) else _pack_pages(v)}" for k, v in payload.items()
    ) + "};"
    return TEMPLATE.replace("{{title}}", _html(parts["title"])).replace("{{made}}", _html(parts["made"])).replace(
        "{{left}}", _html(_left_note(left))).replace("{{pack}}", script).replace("{{app}}", APP)


def _pack_pages(pages):
    return "{" + ",".join(f"{json.dumps(k)}:{_js_string(v)}" for k, v in pages.items()) + "}"


def _html(text):
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def write(root):
    """Write the single-file dashboard if this project wants one; return its path, or None."""
    root = Path(root)
    if not wanted(root):
        return None
    target = path(root)
    html, left = fit(root)
    last_left_out.clear()
    last_left_out.update(left)
    if not target.is_file() or target.read_text(encoding="utf-8") != html:
        target.write_text(html, encoding="utf-8")
    return target


def refresh(root):
    """Rewrite it, and the documents' formatted text, after a change, never failing the command that made it."""
    try:
        doctext.write(root)
    except Exception:  # noqa: BLE001 - the documents' text must never stop real work either
        pass
    try:
        subprojects.write(root)
    except Exception:  # noqa: BLE001 - nor must looking for the sub-projects
        pass
    try:
        return write(root)
    except Exception:  # noqa: BLE001 - a stale single-file dashboard must never stop real work
        return None


TEMPLATE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="generator" content="imagineering">
<title>{{title}}</title>
<style>
html, body { margin: 0; height: 100%; }
body { display: flex; flex-direction: column; font: 13px/1.4 system-ui, sans-serif; }
#pack-note { padding: 4px 12px; color: #555; background: #f4f2ec; border-bottom: 1px solid #e2ded3; }
#pack-frame { flex: 1; width: 100%; border: 0; display: block; }
</style>
</head>
<body>
<div id="pack-note">The project's dashboard in one file, made {{made}} on this computer. It is rewritten
whenever the project changes here; reopen it to see the latest.{{left}}</div>
<iframe id="pack-frame" title="Dashboard"></iframe>
<script>
{{pack}}
{{app}}
</script>
</body>
</html>
"""

# The frame shows one page at a time, made from the packed page with its theme, library and data inline.
# Links to other pages in the pack switch the frame; the address's #fragment remembers the page, so a
# browser's back button works.
APP = r"""
(function () {
  var frame = document.getElementById("pack-frame");
  var PAGE = /^(?:\.\/)?([A-Za-z0-9_-]+\.html)(\?[^#]*)?(#.*)?$/;

  function split(href) {
    href = String(href || "");
    if (href.indexOf(HOLON_PACK.viewer) === 0) href = href.slice(HOLON_PACK.viewer.length);
    var m = PAGE.exec(href);
    if (!m) return null;
    var name = m[1] === "registry.html" ? "about.html" : m[1];
    if (!HOLON_PACK.pages[name]) return null;
    return { page: name, search: m[2] || "", hash: m[3] || "" };
  }

  function compose(to) {
    var bundle = { page: to.page, search: to.search, hash: to.hash, base: HOLON_PACK.base };
    var head = "<script>window.HOLON_BUNDLE = " + JSON.stringify(bundle).replace(/</g, "\\u003c") +
      ";<\/script><script>" + HOLON_PACK.library + "<\/script><script>" + HOLON_PACK.data + "<\/script>";
    return HOLON_PACK.pages[to.page]
      .replace(/<link rel="stylesheet" href="theme\.css"[^>]*>/, function () {
        return "<style>" + HOLON_PACK.css + "</style>";
      })
      .replace(/<script src="holon-pages\.js"[^>]*>\s*<\/script>/, function () { return head; });
  }

  function show(to) {
    frame.srcdoc = compose(to);
  }

  window.HOLON_APP = {
    open: function (href) {
      var to = split(href);
      if (!to) return false;
      var wanted = "#" + to.page + to.search + to.hash;
      if (location.hash === wanted) show(to); else location.hash = wanted;
      return true;
    }
  };

  frame.addEventListener("load", function () {
    var doc = frame.contentDocument;
    if (!doc) return;
    if (doc.title) document.title = doc.title;
    doc.addEventListener("click", function (event) {
      var a = event.target && event.target.closest ? event.target.closest("a[href]") : null;
      if (!a || event.defaultPrevented) return;
      var href = a.getAttribute("href");
      if (href.charAt(0) === "#") return;
      if (window.HOLON_APP.open(href)) { event.preventDefault(); return; }
      a.setAttribute("target", "_blank");  // the web, mail and project files open outside the frame
      a.setAttribute("rel", "noopener");
    });
  });

  function route() {
    show(split(location.hash.slice(1)) || { page: "index.html", search: "", hash: "" });
  }
  window.addEventListener("hashchange", route);
  route();
})();
"""

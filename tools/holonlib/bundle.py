"""The dashboard as one file: every page in the viewer, its theme and the project's data packed together.

The standard pages read the project's data from files beside them, so they only work opened from the project
folder in a web browser. App previews (a file preview, a built-in browser) show a page on its own, without the
files next to it. This module writes `Dashboard (single file).html` at the project root: one HTML file that
needs nothing beside it. Each page is shown in a frame made from the packed page, theme, library and data;
links between pages switch the frame instead of leaving the file.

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

from . import doctext, layout

NAME = "Dashboard (single file).html"
IGNORE_LINE = "/" + NAME
SKIP_PAGES = {"registry.html", "theme-preview.html"}  # a redirect stub, and a page for theme work only

LIBRARY_TAG = re.compile(r'<script src="holon-pages\.js"[^>]*>\s*</script>')
THEME_TAG = re.compile(r'<link rel="stylesheet" href="theme\.css"[^>]*>')
RELATIVE_URL = re.compile(r'url\(\s*(["\']?)(?![a-z][a-z0-9+.-]*:|/|#)([^"\')]+)\1\s*\)', re.I)


def path(root):
    return Path(root) / NAME


def wanted(root):
    """Only a compact project whose .gitignore keeps the file out of Git, with its pages built, gets one."""
    root = Path(root)
    ignore = root / ".gitignore"
    return (layout.compact(root) and (root / layout.viewer(root) / "holon-pages.js").is_file()
            and ignore.is_file() and IGNORE_LINE in ignore.read_text(encoding="utf-8").splitlines())


def _inline_css(css, folder):
    """Theme assets (the logo, images) go into the CSS as data: addresses; web addresses are left alone."""
    def swap(match):
        target = (folder / match.group(2)).resolve()
        if not target.is_file():
            return 'url("data:,")'  # a missing asset: nothing to show, and nothing looked for beside the file
        kind = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
        return f'url("data:{kind};base64,{base64.b64encode(target.read_bytes()).decode()}")'
    return RELATIVE_URL.sub(swap, css)


def _data(root):
    """Every data file the pages read, as the HOLON.data(...) calls they already are."""
    root = Path(root)
    files = [layout.HOLON, layout.RUNS, layout.PEOPLE, layout.ACTIONS, layout.IMAGINEERING / "catalogue.js",
             layout.IMAGINEERING / "pages.js", layout.SETTINGS / "me.js"]
    files += sorted(p.relative_to(root) for p in (root / layout.ARTIFACTS).glob("*/records.js"))
    files.append(layout.viewer(root) / doctext.NAME)
    parts = []
    for name in files:
        if (root / name).is_file():
            parts.append((root / name).read_text(encoding="utf-8").replace("</script", "<\\/script"))
    return "\n".join(parts)


def _js_string(text):
    """A JSON string literal that is safe inside a <script> element."""
    return json.dumps(text).replace("</", "<\\/").replace("<!--", "<\\!--")


def build(root):
    """The single-file dashboard's HTML."""
    root = Path(root).resolve()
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
    css = _inline_css(theme.read_text(encoding="utf-8"), viewer) if theme.is_file() else ""
    library = (viewer / "holon-pages.js").read_text(encoding="utf-8")
    match = re.search(r'"name":\s*("(?:[^"\\]|\\.)*")', (root / layout.HOLON).read_text(encoding="utf-8"))
    title = (json.loads(match.group(1)) if match else "Project") + ": dashboard"
    now = datetime.now()
    made = f"{now.day} {now:%b %Y, %H:%M}"
    payload = {
        "pages": pages,
        "css": css,
        "library": library,
        "data": _data(root),
        "base": root.as_uri() + "/",
        "viewer": (root / layout.viewer(root)).as_uri() + "/",
    }
    script = "var HOLON_PACK = {" + ",".join(
        f"{json.dumps(k)}:{_js_string(v) if isinstance(v, str) else _pack_pages(v)}" for k, v in payload.items()
    ) + "};"
    return TEMPLATE.replace("{{title}}", _html(title)).replace("{{made}}", _html(made)).replace(
        "{{pack}}", script).replace("{{app}}", APP)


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
    html = build(root)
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
whenever the project changes here; reopen it to see the latest.</div>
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

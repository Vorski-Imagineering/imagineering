"""The dashboard as one file: every page in the viewer, its theme and the project's data packed together.

The standard pages read the project's data from files beside them, so they only work opened from the project
folder in a web browser. App previews (a file preview, a built-in browser) show a page on its own, without the
files next to it. This module writes `Dashboard (single file).html` at the project root: one HTML file that
needs nothing beside it. Each page is shown in a frame made from the packed page, theme, library and data;
links between pages switch the frame instead of leaving the file.

The pack is compressed (gzip, then base64) into the file, and unpacked by the browser's own
DecompressionStream when the file opens; `unpack(html)` reads it back here. The Claude desktop app's browser
pane opens and reloads a local file only up to 512 KiB (LIMIT), measured on the compressed file. When even
that would be bigger, the longest documents' text is left out first (their pages say so and link to the
file), then the theme's pictures, and the note at the top of the file says what was left out:
`Dashboard.html` in a real browser still shows everything. A file that still does not fit is written whole,
and its note says it is too big for the app's preview.

It is built from the project's viewer folder (the pages `build_pages` put there, and the project's own pages
beside them) and its data files. A comment in its head carries a fingerprint of everything it was made from, so
a command that changed none of it leaves the file alone, unless the file was cut short. It is never committed:
the root .gitignore block lists it, and it is only written once that line is there.
"""
from __future__ import annotations

import base64
import bisect
import gzip
import hashlib
import itertools
import json
import mimetypes
import re
import zlib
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
last_left_out = {}  # what the last write() left out to fit: {"documents": n, "pictures": n}, "too_big" if still over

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


def _data(root):
    """Every data file the pages read, as the HOLON.data(...) calls they already are; the documents' text apart."""
    root = Path(root)
    files = [layout.HOLON, layout.RUNS, layout.PEOPLE, layout.ACTIONS, layout.IMAGINEERING / "catalogue.js",
             layout.IMAGINEERING / "pages.js", layout.SETTINGS / "me.js"]
    files += sorted(p.relative_to(root) for p in (root / layout.ARTIFACTS).glob("*/records.js"))
    files += _time_files(root)
    files.append(layout.viewer(root) / subprojects.NAME)  # made on this computer, when there are sub-projects
    return [(root / name).read_text(encoding="utf-8") for name in files if (root / name).is_file()]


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


LOOKED = re.compile(r'("checked": "\d{4}-\d\d-\d\d)T[^"]*')  # subprojects.write's "about" line
MADE_FROM = re.compile(r"<!-- made from ([0-9a-f]{64}) (\{.*?\}) -->")
PACKED = re.compile(r'var HOLON_PACKED = "([A-Za-z0-9+/=]*)";')
CHUNK = 64 * 1024  # how much text is compressed between two looks at the size


def _packed(text, room=None):
    """(the pack's JSON text, gzipped at level 9 and base64'd; compressed bytes per byte of text).

    Nothing dates the gzip, so the same project gives the same pack. With `room`, compressing stops as soon as
    the pack alone is longer than that, and the first value is None: the rest could only make it longer."""
    raw = text.encode("utf-8")
    squeeze = zlib.compressobj(9, zlib.DEFLATED, 31)  # 31: a gzip header and trailer
    out = bytearray()
    for start in range(0, len(raw), CHUNK):
        out += squeeze.compress(raw[start:start + CHUNK])
        if room is not None and len(out) * 4 // 3 > room:
            return None, len(out) / (start + CHUNK)
    out += squeeze.flush()
    pack = base64.b64encode(out).decode("ascii")
    return pack if room is None or len(pack) <= room else None, len(out) / len(raw)


def unpack(html):
    """The file's HTML with its compressed pack swapped for the plain `var HOLON_PACK = {...};` it was made from."""
    def plain(match):
        return "var HOLON_PACK = " + gzip.decompress(base64.b64decode(match.group(1))).decode("utf-8") + ";"
    return PACKED.sub(plain, html, count=1)


def build(root):
    """The single-file dashboard's HTML, made to fit in LIMIT where it can."""
    return fit(root)[0]


def fit(root):
    """(html, left_out): the dashboard in one file, and what was left out to keep it within LIMIT.

    Everything goes in when it fits. Otherwise every document's text is first left out, then put back,
    shortest first, while there is room: the most documents stay readable. Only if it still doesn't fit
    without any document's text are the theme's pictures left out, biggest first. A file that still doesn't
    fit is written whole anyway, saying so (left_out carries "too_big"): a real browser opens it. Every size
    is the compressed file's, as it is written; a try that is already over LIMIT is not compressed to its end."""
    return _fit(_parts(Path(root).resolve()))


def _fit(parts):
    texts = parts["texts"]
    whole = _payload(parts, texts)
    pack, rate = _packed(whole, LIMIT)
    html = pack and _page(parts, pack)
    if html and _size(html) <= LIMIT:
        return html, {}
    if not texts and not parts["assets"]:
        left = {"too_big": True}
        return _assemble(parts, texts, (), left), left
    texts = texts or []
    long = sorted((e for e in texts if e.get("html")), key=lambda e: len(json.dumps(e["html"])))  # shortest first

    def attempt(keep, pictures=()):
        """(html, left, rate) with this many documents' text; html is None when that is over LIMIT."""
        kept = {e["id"] for e in long[:keep]}
        chosen = [e if not e.get("html") or e["id"] in kept else _stub(e) for e in texts]
        left = {"documents": len(long) - keep, "pictures": len(pictures)}
        pack, rate = _packed(_payload(parts, chosen if texts else None, pictures), LIMIT)
        html = pack and _page(parts, pack, left)
        return html if html and _size(html) <= LIMIT else None, left, rate

    # The most documents that fit, shortest first: compressed sizes are not additive, so counts are tried, until
    # one fits and the next doesn't. The last try's compression says which count to try, and is close; after three, step down from
    # there (one, two, four fewer), and halve what is left between.
    # Lengths are the bytes that get compressed, whatever the alphabet.
    totals = list(itertools.accumulate(_size(json.dumps(e["html"], ensure_ascii=False)) for e in long))
    fixed = _size(whole) - (totals[-1] if totals else 0)
    best, low, high, tries = None, 1, len(long) - 1, 0  # all of them did not fit
    while low <= high:
        middle = (low + high) // 2
        if tries < 3:
            middle = min(max(bisect.bisect_right(totals, LIMIT * 3 / 4 / rate - fixed), low), high)
        elif not best:
            middle = max(high - (2 ** (tries - 3) - 1), low)
        tries += 1
        html, left, rate = attempt(middle)
        if html:
            best, low = (html, left), middle + 1
        else:
            high = middle - 1
    if best:
        return best
    pictures = list(parts["assets"])
    for gone in range(len(pictures) + 1):
        html, left, _ = attempt(0, pictures[:gone])
        if html:
            return html, left
    left["too_big"] = True
    return _assemble(parts, [_stub(e) if e.get("html") else e for e in texts] or None, pictures, left), left


def _size(text):
    return len(text.encode("utf-8"))


def _parts(root):
    """What every version of the file shares: the pages, the theme, the library, the data, the title, the time and
    the fingerprint of it all; and the documents' text, which a version may leave out."""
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
    parts = {
        "root": root, "viewer": viewer, "pages": pages, "css": css, "assets": _assets(css, viewer),
        "data": _data(root), "texts": _texts(root),
        "library": (viewer / "holon-pages.js").read_text(encoding="utf-8"),
        "title": (json.loads(match.group(1)) if match else "Project") + ": dashboard",
        "made": f"{now.day} {now:%b %Y, %H:%M}",
    }
    # Everything the file is made from but the time: what goes in it, the limit it must fit, and this module.
    # The sub-projects are looked for by every command, so of when that was only the day counts.
    data = [LOOKED.sub(r"\1", text, count=1) if text.startswith('HOLON.data("sub-projects"') else text
            for text in parts["data"]]
    made_from = [_payload(dict(parts, data=data), parts["texts"]), parts["title"], str(LIMIT),
                 Path(__file__).read_text(encoding="utf-8")]
    parts["fingerprint"] = hashlib.sha256("\0".join(made_from).encode("utf-8")).hexdigest()
    return parts


def _left_note(left):
    left = left or {}
    note = ""
    what = []
    if left.get("documents"):
        n = left["documents"]
        what.append(f"the text of its {n} longest document{'s' if n != 1 else ''}")
    if left.get("pictures"):
        what.append("the theme's pictures")
    if what:
        note = (" To fit the app's preview it leaves out " + " and ".join(what) +
                "; Dashboard.html, opened in your own browser, shows everything.")
    if left.get("too_big"):
        note += " It is too big for the Claude app's preview even so; open Dashboard.html in your own browser."
    return note


def size_line(left):
    """The line build-pages prints about what the single file left out or could not fit, or ""."""
    left = left or {}
    lines = []
    if left.get("documents") or left.get("pictures"):
        lines.append(f"{NAME} is over the app preview's {LIMIT // 1024} KB, so it leaves out "
                     f"{left.get('documents', 0)} documents' text and {left.get('pictures', 0)} theme pictures; "
                     "Dashboard.html in a browser shows everything.")
    if left.get("too_big"):
        lines.append(f"{NAME} is over the app preview's {LIMIT // 1024} KB even compressed; "
                     "open Dashboard.html in a browser.")
    return "\n".join(lines)


def _payload(parts, texts, pictures=()):
    """The pack's JSON text: the pages, theme, library and data, with these documents' text."""
    data = list(parts["data"])
    if texts is not None:
        data.append(datafile.dumps("doc-texts", texts, order=TEXT_ORDER, compact=True))
    return json.dumps({
        "pages": parts["pages"],
        "css": _inline_css(parts["css"], parts["viewer"], pictures),
        "library": parts["library"],
        "data": "\n".join(data).replace("</script", "<\\/script"),
        "base": parts["root"].as_uri() + "/",
        "viewer": parts["viewer"].as_uri() + "/",
    }, ensure_ascii=False)


def _page(parts, pack, left=None):
    """The file's HTML around a compressed pack."""
    return TEMPLATE.replace("{{title}}", _html(parts["title"])).replace("{{made}}", _html(parts["made"])).replace(
        "{{from}}", f"{parts['fingerprint']} {json.dumps(left or {})}").replace(
        "{{left}}", _html(_left_note(left))).replace("{{pack}}", f'var HOLON_PACKED = "{pack}";').replace("{{app}}", APP)


def _assemble(parts, texts, pictures=(), left=None):
    return _page(parts, _packed(_payload(parts, texts, pictures))[0], left)


def _html(text):
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def write(root):
    """Write the single-file dashboard if this project wants one; return its path, or None."""
    root = Path(root)
    if not wanted(root):
        return None
    target = path(root)
    parts = _parts(root.resolve())
    left = _left_if_current(target, parts["fingerprint"])
    if left is None:
        html, left = _fit(parts)
        target.write_text(html, encoding="utf-8")
    last_left_out.clear()
    last_left_out.update(left)
    return target


def _left_if_current(target, fingerprint):
    """What the file on disk left out, when it is whole and made from exactly this; None when it must be written."""
    html = target.read_text(encoding="utf-8") if target.is_file() else ""
    match = MADE_FROM.search(html)
    if not match or match.group(1) != fingerprint or not html.endswith("</html>\n"):
        return None
    return json.loads(match.group(2))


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
<!-- made from {{from}} -->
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
  var HOLON_PACK = null;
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

  function route() {
    show(split(location.hash.slice(1)) || { page: "index.html", search: "", hash: "" });
  }

  function start() {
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

    window.addEventListener("hashchange", route);
    route();
  }

  function cannot() {
    document.getElementById("pack-note").textContent = "This browser can't open the dashboard in one file; " +
      "open Dashboard.html in the project folder instead.";
  }

  // The pack is gzipped and base64'd: unpack it with the browser's own DecompressionStream, then show a page.
  if (typeof DecompressionStream !== "function" || typeof Response !== "function") { cannot(); return; }
  var bytes;
  try {
    var raw = atob(HOLON_PACKED);
    bytes = new Uint8Array(raw.length);
    for (var i = 0; i < raw.length; i++) bytes[i] = raw.charCodeAt(i);
  } catch (error) { cannot(); return; }
  new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip"))).text().then(function (text) {
    try { HOLON_PACK = JSON.parse(text); } catch (error) { cannot(); return; }
    start();
  }, cannot);
})();
"""

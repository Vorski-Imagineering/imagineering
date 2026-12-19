"""Turn a project's Markdown document into a styled web page that opens by double-click.

`holon.py doc-page Documents/concept.md` writes `Documents/concept.html` next to it. The page needs nothing
installed and no server: the CSS is inside it, and its photos and map tiles sit in a folder beside it.

What the page shows comes from the document itself:

- the first `# Title` (split at " — " into a title and a subtitle);
- the `- **Key:** value` lines before the first `---`, shown as the page's details, and a `> quote` there;
- every `## ` section as a card, numbered when its heading is (`## 3. What success looks like`);
- **Decided**, **Proposed**, **Open**, **Gap** and **Agreed** as coloured tags; `high`, `medium`, `low`
  table cells as coloured dots; a table with an empty header row as a key-value table.

Everything else is optional and lives in `<document>.page.json` beside it (see `example_settings()`): the
colours, a line above the title, fact cards from a key-value table, a hero photo, and a place block with
maps from OpenStreetMap and photos from Wikimedia Commons. `--fetch` downloads those once into the media
folder, with the credits each needs; later builds use the copies and need no network.
`place` may also be a list of place blocks, each with its own `section`, and an optional `slot` that puts it at a
`<!-- place: name -->` line in that section instead of at its top.
A line `<!-- figure: name -->` in the Markdown is filled from `<document>.figures/name.html` (or `.svg`) beside
it, so a hand-made diagram or gallery is a source the build reads and survives every rebuild.

Python standard library only, like the rest of the tools.
"""

import hashlib
import html
import json
import math
import re
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

USER_AGENT = "imagineering-doc-page/1.0 (https://github.com/Vorski-Imagineering/imagineering)"
STATUS_WORDS = ("Decided", "Agreed", "Proposed", "Open", "Gap")
STATUS_CLASS = {"decided": "decided", "agreed": "decided", "proposed": "proposed", "open": "open", "gap": "gap"}
MAP_W, MAP_H = 1000, 600


def example_settings():
    """The settings a page can take, with an example value for each."""
    return {
        "eyebrow": "Gaia Evolution Foundation · the 2027 arc",
        "badge": "Summer 2027",
        "colours": {"accent": "#9a5b1e", "accent2": "#2f6b4f", "tint": "#fbf3e6", "glow": "#f4e3c6"},
        "motif": "sun",
        "facts": {"section": "5", "keys": ["Size", "Length", "Place", "Dates"]},
        "media": "page-media",
        "hero": "Slavonice, SZ 01.jpg",
        "place": {
            "section": "7",
            "name": "Slavonice", "lat": 48.9976, "lon": 15.3516,
            "distances": [{"to": "Vienna", "lat": 48.2082, "lon": 16.3738}],
            "maps": [{"caption": "Slavonice between Prague and Vienna", "lat": 49.0, "lon": 15.6, "zoom": 7,
                      "points": [{"label": "Slavonice", "lat": 48.9976, "lon": 15.3516, "kind": "main"},
                                 {"label": "Prague", "lat": 50.0755, "lon": 14.4378, "kind": "city", "side": "left"}]}],
            "photos": ["Slavonice, náměstí Míru, SZ 02.jpg"],
        },
    }


# ---- Markdown ---------------------------------------------------------------------------------

_INLINE = [
    (re.compile(r"`([^`]+)`"), lambda m: f"<code>{m.group(1)}</code>"),
    (re.compile(r"\*\*(.+?)\*\*"), lambda m: f"<strong>{m.group(1)}</strong>"),
    (re.compile(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])"), lambda m: f"<em>{m.group(1)}</em>"),
    (re.compile(r"(?<!\w)_(?!\s)(.+?)(?<!\s)_(?!\w)"), lambda m: f"<em>{m.group(1)}</em>"),
]
_LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
_IMAGE = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)\)")


def inline(text):
    """Inline Markdown: code, bold, italic, links and images, with everything else escaped."""
    links, images = [], []

    def keep(m):
        links.append((m.group(1), m.group(2)))
        return f"\x00{len(links) - 1}\x00"

    def picture(m):
        images.append((m.group(1), m.group(2)))
        return f"\x01{len(images) - 1}\x01"

    text = _IMAGE.sub(picture, text)
    text = _LINK.sub(keep, text)
    text = html.escape(text, quote=False)
    for pattern, repl in _INLINE:
        text = pattern.sub(repl, text)
    text = re.sub(r"\x00(\d+)\x00",
                  lambda m: f'<a href="{html.escape(links[int(m.group(1))][1])}">{inline(links[int(m.group(1))][0])}</a>',
                  text)
    return re.sub(r"\x01(\d+)\x01",
                  lambda m: f'<img src="{html.escape(images[int(m.group(1))][1])}" alt="{html.escape(images[int(m.group(1))][0])}">',
                  text)


def _cells(row):
    return [c.strip() for c in row.strip().strip("|").split("|")]


FIGURE_SLOT = re.compile(r"^<!--\s*figure:\s*([a-z0-9][a-z0-9-]*)\s*-->$")
PLACE_SLOT = re.compile(r"^<!--\s*place:\s*([a-z0-9][a-z0-9-]*)\s*-->$")


def place_marker(name):
    """What a `<!-- place: name -->` line becomes in doc-page's build, for the build to replace."""
    return f"<!--place-slot:{name}-->"


def markdown(text, figure=None):
    """Block Markdown: paragraphs, ### headings, lists, tables, quotes and rules.

    With `figure` (doc-page's build), a line `<!-- figure: name -->` becomes a block holding `figure(name)`, and a
    line `<!-- place: name -->` a marker the build replaces with that place block. Without it, both lines are
    plain text, as for every other caller."""
    out, lines, i = [], text.splitlines(), 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if not stripped:
            i += 1
        elif figure is not None and (m := FIGURE_SLOT.match(stripped)):
            out.append(f'<div class="figure" data-figure="{m.group(1)}">{figure(m.group(1))}</div>')
            i += 1
        elif figure is not None and (m := PLACE_SLOT.match(stripped)):
            out.append(place_marker(m.group(1)))
            i += 1
        elif stripped.startswith("```"):
            kind = stripped[3:].strip().split(" ")[0]
            code = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code.append(lines[i])
                i += 1
            i += 1
            note = f' data-lang="{html.escape(kind)}"' if kind else ""
            out.append(f"<pre{note}><code>{html.escape(chr(10).join(code), quote=False)}</code></pre>")
        elif re.match(r"^(-{3,}|\*{3,})$", stripped):
            out.append("<hr>")
            i += 1
        elif m := re.match(r"^(#{1,6})\s+(.*)", stripped):
            level = len(m.group(1))
            out.append(f"<h{level}>{inline(m.group(2))}</h{level}>")
            i += 1
        elif stripped.startswith("|") and i + 1 < len(lines) and re.match(r"^\|?\s*:?-{2,}", lines[i + 1].strip()):
            head = _cells(stripped)
            i += 2
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(_cells(lines[i]))
                i += 1
            out.append(_table(head, rows))
        elif LIST_ITEM.match(stripped):
            block, i = _list(lines, i, figure is not None)
            out.append(block)
        elif stripped.startswith(">"):
            quote = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                quote.append(lines[i].strip()[1:].strip())
                i += 1
            out.append(f"<blockquote>{markdown(chr(10).join(quote), figure)}</blockquote>")
        else:
            para = [stripped]  # always take this line, so a line that only looks like a block can't stall
            i += 1
            while i < len(lines) and lines[i].strip() and not _starts_block(lines, i, figure is not None):
                para.append(lines[i].strip())
                i += 1
            out.append(f"<p>{inline(' '.join(para))}</p>")
    return "\n".join(out)


LIST_ITEM = re.compile(r"^([-*+]|\d+[.)])\s+(.*)")


def _indent(line):
    line = line.expandtabs(4)
    return len(line) - len(line.lstrip(" "))


def _list(lines, i, slots=False):
    """One list from lines[i], with the lists nested under its items: an item indented two or more spaces past
    this list's own is a sub-item (any depth, ordered and unordered mixed); an indented line that isn't an item
    carries on the item above. A blank line, or an item of the other kind at this level, ends the list."""
    level = _indent(lines[i])
    ordered = bool(re.match(r"^\d", lines[i].strip()))
    items = []  # [text, [nested list html, ...]]
    while i < len(lines):
        s, indent = lines[i].strip(), _indent(lines[i])
        m = LIST_ITEM.match(s)
        if not s or (m and indent < level):
            break
        if m and indent < level + 2:
            if bool(re.match(r"^\d", s)) != ordered:
                break
            items.append([m.group(2), []])
            i += 1
        elif m and items:
            nested, i = _list(lines, i, slots)
            items[-1][1].append(nested)
        elif items and indent > level and not (slots and (FIGURE_SLOT.match(s) or PLACE_SLOT.match(s))):
            items[-1][0] += " " + s
            i += 1
        else:
            break
    tag = "ol" if ordered else "ul"
    return f"<{tag}>" + "".join(f"<li>{inline(text)}{''.join(nested)}</li>" for text, nested in items) + f"</{tag}>", i


def _starts_block(lines, i, slots=False):
    s = lines[i].strip()
    if slots and (FIGURE_SLOT.match(s) or PLACE_SLOT.match(s)):
        return True
    return bool(re.match(r"^(#{1,6}\s|[-*+]\s|\d+[.)]\s|>|\||-{3,}$|```)", s))


def _table(head, rows):
    if all(not h for h in head):
        body = "".join("<tr>" + "".join(f"<td>{_cell(c)}</td>" for c in r) + "</tr>" for r in rows)
        return f'<div class="tbl"><table class="kv"><tbody>{body}</tbody></table></div>'
    th = "".join(f"<th>{inline(h)}</th>" for h in head)
    body = "".join("<tr>" + "".join(f"<td>{_cell(c)}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="tbl"><table><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div>'


def _cell(text):
    if text.lower() in ("high", "medium", "low"):
        return f'<span class="lvl {text.lower()}">{html.escape(text)}</span>'
    return inline(text)


def tags(fragment):
    """Bold status words become coloured tags; a paragraph that is only a tag becomes a small heading."""
    words = "|".join(STATUS_WORDS + tuple(w.lower() for w in STATUS_WORDS))
    fragment = re.sub(rf"<strong>({words})</strong>",
                      lambda m: f'<span class="st {STATUS_CLASS[m.group(1).lower()]}">{m.group(1)}</span>', fragment)
    return re.sub(r'<p>(<span class="st \w+">\w+</span>)</p>', r'<h3 class="sub">\1</h3>', fragment)


# ---- the document -----------------------------------------------------------------------------


def parse(text):
    """Split a document into its title, details, opening quote and sections."""
    lines = text.splitlines()
    title, start = "", 0
    for n, line in enumerate(lines):
        if line.startswith("# "):
            title, start = line[2:].strip(), n + 1
            break
    rest = lines[start:]
    rule = next((n for n, line in enumerate(rest) if line.strip() == "---"), None)
    first_section = next((n for n, line in enumerate(rest) if line.startswith("## ")), len(rest))
    if rule is None or rule > first_section:
        rule = first_section
        front, body = rest[:rule], rest[rule:]
    else:
        front, body = rest[:rule], rest[rule + 1:]
    details, quote, intro = [], [], []
    for line in front:
        if m := re.match(r"^\s*[-*]\s+\*\*(.+?):\*\*\s*(.*)", line):
            details.append((m.group(1), m.group(2)))
        elif line.strip().startswith(">"):
            quote.append(line.strip()[1:].strip())
        elif line.strip():
            intro.append(line)
    sections = []
    for chunk in re.split(r"\n(?=## )", "\n".join(body)):
        chunk = chunk.strip("\n")
        if not chunk.startswith("## "):
            if chunk.strip():
                intro.append(chunk)
            continue
        head, _, content = chunk.partition("\n")
        m = re.match(r"## (\d+)[.)]?\s+(.*)", head)
        number, name = (m.group(1), m.group(2).strip()) if m else ("", head[3:].strip())
        sections.append({"number": number, "name": name, "markdown": content})
    return {"title": title, "details": details, "quote": " ".join(quote), "intro": "\n".join(intro),
            "sections": sections}


def facts(section_markdown, keys):
    """Short fact cards from a key-value table: the value up to its first dash or bracket, and its tag."""
    found = []
    for line in section_markdown.splitlines():
        cells = _cells(line) if line.strip().startswith("|") else []
        if len(cells) == 2 and cells[0] in keys:
            short = re.split(r" — | \(|;", cells[1])[0].strip()
            short = re.sub(r"\*\*(\w+)\*\*", "", short).strip(" —-")
            status = re.search(r"\*\*(%s)\*\*" % "|".join(STATUS_WORDS), cells[1], re.I)
            found.append((cells[0], short, STATUS_CLASS[status.group(1).lower()] if status else None))
    return found


# ---- media: photos from Wikimedia Commons, map tiles from OpenStreetMap ------------------------


def _get(url, tries=6):
    for attempt in range(tries):
        try:
            request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(request, timeout=60) as response:
                return response.read()
        except urllib.error.HTTPError as problem:
            if problem.code != 429 or attempt == tries - 1:
                raise
            time.sleep(5 * (attempt + 1))
    raise RuntimeError(url)


def slug(text):
    text = unicodedata.normalize("NFKD", text.replace("ı", "i")).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:60] or "file"


def photo_name(title):
    return slug(title.rsplit(".", 1)[0]) + ".jpg"


def fetch_photo(title, media, credits):
    """Download a Wikimedia Commons photo (1000 px wide at most) and keep its author, licence and page."""
    name = photo_name(title)
    if (media / name).exists() and name in credits:
        return name
    query = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode({
        "action": "query", "format": "json", "titles": "File:" + title, "prop": "imageinfo",
        "iiprop": "url|extmetadata|size", "iiurlwidth": "1000", "iiextmetadatafilter": "Artist|LicenseShortName"})
    page = next(iter(json.loads(_get(query))["query"]["pages"].values()))
    if "imageinfo" not in page:
        raise ValueError(f"Wikimedia Commons has no file called {title!r}")
    info = page["imageinfo"][0]
    meta = info.get("extmetadata", {})
    media.mkdir(parents=True, exist_ok=True)
    (media / name).write_bytes(_get(info.get("thumburl") or info["url"]))
    width, height = info.get("thumbwidth") or info["width"], info.get("thumbheight") or info["height"]
    credits[name] = {"title": title, "page": info["descriptionurl"],
                     "author": re.sub(r"<[^>]+>", "", meta.get("Artist", {}).get("value", "")).strip(),
                     "licence": meta.get("LicenseShortName", {}).get("value", ""), "width": width, "height": height}
    time.sleep(1)
    return name


def project(lat, lon, zoom):
    """Web Mercator: degrees to pixels at a zoom level."""
    n = 256 * 2 ** zoom
    x = (lon + 180) / 360 * n
    y = (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n
    return x, y


def map_tiles(lat, lon, zoom):
    """The tiles covering a MAP_W × MAP_H window around a point, and where each sits in the window."""
    cx, cy = project(lat, lon, zoom)
    x0, y0 = cx - MAP_W / 2, cy - MAP_H / 2
    tiles = []
    for tx in range(int(x0 // 256), int((x0 + MAP_W) // 256) + 1):
        for ty in range(int(y0 // 256), int((y0 + MAP_H) // 256) + 1):
            tiles.append((zoom, tx, ty, tx * 256 - x0, ty * 256 - y0))
    return tiles, (x0, y0)


def tile_name(zoom, x, y):
    return f"osm-{zoom}-{x}-{y}.png"


def fetch_tiles(spec, media):
    tiles, _ = map_tiles(spec["lat"], spec["lon"], spec["zoom"])
    media.mkdir(parents=True, exist_ok=True)
    for zoom, x, y, _, _ in tiles:
        target = media / tile_name(zoom, x, y)
        if not target.exists():
            target.write_bytes(_get(f"https://tile.openstreetmap.org/{zoom}/{x}/{y}.png"))
            time.sleep(0.3)


def km(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(h))


# ---- the page ---------------------------------------------------------------------------------


def credit(name, credits):
    c = credits.get(name, {})
    who = html.escape(c.get("author") or "unknown")
    licence = html.escape(c.get("licence", ""))
    return f'Photo: {who}{", " + licence if licence else ""}, via <a href="{html.escape(c.get("page", "#"))}">Wikimedia Commons</a>'


def map_figure(spec, media_href):
    tiles, (x0, y0) = map_tiles(spec["lat"], spec["lon"], spec["zoom"])
    imgs = "".join(
        f'<img src="{media_href}/{tile_name(z, x, y)}" alt="" style="left:{left / MAP_W * 100:.3f}%;top:{top / MAP_H * 100:.3f}%">'
        for z, x, y, left, top in tiles)
    marks = []
    for p in spec.get("points", []):
        px, py = project(p["lat"], p["lon"], spec["zoom"])
        x, y = round(px - x0, 1), round(py - y0, 1)
        label = html.escape(p["label"])
        left = p.get("side") == "left"
        tx, anchor = (x - 14, "end") if left else (x + 14, "start")
        kind = p.get("kind", "spot")
        if kind == "main":
            marks.append(f'<circle cx="{x}" cy="{y}" r="26" class="pulse"/><circle cx="{x}" cy="{y}" r="11" class="mk-main"/>'
                         f'<circle cx="{x}" cy="{y}" r="4" fill="#fff"/>'
                         f'<text x="{x - 20 if left else x + 20}" y="{y + 8}" text-anchor="{anchor}" class="lb lb-main">{label}</text>')
        elif kind == "city":
            marks.append(f'<circle cx="{x}" cy="{y}" r="6" class="mk-city"/>'
                         f'<text x="{tx}" y="{y + 6}" text-anchor="{anchor}" class="lb">{label}</text>')
        else:
            marks.append(f'<circle cx="{x}" cy="{y}" r="8" class="mk-spot"/>'
                         f'<text x="{tx}" y="{y + 6}" text-anchor="{anchor}" class="lb lb-spot">{label}</text>')
    caption = html.escape(spec.get("caption", ""))
    return (f'<figure class="map"><div class="map-box" role="img" aria-label="Map: {caption}"><div class="tiles">{imgs}</div>'
            f'<svg viewBox="0 0 {MAP_W} {MAP_H}" preserveAspectRatio="xMidYMid slice">{"".join(marks)}</svg></div>'
            f'<figcaption>{caption}</figcaption></figure>')


def place_block(place, media_href, credits):
    parts = []
    if place.get("maps"):
        parts.append('<div class="maps">' + "".join(map_figure(m, media_href) for m in place["maps"]) + "</div>")
    here = (place.get("lat"), place.get("lon"))
    if place.get("distances") and None not in here:
        chips = "".join(f'<span class="chip">≈ {round(km(here, (d["lat"], d["lon"])), -1):.0f} km to {html.escape(d["to"])}</span>'
                        for d in place["distances"])
        parts.append(f'<div class="chips">{chips}<span class="chip muted">as the crow flies</span></div>')
    photos = []
    for title in place.get("photos", []):
        name = photo_name(title)
        c = credits.get(name, {})
        wide = " wide" if c.get("width") and c.get("height") and c["width"] / c["height"] > 2 else ""
        alt = html.escape(title.rsplit(".", 1)[0])
        photos.append(f'<figure class="ph{wide}"><img loading="lazy" src="{media_href}/{name}" alt="{alt}">'
                      f'<figcaption>{credit(name, credits)}</figcaption></figure>')
    if photos:
        parts.append('<div class="gallery">' + "".join(photos) + "</div>")
    if place.get("maps"):
        link = ""
        if None not in here:
            name = html.escape(place.get("name", "it"))
            link = (f' <a href="https://www.openstreetmap.org/?mlat={here[0]}&amp;mlon={here[1]}#map=13/{here[0]}/{here[1]}">'
                    f"Open {name} in OpenStreetMap ↗</a>")
        parts.append(f'<p class="mapcredit">Maps © <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors.{link}</p>')
    return '<div class="place">' + "".join(parts) + "</div>"


def _sibling_links(fragment, folder):
    """A link to a sibling document that has (or is getting) a page of its own points at that page."""
    def swap(m):
        target = m.group(1)
        if "/" not in target and ((folder / (target + ".html")).exists() or (folder / (target + ".page.json")).exists()):
            return f'href="{target}.html"'
        return m.group(0)
    return re.sub(r'href="([^"/:#]+)\.md"', swap, fragment)


MARK = re.compile(r"\n?<!-- made by holon doc-page: ([0-9a-f]{64}) -->\s*\Z")


class PageEdited(Exception):
    """The page was changed after doc-page made it: the page, not the Markdown, is now its source."""

    def __init__(self, target):
        super().__init__(f"{target} has been edited since doc-page made it, so the page is now the source and a "
                         f"rebuild from the Markdown would lose those edits. Edit the page itself, or rebuild "
                         f"with --force to replace it.")
        self.target = target


def stamp(page):
    """The page with a closing note of what doc-page made, so a later rebuild can tell if it was edited."""
    page = page.rstrip("\n") + "\n"
    return page + f"<!-- made by holon doc-page: {hashlib.sha256(page.encode('utf-8')).hexdigest()} -->\n"


def edited(text):
    """True when the page isn't exactly what doc-page made: changed since, or made before pages were stamped."""
    m = MARK.search(text)
    if not m:
        return True
    return hashlib.sha256(text[:m.start()].rstrip("\n").encode("utf-8") + b"\n").hexdigest() != m.group(1)


def build(source, fetch=False, sibling_pages=(), force=False):
    """Write `<source>.html` beside a Markdown document. Returns the page's path."""
    source = Path(source)
    settings_file = source.with_name(source.stem + ".page.json")
    settings = json.loads(settings_file.read_text(encoding="utf-8")) if settings_file.exists() else {}
    doc = parse(source.read_text(encoding="utf-8"))
    media_name = settings.get("media", "page-media")
    media = source.parent / media_name
    media_href = urllib.parse.quote(media_name)
    credits_file = media / "credits.json"
    credits = json.loads(credits_file.read_text(encoding="utf-8")) if credits_file.exists() else {}

    places = settings.get("place") or []
    if isinstance(places, dict):
        places = [places]
    wanted_photos = ([settings["hero"]] if settings.get("hero") else []) + [t for p in places for t in p.get("photos", [])]
    wanted_maps = [spec for p in places for spec in p.get("maps", [])]
    if fetch:
        for title in wanted_photos:
            fetch_photo(title, media, credits)
        for spec in wanted_maps:
            fetch_tiles(spec, media)
        if credits:
            credits_file.write_text(json.dumps(credits, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    missing = [t for t in wanted_photos if not (media / photo_name(t)).exists()]
    for spec in wanted_maps:
        tiles, _ = map_tiles(spec["lat"], spec["lon"], spec["zoom"])
        missing += [tile_name(z, x, y) for z, x, y, _, _ in tiles if not (media / tile_name(z, x, y)).exists()]
    if missing:
        raise FileNotFoundError(f"{len(missing)} photos or map tiles aren't in {media} yet (first: {missing[0]}). "
                                "Build with --fetch to download them.")

    title, _, subtitle = doc["title"].partition(" — ")
    title = re.sub(r"^(Concept|Draft|Document):\s*", "", title)
    title = title[:1].upper() + title[1:]
    folder = source.parent

    figures_dir = folder / (source.stem + ".figures")
    figures = []

    def figure(name):
        """A figure file's markup, inserted as it is: a token now, swapped in after the text is tagged."""
        found = [f for f in (figures_dir / f"{name}.html", figures_dir / f"{name}.svg") if f.is_file()]
        if not found:
            raise FileNotFoundError(f"The figure slot '{name}' in {source.name} has no file: put it in "
                                    f"{figures_dir.name}/{name}.html or {figures_dir.name}/{name}.svg beside it "
                                    f"(looked in {figures_dir}).")
        if len(found) > 1:
            raise FileNotFoundError(f"The figure slot '{name}' has two files, {found[0]} and {found[1]}: keep one.")
        figures.append(found[0].read_text(encoding="utf-8"))
        return f"\x02{len(figures) - 1}\x02"

    def fix(fragment):
        return _sibling_links(tags(fragment), folder)

    def unfold(fragment):
        """Drop the place slots no item filled, then swap the figures in."""
        fragment = re.sub(r"\n?<!--place-slot:[a-z0-9-]+-->", "", fragment)
        return re.sub("\x02(\\d+)\x02", lambda m: figures[int(m.group(1))], fragment)

    cards, toc = [], []
    for n, section in enumerate(doc["sections"]):
        sid = f"s{section['number']}" if section["number"] else f"x{n}-{slug(section['name'])}"
        body = fix(markdown(section["markdown"], figure))
        top = ""
        for place in places:
            if str(place.get("section", "")) not in (section["number"], section["name"]):
                continue
            block = place_block(place, media_href, credits)
            if not place.get("slot"):
                top += block
                continue
            marker = place_marker(place["slot"])
            if marker not in body:
                raise FileNotFoundError(f"The place block '{place.get('name', place['slot'])}' goes in the slot "
                                        f"'{place['slot']}', but section {section['number'] or section['name']} "
                                        f"has no line <!-- place: {place['slot']} -->.")
            body = body.replace(marker, block + marker, 1)
        body = unfold(top + body)
        css = "sec"
        if n == 0:
            css += " lead"
        if section["name"].lower() == "sources":
            css += " sources"
        num = f'<span class="num">{section["number"]}</span>' if section["number"] else ""
        cards.append(f'<section class="{css}" id="{sid}"><h2>{num}{inline(section["name"])}</h2>{body}</section>')
        toc.append(f'<li><a href="#{sid}"><span class="n">{section["number"]}</span><span>{inline(section["name"])}</span></a></li>')
    if doc["intro"].strip():
        cards.insert(0, f'<section class="sec">{unfold(fix(markdown(doc["intro"], figure)))}</section>')

    details = "".join(f"<div><b>{html.escape(k)}</b>{fix(inline(v))}</div>" for k, v in doc["details"]
                      if k.lower() != "status key")
    fact_cards = ""
    if settings.get("facts"):
        spec = settings["facts"]
        section = next((s for s in doc["sections"] if spec.get("section") in (s["number"], s["name"])), None)
        if section:
            fact_cards = "".join(
                f'<div class="fact"><b>{html.escape(k)}</b>{inline(v)}' + (f' <span class="st {s}">{s}</span>' if s else "")
                + "</div>" for k, v, s in facts(section["markdown"], spec.get("keys", [])))
    colours = {"accent": "#2f6b4f", "accent2": "#c9785b", "tint": "#eef4ee", "glow": "#dfeadf"}
    colours.update(settings.get("colours", {}))
    variables = ";".join(f"--{k}:{v}" for k, v in colours.items() if re.match(r"^#[0-9a-fA-F]{3,8}$", str(v)))
    hero = ""
    if settings.get("hero"):
        name = photo_name(settings["hero"])
        hero = (f'<div class="hero-photo" style="background-image:url(\'{media_href}/{name}\')"></div>'
                f'<div class="hero-credit">{credit(name, credits)}</div>')
    badge = f'<span class="badge">{html.escape(settings["badge"])}</span>' if settings.get("badge") else ""
    eyebrow = f'<div class="eyebrow">{html.escape(settings.get("eyebrow", ""))}{badge}</div>' if settings.get("eyebrow") or badge else ""
    quote = f'<div class="history"><p>{fix(inline(doc["quote"]))}</p></div>' if doc["quote"] else ""
    statuses = set(re.findall(r'class="st (\w+)"', "".join(cards) + fact_cards))
    key = ""
    if statuses:
        legend = {"decided": "Decided", "proposed": "Proposed", "open": "Open", "gap": "Gap"}
        key = '<div class="key"><div class="label">Status</div>' + "".join(
            f'<div><span class="st {c}">{w}</span></div>' for c, w in legend.items() if c in statuses) + "</div>"
    version = next((v for k, v in doc["details"] if k.lower() == "version"), "")
    page = PAGE.format(
        title=html.escape(f"{title} — {subtitle}" if subtitle else title), variables=variables, css=CSS,
        hero=hero, motif=MOTIFS.get(settings.get("motif", ""), ""), eyebrow=eyebrow, h1=html.escape(title),
        subtitle=f'<p class="subtitle">{html.escape(subtitle)}</p>' if subtitle else "",
        details=f'<div class="meta">{details}</div>' if details else "",
        facts=f'<div class="facts">{fact_cards}</div>' if fact_cards else "", quote=quote,
        toc="".join(toc), key=key, cards="".join(cards),
        footer=html.escape((version.split(" ")[0] + " · ") if version else "") + f'made from <a href="{html.escape(source.name)}">{html.escape(source.name)}</a>')
    target = source.with_suffix(".html")
    if target.is_file() and not force and edited(target.read_text(encoding="utf-8", errors="replace")):
        raise PageEdited(target)
    target.write_text(stamp(page), encoding="utf-8")
    return target


MOTIFS = {
    "leaves": """<svg class="motif" viewBox="0 0 400 400" aria-hidden="true"><g fill="none" stroke="var(--accent)" stroke-width="1.4">
<path d="M60 380 C140 300 190 240 330 60"/>
<path d="M150 285 c-40 -10 -70 -40 -78 -80 c40 6 70 36 78 80z" fill="var(--accent)" fill-opacity=".10"/>
<path d="M200 220 c40 -6 70 -34 82 -72 c-40 4 -72 32 -82 72z" fill="var(--accent)" fill-opacity=".10"/>
<path d="M245 165 c-36 -12 -58 -42 -62 -80 c36 10 58 40 62 80z" fill="var(--accent)" fill-opacity=".10"/>
<path d="M290 110 c32 -2 58 -22 70 -54 c-34 2 -60 24 -70 54z" fill="var(--accent)" fill-opacity=".10"/>
<circle cx="330" cy="60" r="10" fill="var(--accent2)" fill-opacity=".35" stroke="var(--accent2)"/></g></svg>""",
    "sun": """<svg class="motif" viewBox="0 0 400 400" aria-hidden="true"><g fill="none" stroke="var(--accent)" stroke-width="1.4">
<circle cx="250" cy="150" r="62" fill="var(--accent)" fill-opacity=".10"/><g stroke-opacity=".7">""" + "".join(
        f'<line x1="{250 + 80 * math.cos(a * math.pi / 8):.1f}" y1="{150 + 80 * math.sin(a * math.pi / 8):.1f}" '
        f'x2="{250 + 104 * math.cos(a * math.pi / 8):.1f}" y2="{150 + 104 * math.sin(a * math.pi / 8):.1f}"/>' for a in range(16)) + """</g>
<path d="M30 380 V300 l35 -35 l35 35 V380 M100 380 V285 l45 -45 l45 45 V380 M190 380 V310 l30 -30 l30 30 V380 M250 380 V270 l50 -50 l50 50 V380"/></g></svg>""",
}

PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<style>:root{{{variables}}}{css}</style>
<script>if(window.self!==window.top)document.documentElement.classList.add('in-frame')</script>
</head><body>
<header class="hero">{hero}{motif}
<div class="hero-inner">
{eyebrow}
<h1>{h1}</h1>
{subtitle}
{details}
{facts}
{quote}
</div></header>
<div class="wrap">
<nav class="toc"><div class="label">Contents</div><ol>{toc}</ol>{key}</nav>
<main>{cards}</main>
</div>
<footer><span>{footer}</span><span>Made with Imagineering</span></footer>
<script>
var links=[].slice.call(document.querySelectorAll('nav.toc a'));
if('IntersectionObserver' in window){{var io=new IntersectionObserver(function(es){{es.forEach(function(e){{if(e.isIntersecting){{links.forEach(function(a){{a.classList.toggle('active',a.getAttribute('href')==='#'+e.target.id)}})}}}})}},{{rootMargin:'-20% 0px -70% 0px'}});
[].forEach.call(document.querySelectorAll('section.sec[id]'),function(s){{io.observe(s)}});}}
</script>
</body></html>
"""

CSS = r"""
/* Inside a workshop slide's frame: the slide gives the title, so the page is only its text, at once. */
html.in-frame nav.toc,html.in-frame footer,html.in-frame .hero h1,html.in-frame .hero .eyebrow,html.in-frame .hero svg.motif,html.in-frame .hero-photo,html.in-frame .hero-credit{display:none}
html.in-frame .hero{background:none;border:0}
html.in-frame .hero-inner{max-width:none;padding:14px 22px 0}
html.in-frame .hero-inner:not(:has(> :not(h1):not(.eyebrow))){display:none}
html.in-frame .wrap{display:block;max-width:none;padding:14px 22px 28px}
html.in-frame body{font-size:16px;line-height:1.55;background:var(--paper)}
html.in-frame section.sec{padding:18px 22px;border-radius:12px;margin-bottom:12px}
html.in-frame section.sec h2{font-size:22px;margin-bottom:10px}
html.in-frame body,html.in-frame section.sec h2{font-family:var(--sans)}
html.in-frame section.lead p:first-of-type::first-letter{float:none;font-size:inherit;padding:0;color:inherit}
:root{--ink:#1f2a24;--muted:#5d6a62;--line:#e3e0d6;--paper:#fffdf8;--bg:#f6f3ea;
--serif:"Iowan Old Style","Palatino Linotype",Palatino,"Book Antiqua",Georgia,serif;
--sans:-apple-system,BlinkMacSystemFont,"Segoe UI",Inter,Roboto,"Helvetica Neue",Arial,sans-serif}
*{box-sizing:border-box}
html{scroll-behavior:smooth;scroll-padding-top:24px}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.65 var(--serif);-webkit-font-smoothing:antialiased}
a{color:var(--accent);text-decoration-thickness:1px;text-underline-offset:3px}
a:hover{color:var(--accent2)}
.hero{position:relative;overflow:hidden;background:linear-gradient(160deg,var(--glow),var(--tint) 55%,var(--paper));border-bottom:1px solid var(--line)}
.hero svg.motif{position:absolute;left:-120px;bottom:-200px;width:520px;height:520px;opacity:.35;pointer-events:none}
.hero-photo{position:absolute;inset:0 0 0 50%;background-size:cover;background-position:center;
-webkit-mask-image:linear-gradient(90deg,transparent,#000 38%);mask-image:linear-gradient(90deg,transparent,#000 38%);opacity:.9}
.hero-credit{position:absolute;right:14px;bottom:8px;font:11px var(--sans);color:#fff;text-shadow:0 1px 3px rgba(0,0,0,.7);z-index:1}
.hero-credit a{color:#fff}
.hero-inner{position:relative;max-width:1180px;margin:0 auto;padding:64px 32px 40px}
.hero-inner h1,.hero-inner .subtitle,.hero-inner .meta,.hero-inner .history{text-shadow:0 0 18px var(--tint),0 0 2px var(--tint)}
.eyebrow{font:600 12px/1.4 var(--sans);letter-spacing:.14em;text-transform:uppercase;color:var(--accent)}
.badge{display:inline-block;margin-left:10px;padding:2px 10px;border-radius:99px;background:var(--accent);color:#fff;letter-spacing:.08em}
h1{font-weight:500;font-size:clamp(34px,4.6vw,56px);line-height:1.08;margin:18px 0 6px;max-width:11em;letter-spacing:-.01em}
.subtitle{font-size:clamp(19px,2vw,24px);color:var(--muted);font-style:italic;max-width:26em;margin:0 0 28px}
.meta{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px 28px;font:14px/1.5 var(--sans);max-width:600px}
.meta div{border-left:2px solid var(--accent);padding-left:12px}
.meta b{display:block;font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:var(--muted);font-weight:600}
.facts{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin-top:30px;max-width:1100px}
.fact{background:rgba(255,255,255,.75);backdrop-filter:blur(4px);border:1px solid var(--line);border-radius:14px;padding:14px 16px;font:14px/1.45 var(--sans)}
.fact b{display:block;font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:var(--accent);margin-bottom:4px}
.history{margin-top:26px;max-width:600px;font-style:italic;color:var(--muted);border-left:3px solid var(--accent2);padding:4px 0 4px 16px}
.history p{margin:0}
.place{margin:4px 0 26px}
.figure{margin:18px 0}
.figure svg{max-width:100%;height:auto}
.maps{display:grid;grid-template-columns:1.25fr 1fr;gap:14px}
figure{margin:0}
.map-box{position:relative;aspect-ratio:5/3;border-radius:14px;overflow:hidden;border:1px solid var(--line);background:#e8e6df}
.map-box .tiles{position:absolute;inset:0;filter:saturate(.55)}
.map-box .tiles img{position:absolute;width:25.6%;height:42.667%;display:block}
.map-box svg{position:absolute;inset:0;width:100%;height:100%}
.map-box svg .lb{font:600 22px var(--sans);fill:#1f2a24;paint-order:stroke;stroke:#fff;stroke-width:5px;stroke-linejoin:round}
.map-box svg .lb-main{font-size:30px;fill:var(--accent)}
.map-box svg .lb-spot{font-weight:500;font-style:italic}
.mk-main{fill:var(--accent);stroke:#fff;stroke-width:3}
.mk-city{fill:#1f2a24;stroke:#fff;stroke-width:2.5}
.mk-spot{fill:#fff;stroke:var(--accent2);stroke-width:4}
.pulse{fill:var(--accent);opacity:.18;transform-box:fill-box;transform-origin:center;animation:pulse 2.6s ease-out infinite}
@keyframes pulse{0%{transform:scale(.4);opacity:.4}100%{transform:scale(1.5);opacity:0}}
figcaption{font:12.5px/1.4 var(--sans);color:var(--muted);margin-top:7px}
figcaption a{color:inherit}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0 18px}
.chip{font:600 12.5px var(--sans);padding:6px 12px;border-radius:99px;background:var(--tint);color:var(--accent)}
.chip.muted{background:none;color:var(--muted);font-weight:400;font-style:italic}
.gallery{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-top:14px}
.gallery .ph img{width:100%;aspect-ratio:4/3;object-fit:cover;border-radius:12px;display:block}
.gallery .ph.wide{grid-column:1/-1}
.gallery .ph.wide img{aspect-ratio:auto;max-height:300px}
.mapcredit{font:12.5px var(--sans);color:var(--muted);margin-top:12px}
.wrap{max-width:1180px;margin:0 auto;padding:40px 32px 80px;display:grid;grid-template-columns:230px minmax(0,1fr);gap:56px}
nav.toc{position:sticky;top:24px;align-self:start;font:13.5px/1.4 var(--sans);max-height:calc(100vh - 48px);overflow:auto}
nav.toc .label{font-size:11px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:var(--muted);margin-bottom:10px}
nav.toc ol{list-style:none;margin:0;padding:0}
nav.toc li{margin:0}
nav.toc a{display:flex;gap:10px;padding:6px 10px;border-radius:8px;color:var(--ink);text-decoration:none}
nav.toc a span.n{color:var(--muted);min-width:1.4em;font-variant-numeric:tabular-nums}
nav.toc a:hover,nav.toc a.active{background:var(--tint);color:var(--accent)}
nav.toc .key{margin-top:22px;padding-top:16px;border-top:1px solid var(--line)}
nav.toc .key div{margin:6px 0}
main{min-width:0}
section.sec{background:var(--paper);border:1px solid var(--line);border-radius:18px;padding:34px 40px;margin-bottom:22px}
section.sec h2{display:flex;align-items:baseline;gap:14px;font-weight:500;font-size:28px;line-height:1.2;margin:0 0 18px}
section.sec h2 .num{font:600 13px var(--sans);color:#fff;background:var(--accent);border-radius:99px;min-width:30px;height:30px;display:inline-flex;align-items:center;justify-content:center;flex:none;transform:translateY(-3px)}
section.lead{background:linear-gradient(135deg,var(--tint),var(--paper))}
section.lead p{font-size:21px;line-height:1.6}
section.lead p:first-of-type::first-letter{float:left;font-size:64px;line-height:.9;padding:6px 10px 0 0;color:var(--accent)}
p{margin:0 0 14px}
ul,ol{padding-left:22px;margin:0 0 14px}
li{margin:6px 0}
li::marker{color:var(--accent)}
strong{font-weight:650}
blockquote{margin:0 0 14px;border-left:3px solid var(--accent2);padding:2px 0 2px 16px;color:var(--muted);font-style:italic}
code{font:14px ui-monospace,SFMono-Regular,Menlo,monospace;background:var(--tint);padding:1px 5px;border-radius:5px}
h3,h4{font-weight:600;margin:22px 0 10px}
h3.sub{font:700 12px/1 var(--sans);letter-spacing:.14em;text-transform:uppercase;margin:26px 0 12px;color:var(--muted)}
.tbl{overflow-x:auto;margin:8px 0 18px;border:1px solid var(--line);border-radius:12px}
table{border-collapse:collapse;width:100%;font:14.5px/1.5 var(--sans)}
th{text-align:left;font-size:11px;letter-spacing:.1em;text-transform:uppercase;color:var(--muted);background:var(--tint);padding:10px 14px;border-bottom:1px solid var(--line)}
td{padding:11px 14px;border-top:1px solid var(--line);vertical-align:top}
tr:first-child td{border-top:0}
tbody tr:hover td{background:#fbfaf5}
table.kv td:first-child{width:150px;font-weight:600;color:var(--accent);font-size:12px;letter-spacing:.08em;text-transform:uppercase;padding-top:13px}
.lvl{display:inline-flex;align-items:center;gap:6px;font-weight:600;font-size:13px;white-space:nowrap}
.lvl::before{content:"";width:9px;height:9px;border-radius:50%;background:#c9a227}
.lvl.high::before{background:#b8473a}.lvl.low::before{background:#5a9a6e}
.st{display:inline-block;font:700 10.5px/1 var(--sans);letter-spacing:.1em;text-transform:uppercase;padding:4px 8px 3px;border-radius:99px;vertical-align:2px;white-space:nowrap}
.st.decided{background:#dcefe2;color:#1f6a3a}
.st.proposed{background:#e3e8f6;color:#344f99}
.st.open{background:#fbecd2;color:#8a5a0e}
.st.gap{background:#f7dcd7;color:#9c3326}
section.sources li{font:14.5px/1.5 var(--sans)}
footer{max-width:1180px;margin:0 auto;padding:0 32px 60px;font:13px/1.5 var(--sans);color:var(--muted);display:flex;justify-content:space-between;gap:20px;flex-wrap:wrap}
@media (max-width:900px){.meta{grid-template-columns:1fr}.maps,.gallery{grid-template-columns:1fr}
.hero-photo{inset:0;opacity:.25;-webkit-mask-image:none;mask-image:none}
.wrap{grid-template-columns:1fr;gap:20px;padding:24px 16px 60px}nav.toc{position:static;max-height:none}
section.sec{padding:24px 20px}.hero-inner{padding:44px 20px 30px}.hero svg.motif{opacity:.2}}
@media print{body{background:#fff;font-size:11pt}.hero{background:none}.hero svg.motif,nav.toc,.pulse,.hero-photo{display:none}
.gallery{grid-template-columns:repeat(2,1fr)}.wrap{display:block;padding:0}
section.sec{border:0;padding:12px 0;break-inside:avoid-page}section.sec h2{break-after:avoid}.fact{background:#fff}a{color:inherit}}
"""

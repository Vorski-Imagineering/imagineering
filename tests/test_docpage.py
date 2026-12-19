"""doc-page: a project's Markdown document as a styled page that opens by double-click."""

import json
import tempfile
import unittest
from pathlib import Path

from tests.support import cli
from holonlib import docpage

DOC = """# Concept: the summer village — a month in a small town

- **Version:** 0.1 (draft) · **Date:** 2026-12-07
- **Lead (responsible):** Ana
- **Part of:** the year's arc; prepared by the [spring gathering](concept-spring.md)
- **Status key:** **Decided** · **Proposed** · **Open**

> This began as something else.

---

## 1. The event in one paragraph

People *live* and work together for a month.

## 5. Format

| | |
|---|---|
| Size | 20–40 |
| Place | Riverside — **decided** (30 Nov) |
| Dates | summer — **open** |

## 7. Place and host

- **Town:** small and quiet.

## 11. Risks

| Risk | How likely | Owner |
|---|---|---|
| Late announcement | high | Ana |

## 13. Decisions

**Decided**
- A month in summer.

**Open**
| Question | Owner |
|---|---|
| Dates | Ana |

## Sources

- [Call notes](../Transcripts/call.md)
"""


class MarkdownTest(unittest.TestCase):
    def test_inline(self):
        self.assertEqual(docpage.inline("a **b** *c* `d` [e](f.md) <x>"),
                         'a <strong>b</strong> <em>c</em> <code>d</code> <a href="f.md">e</a> &lt;x&gt;')

    def test_list_right_after_a_line(self):
        out = docpage.markdown("**Decided**\n- one\n- two")
        self.assertIn("<ul><li>one</li><li>two</li></ul>", out)

    def test_table_right_after_a_line_and_key_value_tables(self):
        self.assertIn("<table><thead>", docpage.markdown("**Open**\n| A | B |\n|---|---|\n| 1 | 2 |"))
        self.assertIn('<table class="kv">', docpage.markdown("| | |\n|---|---|\n| Size | 20 |"))


class NestedListTest(unittest.TestCase):
    """17 December 2026: an indented "- sub" under a list item was glued onto it as text ("Four. - a - b")."""

    def test_nested_lists_at_two_three_and_four_spaces(self):
        for pad in ("  ", "   ", "    "):
            out = docpage.markdown(f"- Four.\n{pad}- a\n{pad}- b\n- Five")
            self.assertEqual(out, "<ul><li>Four.<ul><li>a</li><li>b</li></ul></li><li>Five</li></ul>", repr(pad))

    def test_any_depth_and_mixed_kinds(self):
        text = "1. One\n   - a\n     1. deep\n     2. deeper\n   - b\n2. Two\n  1. x\n  - y"
        self.assertEqual(docpage.markdown(text),
                         "<ol><li>One<ul><li>a<ol><li>deep</li><li>deeper</li></ol></li><li>b</li></ul></li>"
                         "<li>Two<ol><li>x</li></ol><ul><li>y</li></ul></li></ol>")

    def test_a_wrapped_line_still_joins_its_item(self):
        self.assertEqual(docpage.markdown("- one\n  carries on\n  - sub\n    goes on"),
                         "<ul><li>one carries on<ul><li>sub goes on</li></ul></li></ul>")


class BuildTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.folder = Path(self.tmp.name)
        self.doc = self.folder / "concept-summer.md"
        self.doc.write_text(DOC, encoding="utf-8")
        (self.folder / "concept-spring.md").write_text("# Spring\n", encoding="utf-8")
        (self.folder / "concept-spring.page.json").write_text("{}", encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def test_page_without_settings(self):
        (self.folder / "concept-spring.page.json").unlink()
        page = docpage.build(self.doc).read_text(encoding="utf-8")
        self.assertIn("<h1>The summer village</h1>", page)
        self.assertIn("a month in a small town", page)
        self.assertIn('id="s13"', page)
        self.assertIn('<h3 class="sub"><span class="st decided">Decided</span></h3>', page)
        self.assertIn('<span class="lvl high">high</span>', page)
        self.assertIn('<table class="kv">', page)
        self.assertNotIn("Status key", page)
        self.assertIn('href="concept-spring.md"', page)  # no page for it yet: keep the Markdown link
        self.assertIn('href="../Transcripts/call.md"', page)
        self.assertNotIn("<script src", page)

    def test_sibling_page_links_and_facts(self):
        (self.folder / "concept-summer.page.json").write_text(json.dumps(
            {"badge": "Summer", "facts": {"section": "5", "keys": ["Size", "Place", "Dates"]},
             "colours": {"accent": "#123456", "tint": "url(evil)"}}), encoding="utf-8")
        page = docpage.build(self.doc).read_text(encoding="utf-8")
        self.assertIn('href="concept-spring.html"', page)
        self.assertIn('<div class="fact"><b>Place</b>Riverside <span class="st decided">decided</span></div>', page)
        self.assertIn("--accent:#123456", page)
        self.assertNotIn("evil", page)

    def test_place_needs_its_media_and_says_how_to_get_it(self):
        settings = {"media": "media", "place": {"section": "7", "name": "Riverside", "lat": 49.0, "lon": 15.3,
                    "maps": [{"caption": "Where", "lat": 49.0, "lon": 15.3, "zoom": 7,
                              "points": [{"label": "Riverside", "lat": 49.0, "lon": 15.3, "kind": "main"}]}],
                    "distances": [{"to": "Vienna", "lat": 48.2082, "lon": 16.3738}]}}
        (self.folder / "concept-summer.page.json").write_text(json.dumps(settings), encoding="utf-8")
        with self.assertRaisesRegex(FileNotFoundError, "--fetch"):
            docpage.build(self.doc)
        tiles, _ = docpage.map_tiles(49.0, 15.3, 7)
        (self.folder / "media").mkdir()
        for zoom, x, y, _, _ in tiles:
            (self.folder / "media" / docpage.tile_name(zoom, x, y)).write_bytes(b"png")
        page = docpage.build(self.doc).read_text(encoding="utf-8")
        place = page.index('<div class="place">')
        self.assertGreater(place, page.index('id="s7"'))
        self.assertLess(place, page.index("small and quiet"))
        self.assertIn('src="media/osm-7-', page)
        self.assertIn("OpenStreetMap</a> contributors", page)
        self.assertIn("km to Vienna", page)

    def test_command(self):
        code, out, err = cli(self.folder, "doc-page", str(self.doc), who=None)
        self.assertEqual(code, 0, err)
        self.assertTrue((self.folder / "concept-summer.html").exists())
        code, out, err = cli(self.folder, "doc-page", "--example-settings", who=None)
        self.assertEqual(code, 0, err)
        self.assertIn("place", json.loads(out))
        code, out, err = cli(self.folder, "doc-page", str(self.folder / "nope.txt"), who=None)
        self.assertNotEqual(code, 0)


    def test_a_page_shown_in_a_workshop_frame_is_only_its_text(self):
        # Victor, 18 December 2026: in a slide's frame the title band and the contents took most of the height.
        self.assertIn("window.self!==window.top", docpage.PAGE)
        for rule in ("html.in-frame nav.toc", "html.in-frame .hero h1", "html.in-frame .wrap{display:block"):
            self.assertIn(rule, docpage.CSS)


class FigureAndPlaceSlotTest(unittest.TestCase):
    """#65: hand-made diagrams and galleries were lost on every rebuild, and photos could only sit at the top of
    one section."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.folder = Path(self.tmp.name)
        self.doc = self.folder / "concept-summer.md"
        self.doc.write_text(DOC.replace("- **Town:** small and quiet.",
                                        "- **Town:** small and quiet.\n\n<!-- figure: town -->\n\nAfter the figure."),
                            encoding="utf-8")
        self.figures = self.folder / "concept-summer.figures"
        self.figures.mkdir()
        (self.figures / "town.svg").write_text("<svg><text>Town</text></svg>", encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def settings(self, settings):
        (self.folder / "concept-summer.page.json").write_text(json.dumps(settings), encoding="utf-8")

    def test_the_slot_is_filled_where_it_stands(self):
        page = docpage.build(self.doc).read_text(encoding="utf-8")
        figure = page.index('<div class="figure" data-figure="town"><svg><text>Town</text></svg></div>')
        self.assertGreater(figure, page.index('id="s7"'))
        self.assertGreater(figure, page.index("small and quiet"))
        self.assertLess(figure, page.index("After the figure."))
        self.assertLess(figure, page.index('id="s11"'))
        self.assertNotIn("&lt;!-- figure", page)

    def test_a_missing_figure_file_stops_the_build(self):
        (self.figures / "town.svg").unlink()
        with self.assertRaises(FileNotFoundError) as caught:
            docpage.build(self.doc)
        self.assertIn("town", str(caught.exception))
        self.assertIn("concept-summer.figures/town.html", str(caught.exception))
        self.assertFalse((self.folder / "concept-summer.html").exists())

    def test_two_files_for_one_slot_stop_the_build(self):
        (self.figures / "town.html").write_text("<p>Town</p>", encoding="utf-8")
        with self.assertRaises(FileNotFoundError) as caught:
            docpage.build(self.doc)
        self.assertIn("town.html", str(caught.exception))
        self.assertIn("town.svg", str(caught.exception))

    def test_the_figure_survives_rebuilds_without_force(self):
        for badge in ("One", "Two"):
            self.settings({"badge": badge})
            page = docpage.build(self.doc).read_text(encoding="utf-8")
            self.assertIn(badge, page)
            self.assertIn('<div class="figure" data-figure="town"><svg><text>Town</text></svg></div>', page)

    def test_other_callers_see_the_slot_line_as_today(self):
        self.assertEqual(docpage.markdown("<!-- figure: town -->"), "<p>&lt;!-- figure: town --&gt;</p>")
        self.assertEqual(docpage.markdown("text\n<!-- figure: town -->"),
                         "<p>text &lt;!-- figure: town --&gt;</p>")

    def test_a_slot_right_under_a_line_of_text_starts_its_own_block(self):
        out = docpage.markdown("Some text.\n<!-- figure: town -->", figure=lambda name: f"[{name}]")
        self.assertEqual(out, '<p>Some text.</p>\n<div class="figure" data-figure="town">[town]</div>')

    def test_a_slot_indented_under_a_list_item_is_still_a_slot(self):
        # Review of #65: an indented line under a list item was glued onto the item as text.
        out = docpage.markdown("- item\n  <!-- figure: town -->", figure=lambda name: f"[{name}]")
        self.assertEqual(out, '<ul><li>item</li></ul>\n<div class="figure" data-figure="town">[town]</div>')
        self.assertEqual(docpage.markdown("- item\n  <!-- figure: town -->"), "<ul><li>item &lt;!-- figure: town --&gt;</li></ul>")

    def photos(self, *titles):
        (self.folder / "media").mkdir(exist_ok=True)
        for title in titles:
            (self.folder / "media" / docpage.photo_name(title)).write_bytes(b"jpg")

    def test_place_as_a_list_puts_each_block_in_its_own_section(self):
        self.photos("File:Hall.jpg", "File:Square.jpg")
        self.settings({"media": "media", "place": [{"section": "5", "photos": ["File:Square.jpg"]},
                                                   {"section": "7", "photos": ["File:Hall.jpg"]}]})
        page = docpage.build(self.doc).read_text(encoding="utf-8")
        self.assertEqual(page.count('<div class="place">'), 2)
        first, second = [i for i in range(len(page)) if page.startswith('<div class="place">', i)]
        self.assertTrue(page.index('id="s5"') < first < page.index('id="s7"') < second < page.index('id="s11"'))
        self.assertIn(docpage.photo_name("File:Square.jpg"), page[first:second])
        self.assertIn(docpage.photo_name("File:Hall.jpg"), page[second:])

    def test_a_place_slot_puts_the_block_where_the_line_is(self):
        self.photos("File:Hall.jpg")
        self.doc.write_text(self.doc.read_text(encoding="utf-8").replace(
            "After the figure.", "After the figure.\n\n<!-- place: hall -->\n\n<!-- place: unused -->"),
            encoding="utf-8")
        self.settings({"media": "media", "place": [{"section": "7", "name": "Hall", "slot": "hall",
                                                    "photos": ["File:Hall.jpg"]}]})
        page = docpage.build(self.doc).read_text(encoding="utf-8")
        self.assertGreater(page.index('<div class="place">'), page.index("small and quiet"))
        self.assertGreater(page.index('<div class="place">'), page.index("After the figure."))
        self.assertLess(page.index('<div class="place">'), page.index('id="s11"'))
        self.assertNotIn("place: ", page)
        self.doc.write_text(self.doc.read_text(encoding="utf-8").replace("<!-- place: hall -->", ""),
                            encoding="utf-8")
        with self.assertRaises(FileNotFoundError) as caught:
            docpage.build(self.doc)
        for word in ("Hall", "hall", "7"):
            self.assertIn(word, str(caught.exception))


if __name__ == "__main__":
    unittest.main()

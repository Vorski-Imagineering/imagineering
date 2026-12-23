"""The single-file dashboard: every page, the theme and the data in one file that needs nothing beside it."""

import base64
import gzip
import os
import random
import re
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest import mock

from tests.support import PLUGIN, cli
from tests.test_sync import git
from holonlib import bundle, datafile, doctext, layout, model


class _Project(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        git(self.root, "init", "-q", "-b", "main")
        code, _, err = cli(self.root, "init", "--name", "Demo <Village>", "--short", "demo", "--kind", "project",
                           "--plugin", str(PLUGIN), "--why", "start")
        self.assertEqual(code, 0, err)
        self.file = self.root / bundle.NAME

    def tearDown(self):
        self.tmp.cleanup()

    def html(self):
        return self.file.read_text(encoding="utf-8")

    def unpacked(self):
        return bundle.unpack(self.html())


class BundleTest(_Project):
    def test_built_with_the_pages_and_kept_out_of_git(self):
        self.assertTrue(self.file.is_file())
        self.assertIn(bundle.IGNORE_LINE, (self.root / ".gitignore").read_text(encoding="utf-8").splitlines())
        status = git(self.root, "status", "--porcelain", "--untracked-files=all").stdout
        self.assertNotIn("single file", status)

    def test_needs_nothing_beside_it(self):
        html = self.html()
        # Nothing loaded from beside the file: no script src, no stylesheet link, no relative url() in the theme.
        outer = re.sub(r"<script>.*?</script>", "", html, flags=re.S)
        self.assertNotRegex(outer, r"<script[^>]+src=")
        self.assertNotRegex(outer, r"<link[^>]+stylesheet")
        self.assertIn("HOLON_APP", html)
        # The packed pages' own tags are swapped for inline copies when shown; the swap must find them.
        packed = self.unpacked()
        self.assertIn('<script src=\\"holon-pages.js\\"', packed)
        self.assertNotRegex(packed, r'url\(\\?"?theme/')
        for page in ("index.html", "documents.html", "about.html", "run.html", "decisions.html"):
            self.assertIn(f'"{page}":', packed, page)
        self.assertNotIn('"registry.html":', packed)
        self.assertIn('HOLON.data(\\"holon\\"', packed)

    def test_text_from_data_cannot_close_the_script(self):
        code, _, err = cli(self.root, "add", "person", "--name", "Ana </script><b>", "--organisation", "Acme", "--role", "Tester", "--why", "test")
        self.assertEqual(code, 0, err)
        html = self.html()
        self.assertEqual(html.count("</script>"), 1)  # only the file's own closing tag
        self.assertIn("<title>Demo &lt;Village&gt;: dashboard</title>", html)  # the title is escaped

    def test_pack_is_compressed_and_unpacks(self):
        html = self.html()
        self.assertIn('var HOLON_PACKED = "', html)
        self.assertNotIn("var HOLON_PACK = {", html)
        unpacked = bundle.unpack(html)
        self.assertIn("var HOLON_PACK = {", unpacked)
        self.assertIn('HOLON.data(\\"holon\\"', unpacked)
        with mock.patch.object(bundle, "datetime") as clock:  # the note's "made" minute stays the same
            clock.now.return_value = datetime(2026, 12, 19, 10, 0)
            bundle.write(self.root)
            before = self.file.stat().st_mtime_ns
            os.utime(self.file, ns=(before - 10 ** 9, before - 10 ** 9))  # older, so a rewrite would show
            bundle.write(self.root)
        self.assertEqual(self.file.stat().st_mtime_ns, before - 10 ** 9)  # the same project gives the same file

    def write_at(self, minute):
        """bundle.write as if at this minute; how many times it compressed."""
        with mock.patch.object(bundle, "datetime") as clock, \
                mock.patch.object(bundle, "_packed", wraps=bundle._packed) as packed:
            clock.now.return_value = datetime(2026, 12, 23, 10, minute)
            bundle.write(self.root)
        return packed.call_count

    def test_a_project_that_did_not_change_leaves_the_file_alone(self):
        holon = self.root / layout.HOLON
        holon.write_text(holon.read_text(encoding="utf-8") + "\n// one\n", encoding="utf-8")
        self.assertEqual(self.write_at(0), 1)
        before = self.html()
        self.assertEqual(self.write_at(5), 0)  # nothing compressed, nothing written, though the minute moved on
        self.assertEqual(self.html(), before)
        self.assertIn("made 23 Dec 2026, 10:00 on this computer", before)
        holon.write_text(holon.read_text(encoding="utf-8") + "\n// two\n", encoding="utf-8")
        self.assertEqual(self.write_at(6), 1)
        self.assertIn("// two", self.unpacked())
        self.assertIn("made 23 Dec 2026, 10:06 on this computer", self.html())

    def test_a_damaged_file_is_written_again(self):
        whole = self.html()
        self.file.write_text(whole[:len(whole) // 2], encoding="utf-8")
        bundle.write(self.root)
        self.assertTrue(self.html().endswith("</html>\n"))
        self.assertIn('HOLON.data(\\"holon\\"', self.unpacked())

    def test_packing_is_gzip_level_9_and_stops_early_when_too_long(self):
        rng = random.Random(9)
        text = " ".join(rng.choice(("village", "garden", "water", "school", "příroda")) + str(rng.randrange(999))
                        for _ in range(60000))
        pack, _ = bundle._packed(text)
        self.assertEqual(gzip.decompress(base64.b64decode(pack)).decode("utf-8"), text)
        self.assertEqual(len(base64.b64decode(pack)), len(gzip.compress(text.encode("utf-8"), 9, mtime=0)))
        self.assertEqual(bundle._packed(text, len(pack))[0], pack)
        self.assertIsNone(bundle._packed(text, len(pack) - 1)[0])
        chunks = []
        real = bundle.zlib.compressobj

        def spied(*args):
            squeeze = real(*args)
            return mock.Mock(compress=lambda c: chunks.append(c) or squeeze.compress(c), flush=squeeze.flush)

        with mock.patch.object(bundle.zlib, "compressobj", spied):
            self.assertIsNone(bundle._packed(text, len(pack) // 8)[0])
        self.assertLess(sum(map(len, chunks)), len(text) / 2)  # the rest is never compressed

    def test_app_unpacks_before_routing(self):
        html = self.html()
        self.assertIn('DecompressionStream("gzip")', html)
        self.assertIn("open Dashboard.html in the project folder instead", html)

    def test_rewritten_after_every_change(self):
        self.assertNotIn("Ana Lima", self.unpacked())
        code, _, err = cli(self.root, "add", "person", "--name", "Ana Lima", "--organisation", "Acme", "--role", "Tester", "--why", "test")
        self.assertEqual(code, 0, err)
        self.assertIn("Ana Lima", self.unpacked())

    def test_not_written_where_git_would_pick_it_up(self):
        self.file.unlink()
        ignore = self.root / ".gitignore"
        ignore.write_text(ignore.read_text(encoding="utf-8").replace(bundle.IGNORE_LINE + "\n", ""),
                          encoding="utf-8")
        self.assertIsNone(bundle.write(self.root))
        self.assertFalse(self.file.exists())

    def test_pages_take_their_address_from_the_pack(self):
        js = (PLUGIN / "pages" / "holon-pages.js").read_text(encoding="utf-8")
        self.assertIn("window.HOLON_BUNDLE", js)
        for page in sorted((PLUGIN / "pages").glob("*.html")):
            text = page.read_text(encoding="utf-8")
            if page.name == "registry.html":
                continue  # a redirect stub the pack leaves out
            self.assertIsNone(re.search(r"window\.location\.(search|hash)\b", text), page.name)


class FitTest(_Project):
    """The app's preview opens a file only up to bundle.LIMIT: longest documents' text goes first, then pictures."""

    def setUp(self):
        super().setUp()
        self.viewer = self.root / layout.viewer(self.root)
        noise = random.Random(113)  # each text carries random words too, so compression keeps their order of size

        def text(letter, size):
            return "<p>" + letter * size + " " + base64.b64encode(noise.randbytes(size)).decode() + "</p>"

        texts = [{"id": f"demo:document/{n}", "path": f"{n}.md", "html": text(n[0], size)}
                 for n, size in (("short", 100), ("middle", 3000), ("long", 40000))]
        texts.append({"id": "demo:document/gone", "path": "gone.md", "missing": True})
        datafile.write(self.viewer / doctext.NAME, "doc-texts", texts, order=bundle.TEXT_ORDER)
        self.texts = texts

    def size_without(self, **kept):
        with mock.patch.object(bundle, "LIMIT", 10 ** 9):
            return bundle._size(bundle._assemble(bundle._parts(self.root.resolve()), kept.get("texts")))

    def test_everything_goes_in_when_it_fits(self):
        bundle.write(self.root)
        self.assertLessEqual(self.file.stat().st_size, bundle.LIMIT)
        self.assertIn("l" * 40000, self.unpacked())
        self.assertNotIn("leaves out", self.html())
        self.assertEqual(bundle.last_left_out, {})

    def test_longest_documents_text_is_left_out_first(self):
        stubs = [bundle._stub(t) if t.get("html") else t for t in self.texts]
        middle = [t if t["id"].endswith("middle") or t["id"].endswith("short") or not t.get("html")
                  else bundle._stub(t) for t in self.texts]
        limit = self.size_without(texts=middle) + 2048  # room for short and middle, not long
        self.assertGreater(self.size_without(texts=self.texts), limit)
        with mock.patch.object(bundle, "LIMIT", limit):
            bundle.write(self.root)
        self.assertLessEqual(self.file.stat().st_size, limit)
        html = self.unpacked()
        self.assertIn("s" * 100, html)
        self.assertIn("m" * 3000, html)
        self.assertNotIn("l" * 1000, html)
        self.assertIn('\\"left_out\\": true', html)
        self.assertIn('\\"missing\\": true', html)  # a missing file stays as it was
        self.assertIn("leaves out the text of its 1 longest document;", html)
        self.assertEqual(bundle.last_left_out, {"documents": 1, "pictures": 0})
        self.assertGreater(limit, self.size_without(texts=stubs))

    def test_as_many_documents_as_fit_found_in_few_tries(self):
        self.few_tries("abcdefghijklmnopqrstuvwxyz", (0, 1, 23, 58))

    def test_few_tries_in_any_alphabet(self):
        self.few_tries("абвгдежзийклмнопрстуфхцчшщъьюя", (23,))  # two bytes a letter, six characters escaped

    def few_tries(self, letters, keeps):
        noise = random.Random(148)
        words = ["".join(noise.choices(letters, k=7)) for _ in range(3000)]
        texts = [{"id": f"demo:document/d{n}", "path": f"d{n}.md",
                  "html": "<p>" + " ".join(noise.choice(words) for _ in range(200 + 40 * n)) + "</p>"}
                 for n in range(60)]
        noise.shuffle(texts)
        datafile.write(self.viewer / doctext.NAME, "doc-texts", texts, order=bundle.TEXT_ORDER)
        shortest = sorted(texts, key=lambda t: len(t["html"]))
        parts = bundle._parts(self.root.resolve())

        def size(keep):
            kept = {t["id"] for t in shortest[:keep]}
            return bundle._size(bundle._assemble(parts, [t if t["id"] in kept else bundle._stub(t) for t in texts],
                                                 (), {"documents": 60 - keep, "pictures": 0}))

        for keep in keeps:
            limit = size(keep) + 10
            self.assertGreater(size(keep + 1), limit)
            with mock.patch.object(bundle, "LIMIT", limit), \
                    mock.patch.object(bundle, "_packed", wraps=bundle._packed) as packed:
                html, left = bundle.fit(self.root)
            self.assertEqual(left, {"documents": 60 - keep, "pictures": 0})
            self.assertLessEqual(bundle._size(html), limit)
            if keep == 23:
                self.assertLessEqual(packed.call_count, 5)  # everything, then a few; halving takes seven

    def test_what_was_left_out_is_still_told_when_nothing_changed(self):
        with mock.patch.object(bundle, "LIMIT", self.size_without(texts=self.texts) - 2000):
            bundle.write(self.root)
            left = dict(bundle.last_left_out)
            self.assertEqual(left, {"documents": 1, "pictures": 0})
            bundle.last_left_out.clear()
            with mock.patch.object(bundle, "_packed", wraps=bundle._packed) as packed:
                bundle.write(self.root)
            self.assertEqual(packed.call_count, 0)
            self.assertEqual(bundle.last_left_out, left)
        bundle.write(self.root)  # another limit is a change
        self.assertEqual(bundle.last_left_out, {})
        self.assertIn("l" * 40000, self.unpacked())

    def test_pictures_go_when_documents_are_not_enough(self):
        (self.viewer / "theme").mkdir(exist_ok=True)
        noise = random.Random(126)  # random bytes, so compression cannot shrink the pictures away
        (self.viewer / "theme" / "big.png").write_bytes(b"\x89PNG" + noise.randbytes(30000))
        (self.viewer / "theme" / "small.png").write_bytes(b"\x89PNG" + noise.randbytes(100))
        (self.viewer / "theme.css").write_text('.a { background: url("theme/big.png"); }\n'
                                               '.b { background: url("theme/small.png"); }\n', encoding="utf-8")
        stubs = [bundle._stub(t) if t.get("html") else t for t in self.texts]
        limit = self.size_without(texts=stubs) - 20000  # the big picture must go, the small one can stay
        with mock.patch.object(bundle, "LIMIT", limit):
            bundle.write(self.root)
        self.assertLessEqual(self.file.stat().st_size, limit)
        html = self.unpacked()
        self.assertEqual(html.count("data:image/png;base64"), 1)
        self.assertEqual(bundle.last_left_out, {"documents": 3, "pictures": 1})
        self.assertIn("the text of its 3 longest documents and the theme's pictures;", html)

    def test_written_whole_when_nothing_makes_it_fit(self):
        with mock.patch.object(bundle, "LIMIT", 1000):
            bundle.write(self.root)
        self.assertTrue(self.file.is_file())
        self.assertIn("HOLON_APP", self.html())
        self.assertEqual(bundle.last_left_out["documents"], 3)

    def test_a_year_of_time_and_activities_fits(self):
        """Sized like EMET-docs: three months of activities, a year of time reports and a long actions log."""
        words = ("workshop concept budget village meeting draft review garden water school roof visit call plan "
                 "survey photos report notes partner grant map route tender design permit contract fieldwork "
                 "interview summary agenda invoice minutes timber solar well path market").split()
        rng = random.Random(113)

        def said(n):
            return " ".join(rng.choice(words) for _ in range(n)) + f" #{rng.randrange(10 ** 6)}"

        def stamp(day):
            return f"{day}T{rng.randrange(8, 19):02d}:{rng.randrange(60):02d}:00+01:00"

        year, month = (int(x) for x in model.today().split("-")[:2])
        months = []
        for _ in range(bundle.TIME_MONTHS):
            months.append((year, month))
            year, month = (year, month - 1) if month > 1 else (year - 1, 12)
        people = [f"demo:person/{name}" for name in ("ana", "bo", "chris", "dana", "eli")]
        for y, m in months:
            records, size = [], 0
            while size < 87000:
                day = f"{y:04d}-{m:02d}-{rng.randrange(1, 29):02d}"
                record = {"id": f"demo:activity/{rng.randrange(16 ** 8):08x}", "who": rng.choice(people),
                          "start": stamp(day), "end": stamp(day), "kind": rng.choice(["meeting", "work", "call"]),
                          "what": said(8), "source": "calendar", "ref": f"cal-{rng.randrange(10 ** 9)}",
                          "written": {"by": rng.choice(people), "via": "assistant", "at": stamp(day)}}
                records.append(record)
                size += len(str(record))
            datafile.write(self.root / layout.ACTIVITIES / f"{y:04d}-{m:02d}.js", f"activities/{y:04d}-{m:02d}",
                           records, order=model.ORDER["activity"], compact=True)
        reports, size = [], 0
        while size < 64000:
            day = f"{months[0][0]:04d}-{rng.randrange(1, 13):02d}-{rng.randrange(1, 29):02d}"
            reports.append({"id": f"demo:time/{rng.randrange(16 ** 8):08x}", "who": rng.choice(people), "day": day,
                            "tz": "Europe/Prague", "hours": rng.randrange(1, 33) / 4,
                            "lines": [{"hours": rng.randrange(1, 9) / 4, "what": said(6)} for _ in range(2)],
                            "confirmed": stamp(day)})
            size += len(str(reports[-1]))
        datafile.write(self.root / layout.TIME / f"{months[0][0]:04d}.js", f"time/{months[0][0]:04d}", reports,
                       order=model.ORDER["time"], compact=True)
        actions, size = [], 0
        while size < 150000:
            day = f"{months[0][0]:04d}-{rng.randrange(1, 13):02d}-{rng.randrange(1, 29):02d}"
            actions.append({"when": stamp(day), "who": rng.choice(people), "did": rng.choice(["add", "update"]),
                            "on": f"demo:decision/{rng.randrange(16 ** 6):06x}", "why": said(10)})
            size += len(str(actions[-1]))
        datafile.write(self.root / layout.ACTIONS, "actions", actions, order=model.ORDER["action"])
        bundle.write(self.root)
        self.assertGreater(len(bundle.unpack(self.html()).encode("utf-8")), bundle.LIMIT)  # the case is real
        self.assertLessEqual(self.file.stat().st_size, bundle.LIMIT)
        self.assertNotIn("too_big", bundle.last_left_out)

    def test_too_big_says_so(self):
        with mock.patch.object(bundle, "LIMIT", 1000):
            bundle.write(self.root)
        self.assertTrue(self.file.is_file())
        self.assertTrue(bundle.last_left_out["too_big"])
        self.assertIn("too big for the Claude app's preview even so", self.html())
        self.assertIn("even compressed; open Dashboard.html", bundle.size_line(bundle.last_left_out))
        self.assertIn("leaves out 2 documents' text", bundle.size_line({"documents": 2, "pictures": 0}))

    def test_document_page_says_when_its_text_is_left_out(self):
        page = (PLUGIN / "pages" / "document.html").read_text(encoding="utf-8")
        self.assertIn("entry.left_out", page)

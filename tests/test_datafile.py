import tempfile
import unittest
from pathlib import Path

from tests import support  # noqa: F401  (puts tools/ on the path)
from holonlib import datafile
from holonlib.datafile import DataFileError


class DataFileTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_round_trip_is_byte_identical(self):
        records = [{"id": "demo:run/a", "steps": [{"id": "s", "people": []}]}, {"id": "demo:run/b"}]
        text = datafile.dumps("runs", records, order=["id"])
        path = self.dir / "runs.js"
        datafile.write(path, "runs", records, order=["id"])
        name, again = datafile.read(path)
        self.assertEqual(name, "runs")
        self.assertEqual(datafile.dumps(name, again, order=["id"]), text)
        self.assertEqual(path.read_text(encoding="utf-8"), text)

    def test_empty_file_is_two_lines(self):
        self.assertEqual(datafile.dumps("runs", []), 'HOLON.data("runs", [\n]);\n')

    def test_key_order(self):
        text = datafile.dumps("x", [{"z": 1, "title": "t", "id": "a", "b": 2}], order=["id", "title"])
        positions = [text.index(f'"{k}"') for k in ("id", "title", "b", "z")]
        self.assertEqual(positions, sorted(positions))

    def test_every_record_ends_with_comma(self):
        for compact in (False, True):
            text = datafile.dumps("x", [{"id": "a"}, {"id": "b"}], compact=compact)
            lines = text.splitlines()
            closing = [l for l in lines[1:-1] if l.startswith("}") or (compact and l.startswith("{"))]
            self.assertEqual(len(closing), 2, text)
            self.assertTrue(all(l.endswith(",") for l in closing), text)

    def test_compact_one_line_per_record(self):
        text = datafile.dumps("actions", [{"a": 1, "b": [1, 2]}, {"a": 2}], compact=True)
        self.assertEqual(text.splitlines()[1:3], ['{"a": 1, "b": [1, 2]},', '{"a": 2},'])

    def test_non_ascii_kept(self):
        self.assertIn("Zdeněk", datafile.dumps("people", [{"name": "Zdeněk"}]))

    def test_missing_file_reads_empty(self):
        self.assertEqual(datafile.read(self.dir / "nope.js"), (None, []))

    def test_bad_wrapper_raises_with_line(self):
        path = self.dir / "runs.js"
        path.write_text("HOLON.data('runs', [\n]);\n", encoding="utf-8")
        with self.assertRaises(DataFileError) as caught:
            datafile.read(path)
        self.assertEqual(caught.exception.line, 1)

    def test_bad_last_line_raises(self):
        path = self.dir / "runs.js"
        path.write_text('HOLON.data("runs", [\n{"id": "a"},\n]\n', encoding="utf-8")
        with self.assertRaises(DataFileError) as caught:
            datafile.read(path)
        self.assertEqual(caught.exception.line, 3)

    def test_bad_json_raises_with_line(self):
        path = self.dir / "runs.js"
        path.write_text(
            'HOLON.data("runs", [\n{\n  "id": "a",\n  "title": "t"\n  "state": "s"\n},\n]);\n',
            encoding="utf-8",
        )
        with self.assertRaises(DataFileError) as caught:
            datafile.read(path)
        self.assertEqual(caught.exception.line, 5)
        self.assertIn("runs.js:5:", str(caught.exception))

    def test_reads_file_without_trailing_comma(self):
        path = self.dir / "runs.js"
        path.write_text('HOLON.data("runs", [\n{"id": "a"},\n{"id": "b"}\n]);\n', encoding="utf-8")
        self.assertEqual(datafile.read(path), ("runs", [{"id": "a"}, {"id": "b"}]))

    def test_write_leaves_unchanged_file_alone(self):
        path = self.dir / "sub" / "runs.js"
        datafile.write(path, "runs", [{"id": "a"}])
        before = path.stat().st_mtime_ns
        datafile.write(path, "runs", [{"id": "a"}])
        self.assertEqual(path.stat().st_mtime_ns, before)


if __name__ == "__main__":
    unittest.main()

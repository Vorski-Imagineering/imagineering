"""Transcription (tools/transcribe, ported from flow-life): transcript status and stamp, the
confirmation gate, every engine through
fakes (no network, no model, no service), grouping and merging, and model fetching."""
import contextlib
import hashlib
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

from tests.support import PLUGIN

sys.path.insert(0, str(PLUGIN / "tools" / "transcribe"))
import diarize_local  # noqa: E402
import engines as te  # noqa: E402
import transcript  # noqa: E402

KEYS = ("ASSEMBLYAI_API_KEY", "ELEVENLABS_API_KEY", "DEEPGRAM_API_KEY", "GEMINI_API_KEY",
        "CLAUDE_PROJECT_DIR")
REAL_NAME = "visa-case-call.m4a"


class FakeHttp:
    """Answers by (method, url substring), in order; records every request."""

    def __init__(self, routes):
        self.routes = routes  # list of (method, substring, status, headers, body-dict-or-bytes)
        self.log = []

    def request(self, method, url, headers=None, body=None):
        self.log.append({"method": method, "url": url, "headers": headers or {}, "body": body or b""})
        for i, (m, sub, status, hdrs, resp) in enumerate(self.routes):
            if m == method and sub in url:
                if len(self.routes) > 1 and i < len(self.routes) - 1 and \
                        any(r[0] == m and r[1] == sub for r in self.routes[i + 1:]):
                    self.routes.pop(i)
                data = resp if isinstance(resp, bytes) else json.dumps(resp).encode()
                return status, hdrs, data
        return 404, {}, b"{}"


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name).resolve()
        self.env = {k: os.environ.pop(k, None) for k in KEYS}
        self.calls = self.root / "visa/processes/active/2026-x/calls"
        self.calls.mkdir(parents=True)
        self.profile({})

    def tearDown(self):
        self.tmp.cleanup()
        for k, v in self.env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    def profile(self, settings):
        """What the skill would pass as options: the engine, and the engine's settings."""
        self.opts = dict(settings)

    def audio(self, name="a.m4a", data=b"fake audio"):
        p = self.calls / name
        p.write_bytes(data)
        return p

    def cli(self, *args, http=None):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            if args[0] == "run":
                ns = list(args)
                confirm = ns[ns.index("--confirm") + 1] if "--confirm" in ns else None
                speakers = int(ns[ns.index("--speakers") + 1]) if "--speakers" in ns else None
                problem = transcript.check_audio(args[1])
                opts = dict(self.opts)
                engine = opts.pop("transcribe_engine", "local")
                code = 2 if problem else transcript.run(args[1], confirm, speakers, engine, opts,
                                                        http=http, sleep=lambda s: None)
            else:
                code = transcript.main(["transcript.py", *args])
        return code, out.getvalue(), err.getvalue()


class Status(Base):
    def test_none_then_current_then_stale(self):
        a = self.audio()
        self.assertEqual(self.cli("status", str(a))[:2], (1, "none\n"))
        stamp = self.cli("stamp", str(a))[1].strip()
        t = a.with_name("a.transcript.md")
        t.write_text(stamp + "\n# Transcript\n")
        self.assertEqual(self.cli("status", str(a))[:2], (0, f"{t}\n"))
        a.write_bytes(b"fake audio, one byte changed")
        self.assertEqual(self.cli("status", str(a))[:2], (3, "stale\n"))

    def test_owner_note_is_foreign_and_damaged_stamp_is_stale(self):
        a = self.audio()
        t = a.with_name("a.transcript.md")
        t.write_text("My own notes on the call.\n")
        self.assertEqual(self.cli("status", str(a))[:2], (4, "foreign\n"))
        t.write_text("<!-- flow-life:transcript sha256=" + "0" * 63 + "x -->\n")
        self.assertEqual(self.cli("status", str(a))[:2], (3, "stale\n"))

    def test_not_a_recording(self):
        p = self.calls / "a.txt"
        p.write_text("x")
        code, _, err = self.cli("status", str(p))
        self.assertEqual(code, 2)
        self.assertIn(".m4a", err)

    def test_stamp_is_sha256(self):
        a = self.audio(data=b"bytes")
        self.assertEqual(self.cli("stamp", str(a))[1].strip(),
                         f"<!-- imagineering:transcript sha256={hashlib.sha256(b'bytes').hexdigest()} -->")


ASSEMBLY_ROUTES = lambda: [  # noqa: E731
    ("POST", "/v2/upload", 200, {}, {"upload_url": "https://cdn/x"}),
    ("POST", "/v2/transcript", 200, {}, {"id": "t1"}),
    ("GET", "/v2/transcript/t1", 200, {}, {"status": "processing"}),
    ("GET", "/v2/transcript/t1", 200, {}, {"status": "completed", "words": [
        {"text": "Hello.", "start": 0, "end": 500, "speaker": "A"},
        {"text": "Hi,", "start": 600, "end": 900, "speaker": "B"},
        {"text": "there.", "start": 900, "end": 1200, "speaker": "B"},
        {"text": "Bye.", "start": 1300, "end": 1600, "speaker": "A"}]}),
    ("DELETE", "/v2/transcript/t1", 200, {}, {}),
]


class Confirm(Base):
    def test_network_engine_needs_matching_confirmation(self):
        self.profile({"transcribe_engine": "assemblyai"})
        os.environ["ASSEMBLYAI_API_KEY"] = "k"
        a = self.audio()
        for args in (("run", str(a)), ("run", str(a), "--confirm", "deepgram")):
            http = FakeHttp(ASSEMBLY_ROUTES())
            code, out, err = self.cli(*args, http=http)
            self.assertEqual(code, 7, args)
            self.assertIn("--confirm assemblyai", err)
            self.assertEqual(http.log, [], args)

    def test_unknown_engine(self):
        self.profile({"transcribe_engine": "openai"})
        code, _, err = self.cli("run", str(self.audio()))
        self.assertEqual(code, 2)
        self.assertIn("assemblyai", err)

    def test_missing_key_sends_nothing_and_key_never_printed(self):
        self.profile({"transcribe_engine": "assemblyai"})
        a = self.audio()
        http = FakeHttp(ASSEMBLY_ROUTES())
        code, out, err = self.cli("run", str(a), "--confirm", "assemblyai", http=http)
        self.assertEqual(code, 5)
        self.assertIn("ASSEMBLYAI_API_KEY", err)
        self.assertEqual(http.log, [])
        os.environ["ASSEMBLYAI_API_KEY"] = "SENTINEL-KEY-123"
        http = FakeHttp([("POST", "/v2/upload", 500, {}, b"server error")])
        code, out, err = self.cli("run", str(a), "--confirm", "assemblyai", http=http)
        self.assertEqual(code, 6)
        self.assertNotIn("SENTINEL-KEY-123", out + err)


def run_adapter(engine, routes, speakers=True, audio=None, settings=None, **kw):
    http = FakeHttp(routes)
    s = {"transcribe_model": "", "transcribe_language": "", "transcribe_aws_bucket": "b",
         "transcribe_aws_region": "", **(settings or {})}
    words, info = te.ADAPTERS[engine](audio, s, speakers, http, lambda x: None, **kw)
    return te.group_words(words), info, http


class Adapters(Base):
    def setUp(self):
        super().setUp()
        for k in ("ASSEMBLYAI_API_KEY", "ELEVENLABS_API_KEY", "DEEPGRAM_API_KEY", "GEMINI_API_KEY"):
            os.environ[k] = "k"
        self.a = self.audio(REAL_NAME)

    def assert_no_real_name(self, http):
        for r in http.log:
            blob = r["url"] + json.dumps(r["headers"]) + r["body"].decode("latin-1")
            self.assertNotIn("visa-case", blob)

    def assert_three_turns(self, segs):
        self.assertEqual([s["speaker"] for s in segs], ["S1", "S2", "S1"])
        self.assertEqual(segs[1]["text"], "Hi, there.")
        self.assertIsInstance(segs[0]["start"], float)

    def test_assemblyai(self):
        segs, info, http = run_adapter("assemblyai", ASSEMBLY_ROUTES(), audio=self.a)
        self.assert_three_turns(segs)
        self.assertEqual(segs[1]["start"], 0.6)
        self.assertEqual(http.log[-1]["method"], "DELETE")
        self.assertTrue(info["remote_deleted"])
        self.assert_no_real_name(http)
        req = json.loads(http.log[1]["body"])
        self.assertTrue(req["speaker_labels"])

    def test_assemblyai_failed_delete(self):
        routes = ASSEMBLY_ROUTES()[:-1] + [("DELETE", "/v2/transcript/t1", 500, {}, {})]
        _, info, _ = run_adapter("assemblyai", routes, audio=self.a)
        self.assertFalse(info["remote_deleted"])

    def test_failed_delete_is_reported_by_the_cli(self):
        self.profile({"transcribe_engine": "assemblyai"})
        routes = ASSEMBLY_ROUTES()[:-1] + [("DELETE", "/v2/transcript/t1", 500, {}, {})]
        code, out, err = self.cli("run", str(self.a), "--confirm", "assemblyai", http=FakeHttp(routes))
        self.assertEqual(code, 0)
        self.assertIn("upload not deleted at AssemblyAI", err)
        self.assertFalse(json.loads(out)["remote_deleted"])

    def test_deepgram(self):
        words = [{"word": "hello", "punctuated_word": "Hello.", "start": 0, "end": .5, "speaker": 0},
                 {"word": "hi", "punctuated_word": "Hi,", "start": .6, "end": .9, "speaker": 1},
                 {"word": "there", "punctuated_word": "there.", "start": .9, "end": 1.2, "speaker": 1},
                 {"word": "bye", "punctuated_word": "Bye.", "start": 1.3, "end": 1.6, "speaker": 0}]
        resp = {"results": {"channels": [{"alternatives": [{"words": words}]}]}}
        segs, info, http = run_adapter("deepgram", [("POST", "/v1/listen", 200, {}, resp)], audio=self.a)
        self.assert_three_turns(segs)
        self.assertIn("diarize=true", http.log[0]["url"])
        self.assertIsNone(info["remote_deleted"])
        self.assert_no_real_name(http)

    def test_elevenlabs(self):
        w = lambda t, s, e, spk: {"text": t, "start": s, "end": e, "type": "word", "speaker_id": spk}  # noqa: E731
        resp = {"words": [w("Hello.", 0, .5, "speaker_0"), {"text": " ", "type": "spacing"},
                          w("Hi,", .6, .9, "speaker_1"), w("there.", .9, 1.2, "speaker_1"),
                          w("Bye.", 1.3, 1.6, "speaker_0")]}
        segs, info, http = run_adapter("elevenlabs", [("POST", "/v1/speech-to-text", 200, {}, resp)],
                                       audio=self.a)
        self.assert_three_turns(segs)
        self.assertIn(b'filename="audio.m4a"', http.log[0]["body"])
        self.assertIn(b'name="diarize"\r\n\r\ntrue', http.log[0]["body"])
        self.assert_no_real_name(http)

    def gemini_routes(self):
        turns = [{"start": 0, "end": .5, "speaker": "A", "text": "Hello."},
                 {"start": .6, "end": 1.2, "speaker": "B", "text": "Hi, there."},
                 {"start": 1.3, "end": 1.6, "speaker": "A", "text": "Bye."}]
        gen = {"candidates": [{"content": {"parts": [{"text": json.dumps(turns)}]}}]}
        return [("POST", "/upload/v1beta/files", 200, {"X-Goog-Upload-URL": "https://up/1"}, {}),
                ("POST", "https://up/1", 200, {}, {"file": {"name": "files/f1", "uri": "u", "state": "ACTIVE"}}),
                ("POST", ":generateContent", 200, {}, gen),
                ("DELETE", "/v1beta/files/f1", 200, {}, {})]

    def test_gemini(self):
        segs, info, http = run_adapter("gemini", self.gemini_routes(), audio=self.a)
        self.assert_three_turns(segs)
        self.assertEqual(http.log[-1]["method"], "DELETE")
        self.assertTrue(info["remote_deleted"])
        self.assertIn("audio.m4a", http.log[0]["body"].decode())
        self.assert_no_real_name(http)

    def run_aws(self, speakers=True):
        result = {"results": {"items": [
            {"type": "pronunciation", "start_time": "0.0", "end_time": "0.5", "speaker_label": "spk_0",
             "alternatives": [{"content": "Hello"}]},
            {"type": "punctuation", "alternatives": [{"content": "."}]},
            {"type": "pronunciation", "start_time": "0.6", "end_time": "0.9", "speaker_label": "spk_1",
             "alternatives": [{"content": "Hi,"}]},
            {"type": "pronunciation", "start_time": "0.9", "end_time": "1.2", "speaker_label": "spk_1",
             "alternatives": [{"content": "there."}]},
            {"type": "pronunciation", "start_time": "1.3", "end_time": "1.6", "speaker_label": "spk_0",
             "alternatives": [{"content": "Bye."}]}]}}
        self.aws_calls = calls = []

        class S3:
            def put_object(self, **kw): calls.append(("put", kw["Key"]))  # noqa: E704
            def get_object(self, **kw): return {"Body": io.BytesIO(json.dumps(result).encode())}  # noqa: E704
            def delete_object(self, **kw): calls.append(("delete", kw["Key"]))  # noqa: E704

        class Tr:
            def start_transcription_job(self, **kw): calls.append(("start", kw))  # noqa: E704
            def get_transcription_job(self, **kw):  # noqa: E301
                return {"TranscriptionJob": {"TranscriptionJobStatus": "COMPLETED"}}
            def delete_transcription_job(self, **kw): calls.append(("deljob", kw))  # noqa: E301,E704

        segs, self.aws_info, _ = run_adapter("aws", [], speakers=speakers, audio=self.a,
                                             clients=lambda r: (S3(), Tr()))
        return segs, [kw for op, kw in calls if op == "start"][0]

    def test_aws(self):
        segs, start = self.run_aws()
        calls, info = self.aws_calls, self.aws_info
        self.assertEqual([s["speaker"] for s in segs], ["S1", "S2", "S1"])
        self.assertEqual(segs[0]["text"], "Hello.")
        put = [k for op, k in calls if op == "put"][0]
        self.assertRegex(put, r"^imagineering-transcribe/[0-9a-f-]{36}\.m4a$")
        self.assertEqual(len([c for c in calls if c[0] == "delete"]), 2)
        self.assertTrue(any(c[0] == "deljob" for c in calls))
        self.assertTrue(start["Settings"]["ShowSpeakerLabels"])
        self.assertTrue(info["remote_deleted"])

    def test_speakers_off_asks_for_no_labels(self):
        _, _, http = run_adapter("assemblyai", ASSEMBLY_ROUTES(), speakers=False, audio=self.a)
        self.assertFalse(json.loads(http.log[1]["body"])["speaker_labels"])
        dg = [{"word": "hi", "start": 0, "end": .5, "speaker": 0}, {"word": "yo", "start": .6, "end": .9, "speaker": 1}]
        segs, _, http = run_adapter("deepgram", [("POST", "/v1/listen", 200, {}, {"results": {
            "channels": [{"alternatives": [{"words": dg}]}]}})], speakers=False, audio=self.a)
        self.assertNotIn("diarize", http.log[0]["url"])
        self.assertTrue(segs and all(s["speaker"] is None for s in segs))
        el = [{"text": "hi", "start": 0, "end": .5, "type": "word", "speaker_id": "speaker_0"},
              {"text": "yo", "start": .6, "end": .9, "type": "word", "speaker_id": "speaker_1"}]
        segs, _, http = run_adapter("elevenlabs", [("POST", "/v1/speech-to-text", 200, {}, {"words": el})],
                                    speakers=False, audio=self.a)
        self.assertIn(b'name="diarize"\r\n\r\nfalse', http.log[0]["body"])
        self.assertTrue(segs and all(s["speaker"] is None for s in segs))
        segs, _, http = run_adapter("gemini", self.gemini_routes(), speakers=False, audio=self.a)
        self.assertNotIn("Label speakers", http.log[2]["body"].decode())
        self.assertTrue(all(s["speaker"] is None for s in segs))
        segs, _, _ = run_adapter("assemblyai", ASSEMBLY_ROUTES(), speakers=False, audio=self.a)
        self.assertTrue(segs and all(s["speaker"] is None for s in segs))
        segs, start = self.run_aws(speakers=False)
        self.assertNotIn("Settings", start)
        self.assertTrue(segs and all(s["speaker"] is None for s in segs))


class Local(Base):
    def fake_tool(self, record):
        """A stand-in for whisper-ctranslate2, run through this Python."""
        script = self.root / "fake_wct2.py"
        script.write_text(
            "import json, sys, pathlib\n"
            f"pathlib.Path({str(record)!r}).write_text(json.dumps(sys.argv[1:]))\n"
            "out = pathlib.Path(sys.argv[sys.argv.index('--output_dir') + 1])\n"
            "words = [{'start': 0.0, 'end': 0.5, 'word': ' Hello.'},"
            " {'start': 0.6, 'end': 0.9, 'word': ' Hi,'}, {'start': 0.9, 'end': 1.2, 'word': ' there.'}]\n"
            "(out / 'x.json').write_text(json.dumps({'segments': [{'words': words}]}))\n")
        return script

    def run_local(self, audio, n=None, speakers=True, turns=None):
        record = self.root / "args.json"
        script = self.fake_tool(record)
        seen = {}

        def words_fn(cmd, a, model, lang):
            def run(args, **kw):
                import subprocess  # noqa: PLC0415
                return subprocess.run([sys.executable, str(script), *args[1:]], **kw)
            return te.local_words(sys.executable, a, model, lang, run=run)

        def speakers_fn(a, model_dir, k):
            seen["n"] = k
            return turns or [{"start": 0, "end": .55, "speaker": 7}, {"start": .55, "end": 2, "speaker": 3}]

        settings = {"transcribe_local_command": "whisper-ctranslate2", "transcribe_model": "",
                    "transcribe_language": "", "transcribe_model_dir": str(self.root / "models")}
        before = sorted(p.name for p in self.calls.iterdir())
        segs, info = te.local(audio, settings, speakers, n, words_fn=words_fn, speakers_fn=speakers_fn)
        self.assertEqual(sorted(p.name for p in self.calls.iterdir()), before)
        return segs, info, json.loads(record.read_text()), seen

    def test_paths_with_spaces_temp_output_and_speaker_count(self):
        a = self.audio("05-01-2026 10.00.m4a")
        segs, info, args, seen = self.run_local(a, n=2)
        self.assertEqual(args[0], str(a))
        self.assertIn("--word_timestamps", args)
        out_dir = Path(args[args.index("--output_dir") + 1])
        self.assertNotEqual(out_dir.resolve(), self.calls)
        self.assertFalse(out_dir.exists())
        self.assertEqual(seen["n"], 2)
        self.assertEqual([s["speaker"] for s in segs], ["S1", "S2"])
        self.assertTrue(info["speakers"])

    def test_one_speaker_or_off_skips_the_split(self):
        a = self.audio()
        for kw in ({"n": 1}, {"speakers": False}):
            segs, info, _, seen = self.run_local(a, **kw)
            self.assertNotIn("n", seen, kw)
            self.assertTrue(all(s["speaker"] is None for s in segs), kw)
            self.assertFalse(info["speakers"])

    def test_speaker_failure_comes_before_the_words(self):
        calls = []

        def words(*a):
            calls.append("words")
            return []

        def speakers(*a):
            calls.append("speakers")
            raise te.Failed("speaker split failed")
        with self.assertRaises(te.Failed):
            te.local(self.audio(), {**transcript.DEFAULTS}, True, 2, words, speakers)
        self.assertEqual(calls, ["speakers"])

    def test_missing_tool(self):
        with self.assertRaises(te.Missing) as e:
            te.local_words("no-such-transcriber-xyz", self.audio(), "", "")
        self.assertIn("uv tool install whisper-ctranslate2", str(e.exception))

    def test_cli_missing_tool_exits_5(self):
        self.profile({"transcribe_local_command": "no-such-transcriber-xyz"})
        code, _, err = self.cli("run", str(self.audio()))
        self.assertEqual(code, 5)
        self.assertIn("uv tool install whisper-ctranslate2", err)


class RoundOne(Base):
    def setUp(self):
        super().setUp()
        for k in ("ASSEMBLYAI_API_KEY", "ELEVENLABS_API_KEY", "GEMINI_API_KEY"):
            os.environ[k] = "k"
        self.a = self.audio()

    def test_assemblyai_deletes_even_when_polling_fails(self):
        routes = ASSEMBLY_ROUTES()[:2] + [("GET", "/v2/transcript/t1", 500, {}, b"down"),
                                          ("DELETE", "/v2/transcript/t1", 200, {}, {})]
        http = FakeHttp(routes)
        with self.assertRaises(te.Failed):
            te.assemblyai(self.a, {"transcribe_model": "", "transcribe_language": ""}, True, http, lambda s: None)
        self.assertEqual(http.log[-1]["method"], "DELETE")

    def test_unexpected_reply_is_one_line_exit_6(self):
        self.profile({"transcribe_engine": "gemini"})
        routes = Adapters.gemini_routes(self)
        routes[2] = ("POST", ":generateContent", 200, {}, {"candidates": [{"content": {"parts": [{"text": "[{cut"}]}}]})
        code, out, err = self.cli("run", str(self.a), "--confirm", "gemini", http=FakeHttp(routes))
        self.assertEqual(code, 6)
        self.assertNotIn("Traceback", err)
        self.assertEqual(len(err.strip().splitlines()), 1)

    def test_gemini_failed_delete_is_reported(self):
        routes = Adapters.gemini_routes(self)
        routes[3] = ("DELETE", "/v1beta/files/f1", 500, {}, {})
        _, info, _ = run_adapter("gemini", routes, audio=self.a)
        self.assertFalse(info["remote_deleted"])

    def test_elevenlabs_deletes_its_transcript(self):
        resp = {"transcription_id": "tx9", "words": []}
        _, info, http = run_adapter("elevenlabs", [("POST", "/v1/speech-to-text", 200, {}, resp),
                                                   ("DELETE", "/transcripts/tx9", 200, {}, {})], audio=self.a)
        self.assertEqual(http.log[-1]["method"], "DELETE")
        self.assertTrue(info["remote_deleted"])

    def test_aws_two_letter_language_is_detected_not_sent(self):
        starts = []

        class S3:
            def put_object(self, **kw): pass  # noqa: E704
            def get_object(self, **kw): return {"Body": io.BytesIO(b'{"results": {"items": []}}')}  # noqa: E704
            def delete_object(self, **kw): pass  # noqa: E704

        class Tr:
            def start_transcription_job(self, **kw): starts.append(kw)  # noqa: E704
            def get_transcription_job(self, **kw):  # noqa: E301
                return {"TranscriptionJob": {"TranscriptionJobStatus": "COMPLETED"}}
            def delete_transcription_job(self, **kw): pass  # noqa: E301,E704

        for lang, expect in (("en", ("IdentifyLanguage", True)), ("en-US", ("LanguageCode", "en-US"))):
            run_adapter("aws", [], audio=self.a, settings={"transcribe_language": lang},
                        clients=lambda r: (S3(), Tr()))
            self.assertEqual(starts[-1].get(expect[0]), expect[1], lang)

    def test_children_run_in_utf8_and_uv_pins_python(self):
        seen = []

        def run(args, **kw):
            seen.append((args, kw))
            raise te.Failed("stop")
        with self.assertRaises(te.Failed):
            te.local_words(sys.executable, self.a, "", "", run=run)
        old = os.environ.get("PATH", "")
        bindir = self.root / "bin"
        bindir.mkdir()
        uv = bindir / ("uv.exe" if os.name == "nt" else "uv")
        uv.write_text("")
        uv.chmod(0o755)
        os.environ["PATH"] = str(bindir) + os.pathsep + old
        try:
            with self.assertRaises(te.Failed):
                te.local_speakers(self.a, self.root / "m", 2, run=run)
        finally:
            os.environ["PATH"] = old
        for args, kw in seen:
            self.assertEqual(kw["env"]["PYTHONUTF8"], "1")
            self.assertEqual(kw["encoding"], "utf-8")
        self.assertEqual(seen[1][0][seen[1][0].index("--python") + 1], "3.12")


class RoundTwo(Base):
    def setUp(self):
        super().setUp()
        os.environ["ASSEMBLYAI_API_KEY"] = "k"
        self.a = self.audio()
        self.profile({"transcribe_engine": "assemblyai"})

    def test_failed_run_still_reports_an_undeleted_upload(self):
        routes = ASSEMBLY_ROUTES()[:2] + [("GET", "/v2/transcript/t1", 500, {}, b"down"),
                                          ("DELETE", "/v2/transcript/t1", 500, {}, {})]
        code, _, err = self.cli("run", str(self.a), "--confirm", "assemblyai", http=FakeHttp(routes))
        self.assertEqual(code, 6)
        self.assertIn("upload not deleted at AssemblyAI", err)

    def test_a_delete_that_raises_keeps_the_finished_transcript(self):
        class Http(FakeHttp):
            def request(self, method, url, headers=None, body=None):
                if method == "DELETE":
                    raise ValueError("bad status line")
                return super().request(method, url, headers, body)
        code, out, err = self.cli("run", str(self.a), "--confirm", "assemblyai", http=Http(ASSEMBLY_ROUTES()))
        self.assertEqual(code, 0)
        self.assertEqual(len(json.loads(out)["segments"]), 3)
        self.assertIn("upload not deleted", err)

    def test_multi_line_errors_print_one_line(self):
        routes = [("POST", "/v2/upload", 502, {}, b"<html>\n<h1>Bad gateway</h1>\n</html>")]
        code, _, err = self.cli("run", str(self.a), "--confirm", "assemblyai", http=FakeHttp(routes))
        self.assertEqual(code, 6)
        self.assertEqual(len(err.strip().splitlines()), 1)

    def test_aws_without_credentials_is_missing(self):
        for name in ("NoRegionError", "NoCredentialsError", "PartialCredentialsError", "ProfileNotFound",
                     "TokenRetrievalError", "UnauthorizedSSOTokenError", "SSOTokenLoadError"):
            err = type(name, (Exception,), {})

            class S3:
                def put_object(self, **kw):
                    raise err("credentials")
            with self.assertRaises(te.Missing, msg=name):
                run_adapter("aws", [], audio=self.a, clients=lambda r: (S3(), None))

    def test_aws_job_delete_failure_counts_only_for_a_started_job(self):
        deleted_keys = []

        class S3:
            def put_object(self, **kw): pass  # noqa: E704
            def delete_object(self, **kw): deleted_keys.append(kw["Key"])  # noqa: E704
            def get_object(self, **kw): return {"Body": io.BytesIO(b'{"results": {"items": []}}')}  # noqa: E704

        class NeverStarts:
            def start_transcription_job(self, **kw): raise ValueError("BadRequest: en-us")  # noqa: E704
            def delete_transcription_job(self, **kw): raise ValueError("no such job")  # noqa: E704

        class Finishes(NeverStarts):
            def start_transcription_job(self, **kw): pass  # noqa: E704
            def get_transcription_job(self, **kw):  # noqa: E301
                return {"TranscriptionJob": {"TranscriptionJobStatus": "COMPLETED"}}
        err = io.StringIO()
        with contextlib.redirect_stderr(err), self.assertRaises(ValueError):
            run_adapter("aws", [], audio=self.a, clients=lambda r: (S3(), NeverStarts()))
        self.assertNotIn("not deleted", err.getvalue())
        self.assertTrue(any(k.startswith("imagineering-transcribe/") and k.endswith(".m4a") for k in deleted_keys))
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            _, info, _ = run_adapter("aws", [], audio=self.a, clients=lambda r: (S3(), Finishes()))
        self.assertFalse(info["remote_deleted"])
        self.assertIn("not deleted at AWS Transcribe", err.getvalue())


class Merge(unittest.TestCase):
    def test_split_at_the_word_by_overlap(self):
        words = [{"start": 0, "end": 1, "word": "one"}, {"start": 1, "end": 2, "word": "two"}]
        turns = [{"start": 0, "end": 1.2, "speaker": "x"}, {"start": 1.2, "end": 3, "speaker": "y"}]
        segs = te.merge_words(words, turns)
        self.assertEqual([(s["speaker"], s["text"]) for s in segs], [("S1", "one"), ("S2", "two")])

    def test_no_overlap_takes_nearest_turn_and_gap_splits(self):
        words = [{"start": 5, "end": 5.5, "word": "a"}, {"start": 9, "end": 9.5, "word": "b"}]
        turns = [{"start": 0, "end": 4, "speaker": "x"}, {"start": 10, "end": 12, "speaker": "y"}]
        segs = te.merge_words(words, turns)
        self.assertEqual([s["speaker"] for s in segs], ["S1", "S2"])
        same = te.merge_words([{"start": 0, "end": 1, "word": "a"}, {"start": 4, "end": 5, "word": "b"}],
                              [{"start": 0, "end": 6, "speaker": "x"}])
        self.assertEqual(len(same), 2)

    def test_whisper_words_keep_their_own_spacing(self):
        words = [{"start": 0, "end": .2, "word": "这是", "raw": True},
                 {"start": .2, "end": .4, "word": "测试", "raw": True},
                 {"start": .5, "end": .7, "word": " Hello", "raw": True},
                 {"start": .7, "end": .9, "word": " world.", "raw": True}]
        self.assertEqual(te.group_words(words)[0]["text"], "这是测试 Hello world.")


class Groups(unittest.TestCase):
    def blobs(self, sizes, seed=1):
        import numpy as np  # noqa: PLC0415
        rng = np.random.default_rng(seed)
        out = []
        for i, n in enumerate(sizes):
            centre = np.zeros(16)
            centre[i] = 1.0
            out += list(centre + rng.normal(0, 0.05, (n, 16)))
        return out

    def test_auto_finds_two(self):
        labels = diarize_local.choose_groups(self.blobs([40, 40]), [1.0] * 80, 0)
        self.assertEqual(len(set(labels)), 2)
        self.assertEqual(set(labels[:40]), {0})

    def test_small_minority_is_folded(self):
        X = self.blobs([40, 40, 3])
        dur = [1.0] * 80 + [0.5] * 3
        self.assertEqual(len(set(diarize_local.choose_groups(X, dur, 0))), 2)

    def test_fixed_count_and_single(self):
        X = self.blobs([40, 40, 3])
        self.assertEqual(len(set(diarize_local.choose_groups(X, [1.0] * 83, 3))), 3)
        self.assertEqual(diarize_local.choose_groups(self.blobs([1]), [1.0], 0), [0])


class Fetch(unittest.TestCase):
    def test_hash_mismatch_leaves_nothing_and_match_is_kept_once(self):
        with tempfile.TemporaryDirectory() as d:
            dest = Path(d) / "m.onnx"
            served = []

            def opener(data):
                def o(url):
                    served.append(url)
                    return contextlib.closing(io.BytesIO(data))
                return o
            with self.assertRaises(diarize_local.BadModel):
                diarize_local.fetch("u", hashlib.sha256(b"good").hexdigest(), dest, opener(b"bad"))
            self.assertEqual(list(Path(d).iterdir()), [])
            diarize_local.fetch("u", hashlib.sha256(b"good").hexdigest(), dest, opener(b"good"))
            self.assertEqual(dest.read_bytes(), b"good")
            diarize_local.fetch("u", hashlib.sha256(b"good").hexdigest(), dest, opener(b"good"))
            self.assertEqual(len(served), 2)

    def test_download_has_a_timeout(self):
        seen = {}

        def fake(url, timeout=None):
            seen["timeout"] = timeout
            return contextlib.closing(io.BytesIO(b""))
        real = diarize_local.urllib.request.urlopen
        diarize_local.urllib.request.urlopen = fake
        try:
            diarize_local.urlopen("u")
        finally:
            diarize_local.urllib.request.urlopen = real
        self.assertEqual(seen["timeout"], diarize_local.TIMEOUT)
        self.assertIs(diarize_local.fetch.__defaults__[0], diarize_local.urlopen)


class Check(Base):
    def test_engine_line_never_shows_a_key(self):
        code, out, _ = self.cli("check", "--engine", "deepgram")
        self.assertEqual(code, 0)
        self.assertIn("DEEPGRAM_API_KEY not set", out)
        os.environ["DEEPGRAM_API_KEY"] = "SENTINEL-KEY-456"
        line = transcript.check_line("deepgram")
        self.assertIn("DEEPGRAM_API_KEY set", line)
        self.assertNotIn("SENTINEL", line)
        self.assertIn("whisper-ctranslate2", transcript.check_line("local"))
        self.assertIn("not an engine", transcript.check_line("openai"))

    def test_flow_life_transcript_counts_as_current(self):
        a = self.audio(data=b"bytes")
        t = a.with_name("a.transcript.md")
        t.write_text(f"<!-- flow-life:transcript sha256={hashlib.sha256(b'bytes').hexdigest()} -->\n")
        self.assertEqual(self.cli("status", str(a))[:2], (0, f"{t}\n"))

    def test_mp4_is_a_recording(self):
        self.assertIsNone(transcript.check_audio(self.audio("meeting.mp4")))


if __name__ == "__main__":
    unittest.main()

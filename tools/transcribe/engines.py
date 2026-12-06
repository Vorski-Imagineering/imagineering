"""Transcription engines for the transcribe skill (from flow-life's, which came first).

With diarize_local.py, the only plugin code that may touch a network. A network engine runs
only when transcript.py was given --confirm for it, which the skill passes after the person
said yes to that file and that service.

Every engine returns (words, info): words are dicts {start, end, word, speaker} in seconds,
speaker a raw label or None; group_words() turns them into segments. Uploads never carry
the recording's file name: the bytes go as `audio.<ext>`.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path

ENGINES = ("local", "assemblyai", "aws", "elevenlabs", "deepgram", "gemini")
SERVICE = {"assemblyai": "AssemblyAI", "aws": "AWS Transcribe", "elevenlabs": "ElevenLabs",
           "deepgram": "Deepgram", "gemini": "Gemini"}
KEYS = {"assemblyai": "ASSEMBLYAI_API_KEY", "elevenlabs": "ELEVENLABS_API_KEY",
        "deepgram": "DEEPGRAM_API_KEY", "gemini": "GEMINI_API_KEY"}
MIME = {".m4a": "audio/mp4", ".mp3": "audio/mpeg", ".wav": "audio/wav", ".ogg": "audio/ogg",
        ".opus": "audio/ogg", ".flac": "audio/flac", ".aac": "audio/aac", ".webm": "audio/webm",
        ".amr": "audio/amr", ".mp4": "video/mp4"}
GAP = 2.0          # seconds of silence that start a new segment
POLL_SECONDS = 3
POLL_LIMIT = 600   # 30 minutes


class Missing(Exception):
    """Something the engine needs is not there (exit 5)."""


class Failed(Exception):
    """The engine ran and failed (exit 6)."""


class Transport:
    """All HTTP goes through here, so tests can pass a fake."""

    def request(self, method, url, headers=None, body=None):
        req = urllib.request.Request(url, data=body, method=method, headers=headers or {})
        try:
            with urllib.request.urlopen(req, timeout=600) as r:
                return r.status, dict(r.headers), r.read()
        except urllib.error.HTTPError as e:
            return e.code, dict(e.headers or {}), e.read()
        except urllib.error.URLError as e:
            raise Failed(f"could not reach the service: {e.reason}") from None
        except OSError as e:  # a read that timed out or a dropped connection
            raise Failed(f"connection to the service failed: {e}") from None


def _ok(status, body, what):
    if not 200 <= status < 300:
        raise Failed(f"{what}: HTTP {status} {body[:200].decode('utf-8', 'replace')}")
    return json.loads(body or b"{}")


def key(engine):
    var = KEYS[engine]
    value = os.environ.get(var)
    if not value:
        raise Missing(f"{var} is not set (see references/engines.md)")
    return value


def upload_name(path):
    return "audio" + Path(path).suffix.lower()


def _delete(http, url, headers, engine):
    try:
        ok = 200 <= http.request("DELETE", url, headers)[0] < 300
    except Exception:  # noqa: BLE001 - a failed delete must not lose a finished transcript
        ok = False
    if not ok:
        not_deleted(engine)
    return ok


def not_deleted(engine):
    print(f"transcript.py: upload not deleted at {SERVICE[engine]}: delete it in its console",
          file=sys.stderr)


def _poll(fetch, done, sleep):
    for _ in range(POLL_LIMIT):
        result = fetch()
        if done(result):
            return result
        sleep(POLL_SECONDS)
    raise Failed("the service did not finish within 30 minutes")


# --- grouping ---------------------------------------------------------------------------

def group_words(words):
    """Segments from words: a new one on a change of speaker or a gap over GAP seconds.
    Speakers are renamed S1, S2, ... in order of first appearance; None stays None."""
    names, segs = {}, []
    for w in words:
        text = w["word"].strip()
        if not text:
            continue
        spk = w.get("speaker")
        if spk is not None:
            spk = names.setdefault(spk, f"S{len(names) + 1}")
        last = segs[-1] if segs else None
        if last and last["speaker"] == spk and w["start"] - last["end"] <= GAP:
            # Whisper's words carry their own leading space, and none in Chinese or Japanese
            if w.get("raw"):
                last["text"] += w["word"] if w["word"][:1].isspace() else w["word"].rstrip()
            else:
                last["text"] += ("" if w.get("punct") else " ") + text
            last["end"] = max(last["end"], w["end"])
        else:
            segs.append({"start": float(w["start"]), "end": float(w["end"]),
                         "speaker": spk, "text": text})
    return segs


def merge_words(words, turns):
    """Give each word the speaker of the turn it overlaps most (no overlap: the nearest
    turn), then group. turns: [{start, end, speaker}]."""
    if not turns:
        return group_words(words)
    out = []
    for w in words:
        best, overlap = None, 0.0
        for t in turns:
            o = min(t["end"], w["end"]) - max(t["start"], w["start"])
            if o > overlap:
                best, overlap = t, o
        if best is None:
            mid = (w["start"] + w["end"]) / 2
            best = min(turns, key=lambda t: min(abs(t["start"] - mid), abs(t["end"] - mid)))
        out.append({**w, "speaker": best["speaker"]})
    return group_words(out)


# --- local ------------------------------------------------------------------------------

def default_model_dir():
    if sys.platform == "win32":
        base = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData/Local")
    elif sys.platform == "darwin":
        base = Path.home() / "Library/Caches"
    else:
        base = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache")
    return base / "imagineering/models"


def UTF8_ENV():  # noqa: N802 - Windows pipes default to cp1252, which breaks non-Western text
    return {**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}


def local_words(cmd, audio, model, language, run=subprocess.run):
    exe = shutil.which(cmd)
    if not exe:
        raise Missing(f"{cmd} not found -> uv tool install whisper-ctranslate2")
    with tempfile.TemporaryDirectory() as tmp:
        args = [exe, str(audio), "--model", model or "small", "--compute_type", "int8",
                "--vad_filter", "True", "--word_timestamps", "True",
                "--output_format", "json", "--output_dir", tmp]
        if language:
            args += ["--language", language]
        r = run(args, capture_output=True, encoding="utf-8", errors="replace", env=UTF8_ENV())
        if r.returncode != 0:
            raise Failed(f"{cmd} failed: {(r.stderr or '').strip()[-300:]}")
        found = list(Path(tmp).glob("*.json"))
        if not found:
            raise Failed(f"{cmd} wrote no JSON")
        data = json.loads(found[0].read_text(encoding="utf-8"))
    return [{"start": w["start"], "end": w["end"], "word": w["word"], "speaker": None, "raw": True}
            for s in data.get("segments", []) for w in (s.get("words") or [])]


def local_speakers(audio, model_dir, n, run=subprocess.run):
    uv = shutil.which("uv")
    if not uv:
        raise Missing("uv not found -> install uv (see references/engines.md)")
    helper = Path(__file__).with_name("diarize_local.py")
    r = run([uv, "run", "--quiet", "--no-project", "--python", "3.12", "--with", "sherpa-onnx==2.0.1",
             "--with", "numpy", "--with", "av", "python", str(helper), str(audio),
             str(model_dir), str(n or 0)], capture_output=True, encoding="utf-8", errors="replace",
            env=UTF8_ENV())
    if r.returncode != 0:
        raise Failed(f"speaker split failed: {(r.stderr or '').strip()[-300:]}")
    return json.loads(r.stdout)


def local(audio, settings, speakers, n, words_fn=local_words, speakers_fn=local_speakers):
    # Speakers first: they take minutes where the words can take most of an hour, so a
    # missing or refused speaker model fails before the long part, not after it.
    cmd = settings["transcribe_local_command"]
    if words_fn is local_words and not shutil.which(cmd):
        raise Missing(f"{cmd} not found -> uv tool install whisper-ctranslate2")
    split = speakers and n != 1
    turns = []
    if split:
        model_dir = settings["transcribe_model_dir"] or default_model_dir()
        turns = speakers_fn(audio, Path(model_dir).expanduser(), n)
    words = words_fn(settings["transcribe_local_command"], audio, settings["transcribe_model"],
                     settings["transcribe_language"])
    return merge_words(words, turns), {"model": settings["transcribe_model"] or "small",
                                       "speakers": split, "remote_deleted": None}


# --- network adapters ---------------------------------------------------------------------

def assemblyai(audio, settings, speakers, http, sleep=time.sleep):
    base, h = "https://api.assemblyai.com", {"authorization": key("assemblyai")}
    st, _, b = http.request("POST", f"{base}/v2/upload",
                            {**h, "content-type": "application/octet-stream"},
                            Path(audio).read_bytes())
    upload_url = _ok(st, b, "upload")["upload_url"]
    req = {"audio_url": upload_url, "speaker_labels": bool(speakers), "punctuate": True}
    if settings["transcribe_model"]:
        req["speech_models"] = [settings["transcribe_model"]]
    if settings["transcribe_language"]:
        req["language_code"] = settings["transcribe_language"]
    st, _, b = http.request("POST", f"{base}/v2/transcript",
                            {**h, "content-type": "application/json"}, json.dumps(req).encode())
    tid = _ok(st, b, "transcript")["id"]

    def fetch():
        s, _, body = http.request("GET", f"{base}/v2/transcript/{tid}", h)
        return _ok(s, body, "poll")
    try:
        result = _poll(fetch, lambda r: r.get("status") in ("completed", "error"), sleep)
    finally:
        deleted = _delete(http, f"{base}/v2/transcript/{tid}", h, "assemblyai")
    if result["status"] == "error":
        raise Failed(f"AssemblyAI: {result.get('error')}")
    words = [{"start": w["start"] / 1000, "end": w["end"] / 1000, "word": w["text"],
              "speaker": w.get("speaker") if speakers else None} for w in result.get("words", [])]
    return words, {"model": settings["transcribe_model"] or "default", "speakers": bool(speakers),
                   "remote_deleted": deleted}


def deepgram(audio, settings, speakers, http, sleep=time.sleep):
    model = settings["transcribe_model"] or "nova-3"
    q = f"model={model}&smart_format=true&mip_opt_out=true"
    q += "&diarize=true" if speakers else ""
    lang = settings["transcribe_language"]
    q += f"&language={lang}" if lang else "&detect_language=true"
    st, _, b = http.request("POST", f"https://api.deepgram.com/v1/listen?{q}",
                            {"Authorization": f"Token {key('deepgram')}",
                             "Content-Type": MIME.get(Path(audio).suffix.lower(), "audio/*")},
                            Path(audio).read_bytes())
    data = _ok(st, b, "listen")
    alt = data["results"]["channels"][0]["alternatives"][0]
    words = [{"start": w["start"], "end": w["end"], "word": w.get("punctuated_word", w["word"]),
              "speaker": w.get("speaker") if speakers else None} for w in alt.get("words", [])]
    return words, {"model": model, "speakers": bool(speakers), "remote_deleted": None}


def _multipart(fields, file_field, filename, content, mime):
    boundary = uuid.uuid4().hex
    parts = []
    for k, v in fields.items():
        parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
    parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{file_field}"; '
                 f'filename="{filename}"\r\nContent-Type: {mime}\r\n\r\n'.encode() + content + b"\r\n")
    parts.append(f"--{boundary}--\r\n".encode())
    return b"".join(parts), f"multipart/form-data; boundary={boundary}"


def elevenlabs(audio, settings, speakers, http, sleep=time.sleep):
    model = settings["transcribe_model"] or "scribe_v2"
    fields = {"model_id": model, "diarize": "true" if speakers else "false"}
    if settings["transcribe_language"]:
        fields["language_code"] = settings["transcribe_language"]
    suffix = Path(audio).suffix.lower()
    body, ctype = _multipart(fields, "file", upload_name(audio), Path(audio).read_bytes(),
                             MIME.get(suffix, "application/octet-stream"))
    h = {"xi-api-key": key("elevenlabs")}
    st, _, b = http.request("POST", "https://api.elevenlabs.io/v1/speech-to-text",
                            {**h, "Content-Type": ctype}, body)
    data = _ok(st, b, "speech-to-text")
    tid = data.get("transcription_id")
    deleted = _delete(http, f"https://api.elevenlabs.io/v1/speech-to-text/transcripts/{tid}", h,
                      "elevenlabs") \
        if tid else None
    words = [{"start": w.get("start", 0.0), "end": w.get("end", 0.0), "word": w["text"],
              "speaker": w.get("speaker_id") if speakers else None}
             for w in data.get("words", []) if w.get("type") == "word"]
    return words, {"model": model, "speakers": bool(speakers), "remote_deleted": deleted}


GEMINI_PROMPT = (
    "Transcribe this recording verbatim. Return only JSON: a list of objects "
    '{"start": seconds, "end": seconds, "speaker": label, "text": words}, one per turn. '
    "Label speakers A, B, C in order of first appearance; never guess names.")
GEMINI_PROMPT_NO_SPEAKERS = (
    "Transcribe this recording verbatim. Return only JSON: a list of objects "
    '{"start": seconds, "end": seconds, "speaker": null, "text": words}, one per sentence.')


def gemini(audio, settings, speakers, http, sleep=time.sleep):
    model = settings["transcribe_model"] or "gemini-2.5-flash"
    base, k = "https://generativelanguage.googleapis.com", key("gemini")
    data = Path(audio).read_bytes()
    mime = MIME.get(Path(audio).suffix.lower(), "application/octet-stream")
    st, hdrs, b = http.request("POST", f"{base}/upload/v1beta/files", {
        "x-goog-api-key": k, "X-Goog-Upload-Protocol": "resumable",
        "X-Goog-Upload-Command": "start", "X-Goog-Upload-Header-Content-Length": str(len(data)),
        "X-Goog-Upload-Header-Content-Type": mime, "Content-Type": "application/json"},
        json.dumps({"file": {"display_name": upload_name(audio)}}).encode())
    _ok(st, b, "upload start")
    upload_url = {k2.lower(): v for k2, v in hdrs.items()}.get("x-goog-upload-url")
    if not upload_url:
        raise Failed("upload start: no upload URL returned")
    st, _, b = http.request("POST", upload_url, {
        "X-Goog-Upload-Command": "upload, finalize", "X-Goog-Upload-Offset": "0",
        "Content-Length": str(len(data))}, data)
    f = _ok(st, b, "upload")["file"]
    name, uri = f["name"], f["uri"]
    try:
        def fetch():
            s, _, body = http.request("GET", f"{base}/v1beta/{name}", {"x-goog-api-key": k})
            return _ok(s, body, "file state")
        if f.get("state") != "ACTIVE":
            state = _poll(fetch, lambda r: r.get("state") in ("ACTIVE", "FAILED"), sleep)
            if state.get("state") == "FAILED":
                raise Failed("Gemini could not process the upload")
        req = {"contents": [{"parts": [{"file_data": {"mime_type": mime, "file_uri": uri}},
                                       {"text": GEMINI_PROMPT if speakers else GEMINI_PROMPT_NO_SPEAKERS}]}],
               "generationConfig": {"responseMimeType": "application/json"}}
        st, _, b = http.request("POST", f"{base}/v1beta/models/{model}:generateContent",
                                {"x-goog-api-key": k, "Content-Type": "application/json"},
                                json.dumps(req).encode())
        out = _ok(st, b, "generateContent")
        text = out["candidates"][0]["content"]["parts"][0]["text"]
        turns = json.loads(text)
    finally:
        deleted = _delete(http, f"{base}/v1beta/{name}", {"x-goog-api-key": k}, "gemini")
    words = [{"start": float(t.get("start") or 0), "end": float(t.get("end") or 0),
              "word": t.get("text", ""), "speaker": t.get("speaker") if speakers else None}
             for t in turns]
    return words, {"model": model, "speakers": bool(speakers), "remote_deleted": deleted}


AWS_FORMATS = {".m4a": "mp4", ".mp3": "mp3", ".wav": "wav", ".flac": "flac", ".ogg": "ogg",
               ".opus": "ogg", ".webm": "webm", ".amr": "amr",
               ".mp4": "mp4"}


def aws_clients(region):
    try:
        import boto3  # noqa: PLC0415
    except ImportError:
        raise Missing("boto3 is not installed -> pip install boto3") from None
    kw = {"region_name": region} if region else {}
    return boto3.client("s3", **kw), boto3.client("transcribe", **kw)


def aws(audio, settings, speakers, http=None, sleep=time.sleep, clients=aws_clients):
    bucket = settings["transcribe_aws_bucket"]
    if not bucket:
        raise Missing("no AWS bucket: pass --aws-bucket (setting \"Transcribe AWS bucket\")")
    fmt = AWS_FORMATS.get(Path(audio).suffix.lower())
    if not fmt:
        raise Missing(f"AWS Transcribe does not take {Path(audio).suffix} files")
    upload = uuid.uuid4()
    job = f"imagineering-{upload.hex}"
    key_in = f"imagineering-transcribe/{upload}{Path(audio).suffix.lower()}"
    key_out = f"imagineering-transcribe/{upload}.json"
    try:
        s3, tr = clients(settings["transcribe_aws_region"])
        s3.put_object(Bucket=bucket, Key=key_in, Body=Path(audio).read_bytes())
    except Exception as e:  # noqa: BLE001
        if type(e).__name__ in ("NoRegionError", "NoCredentialsError", "PartialCredentialsError",
                                  "ProfileNotFound", "TokenRetrievalError",
                                  "UnauthorizedSSOTokenError", "SSOTokenLoadError"):
            raise Missing(f"AWS {type(e).__name__}: set up credentials and a region "
                          "(see references/engines.md)") from None
        raise
    deleted, started = True, False
    try:
        args = {"TranscriptionJobName": job, "Media": {"MediaFileUri": f"s3://{bucket}/{key_in}"},
                "MediaFormat": fmt, "OutputBucketName": bucket, "OutputKey": key_out}
        if "-" in settings["transcribe_language"]:  # AWS takes en-US, not en
            args["LanguageCode"] = settings["transcribe_language"]
        else:
            args["IdentifyLanguage"] = True
        if speakers:
            args["Settings"] = {"ShowSpeakerLabels": True, "MaxSpeakerLabels": 10}
        tr.start_transcription_job(**args)
        started = True
        status = _poll(lambda: tr.get_transcription_job(TranscriptionJobName=job)["TranscriptionJob"],
                       lambda j: j["TranscriptionJobStatus"] in ("COMPLETED", "FAILED"), sleep)
        if status["TranscriptionJobStatus"] == "FAILED":
            raise Failed(f"AWS Transcribe: {status.get('FailureReason')}")
        result = json.loads(s3.get_object(Bucket=bucket, Key=key_out)["Body"].read())
    finally:
        for k in (key_in, key_out):
            try:
                s3.delete_object(Bucket=bucket, Key=k)
            except Exception:  # noqa: BLE001 - reported as remote_deleted false
                deleted = False
        try:
            tr.delete_transcription_job(TranscriptionJobName=job)
        except Exception:  # noqa: BLE001 - a job that never started has nothing to delete
            if started:
                deleted = False
        if not deleted:
            not_deleted("aws")
    words = []
    for it in result["results"]["items"]:
        text = it["alternatives"][0]["content"]
        if it["type"] == "punctuation":
            if words:
                words.append({"start": words[-1]["end"], "end": words[-1]["end"], "word": text,
                              "speaker": words[-1]["speaker"], "punct": True})
            continue
        words.append({"start": float(it["start_time"]), "end": float(it["end_time"]), "word": text,
                      "speaker": it.get("speaker_label") if speakers else None})
    return words, {"model": "default", "speakers": bool(speakers), "remote_deleted": deleted}


ADAPTERS = {"assemblyai": assemblyai, "deepgram": deepgram, "elevenlabs": elevenlabs,
            "gemini": gemini, "aws": aws}


def transcribe(engine, audio, settings, speakers, n=None, http=None, sleep=time.sleep):
    """Segments and info for one recording. Raises Missing or Failed."""
    if engine == "local":
        segs, info = local(audio, settings, speakers, n)
    else:
        words, info = ADAPTERS[engine](audio, settings, speakers, http or Transport(), sleep)
        segs = group_words(words)
    return segs, {"engine": engine, **info}

#!/usr/bin/env python3
"""Say whether a recording's transcript exists and is current; transcribe it. Never writes
beside the recording: the transcript itself is written by the agent (the transcribe skill).

    transcript.py status <audio>   exit 0 and the transcript path when `<stem>.transcript.md`
                                   exists and its first line carries the audio's SHA-256;
                                   1 `none`; 3 `stale` (another hash, or a damaged stamp);
                                   4 `foreign` (the file is not a transcript: never overwrite)
    transcript.py stamp <audio>    print that first line
    transcript.py check [--engine E]
                                   one line: what the engine needs and whether it is found
    transcript.py run <audio> [--engine E] [--confirm E] [--speakers N] [--model M]
                      [--language L] [--aws-bucket B] [--aws-region R]
                                   transcribe and print JSON {engine, model, speakers,
                                   segments, remote_deleted}. The engine is `local` unless
                                   --engine names another; any engine but `local` uploads the
                                   recording, and runs only with --confirm naming it (exit 7).

Exit 2: no such file, not a recording, or a bad option; 5: something the engine needs is
missing (the line says what); 6: the engine failed.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

SUFFIXES = (".m4a", ".mp3", ".wav", ".ogg", ".opus", ".flac", ".aac", ".webm", ".amr", ".mp4")
STAMP = "<!-- imagineering:transcript sha256={} -->"
# flow-life writes the same stamp under its own name; either one marks a transcript.
STAMP_RE = re.compile(r"^<!-- (?:imagineering|flow-life):transcript sha256=([0-9a-f]{64}) -->\s*$")
PREFIXES = ("<!-- imagineering:transcript ", "<!-- flow-life:transcript ")
DEFAULTS = {
    "transcribe_model": "",
    "transcribe_language": "",
    "transcribe_local_command": "whisper-ctranslate2",
    # "" means the system's cache folder plus imagineering/models; never inside a repository.
    "transcribe_model_dir": "",
    "transcribe_aws_bucket": "",
    "transcribe_aws_region": "",
}


def digest(audio):
    h = hashlib.sha256()
    with open(audio, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def transcript_path(audio):
    audio = Path(audio)
    return audio.with_name(audio.stem + ".transcript.md")


def status(audio):
    path = transcript_path(audio)
    if not path.is_file():
        return 1, "none"
    with open(path, encoding="utf-8", errors="replace") as f:
        first = f.readline()
    m = STAMP_RE.match(first)
    if not m:
        return (3, "stale") if first.startswith(PREFIXES) else (4, "foreign")
    if m.group(1) != digest(audio):
        return 3, "stale"
    return 0, str(path)


def check_audio(path):
    p = Path(path)
    if not p.is_file():
        return f"no such file: {path}"
    if p.suffix.lower() not in SUFFIXES:
        return f"not a recording ({p.suffix or 'no suffix'}); one of: {' '.join(SUFFIXES)}"
    return None


def check_line(engine, settings=None):
    """What `engine` needs and whether this computer has it. Never shows a key's value."""
    import engines as te  # noqa: PLC0415
    settings = {**DEFAULTS, **(settings or {})}
    if engine == "local":
        cmd = settings["transcribe_local_command"]
        parts = [f"{cmd} {'found' if shutil.which(cmd) else 'missing -> uv tool install whisper-ctranslate2'}",
                 f"uv {'found' if shutil.which('uv') else 'missing (needed for speakers) -> see references/engines.md'}"]
        return f"transcribe: local ({', '.join(parts)})"
    if engine == "aws":
        try:
            import boto3  # noqa: F401, PLC0415
            boto = True
        except ImportError:
            boto = False
        return (f"transcribe: aws (boto3 {'found' if boto else 'missing -> pip install boto3'}, "
                f"bucket {'set' if settings['transcribe_aws_bucket'] else 'not set -> --aws-bucket'})")
    if engine not in te.ENGINES:
        return f"transcribe: {engine} is not an engine ({', '.join(te.ENGINES)})"
    var = te.KEYS[engine]
    return f"transcribe: {engine} ({var} {'set' if os.environ.get(var) else 'not set'})"


def run(audio, confirm, speakers_n, engine="local", settings=None, http=None, sleep=None):
    import engines as te  # noqa: PLC0415 - offline commands never load it
    if engine not in te.ENGINES:
        print(f"transcript.py: engine {engine!r}; one of: {', '.join(te.ENGINES)}", file=sys.stderr)
        return 2
    if engine != "local" and confirm != engine:
        print(f"transcript.py: needs the person's confirmation: --confirm {engine}", file=sys.stderr)
        return 7
    settings = {**DEFAULTS, **{k: v for k, v in (settings or {}).items() if v is not None}}
    speakers = speakers_n != 1
    try:
        kw = {"http": http} if http else {}
        if sleep:
            kw["sleep"] = sleep
        segs, info = te.transcribe(engine, Path(audio), settings, speakers, speakers_n, **kw)
    except te.Missing as e:
        print(f"transcript.py: {e}", file=sys.stderr)
        return 5
    except te.Failed as e:
        print(f"transcript.py: {' '.join(str(e).split())}", file=sys.stderr)
        return 6
    except Exception as e:  # noqa: BLE001 - an unexpected reply is still one line, exit 6
        print(f"transcript.py: {engine} failed: {type(e).__name__}: {' '.join(str(e).split())[:200]}",
              file=sys.stderr)
        return 6
    print(json.dumps({**info, "segments": segs}, ensure_ascii=False))
    return 0


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("command", choices=("status", "stamp", "check", "run"))
    ap.add_argument("audio", nargs="?")
    ap.add_argument("--engine", default="local")
    ap.add_argument("--confirm")
    ap.add_argument("--speakers", type=int)
    ap.add_argument("--model")
    ap.add_argument("--language")
    ap.add_argument("--aws-bucket")
    ap.add_argument("--aws-region")
    try:
        args = ap.parse_args(argv[1:])
    except SystemExit:
        return 2
    settings = {"transcribe_model": args.model, "transcribe_language": args.language,
                "transcribe_aws_bucket": args.aws_bucket, "transcribe_aws_region": args.aws_region}
    if args.command == "check":
        print(check_line(args.engine, {k: v for k, v in settings.items() if v is not None}))
        return 0
    if not args.audio:
        print(f"transcript.py: {args.command} needs a recording", file=sys.stderr)
        return 2
    problem = check_audio(args.audio)
    if problem:
        print(f"transcript.py: {problem}", file=sys.stderr)
        return 2
    if args.command == "stamp":
        print(STAMP.format(digest(args.audio)))
        return 0
    if args.command == "status":
        code, text = status(args.audio)
        print(text)
        return code
    if args.speakers is not None and args.speakers < 1:
        print("transcript.py: --speakers must be 1 or more", file=sys.stderr)
        return 2
    return run(args.audio, args.confirm, args.speakers, args.engine, settings)


if __name__ == "__main__":
    sys.exit(main(sys.argv))

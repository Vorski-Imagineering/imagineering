# Transcription engines

Choose one with your setting "Transcribe engine" (in an Imagineering project), or name it
when you ask. `local` is the default and sends nothing anywhere. Every other engine uploads
the recording, and runs only after you say yes to that file and that service. The upload never carries the file's
name. Keys come from environment variables, never from settings or the repository.

Prices are approximate, per hour of audio, as of November 2026; check the provider's page.

## local (default): this computer, no account

Words from [whisper-ctranslate2](https://github.com/Softcatala/whisper-ctranslate2) (Whisper
on CTranslate2); speakers from [sherpa-onnx](https://k2-fsa.github.io/sherpa/onnx/speaker-diarization/index.html)
(pyannote segmentation and a 3D-Speaker voiceprint model, run through ONNX). Free.

1. Install `uv`:
   - Linux: the installer on [uv's site](https://docs.astral.sh/uv/getting-started/installation/)
   - macOS: `brew install uv`
   - Windows: `winget install astral-sh.uv`
2. `uv tool install whisper-ctranslate2`
3. Nothing more for speakers: `uv run` fetches sherpa-onnx (and, if the computer has none,
   Python 3.12, about 30 MB) on first use, and the first run
   downloads the two speaker models (about 45 MB) into the system's cache folder, checked by
   their SHA-256. Whisper downloads its own model (`small`, about 500 MB) on first use.

Speed on a CPU: the words take about half the recording's length; the speakers a few minutes
more. Apple-silicon Macs use the GPU automatically. Set "Transcribe model" to `medium` for
better words (slower) or `base` for faster ones.

Only words, no speakers: answer "one person".

## assemblyai

[Speaker diarization docs](https://www.assemblyai.com/docs/speech-to-text/pre-recorded-audio/speaker-diarization).
Key: `ASSEMBLYAI_API_KEY`. About $0.17-0.23 with speakers. After the transcript is fetched,
the tool deletes it at AssemblyAI.

## aws (AWS Transcribe)

[Speaker partitioning docs](https://docs.aws.amazon.com/transcribe/latest/dg/diarization.html).
Needs `pip install boto3`, AWS credentials in the usual places (environment, `aws configure`),
and an S3 bucket you own (setting "Transcribe AWS bucket"), plus "Transcribe AWS region"
if the default region is not the bucket's. AWS uses "Transcribe language" only when it is a
code such as `en-US`, which the local engine does not accept; a two-letter code such as `en`
lets AWS detect the language. The recording stays in your account; the plugin
deletes the upload, the result and the job afterwards. About $1.44 at the first price tier.

## elevenlabs (Scribe)

[Speech to text docs](https://elevenlabs.io/docs/capabilities/speech-to-text). Key:
`ELEVENLABS_API_KEY`. About $0.20. The tool deletes the stored transcript afterwards.

## deepgram

[Diarization docs](https://developers.deepgram.com/docs/diarization). Key:
`DEEPGRAM_API_KEY`. About $0.26. The request opts out of Deepgram's model improvement
programme; Deepgram documents no stored transcript to delete for this call.

## gemini

[Audio understanding docs](https://ai.google.dev/gemini-api/docs/audio). Key:
`GEMINI_API_KEY`. About $0.05-0.15 (Flash). Gemini labels speakers itself; its times are
less exact than a dedicated service. The tool deletes the uploaded file afterwards.

## Setting a key

- Linux and macOS: `export ASSEMBLYAI_API_KEY=...` in the shell before starting Claude Code.
- Windows (PowerShell): `$env:ASSEMBLYAI_API_KEY = "..."` before starting Claude Code.

`python3 <plugin>/tools/transcribe/transcript.py check --engine <engine>` says whether what an
engine needs is found, without showing a key.

---
name: transcribe
description: Turn a recording (a meeting, a call, an interview, a voice message) into a transcript split by speaker, with names the person confirms, written once beside the recording and reused while the recording is unchanged. Works in any repository or folder. Transcribes on this computer unless the person chooses a service, and uploads only after they say yes. Use when someone says "transcribe this", "who said what in this recording?", "make a transcript of the meeting", or hands over an audio or video file to read or log.
---

# Transcribe: a recording, once, with who said what

The tool is `${CLAUDE_PLUGIN_ROOT}/tools/transcribe/transcript.py`, called `T` below. If that
variable is empty (Codex), use `<plugin>/tools/transcribe/transcript.py`, with `<plugin>` from the
"Plugin path" setting. Run it with whichever Python the system has (`python3`; on Windows often
`py`). How to install each engine, and what each costs, is in `references/engines.md` (this
skill's folder).

This works in any folder. In an Imagineering project (a `.imagineering/` folder at the top of the
repository) read the person's choices first, and use the defaults for any not set:
`python3 .imagineering/holon settings get "Transcribe engine"` (default `local`), and the same for
"Transcribe model", "Transcribe language", "Transcribe AWS bucket" and "Transcribe AWS region".
Elsewhere, use `local` unless the person names a service.

1. **Ask the tool first:** `python3 T status <recording>`
   - Exit 0 and a path: read that transcript, answer from it, and say so.
   - Exit 1 (`none`) or 3 (`stale`: the recording changed since): go on.
   - Exit 4 (`foreign`): `<name>.transcript.md` exists and is someone's own note. Write nothing
     there; say the name is taken, and offer another name.
   - Exit 2: the path is wrong or it is not a recording (`.m4a .mp3 .wav .ogg .opus .flac .aac
     .webm .amr .mp4`); say so. Another video file can be converted first with
     `ffmpeg -i <file> -vn -ac 1 <stem>.m4a`.
2. **How many people speak?** Ask ("not sure" is an answer: pass nothing). Pass it as
   `--speakers N`; one person is `--speakers 1` and skips the speaker split. Giving the number
   makes the split much better.
3. **Where it runs.**
   - `local` (the default): say it runs on this computer, nothing is uploaded, and the first run
     downloads the speech and speaker models once. If `python3 T check` says something is
     missing, show the line and the install steps from `references/engines.md`, and stop.
   - Any other engine: ask the person, naming the file and the service, and that the service may
     keep logs under its own terms. Only on a yes, add `--engine <engine> --confirm <engine>`.
     On a no, write nothing and stop.
4. **Run it:**
   ```bash
   python3 T run <recording> [--speakers N] [--engine E --confirm E] [--model M] [--language L] [--aws-bucket B] [--aws-region R]
   ```
   It prints JSON: `engine`, `model`, `speakers`, `segments` (`start`, `end`, `speaker` or null,
   `text`) and `remote_deleted`. A long recording takes a while (on a CPU the words take about
   half its length, the speakers a few minutes more): run it in the background and wait, and
   send its output to a file in your scratch folder rather than reading it all at once.
   - Exit 5: something is missing; relay what it printed and point at `references/engines.md`.
   - Exit 6: the engine failed; relay what it printed. Exit 7: the confirmation was not given.
   - Write nothing on any of these.
   - A line `upload not deleted at <service>` (`remote_deleted: false`): tell the person to
     delete it in that service's console.
5. **Names.** With speakers, propose a name for each label, quoting the line that shows it
   ("Speaker 2 is Maria: 'thanks, Maria'" names the *other* speaker; self-introductions; "as Tom
   said"), and ask the person to confirm or correct, all in one question. Say when two labels look
   like one voice split in two, or a label you can't name. A label nobody confirms stays
   "Speaker N". Never write a name the person did not confirm.
6. **Write `<stem>.transcript.md` beside the recording** (`calls/2026-03-02.m4a` gets
   `calls/2026-03-02.transcript.md`; a stale transcript is rewritten). If the recording's folder
   is not one to write in (outside the repository, or read-only), ask where it should go.
   - line 1: exactly the output of `python3 T stamp <recording>`;
   - `# Transcript: <file name>`, then the length, the engine and model, and that speaker labels
     are automatic (short interjections at a change of speaker may be given to the wrong person);
   - with speakers, a `| Label | Name |` table (`Speaker 1 | <name> (confirmed)`);
   - `## Transcript`, then one paragraph per segment, consecutive segments of one speaker joined:
     `**[hh:mm:ss] <Name>:** text` (without speakers, `**[hh:mm:ss]** text`).
7. **Before anything is committed**, in an Imagineering project pass it through the guard:
   `python3 .imagineering/holon guard scan-text < <transcript>`, and ask about anything it flags
   (contact details are said aloud in recordings). Don't commit unless the person asks; say the
   transcript will be shared with everyone who can see the repository. Never commit the recording
   itself without asking: it is usually large and carries voices.
8. **What next.** For a meeting in an Imagineering project, offer to log it (`log-meeting`) from
   this transcript. Otherwise answer what they wanted to know from it.

The tool uploads only with `--confirm` naming the engine, which you pass only after the person
said yes; never send a recording any other way. The tool reads and prints; you write.

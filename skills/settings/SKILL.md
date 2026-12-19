---
name: settings
description: Show, change or set up the person's own settings and the contact details kept on their computer. Use when someone says "my settings", "my preferences", "who am I here?", "change my …", "stop sending things for me", "send reminders yourself from now on", "forget …", "add Christine's email", or when another skill needs a setting that isn't set yet.
---

# Settings

Each person's settings live in `.imagineering/settings/`, which Git ignores: nothing private in it is ever committed or shared. Talk about "your settings", not files.

| File | Holds |
|---|---|
| `.imagineering/settings/my_preferences.md` | one `- Setting: value` line per preference |
| `.imagineering/settings/contacts.md` | one `- <person id>: <email>` line per person; contact details live only here |

Read and write them with `python3 .imagineering/holon settings get|set|list` (add `--file contacts` for contacts). `get` exits 1 when a setting isn't set.

## Known settings

| Setting | What it is | Ask, the first time it's needed | Used by |
|---|---|---|---|
| Me | Your person id in this project | "Who are you in this project?" (then check they are in the people list) | every skill; pages |
| Auto-send updates | `yes` to let reminders and updates go out in your name without showing you first; `no` (the default) for drafts | "Shall I send reminders myself in future, or always show you drafts first?" | `remind` |
| Email sign-off | How you sign your emails, such as "Kind Regards" | "How do you sign your emails?" | `invite-member`; any team email |
| Who command | Only for an assistant that serves several people from one clone, such as a team's agent in a group chat: a command that prints the person id of whoever sent the message being answered (nothing when no one did, as in a scheduled job, and then Me is used). If it fails, changes are refused rather than recorded as Me's | never asked: the host sets it | every change (who made it) |
| Plugin path | Where the Imagineering plugin is on this computer | "Where did you put the Imagineering plugin?" | `start-project` |
| Transcribe engine | Where recordings are transcribed: `local` (the default, on this computer, nothing uploaded), or `assemblyai`, `aws`, `elevenlabs`, `deepgram`, `gemini` | "Transcribe on this computer (free, nothing uploaded), or with a service?" | `transcribe` |
| Transcribe model | The engine's model; for `local`, `small` (the default), `medium` (better words, slower) or `base` (faster) | "Better words but slower (`medium`), or the default?" | `transcribe` |
| Transcribe language | The recording's language, such as `en` or `cs`; empty lets the engine detect it | "Which language are your recordings usually in?" | `transcribe` |
| Transcribe AWS bucket | An S3 bucket you own, for the `aws` engine | "Which S3 bucket shall AWS Transcribe use?" | `transcribe` |
| Transcribe AWS region | The bucket's AWS region, if not your default | "Which region is that bucket in?" | `transcribe` |
| Last session end | When your last session ended (kept by the session hook) | never asked | session start |
| Session started | When the current session began (kept by the session hook) | never asked | session end |
| Last session checked in | Whether your last session had a check-in, yes or no (kept by the session hook) | never asked | session start |

Add a row here when a skill needs a new setting, with the exact question to ask.

## What people can ask

- **"What are my settings?"** `python3 .imagineering/holon settings list`, shown as a short list in plain words; mention known settings that aren't set and offer to set them.
- **"Change my … to …"** Match their words to a known setting, `python3 .imagineering/holon settings set "<Setting>" "<value>"`, read it back with `get`, and say the new value. Setting `Me` also tells the pages who is looking.
- **"Add Christine's email"** `python3 .imagineering/holon settings --file contacts set "<person id>" "<email>"`.
- **"Show my contacts"** `python3 .imagineering/holon settings --file contacts list`.
- **"Forget my …"** Remove the line from the file and say it will be asked again next time.
- **A secret** (a password, a key): it never goes in settings or anywhere in the repository. Say so, and suggest where it belongs (their password manager, or the tool's own credential store).

## When an address is missing

Any skill that drafts or sends something to a member (`remind`, `invite-member`, the State of the Nation invitation) finds their address this way, in this order:

1. **The address list.** `python3 .imagineering/holon settings --file contacts get "<person id>"`. If it prints an address, use it and ask nothing.
2. **The sender's own sent mail**, only when a mail tool for the sender's own mail is already connected (connect or install nothing new). Say you are looking in their sent mail, then search only their sent messages to the member, by the member's name as the project's record has it (`python3 .imagineering/holon show <person id>`). Show each address found with the subject and date of the newest message it came from, the newest first when there are several, and ask which to keep, if any. The person at the keyboard is the sender: never search anyone else's mail, so skip this step when `python3 .imagineering/holon settings get "Who command"` prints one (an assistant serving several people from one clone).
3. **On the sender's yes** to one address: `python3 .imagineering/holon settings --file contacts set "<person id>" "<email>"`, read it back with `get`, and use it. On a no, keep nothing and go on to 4.
4. **Otherwise**, or with no mail tool: ask the sender for the address once, and keep it the same way.

Never keep an address without the sender's yes, and never write an address, or anything the mail search showed, anywhere in the repository: not in a file, a note or a record. It stays in this computer's address list.

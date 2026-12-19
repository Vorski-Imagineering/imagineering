---
name: publish-dashboard
description: Put the project's dashboard online for its team, on Cloudflare Pages behind one shared password, rebuilt on every push to main. The one deliberate, opt-in way to host the dashboard. Use when someone says "put the dashboard online", "host the dashboard", "share the dashboard with the team", "publish the project", "a link to the dashboard for the team", "Cloudflare", or asks show-dashboard for a hosted copy.
---

# Publish the dashboard

The project's dashboard on the web, for its team: Cloudflare Pages builds it from the repository on every push
to `main` (`holon site build`) and serves it behind one shared password (the gate `holon site gate` writes
into `functions/_middleware.js`). Set up in one sitting; afterwards it updates by itself.

**The person does the parts that are theirs:** they sign in to Cloudflare, pick the account, approve
Cloudflare's GitHub app, and type the password. **Never type a password, a sign-in or a secret for them,
never approve a permission screen for them, and never put the password in the repository, a commit message,
the project's data or this chat.**

## 1. Say what gets published, and get a yes

Build once for a look (it changes nothing that is committed):

```sh
python3 .imagineering/holon site build --no-gate
```

Count what is in `site/` by top folder (`find site -type f | cut -d/ -f2 | sort | uniq -c | sort -rn | head`),
then tell the person, plainly:

- **Everything committed is published**, except a fixed private list: assistant instructions (`CLAUDE.md`,
  `AGENTS.md`, `.claude/`, `.agents/`, `.codex/`), tooling (`tools/`, `functions/`, `.github/`, the hooks),
  and personal settings (`.imagineering/settings/`, never committed anyway). **Transcripts, documents,
  research and the project's data are included**, with the counts by folder.
- Behind **one shared password**: anyone who has it sees all of it. Search engines are told to stay out.
- On **Cloudflare** (their account, the free plan), rebuilt on every push to `main`.
- Not published: anything not committed.

Ask: "Publish all of this behind one shared password?" **Stop unless they say yes.** If something in the list
should not be online, the answer is to take it out of the repository first (or not to publish): the site
has no per-file exclusions.

## 2. Write the gate and test it on this computer

```sh
python3 .imagineering/holon site gate
python3 .imagineering/holon site build
```

`site build` refuses to build without the gate, so the site can never go online unlocked. Add the build's
folders to the project's own lines of `.gitignore`, above the `# imagineering:start` block (never inside it):
`site/` and `.wrangler/`.

Run the gate locally with a throwaway test value (made up now, used only here), in the background:

```sh
npx --yes wrangler pages dev site --binding SITE_PASSWORD=<throwaway> --port 8788
```

Then check with curl, and say what each gave:

- `curl -s -o /dev/null -w '%{http_code}' http://localhost:8788/.imagineering/viewer/index.html` → `401`
- the same for a data file (`/.imagineering/data/holon.js`) → `401`
- a wrong password: `curl -s -o /dev/null -w '%{http_code}' --data-urlencode password=wrong --data-urlencode next=/ http://localhost:8788/__login` → `401`
- the test value: the same with `password=<throwaway>` and `-c jar` → `303` with a `Set-Cookie`; then
  `curl -b jar` on the dashboard and on the data file → `200`

Stop the local server. If `npx` isn't there (no Node), say so and go on: Cloudflare runs the same gate, and
step 6 checks it there.

## 3. Commit and push the gate

First check Git does not ignore the gate: `git check-ignore -q functions/_middleware.js` succeeds when it is
ignored (a project whose `.gitignore` starts with `/*`, as an organisation's folder made into a project
does). Then add the line `!/functions/` at the end of the project's own lines of `.gitignore`, just above
the `# imagineering:start` block (after `/*`, so it wins), and check again.

Commit `functions/_middleware.js` and `.gitignore`, nothing else (never `site/`), with a message that says the
dashboard is being published behind a password. The guard runs as usual; if it stops the commit, fix the
cause, never the guard. Push to `main`.

## 4. Connect Cloudflare, in the person's browser

Use Claude in Chrome (read the `chrome-browser` skill first). If it isn't available, give the same steps as
a short list for the person to click through, and wait.

1. Open `https://dash.cloudflare.com/`. **The person signs in** and, if asked, picks the account. Wait for
   them to say it's done. Read the account id from the address (`dash.cloudflare.com/<account-id>/...`).
2. Go to Workers & Pages > Create > Pages > Connect to Git (directly:
   `https://dash.cloudflare.com/<account-id>/pages/new/provider/github`).
3. If GitHub asks to install or configure Cloudflare's app, **the grant is the person's to approve**: suggest
   "Only select repositories" with just this repository, and let them click.
4. Pick the repository, then set: production branch `main`; framework preset **None**; build command
   `python3 .imagineering/holon site build`; build output directory `site`. Leave the rest.
5. Save and Deploy. The first build takes a minute or two (it fetches the plugin release this project pins,
   then builds). Watch it to the end; if it fails, read its log and fix the cause in the repository.
6. Note the address it gives (`https://<name>.pages.dev`). It answers "Site locked" until the password exists:
   that is right.

If a screen doesn't match these steps, say what you expected and what you see, and ask; don't guess.

## 5. The password

The person chooses the password and adds it themself: the project > Settings > Variables and secrets > Add,
type **Secret**, name `SITE_PASSWORD`, for **Production and Preview**. Suggest a long passphrase, kept in a
password manager. Wait for them to say it's done.

A new secret applies only to new deployments: then open Deployments, and on the latest one choose
**Retry deployment**, and watch it finish.

## 6. Check it online

With curl, against the production address and against the latest per-deployment address
(`https://<hash>.<name>.pages.dev`, on the deployment's page):

- the dashboard and a data file answer `401` without a cookie, and their body is the login page, not the
  dashboard;
- a wrong password is refused (`401`);
- `robots.txt` answers `200` and disallows everything.

Never test with the real password: the person checks that it lets them in, in their own browser. Ask them to
open the address and sign in; ask what they see.

Then tell them, in a few lines: the address; that they share it and the password with the team in person or
through a password manager, never in the repository or a chat; that everyone stays signed in for 30 days;
that changing the password (edit the secret, then retry the latest deployment) signs everyone out; and that
every push to `main` updates the site in a minute or two.

## 7. Record it

A decision, through `holon.py`, never by editing data files:

```sh
python3 .imagineering/holon add artifact --type decision --title "Dashboard hosted online" --state agreed --set decided_on=<today> --set by='["<person id>"]' --set body="The dashboard is hosted at <address> on Cloudflare Pages, behind a shared password, rebuilt on every push to main. Everything committed is published except the plugin's private list." --why "<person> agreed to publish the dashboard"
```

Commit and push it.

## Afterwards

- **A newer gate.** When `site build` notes the gate is older than the plugin's, show the person
  `git diff` after `python3 .imagineering/holon site gate --force`, and commit it on their yes.
- **Taking it offline.** In Cloudflare, the project > Settings > Delete project (the person's click). Then
  record a decision that replaces the one above.
- **Per-person logins** (Cloudflare Access with email codes, free for up to 50 people) are not set up by this
  skill; see `docs/proposals/2026-12-09-publish-dashboard.md` in the plugin.

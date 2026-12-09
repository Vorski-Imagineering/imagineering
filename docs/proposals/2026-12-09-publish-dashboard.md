# Proposal: publish a project's dashboard online, behind a shared password

*Status: design, 9 December 2026. Victor asked the assistant to make the technical choice in section 3; it
chose option A. Option A touches a Hard Stop (what sync writes into projects), so the branch is not merged to
`main` until Victor says yes to that change specifically. Built and proven by hand in The Coherence
Company on 9 December 2026 (TCC commits 37e4616, 6b3a5e6, b60aa57); this turns it into a plugin skill and a
`holon.py` command so any project can have it in one sitting.*

## In one paragraph

A project can put its dashboard online for its team: Cloudflare Pages builds it from the repository on every
push to `main` and serves it behind one shared password. What is published is every committed file except a
fixed private list (assistant instructions, tooling, personal settings); transcripts and documents included.
Markdown opens as a page in the project's theme. The person says yes to exactly that before anything happens,
signs in to Cloudflare themself, approves the GitHub grant themself and types the password themself. It is the
one deliberate, opt-in way to host the dashboard; `show-dashboard`'s "never make a hosted copy" stays for
improvised copies.

## What gets built

### 1. `holon.py site build [--out site]`

Stdlib Python in `tools/holonlib/site.py`, doing everything `build-site.mjs` and `render_markdown.py` do:

1. Remove the old output folder.
2. Make the two files each computer makes: `sync.write_own_pages(root)` and `doctext.write(root)`. If either
   fails the build stops (unlike TCC's script, which went on without them: a site with silently missing
   document text is worse than a failed build that keeps the last good deployment up).
3. Copy every file `git ls-files` lists, plus those two made files, except the **private list**. The list has
   one home, `site.PRIVATE` in `site.py`:
   - names anywhere: `CLAUDE.md`, `AGENTS.md`, `.gitignore`, `.gitattributes`, `.DS_Store`, `__pycache__/`
   - folders at the root: `.claude/`, `.agents/`, `.codex/`, `.github/`, `.githooks/`, `tools/`,
     `functions/`, the output folder
   - under `.imagineering/`: `settings/`, `holonlib/`, `hooks/`, `holon`, `guard-allow.txt`
4. Fail the build on any file over 25 MiB (Cloudflare refuses them), naming each.
5. Write a plain listing `index.html` into every published folder without one (Cloudflare does not list
   folders; many documents are folders). It uses the theme and `data-masthead`, so it carries the menu.
6. Render each `.md` as a page in the theme at the same address (so links keep working) with
   `docpage.markdown`, the dashboard's own renderer; `<body data-masthead>`, loads `holon-pages.js`; the
   original text beside it as `<name>.md.txt`, linked as "Plain text".
7. Write the site's own files: `index.html` redirecting to `/.imagineering/viewer/index.html`, a real
   `404.html` (otherwise Pages answers missing paths with `index.html`), `robots.txt` (`Disallow: /`) and
   `_headers` (`X-Robots-Tag: noindex, nofollow` on everything; `*.md` as `text/html`; `*.md.txt` as
   `text/plain`). Titles use the project's name from its record, not a hard-coded one.
8. Fail over 20,000 files (the free plan), counted after everything above.
9. Check last that nothing on the private list is in the output; fail if it is.
10. Print one line: files copied, listings, Markdown pages, total.

**The output folder must not show up as the project's own pages.** `own_pages` would list a local `site/`'s
copies in the More menu. Rather than add `site` to `SKIP_DIRS` (a project may have a real folder called
`site`), the build writes a marker file `.imagineering-site` into its output and `own_pages` skips any folder
holding that marker. The marker is published; it is empty.

Tests (`tests/test_site.py`, each seen failing first): nothing on the private list is published, including
from nested folders; uncommitted files are not published; folders get listings and folders with their own
`index.html` keep it; Markdown becomes a page with `.md.txt` beside it and its text escaped; the 25 MiB and
20,000-file checks fail the build (with the limits made small for the test); `_headers`, `404.html`,
`robots.txt` are written; `own_pages` skips a marked output folder.

### 2. `holon.py site gate [--force]`

Writes `functions/_middleware.js` (Cloudflare requires it at the repository root) from the plugin's template
`tools/holonlib/site_gate.js`. Written only when the person asks (through the skill); `sync` never writes it,
so it is not a Hard Stop. Refuses to overwrite an existing file without `--force`.

The gate is TCC's (from the CyberFans site): in front of every request on every address (production,
previews, per-commit links); without a valid cookie, a login page; the right password sets a signed,
`HttpOnly`, `Secure`, `SameSite=Lax` cookie (HMAC of a fixed string keyed by the password) for 30 days;
`SITE_PASSWORD` unset means 503 "Site locked"; the password ignores case and surrounding spaces; `next` is
kept to same-site paths.

Changes from TCC's copy:

- **The look comes from the project's theme, not baked-in tokens.** Before login the gate also serves
  `/.imagineering/viewer/theme.css` and `/.imagineering/viewer/theme/*` (styling, fonts, the logo: nothing
  private), and the login page links `theme.css`. So the gate never goes stale when the theme changes, and the
  template is the same for every project. It shows `theme/logo.*` if the theme has one, chosen when the gate
  is written.
- Filled in when written: the project's name, a cookie name from its short name, and the HMAC's fixed string
  `imagineering-site-gate-v1:<project id>`, so two projects' cookies never unlock each other.
- A first line says which template version wrote it. `site build` prints a note when the project's gate is
  older than the plugin's, and `site gate --force` takes the new one (shown to the person as a diff first).
- No parameter or variable is named `password` (the guard flags `password => ...`); the guard is not touched.

Tests: the written gate has the project's name, cookie and secret string filled and no placeholders left;
existing file refused without `--force`; the guard passes the written file.

### 3. How the plugin reaches Cloudflare's build machine (Victor's decision)

Cloudflare's build image (v3) has `python3` and `git` but no plugin.

- **A (recommended): the shim fetches the pinned release.** `.imagineering/holon`, when it finds no plugin,
  shallow-fetches the release the project pins (`sha` in `.imagineering/release.json`) from
  `https://github.com/Vorski-Imagineering/imagineering` into a temporary folder and runs it. Build command:
  `python3 .imagineering/holon site build`. Only when `CF_PAGES=1` (Cloudflare sets it in every build) or
  `IMAGINEERING_FETCH=1`, so a member's computer without the plugin still gets today's "install the plugin"
  message and never runs code it fetched quietly.
  *Trade-off:* the shim is written into every project by `sync`: **a Hard Stop** ("what sync puts into
  projects"). Projects get it on their next sync; until then the build command fails loudly. In return the
  build command is short, lives in the repo, and uses exactly the release the project pins.
- **B: a longer build command in Cloudflare.**
  `git clone -q --depth 1 https://github.com/Vorski-Imagineering/imagineering /tmp/im && IMAGINEERING_PLUGIN=/tmp/im python3 .imagineering/holon site build`
  *Trade-off:* no Hard Stop, but the command lives only in Cloudflare's settings, uses the plugin's `main`
  rather than the pinned release (pinning makes it longer still), and breaks quietly if the repository moves.
- *(C, for completeness: the skill writes a small `tools/build-site.sh` into the project that does B's fetch
  at the pinned sha. No Hard Stop and visible in the repo, but it is a copy in every project that the plugin
  can never update, which is what the plugin moved away from on 6 December.)*

### 4. The skill `publish-dashboard`

`skills/publish-dashboard/SKILL.md`. Name: `publish-dashboard` rather than `publish-site`, because people ask
for the dashboard, and it sits beside `show-dashboard`. Triggers: "put the dashboard online", "host the
dashboard", "share the dashboard with the team", "publish the project", "Cloudflare", "a link to the
dashboard".

a. **Say what gets published and get a yes first.** Every committed file except the private list (named),
   transcripts and documents included, behind one shared password, on Cloudflare, rebuilt on every push to
   `main`; anyone with the password sees all of it. Show the count and the top folders from a dry build.
   Nothing happens without the person's yes.
b. **Build and test locally.** `holon site build`, `holon site gate`, then
   `npx wrangler pages dev site --binding SITE_PASSWORD=<throwaway value>` and curl: refused without a
   cookie, wrong password refused, test password accepted and the cookie opens a page and a data file.
   The skill adds `site/` and `.wrangler/` to the project's own `.gitignore` lines (above the plugin's
   block, which it never edits).
c. **Commit and push the gate** (and `.gitignore`), nothing else; the guard runs as usual.
d. **Connect Cloudflare in the person's browser** (Claude in Chrome). The person signs in and picks the
   account; the assistant never types a password. Workers & Pages > Create > Pages > Connect to Git
   (`/<account-id>/pages/new/provider/github`). The GitHub app grant is the person's to approve
   ("Only select repositories": this one). Production branch `main`, framework None, build command from
   section 3, output `site`. Save and Deploy: it answers "Site locked" until the password exists.
e. **The person adds `SITE_PASSWORD`** as a secret for Production and Preview (Settings > Variables and
   secrets), typing it themself. A new secret applies only to new deployments, so the assistant then retries
   the latest deployment.
f. **Check it with curl:** a page and a data file answer 401 without the cookie, a wrong password is refused,
   the per-deployment address is locked too. Tell the person the address, that changing the password logs
   everyone out, and how to share it (in person or a password manager, not in the repo or a chat log).
g. **Record it** through `holon.py add decision`: the dashboard is hosted at `<address>`, behind a shared
   password, agreed by `<person>`. Never by editing data files.

If anything in Cloudflare's screens has moved, the skill says what it expected and asks, rather than guessing.

### 5. `show-dashboard`

Keep "never make a hosted copy" for improvised copies (artifacts, servers, rebuilt HTML), and name
`publish-dashboard` as the one deliberate, opt-in way to host it: if someone asks to share the dashboard
online, hand over to that skill.

### 6. Docs and history

A CHANGELOG entry (dated, per the release shape; says projects need a sync for option A), the README's skill
list, `docs/how-it-works.html` if it lists commands, and `test_skills.py`'s `CORE` gains `publish-dashboard`.

## Hard Stops this touches

- **Option A** changes `.imagineering/holon`, which sync writes into every project. Needs Victor's yes.
- **`own_pages`** gains the marker skip; it changes what `pages.js` lists only for a folder holding the
  marker, which only `site build` writes. Not a data-format change.
- The **guard** is not changed. The gate template is written to pass it.
- Nothing sends a message for anyone; no settings or contact details are stored. The decision record names
  the person who agreed, as decisions already do.

## Not in scope, and the next step

- **Per-person logins** with Cloudflare Access (email one-time codes): the free plan covers 50 users; the
  one-time-PIN login method is added by hand; the policy puts the emails in Include and One-time PIN in
  Require. It would replace the shared password, so nobody has to rotate it when someone leaves.
- Custom domains.
- A project's own extra exclusions (say, a folder of private transcripts). Today the answer is "don't commit
  it" or "don't publish"; a `.imagineering/site-exclude.txt` could come later if a project needs it.

## Done means

Tests pass; this design approved by Victor; a scratch project publishes end to end with the skill; then The
Coherence Company switches to it (its build command becomes the plugin's, and `tools/build-site.mjs` and
`tools/render_markdown.py` are deleted there), in TCC's repository.

// imagineering site gate v1
// The password gate for this project's dashboard on Cloudflare Pages, written by the Imagineering plugin
// (holon.py site gate). Cloudflare runs it in front of every request on every address: production, branch
// previews and per-commit links. Taken from the CyberFans pitch site's gate.
//
// The shared password is the SITE_PASSWORD secret, set in Cloudflare (Settings > Variables and secrets, for
// Production and Preview), never in the repository. Without it every request gets 503 "Site locked". The right
// password sets a signed cookie for 30 days; changing the password logs everyone out. Before login only the
// theme (its stylesheet, fonts and logo) and robots.txt are served. The site itself is built by
// holon.py site build. To take a newer gate from the plugin: holon.py site gate --force.
const SITE_NAME = "__SITE_NAME__";
const COOKIE = "__COOKIE__";
const SIGNED = "__SIGNED__";
const VIEWER = "__VIEWER__";
const LOGO = "__LOGO__";
const MAX_AGE = 60 * 60 * 24 * 30; // 30 days
const NOINDEX = 'noindex, nofollow';

async function hmacHex(key, msg) {
  const k = await crypto.subtle.importKey('raw', new TextEncoder().encode(key), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  const sig = await crypto.subtle.sign('HMAC', k, new TextEncoder().encode(msg));
  return [...new Uint8Array(sig)].map(b => b.toString(16).padStart(2, '0')).join('');
}

// Constant-time compare of two hex strings of equal length.
function same(a, b) {
  if (a.length !== b.length) return false;
  let diff = 0;
  for (let i = 0; i < a.length; i++) diff |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return diff === 0;
}

// What is typed ignores case and the spaces around it.
const signFor = typed => hmacHex(typed.trim().toLowerCase(), SIGNED);
const cookieOf = req => (req.headers.get('Cookie') || '').split(/;\s*/).find(c => c.startsWith(COOKIE + '='))?.slice(COOKIE.length + 1) || '';
const safeNext = next => (typeof next === 'string' && next.startsWith('/') && !next.startsWith('//') && !next.startsWith('/\\') ? next : '/');
const esc = s => String(s).replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
// Served before login: the look of the login page. Nothing in the theme is private.
const isTheme = path => path === VIEWER + '/theme.css' || path.startsWith(VIEWER + '/theme/');

function loginPage(next, error, status) {
  const page = `<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="${NOINDEX}">
<title>${esc(SITE_NAME)} · Dashboard</title>
<link rel="stylesheet" href="${esc(VIEWER)}/theme.css">
<style>
*{box-sizing:border-box}html,body{margin:0;min-height:100%}
body{background:var(--paper,#f6f7f9);color:var(--ink,#1a1a1a);font-family:var(--sans,system-ui,sans-serif);display:grid;place-items:center;min-height:100vh;padding:16px}
form{background:var(--surface,#fff);border:1px solid var(--rule,#e6e6e6);border-radius:12px;padding:32px;width:min(100%,380px);text-align:center}
img{width:64px;height:64px;object-fit:contain}
h1{font-family:var(--serif,Georgia,serif);font-weight:400;font-size:2rem;line-height:1.2;margin:12px 0 4px}
p{color:var(--ink-soft,#555);margin:0 0 20px}
input{width:100%;font:inherit;padding:12px 14px;border:1px solid var(--rule,#e6e6e6);border-radius:8px;margin-bottom:12px;background:var(--surface,#fff);color:inherit}
input:focus,button:focus{outline:2px solid var(--accent,#2747c9);outline-offset:2px}
button{width:100%;font:inherit;font-weight:500;padding:12px;border:0;border-radius:8px;background:var(--accent,#2747c9);color:#fff;cursor:pointer}
.err{color:var(--danger,#b5352f);margin:0 0 12px}
</style></head><body>
<form method="post" action="/__login">
${LOGO ? `<img src="${esc(LOGO)}" alt="" width="64" height="64">` : ''}
<h1>${esc(SITE_NAME)}</h1><p>Team dashboard. Enter the password to continue.</p>
<input type="hidden" name="next" value="${esc(next)}">
<input type="password" name="password" autocomplete="current-password" aria-label="Password" placeholder="Password" required autofocus>
${error ? `<p class="err" role="alert">${esc(error)}</p>` : ''}
<button type="submit">Enter</button>
</form></body></html>`;
  return new Response(page, { status, headers: { 'Content-Type': 'text/html; charset=utf-8', 'X-Robots-Tag': NOINDEX, 'Cache-Control': 'no-store' } });
}

export async function onRequest(context) {
  const { request, env } = context;
  const url = new URL(request.url);

  if (url.pathname === '/robots.txt' || isTheme(url.pathname)) return context.next();

  const shared = env.SITE_PASSWORD;
  if (!shared) return new Response('Site locked: SITE_PASSWORD is not set.', { status: 503, headers: { 'X-Robots-Tag': NOINDEX, 'Cache-Control': 'no-store' } });
  const good = await signFor(shared);

  if (url.pathname === '/__login' && request.method === 'POST') {
    const form = await request.formData();
    const next = safeNext(form.get('next'));
    const tried = await signFor(String(form.get('password') || ''));
    if (!same(tried, good)) return loginPage(next, 'That password is not right.', 401);
    return new Response(null, {
      status: 303,
      headers: { Location: next, 'Set-Cookie': `${COOKIE}=${good}; Path=/; Max-Age=${MAX_AGE}; HttpOnly; Secure; SameSite=Lax`, 'Cache-Control': 'no-store' }
    });
  }

  if (!same(cookieOf(request), good)) return loginPage(url.pathname + url.search, '', 401);

  const res = await context.next();
  const out = new Response(res.body, res);
  out.headers.set('X-Robots-Tag', NOINDEX);
  return out;
}

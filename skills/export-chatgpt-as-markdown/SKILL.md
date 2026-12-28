---
name: export-chatgpt-as-markdown
description: Save a whole ChatGPT conversation, open in Chrome, as a Markdown (.md) file in Downloads, read straight from the page. Use when someone says "export this ChatGPT conversation", "download the ChatGPT thread", "save this chat as markdown".
---

# Export ChatGPT Page as Markdown

## Overview

Reads a live ChatGPT conversation page via DOM inspection and has Chrome download the conversation as a `.md` file, and every picture in it as its own file, straight into the Downloads folder: no screenshots, no copy-paste.

**Chrome saves the files, not Claude.** The script runs in the page, and the page hands the text and the pictures to Chrome as ordinary downloads. All that comes back to Claude is a short line of counts and file names. Never pass picture data (base64, data URLs, chunks) back through `javascript_tool` to rebuild files on disk: every piece then goes through Claude's context, and a thread with a few dozen pictures takes hours and a large share of the person's usage.

## When to Use

- User says "export this ChatGPT conversation", "save as markdown", "download this chat"
- Active ChatGPT tab is open in Chrome

## Implementation

Use `javascript_tool` to run the following script in the ChatGPT tab. It only starts the export and returns `started`: a long conversation takes several minutes, longer than one call can wait.

```javascript
(function () {
  const state = window.__mdExport = { done: false, status: 'starting' };
  const title = document.title.replace(' - ChatGPT', '').trim() || 'chatgpt';
  const slug = title.replace(/[^a-z0-9 _-]/gi, '_').replace(/\s+/g, '_').toLowerCase();
  const UNIT = '[data-content-search-unit-key]';
  const pause = ms => new Promise(r => setTimeout(r, ms));
  const pictures = [];   // { src, name } in the order they are first seen

  // Each message element's React data holds what the page does not show
  function fiber(el) { return el[Object.keys(el).find(k => k.startsWith('__reactFiber'))]; }
  function itemOf(el) {
    for (let f = fiber(el), i = 0; f && i < 30; f = f.return, i++) {
      if (f.memoizedProps && f.memoizedProps.item) return f.memoizedProps.item;
    }
    return null;
  }
  // The page's own list of every turn in order, mounted or not: what to fetch and check against
  function turnList() {
    const el = document.querySelector(UNIT);
    for (let f = el && fiber(el), i = 0; f && i < 150; f = f.return, i++) {
      for (const key of ['rows', 'entries']) {
        const list = f.memoizedProps && f.memoizedProps[key];
        if (Array.isArray(list) && list[0] && list[0].turn) {
          return list.map(row => {
            const items = row.turn.items || [];
            const user = items.filter(x => x.type === 'user-message').length;
            const assistant = items.filter(x => x.type === 'assistant-message').length;
            return { id: row.rowKey, user, assistant };
          });
        }
      }
    }
    return null;
  }

  function picture(img) {
    const src = img.currentSrc || img.src;
    // Skip favicons, avatars and icons; keep pictures in the conversation
    if (!src || src.includes('/s2/favicons') || (img.width || img.naturalWidth) < 64) return '';
    let p = pictures.find(x => x.src === src);
    if (!p) {
      const type = (src.match(/^data:image\/([a-z]+)/) || [])[1] || 'png';
      p = { src, name: `${slug}-img-${String(pictures.length + 1).padStart(2, '0')}.${type}` };
      pictures.push(p);
    }
    return `![${img.alt || ''}](${p.name})\n\n`;
  }

  // Convert a DOM node tree to Markdown
  function md(node) {
    if (node.nodeType === Node.TEXT_NODE) return node.textContent;
    if (node.nodeType !== Node.ELEMENT_NODE) return '';
    const tag = node.tagName.toLowerCase();
    if (['style', 'script', 'svg'].includes(tag)) return '';
    if (node.hidden || node.hasAttribute('data-conversation-role')) return '';   // "ChatGPT said:"
    if (node.classList.contains('katex')) {
      const tex = node.querySelector('annotation[encoding="application/x-tex"]');
      if (tex) return `$${tex.textContent}$`;
    }
    if (node.getAttribute('aria-hidden') === 'true') return '';
    const inner = () => Array.from(node.childNodes).map(md).join('');
    const block = text => text.trim() ? `${text.replace(/\n+$/, '')}\n\n` : '';
    const list = marker => block(Array.from(node.children).map((li, i) =>
      `${marker(i)} ${md(li).trim().replace(/\n+/g, '\n  ')}`).join('\n'));
    switch (tag) {
      case 'h1': case 'h2': case 'h3': case 'h4': case 'h5': case 'h6':
        return block(`${'#'.repeat(+tag[1])} ${inner().trim().replace(/\*\*/g, '')}`);
      case 'p': return block(inner());
      case 'div': case 'section': case 'figure':
        return inner().trim() ? inner().replace(/([^\n])$/, '$1\n') : '';
      case 'strong': case 'b': return inner().trim() ? `**${inner().trim()}**` : '';
      case 'em': case 'i': return inner().trim() ? `_${inner().trim()}_` : '';
      case 'code': return `\`${node.textContent}\``;
      case 'pre': {
        const code = node.querySelector('code') || node;
        return `\`\`\`${code.getAttribute('data-language') || ''}\n${code.textContent.replace(/\n$/, '')}\n\`\`\`\n\n`;
      }
      case 'blockquote': return block(inner().trim().split('\n').map(l => `> ${l}`).join('\n'));
      case 'a': return inner().trim() ? `[${inner().trim()}](${node.href || ''})` : '';
      case 'img': return picture(node);
      case 'ul': return list(() => '-');
      case 'ol': return list(i => `${i + 1}.`);
      case 'hr': return '---\n\n';
      case 'br': return '\n';
      case 'table': {
        const rows = Array.from(node.querySelectorAll('tr')).map(tr => Array.from(tr.children)
          .map(c => md(c).trim().replace(/\s*\n+\s*/g, ' ').replace(/\|/g, '\\|')));
        return block(rows.map((cells, i) => `| ${cells.join(' | ')} |` +
          (i === 0 ? `\n|${cells.map(() => '---').join('|')}|` : '')).join('\n'));
      }
      default: return inner();
    }
  }

  // The source links that the visible chips hide, some of them nested inside a reference
  function sources(item) {
    const found = new Map();   // address -> title, where the page gives one
    const add = (url, title) => {
      if (typeof url !== 'string' || !/^https?:/.test(url) || url.includes('images.openai.com')) return;
      const clean = url.replace(/([?&])utm_source=chatgpt\.com(&|$)/, (m, a, b) => b ? a : '');
      if (!found.get(clean)) found.set(clean, title || '');
    };
    const walk = ref => {
      if (!ref) return;
      add(ref.url, ref.title);
      [ref.sources, ref.items, ref.source_content_references].forEach(l => Array.isArray(l) && l.forEach(walk));
      [...(ref.safe_urls || []), ...(ref.source_safe_urls || [])].forEach(u => add(u));
    };
    [...(item.sidebarSourceReferences || []), ...(item.contentReferences || [])].forEach(walk);
    return Array.from(found, ([url, title]) =>
      title ? `- [${title.replace(/[[\]]/g, '\\$&')}](<${url}>)` : `- <${url}>`);
  }

  function read(el) {
    const user = el.dataset.contentSearchUnitKey.endsWith(':user');
    const item = itemOf(el) || {};
    if (user) {
      const shown = Array.from(el.querySelectorAll('img')).map(picture).join('');
      return { user, text: `${(item.message || el.innerText).trim()}\n\n${shown}`.trim() };
    }
    let text = md(el).split(/(```[\s\S]*?```)/)
      .map((part, i) => i % 2 ? part : part.replace(/\n{3,}/g, '\n\n')).join('').trim();
    const links = sources(item);
    if (links.length) text += `\n\n**Sources**\n\n${links.join('\n')}`;
    return { user, text };
  }

  const byKey = new Map();   // message key -> what was read, in the order first seen
  function collect() {
    for (const el of document.querySelectorAll(UNIT)) {
      const key = el.dataset.contentSearchUnitKey;
      // A message fills in as it loads, so keep the fullest reading of it
      const got = read(el);
      if (!byKey.has(key) || got.text.length > byKey.get(key).text.length) byKey.set(key, got);
    }
  }

  // The page's security policy refuses to fetch data: addresses, so decode them here
  function dataBlob(src) {
    const comma = src.indexOf(',');
    const [type, ...flags] = src.slice(5, comma).split(';');
    const body = src.slice(comma + 1);
    if (!flags.includes('base64')) return new Blob([decodeURIComponent(body)], { type });
    return new Blob([Uint8Array.from(atob(body), c => c.charCodeAt(0))], { type });
  }

  function save(blob, name) {
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = name;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    setTimeout(() => URL.revokeObjectURL(a.href), 10000);
  }

  const scroller = () => document.querySelector('[data-app-action-timeline-scroll]');
  const have = id => [...byKey.keys()].filter(k => k.startsWith(`${id}:`)).length;

  // Up, until the first message and the height stop changing
  async function toStart() {
    for (let i = 0, same = 0, last = ''; i < 200 && same < 5; i++) {
      scroller().scrollTop = 0;
      await pause(700);
      const now = `${scroller().scrollHeight} ${document.querySelector(UNIT)?.dataset.contentSearchUnitKey}`;
      same = now === last ? same + 1 : 0;
      last = now;
      state.status = 'loading the start';
    }
  }

  // Down in steps. Stop only once the end has held: the first hit is often not the end
  async function walk() {
    for (let i = 0, held = 0; i < 3000 && held < 8; i++) {
      const box = scroller();   // the page can replace it
      const before = byKey.size;
      collect();
      const atEnd = box.scrollTop + box.clientHeight >= box.scrollHeight - 4;
      held = atEnd && byKey.size === before ? held + 1 : 0;
      box.scrollTop += box.clientHeight * 0.6;
      state.status = `reading: ${byKey.size} messages, ${Math.round(100 * box.scrollTop / box.scrollHeight)}%`;
      await pause(450);
    }
  }

  // The page changes its height estimates as it goes and can jump past messages,
  // so head for each turn still missing
  async function fetchMissing(turns) {
    for (let i = 0; i < 600; i++) {
      collect();
      const m = turns.findIndex(t => have(t.id) < t.user + t.assistant);
      if (m < 0) return;
      const box = scroller();
      const mounted = Array.from(document.querySelectorAll('[data-turn-key]'),
        el => ({ el, at: turns.findIndex(t => t.id === el.dataset.turnKey) }));
      const here = mounted.find(x => x.at === m);
      const before = mounted.filter(x => x.at >= 0 && x.at < m).pop();
      if (here) {
        here.el.scrollIntoView({ block: 'start' });
        box.scrollTop += (i % 8) * box.clientHeight * 0.6;   // on through a long turn
      } else if (before) {
        before.el.scrollIntoView({ block: 'end' });
        box.scrollTop += box.clientHeight * 0.6;
      } else {
        box.scrollTop -= box.clientHeight * 0.6;
      }
      state.status = `fetching turn ${m + 1} of ${turns.length}: ${byKey.size} messages so far`;
      await pause(600);
    }
  }

  (async () => {
    if (!scroller() || !document.querySelector(UNIT)) throw new Error('no messages found: the page has changed');

    await toStart();
    await walk();
    const turns = turnList();
    if (turns) await fetchMissing(turns);

    // In the page's order: by turn, then by the number inside the key
    const place = key => [turns ? turns.findIndex(t => key.startsWith(`${t.id}:`)) : 0, +key.split(':')[1]];
    const keys = [...byKey.keys()];
    if (turns) keys.sort((a, b) => place(a)[0] - place(b)[0] || place(a)[1] - place(b)[1]);
    const messages = keys.map(k => byKey.get(k));
    const got = {
      user: messages.filter(m => m.user).length,
      assistant: messages.filter(m => !m.user).length,
    };
    const want = turns && turns.reduce((n, t) =>
      ({ user: n.user + t.user, assistant: n.assistant + t.assistant }), { user: 0, assistant: 0 });
    const check = !want ? 'NOT CHECKED (the page\'s turn list was not found)'
      : want.user === got.user && want.assistant === got.assistant ? 'matches the page'
      : `MISMATCH, the page holds ${want.user} of yours and ${want.assistant} replies`;

    // Chrome downloads each picture itself; nothing but names and counts comes back
    const failed = [];
    let text = [`# ${title}\n`, ...messages.map(m =>
      `## ${m.user ? 'You' : 'Assistant'}\n\n${m.text}\n\n---\n`)].join('\n');
    const used = pictures.filter(p => text.includes(`](${p.name})`));
    for (const p of used) {
      state.status = `saving ${p.name} of ${used.length} pictures`;
      try {
        if (p.src.startsWith('data:')) {
          save(dataBlob(p.src), p.name);
        } else {
          const own = new URL(p.src, location.href).origin === location.origin;
          const res = await fetch(p.src, own ? { credentials: 'include' } : {});
          if (!res.ok) throw new Error(res.status);
          save(await res.blob(), p.name);
        }
      } catch (e) {
        failed.push(p.name);
        // Link to where the picture is, so the file has no dead local link
        if (p.src.startsWith('https:')) text = text.split(`](${p.name})`).join(`](${p.src})`);
      }
      await pause(400);   // keep Chrome from dropping downloads that arrive together
    }
    save(new Blob([text], { type: 'text/markdown' }), `${slug}.md`);

    state.status = `Downloaded ${slug}.md: ${got.user} of yours and ${got.assistant} replies, ${check}; ` +
      `${used.length - failed.length} of ${used.length} pictures` +
      (failed.length ? `; not fetched: ${failed.join(', ')}` : '');
    state.done = true;
  })().catch(e => { state.status = `FAILED: ${e.message}`; state.done = true; });

  return 'started';
})();
```

## Steps

1. Load the Chrome tools via `ToolSearch select:mcp__claude-in-chrome__tabs_context_mcp,mcp__claude-in-chrome__javascript_tool,mcp__claude-in-chrome__computer`
2. Get the ChatGPT tab ID
3. Run the script above via `mcp__claude-in-chrome__javascript_tool`. No scrolling beforehand: the script does it
4. Every half minute or so, read `window.__mdExport.status` until `window.__mdExport.done` is `true`. Leave the tab in view and don't scroll it meanwhile
5. Tell the person what the last status says: the file name, the message counts, the pictures, and that they are in the Downloads folder. If it says `MISMATCH`, `NOT CHECKED` or `FAILED`, say so plainly; do not call the export complete. For a mismatch, reload the page and run it once more

## Notes

- Messages are the `[data-content-search-unit-key]` elements (the key ends in `:user` or `:assistant`). Only those near the screen exist in the page, so the script scrolls the whole conversation and collects them by key. The page moves the view as it re-estimates its height, so after one walk down the script heads for each turn still missing
- The order of the messages and their count come from the page's own list of turns, held in its React data
- Your messages are taken as you typed them. Replies are converted from what is on screen, because widget-style replies have little text of their own; each ends with the list of source links behind its citation chips
- Not captured: ChatGPT's reasoning notes, how interactive widgets behave, and drawings made as SVG
- Pictures are saved next to the `.md` file as `<title>-img-01.png`, `-02`, … (or `.svg`, `.jpeg` and so on, as the picture is), and the Markdown links to them by those names
- The first time, Chrome may ask whether chatgpt.com may download multiple files. The person answers that prompt themselves; until they allow it, only some files arrive
- A picture that cannot be fetched (ChatGPT's page does not allow it for pictures from web search) is named in the status, and the Markdown links to where it is online. Do not fall back to sending its data through Claude
- Filename is derived from the page title; special characters are sanitized
- If it says no messages were found, ChatGPT has changed its page again: the two selectors at the top of the script need finding afresh

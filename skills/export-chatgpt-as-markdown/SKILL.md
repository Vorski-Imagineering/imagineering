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

Use `javascript_tool` to inject and run the following script in the ChatGPT tab:

```javascript
(async function () {
  const title = document.title.replace(' - ChatGPT', '').trim() || 'chatgpt';
  const slug = title.replace(/[^a-z0-9 _-]/gi, '_').replace(/\s+/g, '_').toLowerCase();
  const pictures = [];   // { src, name } in the order they appear
  const failed = [];

  function pictureName(img) {
    const known = pictures.find(p => p.src === img.currentSrc || p.src === img.src);
    if (known) return known.name;
    const n = String(pictures.length + 1).padStart(2, '0');
    const name = `${slug}-img-${n}.png`;
    pictures.push({ src: img.currentSrc || img.src, name });
    return name;
  }

  // Convert a DOM node tree to Markdown string
  function nodeToMd(node) {
    if (node.nodeType === Node.TEXT_NODE) return node.textContent;
    if (node.nodeType !== Node.ELEMENT_NODE) return '';
    const tag = node.tagName.toLowerCase();
    const inner = () => Array.from(node.childNodes).map(nodeToMd).join('');
    switch (tag) {
      case 'h1': return `# ${inner()}\n\n`;
      case 'h2': return `## ${inner()}\n\n`;
      case 'h3': return `### ${inner()}\n\n`;
      case 'h4': return `#### ${inner()}\n\n`;
      case 'p':  return `${inner()}\n\n`;
      case 'strong': case 'b': return `**${inner()}**`;
      case 'em': case 'i':    return `_${inner()}_`;
      case 'code': return node.closest('pre') ? inner() : `\`${inner()}\``;
      case 'pre':  return `\`\`\`\n${inner()}\n\`\`\`\n\n`;
      case 'blockquote': return inner().split('\n').map(l => `> ${l}`).join('\n') + '\n\n';
      case 'a': return `[${inner()}](${node.href || ''})`;
      case 'img': {
        // Skip avatars and icons; keep pictures in the conversation
        if (node.naturalWidth && node.naturalWidth < 64) return '';
        if (!(node.currentSrc || node.src)) return '';
        return `![${node.alt || ''}](${pictureName(node)})\n\n`;
      }
      case 'ul': return Array.from(node.children).map(li => `- ${nodeToMd(li).trim()}`).join('\n') + '\n\n';
      case 'ol': return Array.from(node.children).map((li, i) => `${i + 1}. ${nodeToMd(li).trim()}`).join('\n') + '\n\n';
      case 'li': return inner();
      case 'hr': return '---\n\n';
      case 'br': return '\n';
      case 'table': {
        const rows = Array.from(node.querySelectorAll('tr'));
        return rows.map((row, i) => {
          const cells = Array.from(row.querySelectorAll('th,td')).map(c => nodeToMd(c).trim()).join(' | ');
          const line = `| ${cells} |`;
          return i === 0 ? line + '\n|' + cells.split('|').map(() => '---').join('|') + '|' : line;
        }).join('\n') + '\n\n';
      }
      default: return inner();
    }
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
  const pause = ms => new Promise(r => setTimeout(r, ms));

  const messages = document.querySelectorAll('[data-message-author-role]');
  const parts = [`# ${title}\n`];

  messages.forEach(msg => {
    const role = msg.getAttribute('data-message-author-role');
    const label = role === 'user' ? '## You' : '## Assistant';
    // Pictures sit outside .markdown (uploads, generated images), so read the whole message
    parts.push(`${label}\n\n${nodeToMd(msg).trim()}\n\n---\n`);
  });

  save(new Blob([parts.join('\n')], { type: 'text/markdown' }), `${slug}.md`);

  // Chrome downloads each picture itself; nothing but the name comes back to Claude
  for (const p of pictures) {
    try {
      const res = await fetch(p.src, { credentials: 'include' });
      if (!res.ok) throw new Error(res.status);
      save(await res.blob(), p.name);
    } catch (e) {
      failed.push(p.name);
    }
    await pause(400);   // keep Chrome from dropping downloads that arrive together
  }

  return `Downloaded: ${slug}.md and ${pictures.length - failed.length} of ${pictures.length} pictures` +
    (failed.length ? `; failed: ${failed.join(', ')}` : '');
})();
```

## Steps

1. Load the Chrome tools via `ToolSearch select:mcp__claude-in-chrome__tabs_context_mcp,mcp__claude-in-chrome__javascript_tool`
2. Get the active ChatGPT tab ID
3. Scroll the conversation from the top to the bottom once, so ChatGPT has loaded every message and picture
4. Run the script above via `mcp__claude-in-chrome__javascript_tool`
5. Confirm the returned file names and picture count to the user, and where they are (the Downloads folder)

## Notes

- Selects message containers via the `[data-message-author-role]` attribute, and reads the whole message so uploaded and generated pictures are kept
- Pictures are saved next to the `.md` file as `<title>-img-01.png`, `-02`, …, and the Markdown links to them by those names, so the file shows them when opened in the same folder
- The first time, Chrome may ask whether chatgpt.com may download multiple files. The person answers that prompt themselves; until they allow it, only the `.md` arrives
- A picture that cannot be fetched is named in the returned line. Tell the person which, and that they can save it from the page by hand; do not fall back to sending its data through Claude
- Filename is derived from the page title; special characters are sanitized
- Typical output: ~23 KB of Markdown for a long conversation, plus its pictures

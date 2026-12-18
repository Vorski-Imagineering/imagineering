/* The workshop page's behaviour, shared by every project (copied into each project's viewer by holon sync).

   - Slides: one on screen at a time, moved with the arrows or the keyboard; the slide is in the address (#id).
   - Steps: the host checks each off when everyone has agreed: a proposal checked off is agreed; the first not
     done is the current one.
   - The assistant's notice: a note to the host on the page (holon workshop notice), never only in the chat;
     the host clicks it away.
   - A document behind the room: a slide whose document is older than an answer agreed for it says so on the
     slide ("Updating from: ...") until the document is rebuilt.
   - Live: served by `holon workshop serve`, the page listens to the server and draws what happens in the room
     from the workshop's state file: each person's Said today, a proposal and its yes, a step left open,
     questions added in the room, parked points, the readback cards, and the carried-in box on later slides
     (each earlier step's answer coming back, ws-carried). Under each step, the slides it feeds (data-feeds).
     Nothing reloads and nothing polls. The
     host's clicks (a slide, a step checked off) go back to the server, which logs them with their time.
   - Opened as a file: it draws the state that `holon workshop close` wrote into the page, and the step ticks
     stay in this browser.
   - Presenter mode is the default: no menu or footer, large text, one slide per screen, moved with the arrows
     or PgUp/PgDn. `?doc` shows the record layout instead: every slide in turn, as a page.
   - ?ws-fit: measures whether every slide fits the window (workshop-ready reads the result). */
(function () {
  var byId = function (id) { return document.getElementById(id); };
  var slides = Array.prototype.slice.call(document.querySelectorAll('section.workshop-slide[id]'));
  var index = 0, state = null, live = location.protocol !== 'file:';
  var page = location.pathname;
  var fit = /[?&]ws-fit\b/.test(location.search);
  var docview = /[?&]doc\b/.test(location.search);
  var updated = '';

  function esc(text) {
    return String(text == null ? '' : text).replace(/[&<>"]/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c];
    });
  }
  function paragraphs(text) {
    return String(text || '').split(/\n\s*\n/).map(function (p) { return '<p>' + esc(p.trim()) + '</p>'; }).join('');
  }
  function hhmm(iso) { return iso ? String(iso).slice(11, 16) : ''; }
  function post(data) {
    if (!live) return Promise.reject();
    data.page = page;
    return fetch('/_ws/click', { method: 'POST', headers: { 'Content-Type': 'application/json' },
                                 body: JSON.stringify(data) }).then(function (r) { if (!r.ok) throw r; return r; });
  }

  // ---- slides ---------------------------------------------------------------------------------------
  function show(moved) {
    var found = slides.map(function (s) { return '#' + s.id; }).indexOf(location.hash);
    index = found < 0 ? 0 : found;
    slides.forEach(function (s, i) { s.hidden = docview ? false : i !== index; });
    if (byId('previous')) byId('previous').disabled = index === 0;
    if (byId('next')) byId('next').disabled = index === slides.length - 1;
    if (byId('position')) byId('position').textContent = 'Slide ' + (index + 1) + ' of ' + slides.length;
    if (byId('slide-progress')) { byId('slide-progress').max = slides.length; byId('slide-progress').value = index + 1; }
    if (moved && slides[index]) {
      var h = slides[index].querySelector('h2'); if (h) h.focus({ preventScroll: true });
      scrollTo(0, 0);
      post({ action: 'slide', slide: slides[index].id }).catch(function () {});
    }
    fitSlide();
    tick();
    celebrate();
  }
  // The slide on screen fills the window under the header: measured, since a theme's header can be any height.
  function fitSlide() {
    var slide = slides[index]; if (!slide) return;
    var top = slide.getBoundingClientRect().top + scrollY;
    document.documentElement.style.setProperty('--ws-top', Math.ceil(top) + 'px');
  }
  addEventListener('resize', fitSlide);
  function move(step) {
    var to = index + step;
    while (slides[to] && slides[to].hasAttribute('data-skip-live')) to += step;
    if (slides[to]) location.hash = slides[to].id;
  }

  // ---- the timer: how long this slide has been on screen ----------------------------------------------
  function tick() {
    var timer = byId('speaker-timer'); if (!timer) return;
    var current = state && state.current, since = current && current.slide === (slides[index] || {}).id && Date.parse(current.since);
    timer.hidden = !since || (state && state.closed);
    if (timer.hidden) return;
    var seconds = Math.max(0, Math.floor((Date.now() - since) / 1000));
    if (byId('speaker-name')) byId('speaker-name').textContent = 'On this slide';
    if (byId('speaker-elapsed')) byId('speaker-elapsed').textContent = Math.floor(seconds / 60) + ':' + ('0' + seconds % 60).slice(-2);
    // Past the slide's planned minutes (its ws-round instruction starts "4 min"), the timer says so, while time can still be saved.
    var round = slides[index] && slides[index].querySelector('.ws-round');
    var planned = round && /^\s*(\d+)\s*min\b/.exec(round.textContent);
    timer.classList.toggle('ws-over', !!planned && seconds > planned[1] * 60);
    timer.title = planned ? 'Planned: ' + planned[1] + ' min' : '';
  }

  // ---- steps checked off ----------------------------------------------------------------------------
  var doneKey = function (slide) { return 'ws-done:' + page + ':' + slide.id; };
  function localDone(slide) { try { return JSON.parse(localStorage.getItem(doneKey(slide)) || '[]'); } catch (e) { return []; } }
  function isDone(slide, n) {
    var steps = state && state.slides && state.slides[slide.id] && state.slides[slide.id].steps;
    if (live && state) return !!(steps && steps[n] && steps[n].done);
    return localDone(slide).indexOf(n - 1) !== -1;
  }
  function markSteps() {
    slides.forEach(function (slide) {
      var current = false;
      slide.querySelectorAll('.ws-step').forEach(function (step, i) {
        var done = step.classList.contains('ws-added') ? step.dataset.answered === '1' : isDone(slide, i + 1);
        step.classList.toggle('is-done', done);
        step.classList.toggle('is-current', !done && !current);
        if (!done) current = true;
        var button = step.querySelector('.ws-check');
        if (button) button.setAttribute('aria-pressed', done ? 'true' : 'false');
      });
    });
  }
  window.wsSteps = markSteps;
  document.addEventListener('click', function (e) {
    var button = e.target.closest('.ws-check'); if (!button) return;
    var step = button.closest('.ws-step'), slide = button.closest('section.workshop-slide');
    if (step.classList.contains('ws-added')) return;
    var n = Array.prototype.indexOf.call(slide.querySelectorAll('.ws-step:not(.ws-added)'), step) + 1;
    var done = !step.classList.contains('is-done');
    step.classList.toggle('is-done', done);
    post({ action: 'done', slide: slide.id, step: n, done: done }).catch(function () {
      var list = localDone(slide), at = list.indexOf(n - 1);
      if (done && at === -1) list.push(n - 1); else if (!done && at !== -1) list.splice(at, 1);
      try { localStorage.setItem(doneKey(slide), JSON.stringify(list)); } catch (e2) {}
      markSteps();
    });
  });

  // ---- drawing the state ----------------------------------------------------------------------------
  function names(slide) {
    var found = {};
    slide.querySelectorAll('.ws-answer[data-speaker]').forEach(function (a) {
      var h = a.querySelector('h3'); found[a.dataset.speaker] = h ? h.textContent.trim() : a.dataset.speaker;
    });
    return found;
  }
  // Who is next on this slide: the first person in its speaking order who has not spoken yet.
  function nextSpeaker(slide, said) {
    var line = slide.querySelector('.ws-order'); if (!line) return null;
    var match = /^\s*Speaking order:\s*(.+?)\s*$/.exec(line.dataset.raw || line.textContent);
    if (!match) return null;
    var who = names(slide), byName = {};
    Object.keys(who).forEach(function (id) { byName[who[id]] = id; });
    var order = match[1].split(/\s*,\s*(?:then\s+)?|\s+then\s+/);
    for (var i = 0; i < order.length; i++) {
      var id = byName[order[i]];
      if (id && !(said && said[id] && said[id].length)) return id;
    }
    return null;
  }
  function drawSaid(slide, said) {
    var next = nextSpeaker(slide, said);
    slide.querySelectorAll('.ws-said[data-said]').forEach(function (slot) {
      var items = (said && said[slot.dataset.said]) || [];
      if (slot.dataset.marker) { slot.textContent = ''; delete slot.dataset.marker; }
      slot.classList.remove('ws-up-next', 'ws-none-said');
      if (!items.length && !slot.dataset.live) {  // leave what the file holds until the room speaks
        if (slot.textContent.trim()) return;
        if (state && state.closed) { slot.textContent = 'No answer'; slot.classList.add('ws-none-said'); slot.dataset.marker = '1'; }
        else if (state && slot.dataset.said === next) { slot.textContent = 'Up next'; slot.classList.add('ws-up-next'); slot.dataset.marker = '1'; }
        return;
      }
      slot.dataset.live = '1';
      slot.innerHTML = items.map(function (item) {
        var more = item.full && item.full !== item.gist
          ? '<details><summary>Full words</summary>' + paragraphs(item.full) + '</details>' : '';
        return '<div class="ws-said-item"><p><span class="ws-source">Said today ' + hhmm(item.at) + '</span>' +
               esc(item.gist) + '</p>' + more + '</div>';
      }).join('');
    });
    slide.querySelectorAll('.ws-answer[data-after]').forEach(function (answer) {
      var who = answer.dataset.after;
      answer.classList.toggle('ws-held', !(said && said[who] && said[who].length) && !(state && state.closed));
    });
  }
  var LABEL = { proposed: 'Proposed · do we agree?', agreed: 'Agreed', open: 'Open · no agreement yet' };
  function drawSlot(slot, step, who) {
    if (!slot || !step || !step.status) return;
    slot.dataset.status = step.status;
    var label = LABEL[step.status];
    if (step.status === 'agreed' && step.by && step.by.length) label += ' · ' + step.by.map(function (p) { return who[p] || p; }).join(', ');
    var body = step.status === 'open' ? (step.text ? '<p><em>Proposed:</em> ' + esc(step.text) + '</p>' : '') + (step.note ? '<p>' + esc(step.note) + '</p>' : '') : paragraphs(step.text);
    slot.innerHTML = '<span class="ws-status">' + label + '</span>' + body;
  }
  function drawOrder(slide, said) {
    slide.querySelectorAll('.ws-order').forEach(function (line) {
      if (!line.dataset.raw) line.dataset.raw = line.textContent;
      var match = /^\s*Speaking order:\s*(.+?)\s*$/.exec(line.dataset.raw);
      if (!match) return;
      var who = names(slide), byName = {};
      Object.keys(who).forEach(function (id) { byName[who[id]] = id; });
      var order = match[1].split(/\s*,\s*(?:then\s+)?|\s+then\s+/);
      line.innerHTML = 'Speaking order: ' + order.map(function (name) {
        var id = byName[name], spoke = !!(id && said && said[id] && said[id].length);
        return { name: name, spoke: spoke };
      }).map(function (o, i, all) {
        var firstWaiting = all.findIndex(function (x) { return !x.spoke; });
        var cls = 'ws-who' + (o.spoke ? ' ws-spoke' : '') + (i === firstWaiting ? ' ws-next' : '');
        return '<span class="' + cls + '">' + esc(o.name) + '</span>';
      }).join(', then ');
    });
  }
  function drawAsked(slide, asked) {
    var list = slide.querySelector('.ws-list'); if (!list) return;
    list.querySelectorAll('.ws-step.ws-added').forEach(function (el) { el.remove(); });
    (asked || []).forEach(function (q) {
      var li = document.createElement('li');
      li.className = 'ws-step ws-added'; li.dataset.kind = 'ask'; li.dataset.answered = q.status === 'answered' ? '1' : '';
      li.innerHTML = '<div class="ws-icon" aria-hidden="true"><span class="ws-mark">?</span></div>' +
        '<div class="ws-step-body"><p class="ws-label">Added in the room</p><h3 class="ws-q">' + esc(q.text) + '</h3>' +
        (q.status === 'answered' ? '<div class="ws-a" data-status="agreed"><span class="ws-status">Answered</span>' + paragraphs(q.answer) + '</div>' : '') +
        '</div><span></span>';
      list.appendChild(li);
    });
  }
  function drawLists() {
    var parked = (state.parked || []).map(function (p) {
      var from = byId(p.from), title = from && from.querySelector('h2') ? from.querySelector('h2').textContent.replace(/^We answered:\s*/, '') : p.from;
      return '<li>' + esc(p.text) + ' <span class="ws-source">from: ' + esc(title.slice(0, 60)) + '</span></li>';
    }).join('');
    document.querySelectorAll('.ws-parked-list').forEach(function (ul) { ul.innerHTML = parked; });
    var open = byId('open-questions');
    if (open && open.querySelector('.list')) {
      var items = [];
      Object.keys(state.slides || {}).forEach(function (sid) {
        var steps = state.slides[sid].steps || {}, slide = byId(sid);
        Object.keys(steps).forEach(function (n) {
          if (steps[n].status === 'open' || steps[n].status === 'proposed') {
            var q = slide && slide.querySelectorAll('.ws-step:not(.ws-added) .ws-q')[n - 1];
            items.push('<li>' + esc(q ? q.textContent : sid + ' step ' + n) + ' <span class="ws-source">' + esc(steps[n].status) + '</span></li>');
          }
        });
      });
      open.querySelector('.list').innerHTML = parked + items.join('');
    }
    var readback = byId('readback');
    if (readback) {
      // Cards name themselves (data-card); a page made before 18 December 2026 has three in this order.
      var cards = readback.querySelectorAll('.card .list'), keys = ['agreed', 'decisions', 'todos'];
      cards.forEach(function (ul, i) {
        var card = ul.closest('[data-card]'), key = card ? card.dataset.card : keys[i];
        var items = (state.readback || {})[key] || [];
        ul.innerHTML = items.map(function (item) {
          return '<li>' + (item.type ? '<span class="ws-type" data-type="' + esc(item.type) + '">' + esc(item.type) + '</span> ' : '') +
                 esc(item.text) + '</li>';
        }).join('');
      });
    }
  }
  // ---- the flow: where each step's answer goes, and what comes back on later slides ------------------
  // A step says where its answer goes (data-feeds="promise offer", or "report" for the write-up); a later
  // slide's carried-in box (<div class="ws-carried" data-from="market-a:1 market-b:1">) shows each source
  // step's answer, agreed or proposed, under the source slide's short title, so the room sees it come back.
  function slideTitle(id) {
    if (id === 'report') return 'Report';
    var slide = byId(id); if (!slide) return id;
    if (slide.dataset.title) return slide.dataset.title;
    var h = slide.querySelector('h2'), text = h ? h.textContent.replace(/^\s*We answered:\s*/, '').trim() : id;
    return text.length > 28 ? text.slice(0, 27).replace(/\s+\S*$/, '') + '…' : text;
  }
  function drawFeeds() {
    document.querySelectorAll('.ws-step[data-feeds]').forEach(function (step) {
      var line = step.querySelector('.ws-feeds');
      if (!line) {  // on the step's label line, so it costs the slide no height
        var label = step.querySelector('.ws-label'), q = step.querySelector('.ws-q');
        line = document.createElement('span'); line.className = 'ws-feeds';
        if (label) label.appendChild(line);
        else if (q) q.insertAdjacentElement('beforebegin', line);
        else return;
      }
      line.textContent = 'Feeds: ' + step.dataset.feeds.trim().split(/\s+/).map(slideTitle).join(', ');
    });
  }
  var WAITING = 'shows here once we answer it on that slide';
  var LONG = 'A two-line answer, as long as an agreed answer carried in can be on screen, so the slide is ' +
             'measured with its carried-in lines full; the room never sees this text, only the fit check does.';
  function drawCarried() {
    document.querySelectorAll('.ws-carried[data-from]').forEach(function (box) {
      var sources = box.dataset.from.trim().split(/\s+/).filter(Boolean), seen = {};
      sources.forEach(function (s) { var id = s.split(':')[0]; seen[id] = (seen[id] || 0) + 1; });
      box.classList.toggle('ws-carried-many', sources.length > 2);
      box.innerHTML = '<p class="ws-carried-head">What we said earlier</p>' + sources.map(function (source) {
        var parts = source.split(':'), id = parts[0], n = parts[1] || '1';
        var from = byId(id), steps = from ? from.querySelectorAll('.ws-step:not(.ws-added)') : [];
        var label = slideTitle(id);
        if (seen[id] > 1 && steps[n - 1] && steps[n - 1].querySelector('.ws-q'))
          label += ' · ' + steps[n - 1].querySelector('.ws-q').textContent.trim().slice(0, 30);
        var step = state && state.slides && state.slides[id] && (state.slides[id].steps || {})[n];
        var status = step && step.status, text = step && step.text, mark = '';
        if (status === 'proposed') mark = '<span class="ws-carried-mark">proposed</span>';
        else if (status === 'open') { mark = '<span class="ws-carried-mark">open</span>'; text = text || step.note; }
        if (fit) { text = LONG; status = 'agreed'; }
        return '<p class="ws-carried-item" data-status="' + esc(text ? status || '' : 'waiting') + '"' +
               (text && !fit ? ' title="' + esc(String(text).replace(/\s+/g, ' ')) + '"' : '') + '>' +
               '<span class="ws-carried-from">' + esc(label) + '</span>' + mark +
               (text ? esc(String(text).replace(/\s+/g, ' ')) : '<em>' + WAITING + '</em>') + '</p>';
      }).join('');
    });
  }
  // ---- the assistant's notice to the host, and documents behind the room ------------------------------
  function drawNotice() {
    var box = byId('ws-notice');
    var note = state && !state.closed && state.notice;
    if (!note || !note.text) { if (box) box.remove(); return; }
    if (!box) {
      box = document.createElement('div'); box.id = 'ws-notice'; box.setAttribute('role', 'status');
      document.body.appendChild(box);
      box.addEventListener('click', function (e) {
        if (!e.target.closest('button')) return;
        box.remove();
        post({ action: 'dismiss', slide: (slides[index] || {}).id }).catch(function () {});
      });
    }
    box.innerHTML = '<span class="ws-notice-from">Claude</span><span class="ws-notice-text">' + esc(note.text) +
                    '</span><button type="button">Got it</button>';
  }
  function drawStale() {
    var behind = (state && !state.closed && state.stale) || {};
    slides.forEach(function (slide) {
      var doc = slide.querySelector('.ws-doc'); if (!doc) return;
      var strip = doc.querySelector('.ws-stale'), items = behind[slide.id];
      if (!items || !items.length) { if (strip) strip.remove(); return; }
      if (!strip) { strip = document.createElement('p'); strip.className = 'ws-stale'; doc.insertBefore(strip, doc.firstChild); }
      var seen = {}, from = items.map(function (x) { return x.title; }).filter(function (x) { return seen[x] ? false : (seen[x] = true); });
      strip.innerHTML = '<strong>Updating from: ' + esc(from.join(', ')) + '</strong> · the document below doesn\u2019t show what we agreed yet';
    });
  }
  // A carried-in line cut short opens in full when clicked, and shows in full on hover.
  document.addEventListener('click', function (e) {
    var item = e.target.closest('.ws-carried-item'); if (item) item.classList.toggle('is-open');
  });

  function draw() {
    drawFeeds();
    drawCarried();
    drawNotice();
    drawStale();
    if (!state) { markSteps(); return; }
    slides.forEach(function (slide) {
      var slot = (state.slides || {})[slide.id] || {}, who = names(slide);
      drawSaid(slide, slot.said);
      drawOrder(slide, slot.said);
      drawAsked(slide, slot.asked);
      var steps = slide.querySelectorAll('.ws-step:not(.ws-added)');
      Object.keys(slot.steps || {}).forEach(function (n) {
        var step = steps[n - 1]; if (step) drawSlot(step.querySelector('.ws-a'), slot.steps[n], who);
      });
    });
    drawLists();
    markSteps();
    tick();
  }

  // ---- the live connection --------------------------------------------------------------------------
  function badge(mode) {
    var b = byId('ws-live'); if (!b) return;
    b.dataset.live = mode; b.textContent = mode === 'on' ? 'Live' : mode === 'off' ? 'Reconnecting' : '';
    if (mode === 'on' && updated) {
      var mark = document.createElement('span'); mark.className = 'ws-updated'; mark.textContent = 'updated ' + updated;
      b.appendChild(mark);
    }
  }
  function stamp() {
    var now = new Date();
    updated = ('0' + now.getHours()).slice(-2) + ':' + ('0' + now.getMinutes()).slice(-2);
    var b = byId('ws-live'); if (b) badge(b.dataset.live || 'on');
  }
  function swapPage() {
    fetch(page, { cache: 'no-store' }).then(function (r) { return r.text(); }).then(function (text) {
      var doc = new DOMParser().parseFromString(text, 'text/html');
      doc.querySelectorAll('section.workshop-slide[id]').forEach(function (fresh) {
        var here = byId(fresh.id); if (!here) return;
        var hidden = here.hidden;
        if (here.querySelector('.ws-doc')) {
          var a = here.querySelector('.ws-steps'), b = fresh.querySelector('.ws-steps');
          if (a && b) a.innerHTML = b.innerHTML;
          var c = here.querySelector('.ws-carried'), d = fresh.querySelector('.ws-carried');
          if (c && d) c.dataset.from = d.dataset.from || '';
        } else { here.innerHTML = fresh.innerHTML; }
        here.hidden = hidden;
      });
      draw();
    }).catch(function () {});
  }
  function reloadFrames(name) {
    document.querySelectorAll('.ws-doc iframe').forEach(function (frame) {
      var src = (frame.getAttribute('src') || '').split(/[?#]/)[0];
      if (src.split('/').pop() !== name) return;
      var y = 0; try { y = frame.contentWindow.scrollY; } catch (e) {}
      frame.addEventListener('load', function once() {
        frame.removeEventListener('load', once);
        try { frame.contentWindow.scrollTo(0, y); } catch (e) {}
      });
      try { frame.contentWindow.location.replace(frame.contentWindow.location.href); } catch (e) { frame.src = frame.getAttribute('src'); }
    });
  }
  function connect() {
    if (!live || !window.EventSource) return;
    var source = new EventSource('/_ws/events?page=' + encodeURIComponent(page));
    source.addEventListener('open', function () { badge('on'); });
    source.addEventListener('error', function () { badge('off'); });
    source.addEventListener('state', function (e) { state = JSON.parse(e.data); draw(); stamp(); });
    source.addEventListener('page', function () { swapPage(); stamp(); });
    source.addEventListener('file', function (e) { reloadFrames(JSON.parse(e.data).name); });
  }
  function baked() {
    var el = byId('ws-state');
    if (!el) return null;
    try { return JSON.parse(el.textContent); } catch (e) { return null; }
  }

  // ---- celebration ----------------------------------------------------------------------------------
  function celebrate() {
    var slide = document.querySelector('section.ws-celebrate');
    if (!slide) return;
    if (slide.hidden) { delete slide.dataset.celebrated; return; }
    if (!slide.dataset.celebrated) { slide.dataset.celebrated = '1'; confetti(); }
  }
  function confetti() {
    if (fit || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    var colours = ['var(--ws-accent)', 'var(--ws-ink)', 'var(--ws-ghost)',
                   'color-mix(in srgb, var(--ws-accent) 55%, var(--ws-surface))', 'var(--ws-soft)'];
    for (var n = 0; n < 80; n++) {
      var piece = document.createElement('span'); piece.className = 'ws-confetti';
      piece.style.left = Math.random() * 100 + 'vw'; piece.style.background = colours[n % colours.length];
      piece.style.animationDelay = Math.random() * .6 + 's';
      document.body.appendChild(piece); setTimeout(function (el) { el.remove(); }, 3200, piece);
    }
  }

  // ---- does every slide fit the window? -------------------------------------------------------------
  function fitCheck() {
    var results = slides.map(function (slide, i) {
      slides.forEach(function (s) { s.hidden = s !== slide; });
      index = i; fitSlide();
      var over = Math.max(0, document.documentElement.scrollHeight - innerHeight);
      var cramped = [];
      slide.querySelectorAll('.ws-steps, .ws-answers').forEach(function (col) {
        if (col.scrollHeight > col.clientHeight + 2) cramped.push(col.classList.contains('ws-steps') ? 'steps' : 'answers');
      });
      return { slide: slide.id, over: over, scrolls: cramped };
    });
    var out = document.createElement('pre'); out.id = 'ws-fit'; out.textContent = JSON.stringify({ width: innerWidth, height: innerHeight, slides: results });
    document.body.appendChild(out);
  }

  // ---- start ----------------------------------------------------------------------------------------
  if (!live || docview) document.body.classList.add('ws-scroll');
  if (docview) document.body.classList.add('ws-docview');
  if (byId('previous')) byId('previous').addEventListener('click', function () { move(-1); });
  if (byId('next')) byId('next').addEventListener('click', function () { move(1); });
  addEventListener('hashchange', function () { show(true); });
  addEventListener('keydown', function (e) {
    if (e.altKey || e.ctrlKey || e.metaKey || e.shiftKey) return;
    if (/^(INPUT|TEXTAREA|SELECT)$/.test((document.activeElement || {}).tagName)) return;
    if (docview) return;
    if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') { e.preventDefault(); move(e.key === 'ArrowLeft' ? -1 : 1); }
    else if (e.key === 'PageUp' || e.key === 'PageDown') { e.preventDefault(); move(e.key === 'PageUp' ? -1 : 1); }
  });
  state = live ? null : baked();
  badge(live ? 'off' : 'file');
  show(false);
  draw();
  if (fit) { document.body.classList.remove('ws-scroll'); fitCheck(); return; }
  if (live) post({ action: 'slide', slide: (slides[index] || {}).id }).catch(function () {});
  connect();
  setInterval(tick, 1000);
})();

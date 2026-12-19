/* The celebration engine, shared by every closing workshop's page. Copied beside the page unchanged by
   plan-workshop; the workshop's own choices (its logo, its colours, its motif) are in celebrate.js beside it,
   one WS_CELEBRATE({...}) call.

   On the last slide (section.ws-celebrate): points swirl in and draw the logo, the logo turns once about its
   upright axis, then it bursts into the motif, which keeps turning slowly behind the words.

   - Starts each time the slide is shown (by the arrows, the address, or the page's live swap), and stops and
     hides when the slide is left.
   - prefers-reduced-motion: one still frame of the settled motif, and the words at once.
   - The canvas lives on document.body, outside the section, so the page's live swap of the slide leaves it
     alone. The words are held back (ws-cele-intro on the section) until the burst; workshop.css does the rest.
   - A plain 2D canvas, a classic script, no library and nothing from the network: it works opened as a file.
   - Add ?cele-t=<seconds> to the address to freeze the animation at that moment (for screenshots only).
   - A logo that cannot be read (missing, or a browser that refuses to read a picture opened as a file) gives
     a ring of points instead, never a blank slide.

   Options: logo (a picture beside the page), colors {mark, accent, dust} (any CSS colour, var(--ws-accent)
   included), motif ("spiral", "orbits", or a function settle(i, n, rng) returning [x, y, z], about -2 to 2),
   points (default 9000), seed (a number). */
(function () {
  'use strict';

  var T_ASSEMBLED = 2.9;          // every point has reached the logo
  var T_BURST = 3.7;              // the logo bursts and the words come in
  var T_STILL = T_BURST + 3.2;    // the frame shown with reduced motion
  var CAMERA = 3.4;               // distance of the eye, for the perspective of the turn

  function mulberry(seed) {
    return function () {
      seed |= 0; seed = seed + 0x6D2B79F5 | 0;
      var t = Math.imul(seed ^ seed >>> 15, 1 | seed);
      t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
      return ((t ^ t >>> 14) >>> 0) / 4294967296;
    };
  }
  function clamp(x, a, b) { return x < a ? a : x > b ? b : x; }
  function smooth(a, b, x) { x = clamp((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); }
  function easeInOut(x) { return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; }
  function rotX(p, a) { var c = Math.cos(a), s = Math.sin(a); return [p[0], p[1] * c - p[2] * s, p[1] * s + p[2] * c]; }
  function rotY(p, a) { var c = Math.cos(a), s = Math.sin(a); return [p[0] * c + p[2] * s, p[1], -p[0] * s + p[2] * c]; }
  function rotZ(p, a) { var c = Math.cos(a), s = Math.sin(a); return [p[0] * c - p[1] * s, p[0] * s + p[1] * c, p[2]]; }

  /* A colour as the page resolves it (a theme variable, color-mix, a name), for the canvas. */
  function resolve(color, fallback) {
    var probe = document.createElement('span');
    probe.style.color = fallback; probe.style.color = color || fallback;
    document.body.appendChild(probe);
    var out = getComputedStyle(probe).color;
    probe.remove();
    return out;
  }

  /* The motifs: where each point settles (place, once) and where it is b seconds after the burst (at). */
  var MOTIFS = {
    // the golden-angle spiral of sunflowers: inner arms turn faster than outer ones, so it winds up slowly
    spiral: {
      place: function (i, n, rng) { return { ang: i * 2.39996323, R: 0.3 + 1.8 * Math.sqrt((i + 0.5) / n), z: rng() - 0.5 }; },
      at: function (q, b) {
        var a = q.ang + b * 0.16 / (0.35 + q.R);
        var p = [Math.cos(a) * q.R, Math.sin(a) * q.R, q.z * 0.1 + 0.18 * Math.sin(q.R * 5 - b * 0.6)];
        return rotX(rotZ(p, 0.18), 0.95);
      }
    },
    // three tilted orbits round the words, each turning at its own pace
    orbits: {
      place: function (i, n, rng) {
        var band = i % 3;
        return { band: band, ang: rng() * Math.PI * 2, R: [1.0, 1.4, 1.8][band] + (rng() - 0.5) * 0.08, z: (rng() - 0.5) * 0.06 };
      },
      at: function (q, b) {
        var a = q.ang + b * (0.24 - q.band * 0.06);
        var p = [Math.cos(a) * q.R, Math.sin(a) * q.R, q.z];
        return rotZ(rotY(rotX(p, [1.15, 1.0, 1.3][q.band]), [0.35, -0.5, 0.1][q.band]), [0.2, -0.3, 0.9][q.band]);
      }
    }
  };
  function ownMotif(settle) {
    return {
      place: function (i, n, rng) { return { p: settle(i, n, rng) || [0, 0, 0] }; },
      at: function (q, b) { return rotY(q.p, b * 0.12); },
      wide: false   // the page's own shape, kept as it drew it
    };
  }
  var DUST = {   // one point in eight stays loose dust, for depth
    place: function (i, n, rng) {
      var d = [rng() - 0.5, rng() - 0.5, (rng() - 0.5) * 0.6], l = Math.hypot(d[0], d[1], d[2]) || 1, R = 1.3 + rng() * 1.3;
      return { p: [d[0] / l * R, d[1] / l * R, (d[2] / l - 0.2) * R] };
    },
    at: function (q, b) { return rotY(q.p, b * 0.05); }
  };

  /* Points from the logo: its inked pixels (opaque on a clear picture, or unlike the corner on a solid one),
     centred, y up, radius about 1. A ring when the picture cannot be read. */
  function sampleLogo(img, count, rng) {
    var pts = [];
    try {
      var w = img.naturalWidth || 400, h = img.naturalHeight || 400, k = 400 / Math.max(w, h);   // an SVG may have no size
      w = Math.max(1, Math.round(w * k)); h = Math.max(1, Math.round(h * k));
      var c = document.createElement('canvas'); c.width = w; c.height = h;
      var g = c.getContext('2d'); g.drawImage(img, 0, 0, w, h);
      var data = g.getImageData(0, 0, w, h).data, clear = data[3] < 128;
      var x0 = w, x1 = 0, y0 = h, y1 = 0;
      for (var y = 0; y < h; y++) for (var x = 0; x < w; x++) {
        var o = (y * w + x) * 4, ink;
        if (clear) ink = data[o + 3] >= 128;
        else ink = data[o + 3] >= 128 && Math.abs(data[o] - data[0]) + Math.abs(data[o + 1] - data[1]) + Math.abs(data[o + 2] - data[2]) > 90;
        if (!ink) continue;
        pts.push(x, y);
        if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y;
      }
    } catch (e) { pts = []; }   // a picture the browser will not let the page read: the ring below
    var out = [];
    if (pts.length < 40) {
      for (var j = 0; j < count; j++) {
        var a = rng() * Math.PI * 2, r = 0.82 + (rng() - 0.5) * 0.12;
        out.push([Math.cos(a) * r, Math.sin(a) * r]);
      }
      return out;
    }
    var cx = (x0 + x1) / 2, cy = (y0 + y1) / 2, size = Math.max(x1 - x0, y1 - y0, 1), n = pts.length / 2;
    for (var i = 0; i < count; i++) {
      var p = Math.floor(rng() * n) * 2;
      out.push([(pts[p] + rng() - cx) / size * 2, -(pts[p + 1] + rng() - cy) / size * 2]);
    }
    return out;
  }

  window.WS_CELEBRATE = function (options) {
    options = options || {};
    var section = document.querySelector('section.ws-celebrate');
    if (!section || /[?&](doc|ws-fit)\b/.test(location.search)) return;   // the record layout and the fit check: still
    var reduce = matchMedia('(prefers-reduced-motion: reduce)');
    var frozen = parseFloat(new URLSearchParams(location.search).get('cele-t'));
    var count = options.points || 9000, seed = options.seed == null ? 20261219 : options.seed;
    var motif = typeof options.motif === 'function' ? ownMotif(options.motif) : MOTIFS[options.motif] || MOTIFS.spiral;
    var colors = options.colors || {};

    var canvas = document.createElement('canvas');
    canvas.className = 'ws-cele-canvas'; canvas.hidden = true; canvas.setAttribute('aria-hidden', 'true');
    document.body.appendChild(canvas);
    var g = canvas.getContext('2d');

    var P = null, loading = null, running = false, shown = false, raf = 0, startedAt = 0;
    var view = { w: 1, h: 1, ratio: 1, unit: 1, spread: 1, textY: 0 };

    /* Every point once: where it starts, its place in the logo, where it settles, its delay, size and colour. */
    function build(img) {
      var rng = mulberry(seed), mark = sampleLogo(img, count, rng);
      var palette = [resolve(colors.mark, 'var(--ws-ink)'), resolve(colors.accent, 'var(--ws-accent)'),
                     resolve(colors.dust || colors.accent, 'var(--ws-accent)')];
      P = { palette: palette, list: [] };
      var settled = 0, todo = Math.round(count * 7 / 8);
      for (var i = 0; i < count; i++) {
        var m = [mark[i][0], mark[i][1], (rng() - 0.5) * 0.12], dust = rng() < 0.125;
        var sweep = ((Math.atan2(m[0], m[1]) + Math.PI) / (Math.PI * 2) + 0.5) % 1;
        P.list.push({
          mark: m,
          from: [1.9 + rng() * 1.6, (2.2 + rng() * 1.6) * (rng() < 0.85 ? 1 : -1), (rng() - 0.5) * 2.4],
          motif: dust ? DUST : motif,
          q: dust ? DUST.place(i, count, rng) : motif.place(settled++ % todo, todo, rng),
          delay: 0.15 + sweep * 1.25 + rng() * 0.2,
          size: 1.4 + rng() * 1.3,
          phase: rng(),
          color: dust ? 2 : rng() < 0.22 ? 1 : 0
        });
      }
    }

    function ready() {
      if (!loading) {
        loading = new Promise(function (done) {
          if (!options.logo) { done(null); return; }
          var img = new Image();
          img.onload = function () { done(img); };
          img.onerror = function () { done(null); };
          img.src = options.logo;
        }).then(function (img) { build(img || { naturalWidth: 0, naturalHeight: 0 }); })
          .catch(function () { P = null; });   // a page's own motif that throws: the words and the confetti instead
      }
      return loading;
    }

    function resize() {
      view.ratio = Math.min(devicePixelRatio || 1, 2);
      view.w = innerWidth; view.h = innerHeight;
      canvas.width = Math.round(view.w * view.ratio); canvas.height = Math.round(view.h * view.ratio);
      view.unit = Math.min(view.w, view.h) * 0.31;           // the logo fills about two thirds of the height
      view.spread = Math.max(1, view.w / view.h * 0.78);     // the motif reaches across the width
      var title = document.getElementById('celebrate-title'), box = title && title.getBoundingClientRect();
      view.textY = box && box.height ? (box.top + box.bottom) / 2 + 40 : view.h * 0.45;
    }

    /* One frame at t seconds. */
    function draw(t) {
      var W = view.w, H = view.h, cx = W / 2, cy = H / 2, b = Math.max(t - T_BURST, 0);
      var k = b > 0 ? 1 - Math.exp(-2.4 * b) : 0;
      var turn = easeInOut(smooth(T_ASSEMBLED - 0.6, T_BURST, t)) * Math.PI * 2;
      var spark = b > 0 ? 1 + 1.4 * Math.exp(-3 * b) : 1;
      var buckets = [[], [], []];
      g.setTransform(view.ratio, 0, 0, view.ratio, 0, 0);
      g.clearRect(0, 0, W, H);
      for (var i = 0; i < P.list.length; i++) {
        var o = P.list[i], m = o.mark, p;
        // 1. Write the logo: each point spirals in from far out, on a delay that sweeps round it.
        var a = easeInOut(clamp((t - o.delay) / 1.5, 0, 1));
        var from = [m[0] * o.from[0], m[1] * o.from[0], o.from[2]];
        p = rotZ([from[0] + (m[0] - from[0]) * a, from[1] + (m[1] - from[1]) * a, from[2] + (m[2] - from[2]) * a], (1 - a) * o.from[1]);
        // 2. The finished logo turns once about its upright axis.
        var turned = rotY(m, turn);
        if (t > T_ASSEMBLED - 0.6) { var u = smooth(T_ASSEMBLED - 0.6, T_ASSEMBLED, t); p = [p[0] + (turned[0] - p[0]) * u, p[1] + (turned[1] - p[1]) * u, p[2] + (turned[2] - p[2]) * u]; }
        // 3. The burst: out along a curve into the motif, which keeps turning.
        if (b > 0) {
          var f = o.motif.at(o.q, b), len = Math.hypot(turned[0], turned[1]) || 1, sw = Math.sin(Math.PI * k) * 0.45;
          f = [f[0] * (o.motif.wide === false ? 1 : view.spread), f[1], f[2]];
          p = [turned[0] + (f[0] - turned[0]) * k - turned[1] / len * sw, turned[1] + (f[1] - turned[1]) * k + turned[0] / len * sw, turned[2] + (f[2] - turned[2]) * k];
        }
        var depth = CAMERA / Math.max(CAMERA - p[2], 0.4);
        var x = cx + p[0] * view.unit * depth, y = cy - p[1] * view.unit * depth;
        if (x < -10 || y < -10 || x > W + 10 || y > H + 10) continue;
        var alpha = smooth(0, 0.3, t - o.delay + 0.05) * (0.95 + ((o.color === 2 ? 0.35 : 0.7) - 0.95) * k);
        if (k > 0) {   // keep the words clear: points that settle behind them fade
          var clearOf = smooth(0.55, 1.2, Math.hypot((x - cx) / (W * 0.3), (y - view.textY) / (H * 0.2)));
          alpha *= 1 + (0.18 + 0.82 * clearOf - 1) * k;
          alpha *= 1 + (0.8 + 0.2 * Math.sin(t * 2.2 + o.phase * 40) - 1) * k;
        }
        var level = Math.min(4, Math.floor(alpha * 5));
        if (level <= 0) continue;
        buckets[o.color].push(x, y, o.size * depth * spark, level);
      }
      // drawn by colour and by one of five strengths, so the canvas changes its paint a few times per frame
      for (var c = 0; c < 3; c++) {
        g.fillStyle = P.palette[c];
        for (var lv = 1; lv <= 4; lv++) {
          g.globalAlpha = (lv + 0.5) / 5;
          var list = buckets[c];
          for (var j = 0; j < list.length; j += 4) {
            if (list[j + 3] !== lv) continue;
            var s = list[j + 2];
            g.fillRect(list[j] - s / 2, list[j + 1] - s / 2, s, s);
          }
        }
      }
      g.globalAlpha = 1;
    }

    function words(hold) { section.classList.toggle('ws-cele-intro', hold); }

    function frame(now) {
      if (!running) return;
      var t = (now - startedAt) / 1000;
      if (t >= T_BURST) words(false);
      draw(t);
      raf = requestAnimationFrame(frame);
    }

    function start() {
      var still = reduce.matches || frozen >= 0;
      canvas.hidden = false;
      words(!still || (frozen >= 0 && frozen < T_BURST));
      resize();
      ready().then(function () {
        if (!shown) return;
        if (!P) { words(false); canvas.hidden = true; return; }
        resize();
        if (still) { words(frozen >= 0 && frozen < T_BURST); draw(frozen >= 0 ? frozen : T_STILL); return; }
        running = true; startedAt = performance.now();
        cancelAnimationFrame(raf); raf = requestAnimationFrame(frame);
      });
    }

    function stop() {
      running = false; cancelAnimationFrame(raf);
      if (!canvas.hidden) document.querySelectorAll('.ws-confetti').forEach(function (bit) { bit.remove(); });   // hidden behind the canvas: never shown after it
      words(false);
      canvas.hidden = true;
    }

    function check() {
      var now = !section.hidden;
      if (now === shown) return;
      shown = now;
      if (now) start(); else stop();
    }

    new MutationObserver(check).observe(section, { attributes: true, attributeFilter: ['hidden'] });
    addEventListener('hashchange', function () { setTimeout(check, 0); });
    addEventListener('resize', function () { if (shown) { resize(); if (!running && P) draw(frozen >= 0 ? frozen : T_STILL); } });
    if (reduce.addEventListener) reduce.addEventListener('change', function () { if (shown) { stop(); shown = false; check(); } });
    check();
  };
})();

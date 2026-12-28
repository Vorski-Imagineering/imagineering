/* Imagineering pages: load the project's data files and help draw them.
 *
 * Data files are plain JSON wrapped as HOLON.data("<name>", [ ... ]); and loaded with classic
 * <script> tags, so pages open by double-click with nothing installed. This file defines HOLON
 * (which the data files call) and HP (which pages use). Copied into each project by sync.
 */
(function () {
  "use strict";

  var store = {};
  window.HOLON = { data: function (name, records) { store[name] = records; } };

  var BANDS = ["not started", "active", "waiting", "finished"];
  /* The viewer lives in .imagineering/viewer. Pages anywhere in the repository find both the
     project root (HP.base) and the standard pages (HP.pages) from this script's own address. */
  var here = "";
  try {
    var me = document.currentScript;
    here = ((me && me.getAttribute("src")) || "").replace(/holon-pages\.js(?:[?#].*)?$/, "");
  } catch (e) { here = ""; }
  /* Packed into the single-file dashboard (bundle.py), a page gets its data inline and its address from
     HOLON_BUNDLE: the page's name, its ?query and #fragment, and the project folder for links to files. */
  var bundle = window.HOLON_BUNDLE || null;
  var HP = { base: bundle ? bundle.base : here + "../../", pages: bundle ? "" : here, problems: [], store: store,
             bundled: !!bundle };
  var started = false;

  /* The menu's icons size and line up on their own, ahead of the theme: a project keeps its theme.css from
     before the icons (sync never rewrites it), and an icon left unsized fills the whole menu. Put first in
     <head>, so a theme's own rules still win; the old theme's text chevron is hidden, the icon replaces it. */
  (function () {
    if (!document.head || document.getElementById("hp-base-style")) return;
    var style = document.createElement("style");
    style.id = "hp-base-style";
    style.textContent =
      ".icon{display:inline-flex;flex:none;width:1.15em;height:1.15em}" +
      ".icon svg{width:100%;height:100%}" +
      ".icon-chevron{width:0.9em;height:0.9em;transition:transform .15s}" +
      ".nav-more[open]>summary .icon-chevron{transform:rotate(180deg)}" +
      /* The menu is one line (links that don't fit move into More); hidden ones stay hidden whatever the theme says. */
      ".nav{align-items:center;flex-wrap:nowrap!important;flex:1 1 16rem;min-width:0}" +
      "nav.nav [hidden]{display:none!important}" +
      /* The name small above the menu, which then has the whole width. */
      "header.masthead.masthead-stacked{flex-direction:column;flex-wrap:nowrap;align-items:stretch;gap:.35rem;" +
      "padding-top:.5rem;padding-bottom:.35rem}" +
      "header.masthead.masthead-stacked .masthead-name,header.masthead.masthead-stacked .masthead-text{font-size:.78rem;gap:.4rem}" +
      "header.masthead.masthead-stacked .masthead-logo{width:1.3rem;height:1.3rem}" +
      "header.masthead.masthead-stacked>.nav{flex:none;width:100%}" +
      /* The compact menu: each icon over a small label, so more fit on one line. */
      "nav.nav.nav-compact{column-gap:.85rem}" +
      "nav.nav.nav-compact>a,nav.nav.nav-compact>.nav-more>summary{flex-direction:column;gap:.15rem;" +
      "font-size:.68rem;line-height:1.1;letter-spacing:.02em;padding-top:.15rem;padding-bottom:.25rem}" +
      "nav.nav.nav-compact>a>.icon,nav.nav.nav-compact>.nav-more>summary>.icon{width:1.3rem;height:1.3rem}" +
      "nav.nav.nav-compact>.nav-more>summary>.icon-chevron{display:none}" +
      ".nav a,.nav-more>summary{display:inline-flex;align-items:center;gap:0.4rem;white-space:nowrap;flex:none}" +
      "nav.nav .nav-more-menu a{display:flex;align-items:center;gap:0.4rem}" +
      "nav.nav .nav-more>summary::after{content:none}" +
      /* The Documents page's ⓘ button and details panel, laid out ahead of a theme from before them. */
      ".doc>.band{width:6.5rem}.doc>.doc-meta{width:9rem;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}" +
      ".doc-info{flex:none;display:inline-flex;align-items:center;justify-content:center;width:2rem;height:2rem;" +
      "padding:0;border:0;border-radius:50%;background:none;color:inherit;opacity:.65;cursor:pointer;font:inherit}" +
      ".doc-info:hover,.doc-info[aria-expanded=true]{opacity:1}" +
      ".details{position:fixed;top:0;right:0;bottom:0;z-index:20;width:min(26rem,100%);overflow:auto;" +
      "box-sizing:border-box;padding:1.2rem 1.4rem;background:#fff;background:var(--surface,#fff);" +
      "border-left:1px solid var(--rule,#ddd);box-shadow:-8px 0 24px rgba(0,0,0,.08)}" +
      ".details[hidden]{display:none}" +
      ".details dl{margin:0}.details dt{margin-top:1rem;font-size:.85rem;opacity:.7}.details dd{margin:.15rem 0 0}" +
      ".details ul{margin:.15rem 0 0;padding-left:1.1rem}" +
      /* Home's dashboard frame (<body class="hud">): bars top and bottom stay put, only the panels scroll.
         The layout is scoped to body.hud so it wins over a theme from before it, which gives .stats, .yours
         and headings page-flow sizes; the look (colours, borders, corners) is in :where(), so any theme wins. */
      /* The frame around every page (<body class="framed">, set by HP.masthead): a dark band holds the menu at
         the top and the assistant's bar at the bottom, and the page scrolls in a light panel between them.
         Its colours are --frame, --frame-ink and --frame-soft, which a theme may set; by default the band is
         nearly black, tinted with the theme's accent. Scoped to body.framed so a theme from before it can't
         undo it. */
      "body.framed{display:flex;flex-direction:column;height:100vh;height:100dvh;margin:0;overflow:hidden;" +
      "background:#15181d;background:var(--frame,color-mix(in srgb,var(--accent,#2747c9) 24%,#0f1115))}" +
      "body.framed>*{flex:none}" +
      "body.framed>.frame-body{flex:1 1 auto;min-height:0;overflow:auto;margin:0 .5rem;border-radius:12px;" +
      "background:#f6f7f9;background:var(--paper,#f6f7f9);color:var(--ink,#1f2933)}" +
      "body.framed>.masthead,body.framed>.dock{margin:0;background:transparent;border:0;box-shadow:none;" +
      "color:#f3f4f6;color:var(--frame-ink,#f3f4f6)}" +
      "body.framed>.masthead .masthead-name,body.framed>.masthead .masthead-text{color:#f3f4f6;color:var(--frame-ink,#f3f4f6)}" +
      "body.framed>.masthead .masthead-logo{padding:3px;border-radius:7px;background-color:rgba(255,255,255,.92);" +
      "background-origin:content-box;mix-blend-mode:normal}" +
      "body.framed>.masthead .nav>a,body.framed>.masthead .nav-more>summary{color:rgba(255,255,255,.72);" +
      "color:var(--frame-soft,rgba(255,255,255,.72));background:transparent}" +
      "body.framed>.masthead .nav>a:hover,body.framed>.masthead .nav-more>summary:hover{color:var(--frame-ink,#f3f4f6)}" +
      "body.framed>.masthead .nav>a.nav-current,body.framed>.masthead .nav-more>summary.nav-current{color:var(--frame-ink,#f3f4f6);" +
      "border-bottom-color:#9fb0ff;border-bottom-color:var(--frame-accent,color-mix(in srgb,var(--accent,#2747c9) 55%,#fff))}" +
      "body.framed>.dock{display:flex;flex-wrap:wrap;align-items:center;gap:.5rem 1rem;" +
      "padding:.55rem clamp(.8rem,2vw,1.4rem) calc(.55rem + env(safe-area-inset-bottom,0px))}" +
      "body.framed>.dock .dock-say{flex:1 1 18rem;min-width:0;margin:0}" +
      "body.framed>.dock .muted{color:var(--frame-soft,rgba(255,255,255,.72))}" +
      "body.framed>.dock .ask{display:flex;flex-wrap:wrap;gap:.4rem}" +
      "body.framed>.dock .button{border-radius:999px;font-size:.88rem;color:var(--frame-ink,#f3f4f6);" +
      "background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.25)}" +
      "body.framed>.dock .button:hover{background:rgba(255,255,255,.16)}" +
      "@media (max-width:720px){body.framed>.dock .ask{display:none}body.framed>.dock .dock-say{display:-webkit-box;" +
      "-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}body.framed>.frame-body{margin:0 .25rem;border-radius:9px}}" +
      "@media print{body.framed{display:block;height:auto;overflow:visible;background:#fff}" +
      "body.framed>.frame-body{overflow:visible;margin:0}body.framed>.dock{display:none}" +
      "body.framed>.masthead{color:#000}}" +
      /* Home inside the frame: the panels scroll, not the page. */
      "body.hud>.frame-body{display:flex;flex-direction:column;overflow:hidden}body.hud .board{flex:1 1 auto}" +
      "body.hud .hud-strip{display:flex;flex-wrap:wrap;align-items:center;gap:.45rem 1.2rem;margin:0;" +
      "padding:.55rem clamp(.8rem,2vw,1.4rem)}" +
      "body.hud .hud-strip h1{margin:0;font-size:1.2rem;line-height:1.3}" +
      "body.hud .hud-strip .lede{flex:1 1 14rem;min-width:0;max-width:none;margin:0;font-size:.95rem;" +
      "overflow:hidden;text-overflow:ellipsis;white-space:nowrap}" +
      "body.hud .stats{display:flex;flex-wrap:nowrap;gap:.45rem;margin:0;max-width:100%;overflow-x:auto;scrollbar-width:none}" +
      "body.hud .stat{flex:none;flex-direction:row;align-items:baseline;gap:.4rem;padding:.25rem .8rem;white-space:nowrap}" +
      "body.hud .stat-number{font-size:1.05rem;line-height:1.3}" +
      "body.hud .board{display:grid;gap:.8rem;min-height:0;max-width:none;margin:0;padding:.8rem clamp(.8rem,2vw,1.4rem);" +
      "grid-template-columns:minmax(0,1fr) minmax(0,1.5fr) minmax(0,1fr);grid-template-rows:minmax(0,1fr) minmax(0,1fr);" +
      "grid-template-areas:'yours flows next' 'yours changed next'}" +
      "body.hud .board>[data-area=yours]{grid-area:yours}body.hud .board>[data-area=flows]{grid-area:flows}" +
      "body.hud .board>[data-area=changed]{grid-area:changed}body.hud .board>[data-area=next]{grid-area:next}" +
      "body.hud .panel{display:flex;flex-direction:column;min-width:0;min-height:0;max-width:none;margin:0;padding:0}" +
      "body.hud .panel-head{display:flex;align-items:baseline;justify-content:space-between;gap:.5rem;padding:.65rem 1rem .5rem}" +
      "body.hud .panel-head .section-title{margin:0;font-size:1rem;line-height:1.3}" +
      "body.hud .panel-body{flex:1 1 auto;min-height:0;overflow:auto;padding:.2rem 1rem .8rem}" +
      "body.hud .panel-sub{margin:.9rem 0 .2rem;font-size:.8rem}" +
      "body.hud .panel .list{margin:0}" +
      "@media (max-width:1100px){body.hud .board{grid-template-columns:minmax(0,1fr) minmax(0,1fr);" +
      "grid-template-areas:'yours flows' 'next changed'}}" +
      /* A phone or a short window: the page scrolls as one column and the bar at the bottom stays. */
      "@media (max-width:720px),(max-height:560px){body.hud>.frame-body{display:block;overflow:auto}" +
      "body.hud .board{grid-template-columns:minmax(0,1fr);grid-template-rows:none;grid-auto-rows:auto;" +
      "grid-template-areas:'yours' 'next' 'flows' 'changed'}body.hud .panel,body.hud .panel-body{min-height:auto}" +
      "body.hud .panel-body{overflow:visible}}" +
      ":where(body.hud .hud-strip){border-bottom:1px solid #ddd;border-bottom-color:var(--rule,#ddd)}" +
      ":where(body.hud .panel){background:#fff;background:var(--surface,#fff);border:1px solid #ddd;" +
      "border-color:var(--rule,#ddd);border-radius:8px}" +
      ":where(body.hud .panel-head){border-bottom:1px solid #ddd;border-bottom-color:var(--rule,#ddd)}" +
      ":where(body.hud .panel-head .section-title,body.hud .panel-sub){letter-spacing:.06em;text-transform:uppercase}" +
      ":where(.meter){display:block;height:6px;margin:.35rem 0 .15rem;border-radius:3px;overflow:hidden;" +
      "background:rgba(127,127,127,.2)}" +
      ":where(.meter>span){display:block;height:100%;border-radius:inherit;background:#2747c9;background:var(--accent,#2747c9)}" +
      ":where(.meter-waiting>span){background:var(--waiting,#a86a12)}" +
      ":where(.stat-alert .stat-number){color:var(--danger,#b42318)}" +
      /* Help's prompt box, tiles and folded lists, for a theme from before them. */
      ".prompt{margin:0 0 2rem;padding:1.2rem 1.4rem}" +
      ".prompt .section-title{margin-top:0}" +
      ".prompt-text{margin:0 0 .8rem;font-size:1.25rem;line-height:1.45}" +
      ".tiles{display:grid;grid-template-columns:repeat(auto-fill,minmax(14rem,1fr));gap:.7rem;margin:0 0 1rem;padding:0;list-style:none}" +
      ".tile{display:flex;flex-direction:column;align-items:flex-start;gap:.3rem;margin:0;padding:.8rem 1rem;" +
      "text-align:left;font:inherit;color:inherit;text-decoration:none}" +
      ".tile>strong{display:inline-flex;align-items:center;gap:.4rem}" +
      "button.tile{cursor:pointer}" +
      ".path{counter-reset:none}.path>.tile{position:relative}" +
      ".fold>summary{cursor:pointer;padding:.6rem 0;font-weight:600}" +
      ":where(.prompt){background:#fff;background:var(--surface,#fff);border:1px solid #ddd;" +
      "border-color:var(--accent,#2747c9);border-radius:10px}" +
      ":where(.prompt-text){font-family:var(--serif,Georgia,serif)}" +
      ":where(.tile){background:#fff;background:var(--surface,#fff);border:1px solid #ddd;border-color:var(--rule,#ddd);border-radius:8px}" +
      ":where(a.tile:hover,button.tile:hover){border-color:var(--accent,#2747c9)}" +
      ":where(.path>.tile:not(:last-child))::after{content:'\\2192';position:absolute;right:-.62rem;top:50%;" +
      "transform:translateY(-50%);color:var(--accent,#2747c9);font-weight:700}" +
      ":where(.fold){border-top:1px solid #ddd;border-top-color:var(--rule,#ddd)}" +
      "@media (max-width:40rem){:where(.path>.tile:not(:last-child))::after{content:'\\2193';right:auto;left:50%;" +
      "top:auto;bottom:-.95rem;transform:translateX(-50%)}}";
    document.head.insertBefore(style, document.head.firstChild);
  })();

  /* ---- loading ------------------------------------------------------------------------- */

  function loadScript(file, name, optional, next) {
    var tag = document.createElement("script");
    tag.src = HP.base + file;
    tag.onload = function () {
      if (!(name in store) && !optional) HP.problems.push(file);
      next();
    };
    tag.onerror = function () {
      if (!optional) HP.problems.push(file);
      next();
    };
    document.head.appendChild(tag);
  }

  function loadAll(list, done) {
    if (!list.length) return done();
    var first = list[0];
    loadScript(first[0], first[1], first[2], function () { loadAll(list.slice(1), done); });
  }

  /* options.texts: also load the documents' formatted text (doc-texts.js, built beside the pages). */
  HP.load = function (onReady, options) {
    started = true;
    if (bundle) return ready(onReady);
    var core = [[".imagineering/data/holon.js", "holon"], [".imagineering/catalogue.js", "catalogue"],
                [".imagineering/data/runs.js", "runs"], [".imagineering/data/people.js", "people"],
                [".imagineering/data/actions.js", "actions"], [".imagineering/settings/me.js", "me", true],
                [".imagineering/pages.js", "own-pages", true]];
    if (options && options.texts) core.push([".imagineering/viewer/doc-texts.js", "doc-texts", true]);
    /* Which sub-projects are on this computer: made here by holon.py when the project has any, never committed. */
    core.push([".imagineering/viewer/sub-projects.js", "sub-projects", true]);
    loadAll(core, function () {
      var types = (HP.holon().types || []).map(function (t) {
        return [".imagineering/data/artifacts/" + t + "/records.js", "artifacts/" + t];
      });
      loadAll(types, function () { ready(onReady); });
    });
  };

  function ready(onReady) {
    if (HP.problems.length) showProblems();
    try { autoMenu(); onReady(); } catch (error) {
      HP.problems.push("(page) " + error.message);
      showProblems();
      throw error;
    }
  }

  /* Where the page is: its ?query and #fragment, from the address or, when packed, from HOLON_BUNDLE. */
  HP.search = function () { return bundle ? bundle.search || "" : window.location.search; };
  HP.hash = function () { return bundle ? bundle.hash || "" : window.location.hash; };
  /* Go to another page: in the single-file dashboard the frame switches; otherwise the browser goes there. */
  HP.go = function (href) {
    if (bundle && window.parent && window.parent.HOLON_APP && window.parent.HOLON_APP.open(href)) return;
    window.location.href = href;
  };

  function showProblems() {
    var old = document.getElementById("hp-banner");
    if (old) old.remove();
    /* Nothing could be read and the page isn't opened from disk: it is shown outside its folder (an app
       preview, a web host), not broken. Say how to open it rather than sending people to check the data. */
    var outside = !bundle && location.protocol !== "file:" && !("holon" in store);
    var banner = HP.el("div", { "class": "banner", id: "hp-banner", role: "alert" }, outside ? [
      HP.el("strong", {}, "This page can't read the project's files from here. "),
      "Open it in your web browser from the project folder: double-click ",
      HP.el("code", {}, "Dashboard.html"),
      " in your file manager, or paste its file:// address into your browser. App previews show the page without its folder, so it looks empty there."
    ] : [
      HP.el("strong", {}, "Couldn't read " + HP.problems.join(", ") + ". "),
      "Some of this page may be missing. Check the project with ",
      HP.el("code", {}, "python3 .imagineering/holon check"),
      " to see what to fix."
    ]);
    document.body.insertBefore(banner, document.body.firstChild);
  }

  /* ---- data ---------------------------------------------------------------------------- */

  HP.data = function (name) { return store[name] || []; };
  HP.holon = function () { return (store.holon || [])[0] || {}; };
  HP.runs = function () { return HP.data("runs"); };
  HP.people = function () { return HP.data("people"); };
  HP.actions = function () { return HP.data("actions"); };
  HP.catalogue = function () { return HP.data("catalogue"); };
  /* Pages made for this project (listed by sync and the doctor): [{path, title}], paths from the root. */
  HP.ownPages = function () { return HP.data("own-pages"); };
  /* Sub-projects: the repositories this project is made of. What was seen on this computer when it was last
     looked at (sub-projects.js), else the project record's list, with where they are not known ("here": null). */
  HP.subProjectsSeen = function () {
    return HP.data("sub-projects").filter(function (r) { return r && r.about; })[0] || null;
  };
  HP.subProjects = function () {
    var seen = HP.data("sub-projects").filter(function (r) { return r && !r.about; });
    if (HP.subProjectsSeen()) return seen;
    return (HP.holon().children || []).filter(function (c) { return c && typeof c === "object"; }).map(function (c) {
      var path = String(c.path || ""), parts = path.split("/");
      var gh = String(c.github || "");
      return { name: c.name || parts[parts.length - 1], path: path, group: parts.length > 1 ? parts[0] : null,
               github: /^https?:\/\//.test(gh) ? gh : /^[\w.-]+\/[\w.-]+$/.test(gh) ? "https://github.com/" + gh : null,
               description: c.description || null, listed: true, here: null };
    });
  };
  HP.process = function (id) {
    return HP.catalogue().filter(function (e) { return e.kind === "process" && e.id === id; })[0] || null;
  };

  HP.artifacts = function (type) {
    var out = [];
    Object.keys(store).forEach(function (key) {
      if (key.indexOf("artifacts/") !== 0) return;
      if (type && key !== "artifacts/" + type) return;
      out = out.concat(store[key]);
    });
    return out;
  };

  /* ---- activities and time reports (tools/holonlib/timelog.py) ----------------------------
     Split by period, with no list of the files: data/activities/<YYYY-MM>.js and data/time/<YYYY>.js.
     HP.loadTime asks for the last `months` months (and their years); a month with no file is simply empty.
     In the single-file dashboard they are already inline. */
  HP.loadTime = function (months, done) {
    if (bundle) return done();
    var now = new Date(), list = [], years = {};
    for (var i = 0; i < months; i++) {
      var d = new Date(now.getFullYear(), now.getMonth() - i, 1);
      var month = d.getFullYear() + "-" + (d.getMonth() < 9 ? "0" : "") + (d.getMonth() + 1);
      list.push([".imagineering/data/activities/" + month + ".js", "activities/" + month, true]);
      years[d.getFullYear()] = true;
    }
    Object.keys(years).forEach(function (y) { list.push([".imagineering/data/time/" + y + ".js", "time/" + y, true]); });
    loadAll(list, done);
  };
  function prefixed(prefix) {
    var out = [];
    Object.keys(store).sort().forEach(function (key) { if (key.indexOf(prefix) === 0) out = out.concat(store[key]); });
    return out;
  }
  HP.activities = function () { return prefixed("activities/"); };
  HP.timeReports = function () { return prefixed("time/"); };
  function replacedIds(r) {
    var v = r.replaces;
    return v === undefined || v === null || v === "" ? [] : [].concat(v);
  }
  /* Which report counts for one person's day. The same rules as timelog.day_state, which every total uses
     (tests/test_timelog.py runs both on the same cases): links decide, never times; one current report
     counts unless it is a withdrawal; none is a gap; more than one is disputed and counts nothing. */
  HP.timeDay = function (reports, person, day) {
    var byId = {};
    reports.forEach(function (r) { byId[r.id] = r; });
    var valid = reports.filter(function (r) {
      if (r.who !== person || r.day !== day) return false;
      return !replacedIds(r).some(function (ref) {
        return byId[ref] && (byId[ref].who !== person || byId[ref].day !== day);
      });
    });
    var replaced = {};
    valid.forEach(function (r) { replacedIds(r).forEach(function (ref) { replaced[ref] = true; }); });
    var current = valid.filter(function (r) { return !replaced[r.id]; });
    if (valid.length && !current.length) current = valid;
    current.sort(function (a, b) { return a.id < b.id ? -1 : a.id > b.id ? 1 : 0; });
    var state = { person: person, day: day, status: "gap", hours: null, report: null, current: current };
    if (current.length === 1) {
      state.report = current[0];
      if (!current[0].withdrawn) { state.status = "reported"; state.hours = current[0].hours; }
    } else if (current.length > 1) {
      state.status = "disputed";
    }
    return state;
  };

  /* Documents: records whose type the catalogue marks as a document (and always the "document" type). */
  HP.isDocument = function (record) {
    if (!record || !record.type) return false;
    if (record.type === "document") return true;
    return HP.catalogue().some(function (e) { return e.kind === "type" && e.id === record.type && e.document; });
  };
  HP.documents = function () { return HP.artifacts().filter(HP.isDocument); };

  /* How a process worked on a record, as people say it: "reviewed in", "started in". */
  var ROLE_VERBS = { starts: "started in", drafts: "drafted in", reviews: "reviewed in", revises: "revised in",
                     uses: "used in", made: "made in", used: "used in" };
  HP.roleVerb = function (role) { return ROLE_VERBS[role] || "linked to"; };

  HP.get = function (id) {
    var all = HP.runs().concat(HP.artifacts(), HP.people());
    for (var i = 0; i < all.length; i++) if (all[i].id === id) return all[i];
    return null;
  };

  HP.person = function (id) {
    var p = HP.get(id);
    return p && p.name ? p.name : id;
  };

  HP.names = function (ids) {
    var names = (ids || []).map(HP.person);
    if (names.length < 2) return names.join("");
    return names.slice(0, -1).join(", ") + " and " + names[names.length - 1];
  };

  HP.today = function () {
    var d = new Date();
    var pad = function (n) { return (n < 10 ? "0" : "") + n; };
    return d.getFullYear() + "-" + pad(d.getMonth() + 1) + "-" + pad(d.getDate());
  };

  /* ---- flows inside flows ---------------------------------------------------------------- */

  HP.stepDef = function (run, stepId) {
    return (((HP.process(run.process) || {}).steps) || []).filter(function (s) { return s.id === stepId; })[0] || {};
  };
  HP.stepOf = function (run, stepId) {
    return (run.steps || []).filter(function (s) { return s.id === (stepId || run.step); })[0] || null;
  };
  /* The flows directly inside one, or inside one step of it ("" for those in no step). */
  HP.inside = function (run, stepId) {
    return HP.runs().filter(function (r) {
      return r.parent === run.id && (stepId === undefined || (r.in_step || "") === stepId);
    });
  };
  /* The flows above one, the nearest last; stops where a circle closes. */
  HP.above = function (run) {
    var out = [], seen = {}, up = HP.get(run.parent);
    while (up && !seen[up.id]) { seen[up.id] = true; out.unshift(up); up = HP.get(up.parent); }
    return out;
  };
  /* Lines from this flow, and lines from others that end at it: {run, kind, what, step, out}. */
  HP.lines = function (run) {
    var out = [];
    (run.links || []).forEach(function (l) {
      var other = HP.get(l.to);
      if (other) out.push({ run: other, kind: l.kind, what: l.what, step: l.step, out: true });
    });
    HP.runs().forEach(function (r) {
      (r.links || []).forEach(function (l) {
        if (l.to === run.id) out.push({ run: r, kind: l.kind, what: l.what, step: l.step, out: false });
      });
    });
    return out;
  };
  function gotTo(run, stepId) {
    if (!run) return false;
    if (!stepId) return run.band === "finished";
    var s = HP.stepOf(run, stepId);
    return !!s && s.band === "finished";
  }
  /* What holds a flow back now: flows it waits for, and questions nobody has answered. Worked out, never kept. */
  HP.heldBy = function (run) {
    return HP.lines(run).filter(function (l) { return l.out && l.kind === "waits-for" && !gotTo(l.run, l.step); })
      .map(function (l) { return l.run; })
      .concat(HP.questions(run).filter(function (q) { return q.state === "open" && q.holds; }));
  };
  HP.questions = function (run) {
    return HP.artifacts("question").filter(function (q) {
      return !run || (q.runs || []).some(function (l) { return l.run === run.id; });
    });
  };
  /* What someone said about where a flow stands, beyond its steps (tools/holonlib/standing.py). */
  HP.stand = function (run) { return (run && run.stand) || {}; };
  /* The one flow above the others, when someone has said where those stand: then At a glance is the first page. */
  HP.whole = function () {
    return HP.runs().filter(function (r) {
      var kids = HP.inside(r);
      return HP.guided(r) && !HP.get(r.parent) && kids.length > 1 && kids.some(function (k) { return k.stand; });
    })[0] || null;
  };
  /* The assistant's session where a flow is worked on, or the nearest one above it. */
  HP.sessionHref = function (run) {
    var id = HP.stand(run).session;
    if (id) return /^[\w-]+$/.test(id) ? "claude://claude.ai/epitaxy/" + id : null;
    return run && HP.get(run.parent) ? HP.sessionHref(HP.get(run.parent)) : null;
  };
  /* The flows a journey was written for in this way: its steps say what the job is. */
  HP.guided = function (run) {
    return (((HP.process(run.process) || {}).steps) || []).some(function (s) { return s.job; });
  };

  /* Where a flow is, in words. A journey may name its steps by what is reached ("names": "reached"): then the
     step it is at isn't reached yet, and saying "Agreed" would claim a yes nobody gave. A step that "stays"
     open (Live) is reached as soon as the flow is at it. */
  HP.where = function (run) {
    var now = HP.stepOf(run), steps = run.steps || [];
    if (HP.stand(run).replaced) return { text: "Replaced", reached: "Replaced", next: null };
    if (run.band === "finished") return { text: "Finished", reached: "Finished", next: null };
    if (!now) return { text: run.state, reached: run.state, next: null };
    if ((HP.process(run.process) || {}).names !== "reached" || HP.stepDef(run, now.id).stays) {
      return { text: now.name, reached: now.name, next: null };
    }
    var before = steps.slice(0, steps.indexOf(now)).filter(function (s) { return s.band === "finished"; }).pop();
    var reached = before ? before.name : "Not begun";
    return { text: reached + ", next: " + now.name.toLowerCase(), reached: reached, next: now.name };
  };

  /* A small row of boxes, one for each step: done, now, to come. */
  HP.track = function (run) {
    var now = HP.stepOf(run), label = HP.where(run).text;
    return HP.el("span", { "class": "track" }, [HP.el("span", { "class": "track-boxes", "aria-hidden": "true" },
      (run.steps || []).map(function (s) {
        return HP.el("i", { "class": s.band === "finished" ? "track-done" : s === now ? "track-now" : "track-next" });
      })), " ", label, (run.rounds || []).length ? ", round " + (run.rounds.length + 1) : ""]);
  };

  /* What to ask an assistant for, to work on a flow. Files are named, never copied into it. */
  HP.brief = function (run, question) {
    var up = HP.above(run), def = HP.stepDef(run, run.step), text = [];
    var journey = (HP.process(run.process) || {}).name || run.process;
    text.push("Work on the flow \u201c" + run.title + "\u201d (" + journey.toLowerCase() +
      (up.length ? ", inside \u201c" + up[up.length - 1].title + "\u201d" : "") + ").");
    var where = HP.where(run);
    text.push("It is at: " + where.reached + "." + (where.next ? " Next: " + where.next + "." : "") + (def.done_when ? "\nThat is done when: " + def.done_when + "." : ""));
    if (question) text.push("Start with this question: " + question.title);
    else if (def.job) text.push("The job: " + def.job + ".");
    var open = HP.questions(run).filter(function (q) { return q.state === "open" && q !== question; });
    if (open.length) text.push((question ? "Also open:" : "Open questions:") + open.slice(0, 5).map(function (q) { return "\n- " + q.title; }).join("") +
      (open.length > 5 ? "\n- and " + (open.length - 5) + " more" : ""));
    var files = [];
    [run].concat(up.slice().reverse()).forEach(function (r) {
      if (files.length) return;
      HP.documents().forEach(function (d) {
        if ((d.runs || []).some(function (l) { return l.run === r.id; })) files = files.concat(HP.docFiles(d));
      });
    });
    if (files.length) text.push("Read first: " + files.slice(0, 4).join(", "));
    var near = HP.lines(run).map(function (l) { return l.run.title; });
    near = near.filter(function (t, i) { return near.indexOf(t) === i; });
    if (near.length) text.push("Connected to: " + near.slice(0, 8).join(", "));
    var holon = "python3 .imagineering/holon ";
    text.push("Where it stands: " + holon + "status " + run.id);
    text.push("When we stop, leave nothing only in the chat:\n- an answer, in the person's own words: " + holon + "answer <question id> \"<words>\" --why \"<why>\"\n- a new question: " +
      holon + "ask " + run.id + " \"<question>\" --of <person> --why \"<why>\"\n- the step, only if it is done: " + holon + "give " + run.id + " " + run.step + " --why \"<what was done>\"\n- then say what is open and what comes next, commit and push");
    return text.join("\n\n");
  };
  /* Links that open a new session with the brief filled in. Nothing is sent until the person sends it. */
  HP.startLinks = function (text) {
    var out = [], q = encodeURIComponent(text), path = "";
    try { path = decodeURIComponent(window.location.pathname); } catch (e) { path = ""; }
    var at = path.indexOf("/.imagineering/viewer/");
    var phone = /Android|iPhone|iPad/.test(window.navigator ? window.navigator.userAgent : "");
    if (!phone && !bundle && window.location.protocol === "file:" && at > 0) {
      out.push(["Start in the Claude app", "claude://code/new?folder=" + encodeURIComponent(path.slice(0, at)) + "&q=" + q]);
    }
    if (HP.holon().github && (phone || !out.length)) {
      out.push(["Start in the cloud", "https://claude.ai/code/new?repo=" + HP.holon().github + "&q=" + q]);
    }
    return out;
  };
  HP.startBox = function (run, question) {
    var text = HP.brief(run, question);
    return HP.el("div", { "class": "start" }, [
      HP.el("div", { "class": "start-buttons" }, HP.startLinks(text).map(function (l) {
        return HP.el("a", { "class": "button", href: l[1] }, l[0]);
      }).concat([HP.copyButton("Copy the prompt", text)])),
      HP.el("details", {}, [HP.el("summary", {}, "Read the prompt"), HP.el("p", { "class": "start-text" }, text)])
    ]);
  };
  /* One question: open ones with what is proposed, answered ones with the words that were said. */
  HP.questionCard = function (q, run, plain) {
    var open = q.state === "open", card = HP.el("div", { "class": "card" + (open ? " ask-open" : ""), id: q.id }, [
      HP.el("p", { "class": "question" }, q.title)]);
    if (q.body) card.appendChild(HP.el("div", { "class": "prose", html: HP.md(q.body) }));
    if (open) {
      if ((q.options || []).length) card.appendChild(HP.el("ul", {}, q.options.map(function (o) { return HP.el("li", {}, o); })));
      card.appendChild(HP.el("p", { "class": "muted" }, [(q.asked ? "Asked of " + HP.person(q.asked) : "Nobody has been asked") +
        (q.asked_on ? ", " + HP.date(q.asked_on) : "") + "." + (q.holds ? " " : ""),
        q.holds ? HP.el("span", { "class": "owed" }, "Holds this back.") : ""]));
      if (run && !plain) card.appendChild(HP.startBox(run, q));
    } else {
      if (q.answer) card.appendChild(HP.el("div", { "class": "answer", html: HP.md(q.answer) }));
      card.appendChild(HP.el("p", { "class": "muted" }, (q.state === "dropped" ? "No longer needed" : HP.person(q.answered_by) + " answered") +
        (q.answered_on ? ", " + HP.date(q.answered_on) : "") + "."));
    }
    return card;
  };
  /* The shapes these parts need, in the theme's own colours, so a theme made before them still shows them. */
  HP.treeStyle = function () {
    if (document.getElementById("hp-tree-style")) return;
    document.head.appendChild(HP.el("style", { id: "hp-tree-style" },
      ".track{display:inline-flex;align-items:center;gap:.5em;font-size:.88rem;color:var(--ink-soft)}" +
      ".track-boxes{display:inline-flex;gap:3px}.track-boxes i{width:14px;height:9px;border-radius:2px;border:1px solid var(--idle)}" +
      ".track-boxes .track-done{background:var(--finished);border-color:var(--finished)}" +
      ".track-boxes .track-now{background:repeating-linear-gradient(135deg,var(--accent) 0 1.5px,transparent 1.5px 4px);border-color:var(--accent)}" +
      ".start{margin:.8rem 0 0}.start-buttons{display:flex;flex-wrap:wrap;gap:.5rem}.start details{margin-top:.5rem;font-size:.92rem}" +
      ".start summary{cursor:pointer;color:var(--ink-soft)}.start-text{white-space:pre-wrap;overflow-wrap:anywhere;background:var(--paper);border-radius:6px;padding:.7rem .9rem;margin:.4rem 0 0}" +
      ".ask-open{border-left:4px solid var(--waiting)}.crumbs{font-size:.92rem;color:var(--ink-soft)}" +
      ".flows{list-style:none;padding:0;margin:0 0 1rem}.flows .flows{margin:0 0 0 1.05rem;border-left:2px solid var(--rule)}" +
      ".flow-line{display:flex;gap:.2rem;align-items:center}.flow-line>a{flex:1;display:flex;flex-wrap:wrap;gap:.1rem 1rem;justify-content:space-between;padding:.5rem .6rem;text-decoration:none;color:var(--ink);border-radius:6px}" +
      ".flow-line>a:hover{background:var(--surface)}.flow-open{border:0;background:none;color:var(--ink-soft);font-size:1.15rem;width:2.2rem;height:2.2rem;cursor:pointer}" +
      ".flow-count{color:var(--waiting);font-size:.88rem}" +
      ".stages{list-style:none;display:grid;grid-template-columns:repeat(auto-fit,minmax(6.2rem,1fr));gap:.4rem;padding:0;margin:.8rem 0 1.2rem}" +
      ".stages a{display:block;height:100%;border-top:5px solid var(--rule);padding:.4rem .2rem;text-decoration:none;color:var(--ink-soft);font-size:.9rem;line-height:1.3}" +
      ".stages a b{display:block;color:var(--ink)}.stages a:hover b{text-decoration:underline}.stages .stage-done{border-color:var(--finished)}.stages .stage-now{border-color:var(--accent)}.stages .stage-now b{color:var(--accent)}" +
      "@media(max-width:640px){.stages{display:block}.stages a{border-top:0;border-left:5px solid var(--rule);padding:.35rem .7rem}}" +
      ".graph{width:100%;height:auto;background:var(--surface);border:1px solid var(--rule);border-radius:6px}" +
      ".graph text{font:600 15px var(--sans);fill:var(--ink);text-anchor:middle;dominant-baseline:middle}.graph rect{fill:var(--paper);stroke:var(--idle);stroke-width:1.5}" +
      ".graph a:hover rect,.graph a:focus rect{stroke:var(--accent);stroke-width:2.5}.graph path{fill:none;stroke:var(--idle);stroke-width:1.5}.graph .graph-on{stroke:var(--accent);stroke-width:2.5}.graph .graph-off{opacity:.15}"));
  };
  /* What a record leaves open: the fields its kind asks for that nobody has filled in. */
  HP.gaps = function (record) {
    var kind = HP.catalogue().filter(function (e) { return e.kind === "type" && e.id === record.type; })[0] || {};
    return (kind.asks || []).filter(function (a) { return !record[a[0]]; });
  };
  HP.madeIn = function (run, stepId) {
    return (run.artifacts || []).map(HP.get).filter(function (a) {
      return a && (a.runs || []).some(function (l) { return l.run === run.id && l.step === stepId; });
    });
  };
  /* The steps of a flow as links to where each is on its page. */
  HP.stages = function (run, notes) {
    var now = HP.stepOf(run);
    return HP.el("ol", { "class": "stages" }, (run.steps || []).map(function (s) {
      var n = HP.questions(run).filter(function (q) {
        return q.state === "open" && (q.runs || []).some(function (l) { return l.run === run.id && l.step === s.id; });
      }).length;
      var say = [s === now && run.band !== "finished" ? (HP.where(run).next ? "Next" : "Now") : s.band === "finished" ? "Done" : ""];
      if (n) say.push(n + (n === 1 ? " open question" : " open questions"));
      var gaps = HP.madeIn(run, s.id).filter(function (a) { return HP.gaps(a).length; }).length;
      if (gaps) say.push(gaps + (gaps === 1 ? " gap" : " gaps"));
      return HP.el("li", {}, HP.el("a", { "class": s.band === "finished" ? "stage-done" : s === now ? "stage-now" : null,
        "aria-current": s === now ? "step" : null, href: HP.pages + "run.html?id=" + encodeURIComponent(run.id) + "#step-" + s.id },
        [HP.el("b", {}, s.name), say.filter(Boolean).join(" \u00b7 ")]));
    }));
  };

  /* Who is looking: settings/me.js, else a choice remembered in this browser. */
  function meKey() { return "imagineering:me:" + (HP.holon().short || ""); }
  HP.me = function () {
    var fromSettings = (store.me || [])[0];
    if (fromSettings && fromSettings.person) return fromSettings.person;
    try { return window.localStorage.getItem(meKey()); } catch (e) { return null; }
  };
  HP.setMe = function (id) {
    try { window.localStorage.setItem(meKey(), id); } catch (e) { /* private mode */ }
  };
  HP.picker = function (onPick) {
    var select = HP.el("select", { id: "hp-me" }, [HP.el("option", { value: "" }, "Choose…")].concat(
      HP.people().map(function (p) { return HP.el("option", { value: p.id }, p.name); })));
    select.value = HP.me() || "";
    select.addEventListener("change", function () { HP.setMe(select.value); if (onPick) onPick(select.value); });
    return HP.el("label", { "class": "picker" }, ["You are ", select]);
  };

  /* Last visit, kept in this browser. Returns the previous visit and records this one. */
  HP.lastVisit = function () {
    var key = "imagineering:visit:" + (HP.holon().short || "");
    var previous = null;
    try {
      previous = window.localStorage.getItem(key);
      window.localStorage.setItem(key, new Date().toISOString());
    } catch (e) { /* private mode */ }
    return previous;
  };

  /* What each person still owes, in steps that are open. */
  HP.waiting = function (person) {
    var today = HP.today(), out = [];
    HP.runs().forEach(function (run) {
      if (run.band === "finished") return;
      (run.steps || []).forEach(function (step) {
        if (step.band !== "active" && step.band !== "waiting") return;
        (step.people || []).forEach(function (part) {
          if (part.done || (person && part.person !== person)) return;
          out.push({ run: run, step: step, part: part, overdue: !!(part.due && part.due < today) });
        });
      });
    });
    out.sort(function (a, b) {
      if (a.overdue !== b.overdue) return a.overdue ? -1 : 1;
      return (a.part.due || "9999").localeCompare(b.part.due || "9999");
    });
    return out;
  };

  /* The person in another project's people who is this one, as holon.py's same_person: by GitHub username,
     then id, then name without case, accents or extra spaces; each only when exactly one person matches. */
  var MARKS;
  try { MARKS = new RegExp("\\p{Mn}", "gu"); } catch (e) { MARKS = /[\u0300-\u036f\u1ab0-\u1aff\u1dc0-\u1dff\u20d0-\u20ff\ufe20-\ufe2f]/g; }  /* older browsers */
  function fold(text) {
    var t = String(text === null || text === undefined ? "" : text);
    if (t.normalize) t = t.normalize("NFKD").replace(MARKS, "");
    return t.toLowerCase().split(/\s+/).filter(Boolean).join(" ");
  }
  function handle(p) { return String((p && p.github) || "").toLowerCase().replace(/^@+/, ""); }
  HP.samePerson = function (people, person) {
    if (!person) return null;
    var github = handle(person);
    var tests = [function (p) { return github && handle(p) === github; },
                 function (p) { return p.id === person.id; },
                 function (p) { return fold(p.name) === fold(person.name); }];
    for (var i = 0; i < tests.length; i++) {
      var found = (people || []).filter(function (p) { return p && tests[i](p); });
      if (found.length === 1) return found[0];
    }
    return null;
  };

  /* What waits on this person in the sub-projects on this computer, as last looked at (sub-projects.js):
     [{sub, item, overdue}], overdue first, then by due date, then sub-project name. */
  HP.subWaiting = function (personId) {
    var me = personId ? HP.get(personId) : null, today = HP.today(), out = [];
    if (!me) return out;
    HP.subProjects().forEach(function (sub) {
      var info = sub.imagineering;
      if (!sub.listed || sub.here !== true || !info || !info.waiting) return;
      var them = HP.samePerson(info.people || [], me);
      if (!them) return;
      info.waiting.forEach(function (item) {
        if (item && item.person === them.id) out.push({ sub: sub, item: item, overdue: !!(item.due && item.due < today) });
      });
    });
    out.sort(function (a, b) {
      if (a.overdue !== b.overdue) return a.overdue ? -1 : 1;
      var due = (a.item.due || "9999").localeCompare(b.item.due || "9999");
      return due || String(a.sub.name || "").localeCompare(String(b.sub.name || ""));
    });
    return out;
  };

  /* The same three plain suggestions as holon.py suggest. */
  HP.suggest = function () {
    var out = [], today = HP.today();
    HP.waiting().forEach(function (w) {
      if (w.overdue) out.push({ text: HP.person(w.part.person) + "'s " + w.part.asked + " for " + w.run.title +
        " were due " + HP.date(w.part.due) + ". Send a reminder, or go on without them?", on: w.run.id });
    });
    var last = {};
    HP.actions().forEach(function (a) { (a.on || []).forEach(function (id) { last[id] = a.when; }); });
    HP.runs().forEach(function (run) {
      if (run.band === "finished") return;
      var def = HP.process(run.process) || { steps: [] };
      var defs = {};
      (def.steps || []).forEach(function (s) { defs[s.id] = s; });
      var wanted = [];
      (run.steps || []).forEach(function (s) {
        if (s.band === "finished") wanted = wanted.concat((defs[s.id] || {}).may_trigger || []);
      });
      if ((run.steps || []).length && run.steps.every(function (s) { return s.band === "finished"; })) {
        wanted = wanted.concat(def.may_trigger || []);
      }
      if (HP.guided(run)) wanted = [];  /* its journey says what the job is; the Board shows it */
      var started = (run.children || []).map(function (c) { return (HP.get(c) || {}).process; });
      wanted.filter(function (p, i) { return wanted.indexOf(p) === i && started.indexOf(p) < 0; })
        .forEach(function (p) {
          var name = ((HP.process(p) || {}).name || p).toLowerCase();
          out.push({ text: run.title + " could lead to a " + name + ". Start one?", on: run.id });
        });
      var since = (last[run.id] || run.started || today).slice(0, 10);
      if ((Date.parse(today) - Date.parse(since)) / 86400000 >= 14) {
        out.push({ text: run.title + " has had no change since " + HP.date(since) + ". Still going?", on: run.id });
      }
    });
    return out;
  };

  /* ---- drawing ------------------------------------------------------------------------- */

  HP.el = function (tag, attrs, children) {
    var node = document.createElement(tag);
    Object.keys(attrs || {}).forEach(function (k) {
      if (attrs[k] === null || attrs[k] === undefined || attrs[k] === false) return;
      if (k === "html") node.innerHTML = attrs[k];
      else node.setAttribute(k, attrs[k]);
    });
    (function add(child) {  /* a child may be a list, nested to any depth */
      if (child === null || child === undefined || child === false || child === "") return;
      if (Array.isArray(child)) return child.forEach(add);
      node.appendChild(typeof child === "string" || typeof child === "number" ?
        document.createTextNode(String(child)) : child);
    })(children);
    return node;
  };

  HP.esc = function (text) {
    return String(text === null || text === undefined ? "" : text)
      .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  };

  /* A small, safe Markdown: paragraphs, headings, lists, bold, italics, code, links. */
  HP.md = function (text) {
    function inline(s) {
      return HP.esc(s)
        .replace(/`([^`]+)`/g, "<code>$1</code>")
        .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
        .replace(/(^|[^*])\*([^*]+)\*/g, "$1<em>$2</em>")
        .replace(/\[([^\]]+)\]\((https?:\/\/[^)\s]+|[^):\s]+\.(?:html|md|pdf)(?:#[^)\s]*)?)\)/g,
          '<a href="$2">$1</a>');
    }
    var html = [], list = null, para = [];
    function flushPara() { if (para.length) { html.push("<p>" + inline(para.join(" ")) + "</p>"); para = []; } }
    function flushList() { if (list) { html.push("<" + list.tag + ">" + list.items.join("") + "</" + list.tag + ">"); list = null; } }
    String(text || "").split(/\r?\n/).forEach(function (line) {
      var m;
      if (!line.trim()) { flushPara(); flushList(); return; }
      if ((m = line.match(/^(#{1,4})\s+(.*)$/))) {
        flushPara(); flushList();
        var level = Math.min(m[1].length + 2, 6);
        html.push("<h" + level + ">" + inline(m[2]) + "</h" + level + ">");
        return;
      }
      if ((m = line.match(/^\s*(?:[-*]|(\d+)[.)])\s+(.*)$/))) {
        flushPara();
        var tag = m[1] ? "ol" : "ul";
        if (!list || list.tag !== tag) { flushList(); list = { tag: tag, items: [] }; }
        list.items.push("<li>" + inline(m[2]) + "</li>");
        return;
      }
      if ((m = line.match(/^>\s?(.*)$/))) { flushPara(); flushList(); html.push('<blockquote class="quote">' + inline(m[1]) + "</blockquote>"); return; }
      flushList();
      para.push(line.trim());
    });
    flushPara(); flushList();
    return html.join("\n");
  };

  HP.slug = function (text) { return String(text || "").toLowerCase().replace(/[^a-z0-9]+/g, "-"); };

  HP.band = function (band) {
    var known = BANDS.indexOf(band) >= 0;
    return HP.el("span", { "class": "band band-" + (known ? HP.slug(band) : "not-started") }, known ? band : "no band");
  };

  HP.gap = function (value, question) {
    var empty = value === null || value === undefined || value === "" ||
      (Array.isArray(value) && !value.length);
    if (empty) return HP.el("span", { "class": "gap" }, question || "Not known yet");
    return document.createTextNode(String(value));
  };

  HP.date = function (iso) {
    if (!iso) return "";
    var d = new Date(String(iso).slice(0, 10) + "T12:00:00");
    if (isNaN(d)) return String(iso);
    return d.getDate() + " " + ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov",
      "Dec"][d.getMonth()] + " " + d.getFullYear();
  };

  /* Links that come from data: only web addresses, mail and plain relative links, never a script. */
  HP.safeHref = function (url) {
    var text = String(url === null || url === undefined ? "" : url).trim();
    if (!text || /^\/\//.test(text)) return null;
    if (/^[a-z][a-z0-9+.-]*:/i.test(text)) return /^(https?|mailto):/i.test(text) ? text : null;
    return text;
  };
  /* A file in the repository, given from the project's root, as seen from pages/. */
  HP.fileHref = function (path) {
    var safe = HP.safeHref(path);
    if (!safe || /^[a-z][a-z0-9+.-]*:/i.test(safe) || safe.charAt(0) === "#") return safe;
    return HP.base + safe.replace(/^\/+/, "");
  };
  /* A source: {url} for the web, {path} for a file in the repository. */
  HP.sourceHref = function (src) {
    src = src || {};
    if (src.url) return HP.safeHref(src.url);
    return src.path ? HP.fileHref(src.path) : null;
  };

  /* Where a document opens. Its own HTML page when its files include one (a presentation page); a Markdown
     document opens formatted on the standard document page, never as the raw file; anything else opens as
     its first file (a path in the repository or a web address). */
  HP.docFiles = function (doc) {
    return ((doc && doc.files) || []).map(function (f) { return typeof f === "string" ? f : f && f.path; })
      .filter(Boolean);
  };
  HP.docHref = function (doc) {
    var files = HP.docFiles(doc);
    var local = files.filter(function (p) { return !/^[a-z][a-z0-9+.-]*:/i.test(p); });
    var page = local.filter(function (p) { return /\.html?$/i.test(p); })[0];
    if (page) return HP.fileHref(page);
    if (doc && doc.id && local.some(function (p) { return /\.md$/i.test(p); })) {
      return HP.pages + "document.html?id=" + encodeURIComponent(doc.id);
    }
    return files.length ? HP.fileHref(files[0]) : null;
  };
  /* The folder a document sits in on the Documents page: the folder of the file it opens (its HTML page, else
     its Markdown, else its first file in the repository), so a PDF kept elsewhere doesn't pull it away from its
     neighbours. A document that is a folder ("Transcripts/fathom/") sits beside it, in "Transcripts". "" for the
     top; null when it has no file in the repository (nothing yet, or only web addresses). */
  HP.docFolder = function (doc) {
    var local = HP.docFiles(doc).filter(function (p) { return !/^[a-z][a-z0-9+.-]*:/i.test(p); });
    var home = local.filter(function (p) { return /\.html?$/i.test(p); })[0] ||
      local.filter(function (p) { return /\.md$/i.test(p); })[0] || local[0];
    if (home === undefined) return null;
    var path = HP.cleanPath(home);
    var cut = path.lastIndexOf("/");
    return cut > 0 ? path.slice(0, cut) : "";
  };
  /* A document's formatted text writes its links and pictures from the document's own folder (path is its file,
     from the project root): point them from the pages instead, a link to another document at that document's page,
     and drop any link that isn't a web address, mail or a file in the repository. */
  HP.fixDocLinks = function (box, path) {
    var folder = path.indexOf("/") >= 0 ? path.slice(0, path.lastIndexOf("/") + 1) : "";
    var byFile = {};
    HP.documents().forEach(function (d) {
      HP.docFiles(d).forEach(function (p) { byFile[HP.cleanPath(p)] = d; });
    });
    function fix(el, attr) {
      var url = el.getAttribute(attr) || "";
      if (url.charAt(0) === "#") return;
      if (/^[a-z][a-z0-9+.-]*:/i.test(url) || /^\/\//.test(url)) {
        var safe = HP.safeHref(url);
        if (safe) el.setAttribute(attr, safe); else el.removeAttribute(attr);
        return;
      }
      var cut = url.search(/[?#]/);
      var target = HP.cleanPath((url.charAt(0) === "/" ? "" : folder) + (cut >= 0 ? url.slice(0, cut) : url));
      var other = attr === "href" ? byFile[target] : null;
      el.setAttribute(attr, other ? HP.docHref(other) : HP.fileHref(target) + (cut >= 0 ? url.slice(cut) : ""));
    }
    Array.prototype.forEach.call(box.querySelectorAll("a[href]"), function (a) { fix(a, "href"); });
    Array.prototype.forEach.call(box.querySelectorAll("img[src]"), function (img) { fix(img, "src"); });
  };
  /* A path from the project root, with ./ and ../ worked out: "Plans/../Notes/a.md" is "Notes/a.md". */
  HP.cleanPath = function (path) {
    var out = [];
    String(path || "").split("/").forEach(function (part) {
      if (part === "..") out.pop(); else if (part && part !== ".") out.push(part);
    });
    return out.join("/");
  };

  /* Documents by their folder ("Plans/2027"): {docs, folders: {name: node}, count}, count including subfolders. */
  HP.folderTree = function (docs) {
    function node() { return { docs: [], folders: {}, count: 0 }; }
    var root = node();
    (docs || []).forEach(function (doc) {
      var here = root;
      root.count++;
      String(doc.folder || "").split("/").filter(function (p) { return p.trim(); }).forEach(function (part) {
        here.folders[part] = here.folders[part] || node();
        here = here.folders[part];
        here.count++;
      });
      here.docs.push(doc);
    });
    return root;
  };

  HP.href = function (id) {
    var rec = HP.get(id);
    if (!rec) return null;
    if (HP.runs().indexOf(rec) >= 0) return HP.pages + "run.html?id=" + encodeURIComponent(id);
    if (HP.isDocument(rec) && HP.docHref(rec)) return HP.docHref(rec);
    var link = (rec.runs || [])[0];
    if (link) return HP.pages + "run.html?id=" + encodeURIComponent(link.run) + "#" + encodeURIComponent(id);
    return HP.docHref(rec) || (PAGE_OF_TYPE[rec.type] ? HP.pages + PAGE_OF_TYPE[rec.type] + "#" +
      encodeURIComponent(id) : null);
  };
  /* Records no flow made, with no file of their own, are found on the standard page that lists their kind. */
  var PAGE_OF_TYPE = { "meeting-notes": "conversations.html", decision: "decisions.html", "to-do": "todos.html" };
  HP.PAGE_OF_TYPE = PAGE_OF_TYPE;

  /* When a meeting was held (held_on), else when its notes were logged. */
  HP.heldOn = function (note) { return String((note && (note.held_on || note.created)) || "").slice(0, 10); };

  HP.link = function (id, text) {
    var rec = HP.get(id), href = HP.href(id);
    var label = text || (rec && (rec.title || rec.name)) || id;
    return href ? HP.el("a", { href: href }, label) : HP.el("span", {}, label);
  };

  /* The standard icons: 24-unit line drawings in the text's own colour, so every theme and dark mode suits them.
     HP.icon("home") gives one, ready to put before a label; an unknown name gives nothing. */
  var ICONS = {
    home: '<path d="M3 10.5 12 3l9 7.5"/><path d="M5 9v12h5v-6h4v6h5V9"/>',
    overview: '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1" fill="currentColor"/>',
    flows: '<circle cx="5" cy="12" r="2.5"/><circle cx="19" cy="5" r="2.5"/><circle cx="19" cy="19" r="2.5"/>' +
      '<path d="M7.5 12H10c2.5 0 3-5 6.6-6.3"/><path d="M10 12c2.5 0 3 5 6.6 6.3"/>',
    board: '<rect x="9" y="2.5" width="6" height="5" rx="1"/><rect x="2" y="16.5" width="6" height="5" rx="1"/>' +
      '<rect x="16" y="16.5" width="6" height="5" rx="1"/><path d="M12 7.5v4M5 16.5v-5h14v5"/>',
    chapters: '<path d="M2 5h6a4 4 0 0 1 4 4v11a3 3 0 0 0-3-3H2z"/><path d="M22 5h-6a4 4 0 0 0-4 4v11a3 3 0 0 1 3-3h7z"/>',
    documents: '<path d="M8 4V3.5A1.5 1.5 0 0 1 9.5 2h9A1.5 1.5 0 0 1 20 3.5v13a1.5 1.5 0 0 1-1.5 1.5H18"/>' +
      '<rect x="4" y="6" width="12" height="16" rx="1.5"/><path d="M7.5 10.5h5M7.5 14h5M7.5 17.5h3"/>',
    conversations: '<path d="M4 3h10a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2H8.5L5 15v-3H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2z"/>' +
      '<path d="M18 8h2a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-1v3l-3.5-3H12a2 2 0 0 1-2-2v-1"/>',
    decisions: '<path d="M12 2v3M12 10v3M12 18v4"/><path d="M5 5h13l2.5 2.5L18 10H5z"/>' +
      '<path d="M19 13H6l-2.5 2.5L6 18h13z"/>',
    todos: '<path d="M3 6l2 2 3.5-3.5M3 12l2 2 3.5-3.5M3 18l2 2 3.5-3.5"/><path d="M12 6.5h9M12 12.5h9M12 18.5h9"/>',
    projects: '<rect x="2.5" y="4" width="8" height="7" rx="1.5"/><rect x="13.5" y="4" width="8" height="7" rx="1.5"/>' +
      '<rect x="2.5" y="14" width="8" height="7" rx="1.5"/><path d="M13.5 17.5h8M17.5 13.5v8"/>',
    more: '<rect x="3" y="3" width="7" height="7" rx="2"/><rect x="14" y="3" width="7" height="7" rx="2"/>' +
      '<rect x="3" y="14" width="7" height="7" rx="2"/><rect x="14" y="14" width="7" height="7" rx="2"/>',
    history: '<path d="M3.5 12a8.5 8.5 0 1 0 2.5-6L3.5 8.5"/><path d="M3.5 4v4.5H8"/><path d="M12 7.5V12l3 2"/>',
    time: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.5 2"/>',
    about: '<circle cx="12" cy="12" r="9"/><path d="M12 11v5.5"/><path d="M12 7.5h.01" stroke-width="2.6"/>',
    help: '<circle cx="12" cy="12" r="9"/><path d="M9.5 9.5a2.6 2.6 0 0 1 5 .9c0 1.7-2.5 2.2-2.5 3.8"/>' +
      '<path d="M12 17.3h.01" stroke-width="2.6"/>',
    copy: '<rect x="8" y="8" width="13" height="13" rx="2"/><path d="M16 8V5a2 2 0 0 0-2-2H5a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h3"/>',
    page: '<path d="M14 3H6.5A1.5 1.5 0 0 0 5 4.5v15A1.5 1.5 0 0 0 6.5 21h11a1.5 1.5 0 0 0 1.5-1.5V8z"/>' +
      '<path d="M14 3v5h5"/>',
    folder: '<path d="M3 6.5A1.5 1.5 0 0 1 4.5 5H9l2 2.5h8.5A1.5 1.5 0 0 1 21 9v9.5a1.5 1.5 0 0 1-1.5 1.5h-15A1.5 ' +
      '1.5 0 0 1 3 18.5z"/>',
    chevron: '<path d="M6 9l6 6 6-6"/>'
  };
  HP.icon = function (name) {
    if (!ICONS[name]) return null;
    return HP.el("span", { "class": "icon icon-" + name, "aria-hidden": "true", html:
      '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" ' +
      'stroke-linejoin="round">' + ICONS[name] + "</svg>" });
  };

  HP.masthead = function (current) {
    if (document.querySelector && document.querySelector("header.masthead")) return;
    var holon = HP.holon();
    var chapterRun = HP.runs().filter(function (r) { return r.process === "plan-a-chapter"; }).slice(-1)[0];
    /* Overview comes straight after Home. Help follows, and never folds into More, so it is always there to find. */
    var links = [["index.html", "Home", false, "home"], ["overview.html", "Overview", false, "overview"],
                 ["about.html", "Help", false, "help"]];
    if (HP.subProjects().some(function (s) { return s.listed; })) links.push(["projects.html", "Sub-projects", false, "projects"]);
    /* A flow with others inside it: its overview comes first, in Home's place; Overview only once it is written. */
    if (HP.whole()) {
      links = links.filter(function (l) { return l[0] === "about.html"; });
      links.unshift(["glance.html", "At a glance", false, "home"]);
    }
    if (HP.runs().some(HP.guided)) links.push(["board.html", "Board", false, "board"]);
    links.push(["run.html", "Flows", false, "flows"]);
    if (chapterRun) links.push(["chapter-comparison.html", "Chapters", false, "chapters"]);
    links.push(["documents.html", "Documents", false, "documents"],
               ["conversations.html", "Conversations", false, "conversations"],
               ["decisions.html", "Decisions", false, "decisions"], ["todos.html", "To-dos", false, "todos"]);
    var standard = ["index.html", "glance.html", "overview.html", "board.html", "projects.html", "run.html", "chapter-comparison.html", "documents.html", "conversations.html",
                    "decisions.html", "todos.html", "activity.html", "time.html", "about.html", "records.html", "registry.html", "theme-preview.html"];
    var own = HP.ownPages().filter(function (page) {
      var name = (page.path || "").split("/").pop();
      return standard.indexOf(name) < 0;
    }).map(function (page) { return [page.path, page.title || "Project page", true, "page"]; });
    /* More: the standard History and Time, then, under their own heading, the pages made for this project. */
    var moreLinks = [["activity.html", "History", false, "history"], ["time.html", "Time", false, "time"]].concat(own);
    var currentName = (current || "").split("/").pop();
    function anchor(l) {
      var name = (l[0] || "").split("/").pop();
      var selected = name === currentName;
      return HP.el("a", { href: l[2] ? HP.fileHref(l[0]) : HP.pages + l[0],
        "class": selected ? "nav-current" : null, "aria-current": selected ? "page" : null }, [HP.icon(l[3]), HP.el("span", {}, l[1])]);
    }
    /* Every main link also has a copy at the top of More, hidden until the link itself doesn't fit. */
    var spares = links.map(function (l) { var a = anchor(l); a.hidden = true; return a; });
    var mainLinks = links.map(anchor);
    var summary = HP.el("summary", {}, [HP.icon("more"), HP.el("span", {}, "More"), HP.icon("chevron")]);
    var nav = HP.el("nav", { "class": "nav", "aria-label": "Project pages" }, mainLinks.concat([
      HP.el("details", { "class": "nav-more" }, [summary,
        HP.el("div", { "class": "nav-more-menu" }, spares.concat(moreLinks.slice(0, 2).map(anchor)).concat(own.length ?
          [HP.el("div", { "class": "nav-more-heading" }, "Made for this project")].concat(own.map(anchor)) : []))
      ])]));
    var header = HP.el("header", { "class": "masthead" }, [
      HP.el("a", { "class": "masthead-name", href: HP.pages + "index.html" }, [
        HP.el("span", { "class": "masthead-logo", "aria-hidden": "true" }),
        HP.el("span", { "class": "masthead-text" }, holon.name || "Project")]), nav]);
    document.body.insertBefore(header, document.body.firstChild);
    /* The menu keeps to one line, in steps as the window narrows: the project's name beside the menu; then
       the name small above it, so the menu has the whole width; then links move into More, from the right,
       keeping icons beside their labels; and when fewer than four would still show (a phone), each icon goes
       over a small label so more fit. Home and Help always stay. */
    function fit() {
      function over() { return nav.scrollWidth > nav.clientWidth + 1; }
      mainLinks.forEach(function (a, i) { a.hidden = false; spares[i].hidden = true; });
      header.classList.remove("masthead-stacked");
      nav.classList.remove("nav-compact");
      if (over()) header.classList.add("masthead-stacked");
      function fold() {
        mainLinks.forEach(function (a, i) { a.hidden = false; spares[i].hidden = true; });
        var shown = mainLinks.length;
        for (var i = mainLinks.length - 1; i > 0 && over(); i--) {
          if (links[i][0] === "about.html") continue;
          mainLinks[i].hidden = true; spares[i].hidden = false; shown--;
        }
        return shown;
      }
      /* Labels beside icons as long as four links still fit that way; fewer (a phone): the compact bar. */
      if (fold() < Math.min(4, mainLinks.length)) { nav.classList.add("nav-compact"); fold(); }
      var inMore = moreLinks.some(function (l) { return (l[0] || "").split("/").pop() === currentName; }) ||
        links.some(function (l, i) { return mainLinks[i].hidden && (l[0] || "").split("/").pop() === currentName; });
      summary.className = inMore ? "nav-current" : "";
    }
    fit();
    if (window.ResizeObserver) new ResizeObserver(fit).observe(header);
    else window.addEventListener("resize", fit);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(fit);
    frame(header);
    document.title = (document.title ? document.title + ": " : "") + (holon.name || "Project");
  };

  /* A button that copies some text (a prompt to paste to the assistant) and says so for a moment. */
  HP.copyButton = function (label, text, cls) {
    var b = HP.el("button", { "class": cls || "button", type: "button", title: "Copy: " + text }, [
      HP.el("span", {}, [HP.icon("copy"), " ", HP.el("span", {}, label)])]);
    var shown = b.querySelector("span span");
    b.addEventListener("click", function () {
      function copied() { shown.textContent = "Copied"; setTimeout(function () { shown.textContent = label; }, 1200); }
      if (navigator.clipboard && navigator.clipboard.writeText) return navigator.clipboard.writeText(text).then(copied, fallback);
      fallback();
      function fallback() {
        var t = HP.el("textarea", { style: "position:fixed;opacity:0" }, text);
        document.body.appendChild(t); t.select();
        try { if (document.execCommand("copy")) copied(); } catch (e) { /* nothing to copy with here */ }
        t.remove();
      }
    });
    return b;
  };

  /* The frame around every page: the page's own content moves into a panel that scrolls between the menu
     and the assistant's bar. Whatever the page adds to <body> later goes into the panel too. */
  function frame(header) {
    var body = document.body;
    if (!body.classList || body.classList.contains("framed")) return;
    var panel = HP.el("div", { "class": "frame-body" });
    function stays(n) {
      return n === header || n === panel || n.nodeName === "SCRIPT" || n.id === "hp-banner" || n.id === "hp-outside" ||
        (n.classList && n.classList.contains("dock"));
    }
    Array.prototype.slice.call(body.childNodes).forEach(function (n) { if (!stays(n)) panel.appendChild(n); });
    body.insertBefore(panel, header.nextSibling);
    body.appendChild(HP.dock());
    body.classList.add("framed");
    if (window.MutationObserver) new MutationObserver(function (changes) {
      changes.forEach(function (c) {
        Array.prototype.forEach.call(c.addedNodes, function (n) {
          if (n.nodeType === 1 && !stays(n) && n.nodeName !== "TEXTAREA") panel.appendChild(n);
        });
      });
    }).observe(body, { childList: true });
  }

  /* The assistant's bar at the bottom of every page: the one thing that stands out, and questions to ask,
     copied on a click. */
  HP.dock = function () {
    var suggestions = HP.suggest(), me = HP.me(), mine = me ? HP.waiting(me) : [];
    var open = HP.whole() ? HP.questions().filter(function (q) { return q.state === "open" && q.asked === me; }).length : 0;
    var lead = open ? "You have " + open + (open === 1 ? " open question." : " open questions.") : suggestions.length ? suggestions[0].text : mine.length ?
      "You have " + mine.length + (mine.length === 1 ? " part" : " parts") + " to give." : "Nothing stands out right now.";
    return HP.el("footer", { "class": "dock", "aria-label": "Ask the assistant" }, [
      HP.el("p", { "class": "dock-say" }, [HP.el("strong", {}, lead),
        HP.el("span", { "class": "muted" }, " Ask the assistant in your session. A click copies the question.")]),
      HP.el("div", { "class": "ask" }, ["What's waiting on me?", "What should we do next?", "Wrap up"].map(function (q) {
        return HP.copyButton(q, q);
      }))
    ]);
  };

  HP.param = function (name) {
    var m = new RegExp("[?&]" + name + "=([^&#]*)").exec(HP.search());
    return m ? decodeURIComponent(m[1].replace(/\+/g, " ")) : null;
  };

  /* A page that asks for it with <body data-masthead> gets the standard menu without any code of its own. */
  function autoMenu() {
    var body = document.body;
    if (!body || !body.hasAttribute || !body.hasAttribute("data-masthead")) return;
    var current = body.getAttribute("data-masthead") || (bundle ? bundle.page : window.location.pathname.split("/").pop()) ||
      "index.html";
    HP.masthead(current);
  }
  if (typeof document.addEventListener === "function") {
    document.addEventListener("DOMContentLoaded", function () {
      if (!started && document.body.hasAttribute("data-masthead")) HP.load(function () {});
    });
  }

  window.HP = HP;
})();

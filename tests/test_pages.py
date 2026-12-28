"""Static checks on the standard pages: they must open by double-click and stay within the theme."""

import json
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests.support import PLUGIN
from holonlib import check

PAGES = PLUGIN / "pages"
EXPECTED = {"theme-preview.html", "index.html", "activity.html", "run.html", "documents.html", "about.html",
            "chapter-comparison.html", "records.html", "conversations.html", "decisions.html", "todos.html",
            "time.html", "projects.html", "overview.html", "board.html", "glance.html"}
# Words people see: a run is a "process", an artifact a "document" (the data keeps run and artifact).
INTERNAL_WORDS = re.compile(r"\b(runs?|artifacts?|registry)\b", re.I)
STRING = re.compile(r'"((?:[^"\\\n]|\\.)*)"')
TEXT = re.compile(r">([^<>]+)<")
CLASS_ATTR = re.compile(r"""class(?:Name)?["']?\s*[:=]\s*["']([^"']+)["']""")


def page_files():
    return sorted(PAGES.glob("*.html"))


def visible_text(path):
    """Text a person can read: HTML text between tags, and JS strings that look like words, not paths or keys."""
    text = path.read_text(encoding="utf-8")
    script = "\n".join(re.findall(r"<script>(.*?)</script>", text, re.S)) if path.suffix == ".html" else text
    markup = re.sub(r"<script>.*?</script>", "", text, flags=re.S) if path.suffix == ".html" else ""
    found = [s.strip() for s in TEXT.findall(markup) if s.strip()]
    for s in STRING.findall(script):
        if re.search(r"[./#?=_]|^[a-z-]+$", s) and " " not in s:
            continue
        found.append(s)
    return found


def classes_used():
    used = set()
    for path in page_files() + [PAGES / "holon-pages.js"]:
        for group in CLASS_ATTR.findall(path.read_text(encoding="utf-8")):
            used.update(c for c in group.split() if not c.startswith("{") and not c.endswith("-"))
    return used


class PagesTest(unittest.TestCase):
    def test_expected_pages_exist(self):
        names = {p.name for p in page_files()}
        self.assertLessEqual(EXPECTED, names, sorted(EXPECTED - names))

    def test_menu_uses_plain_names(self):
        js = (PAGES / "holon-pages.js").read_text(encoding="utf-8")
        labels = re.findall(r'\["[a-z-]+\.html", "([^"]+)"(?:, (?:false|true), "[a-z-]+")?\]', js)
        self.assertEqual(labels, ["Home", "Overview", "Help", "Sub-projects", "At a glance", "Board", "Flows", "Chapters", "Documents", "Conversations", "Decisions",
                                  "To-dos", "History", "Time"])

    def test_overview_shows_six_sections_in_order(self):
        # #75: the Overview page shows the project's six sections, in this order, and says when one is empty.
        text = (PAGES / "overview.html").read_text(encoding="utf-8")
        names = ["Vision", "Values", "Goals", "People", "Customers", "How we communicate"]
        listed = re.search(r"var SECTIONS = \[(.*?)\];", text, re.S)
        self.assertIsNotNone(listed, "overview.html lists its sections in var SECTIONS")
        self.assertEqual(re.findall(r'"([^"]+)"', listed.group(1)), names)
        self.assertIn("Not written yet", text)
        self.assertIn("Ask the assistant to fill in the overview.", text)

    def test_overview_draws_people_from_records(self):
        text = (PAGES / "overview.html").read_text(encoding="utf-8")
        self.assertIn("HP.people()", text)
        # People is never taken from the document: the page skips a People heading in the text.
        self.assertRegex(text, r'name === "People"')

    def test_overview_finds_its_document_by_file(self):
        text = (PAGES / "overview.html").read_text(encoding="utf-8")
        self.assertIn("overview.md", text)
        self.assertIn("HP.docFiles(", text)
        self.assertNotRegex(text, r'\.title\s*===\s*"Overview"')

    @unittest.skipUnless(shutil.which("node"), "needs node")
    def test_overview_heading_with_nothing_under_it_is_not_written(self):
        # #75 review: the formatted text has line breaks between blocks; a heading followed only by one is empty.
        text = (PAGES / "overview.html").read_text(encoding="utf-8")
        found = re.search(r"\n  function splitParts\(nodes\) \{\n.*?\n  \}\n", text, re.S)
        self.assertIsNotNone(found, "overview.html splits its text with splitParts(nodes)")
        nodes = [{"nodeName": "H2", "nodeType": 1, "textContent": "Values"}, {"nodeName": "#text", "nodeType": 3, "textContent": "\n"},
                 {"nodeName": "H2", "nodeType": 1, "textContent": "Goals"}, {"nodeName": "#text", "nodeType": 3, "textContent": "\n"},
                 {"nodeName": "OL", "nodeType": 1, "textContent": "Run four markets"}]
        script = (found.group(0) + "function key(t){return String(t||'').trim().toLowerCase();}"
                  "const r=splitParts(" + json.dumps(nodes) + ");"
                  "console.log(JSON.stringify(r.order.map(k=>[k,r.parts[k].nodes.length])))")
        out = json.loads(subprocess.run(["node", "-e", script], capture_output=True, text=True, check=True).stdout)
        self.assertEqual(out, [["values", 0], ["goals", 1]])

    def test_each_page_is_headed_by_its_menu_name(self):
        js = (PAGES / "holon-pages.js").read_text(encoding="utf-8")
        for page, label in re.findall(r'\["([a-z-]+\.html)", "([^"]+)"(?:, (?:false|true), "[a-z-]+")?\]', js):
            text = (PAGES / page).read_text(encoding="utf-8")
            if "<h1>" not in text:
                continue  # drawn from data (Home, a process, a chapter)
            self.assertIn(f"<title>{label}</title>", text, page)
            self.assertIn(f"<h1>{label}</h1>", text, page)

    def test_people_see_process_and_document_not_run_and_artifact(self):
        for path in page_files() + [PAGES / "holon-pages.js"]:
            for s in visible_text(path):
                self.assertNotRegex(s, INTERNAL_WORDS, f"{path.name}: {s!r}")

    def test_old_registry_link_leads_to_about(self):
        text = (PAGES / "registry.html").read_text(encoding="utf-8")
        self.assertIn('http-equiv="refresh"', text)
        self.assertIn("about.html", text)

    def test_about_lists_skills_and_processes(self):
        text = (PAGES / "about.html").read_text(encoding="utf-8")
        for kind in ('"skill"', '"process"', '"type"'):
            self.assertIn(kind, text)

    def test_documents_page_lists_documents_only(self):
        text = (PAGES / "documents.html").read_text(encoding="utf-8")
        self.assertIn("HP.documents()", text)
        self.assertNotIn("HP.artifacts()", text)
        self.assertIn("records.html", text)
        self.assertIn("What is this for?", text)

    def test_records_page_keeps_the_other_records(self):
        text = (PAGES / "records.html").read_text(encoding="utf-8")
        self.assertIn("HP.artifacts()", text)
        self.assertIn("HP.isDocument", text)  # to leave the documents out
        self.assertIn("<h1>Records</h1>", text)

    def test_process_page_shows_its_documents(self):
        self.assertIn("HP.roleVerb", (PAGES / "run.html").read_text(encoding="utf-8"))

    def test_documents_page_reads_text_readers_and_file_objects(self):
        text = (PAGES / "documents.html").read_text(encoding="utf-8")
        self.assertIn("[].concat(d.readers", text)
        self.assertIn("HP.docHref(d)", text)

    def test_process_page_calls_its_records_records(self):
        text = (PAGES / "run.html").read_text(encoding="utf-8")
        self.assertNotIn('"Other documents"', text)
        self.assertIn('"Other records"', text)
        self.assertIn("(step.name || step.id)", text)

    def test_about_links_to_records(self):
        self.assertIn("records.html", (PAGES / "about.html").read_text(encoding="utf-8"))

    def test_a_document_links_to_its_file_first(self):
        js = (PAGES / "holon-pages.js").read_text(encoding="utf-8")
        href = js[js.index("HP.href = function"):js.index("HP.link = function")]
        self.assertIn("HP.isDocument(rec)", href)

    def test_helpers_for_documents(self):
        js = (PAGES / "holon-pages.js").read_text(encoding="utf-8")
        for name in ("HP.documents = ", "HP.isDocument = ", "HP.roleVerb = "):
            self.assertIn(name, js)
        for verb in ("started in", "drafted in", "reviewed in", "revised in", "used in", "made in"):
            self.assertIn(verb, js)

    def test_open_by_double_click(self):
        for path in page_files() + [PAGES / "holon-pages.js"]:
            text = path.read_text(encoding="utf-8")
            for banned in ('type="module"', "import ", "fetch(", "XMLHttpRequest"):
                self.assertNotIn(banned, text, f"{path.name} uses {banned}")

    def test_pages_use_theme_and_library(self):
        for path in page_files():
            text = path.read_text(encoding="utf-8")
            self.assertIn('href="theme.css"', text, path.name)
            self.assertIn('src="holon-pages.js"', text, path.name)
            self.assertIn('<meta name="viewport"', text, path.name)
            self.assertIn('<meta name="generator" content="imagineering">', text, path.name)

    def test_pages_say_how_to_open_them_when_shown_outside_their_folder(self):
        # An app's file preview or built-in browser shows a page without the files beside it: the page must
        # say to open it in a browser from the folder, not stay empty or blame the data.
        for path in page_files() + [PLUGIN / "project" / "page-template.html"]:
            text = path.read_text(encoding="utf-8")
            tag = re.search(r'<script src="holon-pages\.js"[^>]*>', text).group(0)
            self.assertIn("onerror=", tag, path.name)
            self.assertIn("Dashboard.html", tag, path.name)
        js = (PAGES / "holon-pages.js").read_text(encoding="utf-8")
        self.assertIn('location.protocol !== "file:"', js)
        self.assertIn("can't read the project's files from here", js)

    def test_dashboard_tells_unbuilt_pages_from_a_preview(self):
        text = (PLUGIN / "project" / "Dashboard.html").read_text(encoding="utf-8")
        body = re.sub(r"<script>.*?</script>", "", text, flags=re.S)
        # Without any script (some app previews run none, or show hidden text), what shows is the advice
        # to open it in a browser, and no link that can't work there.
        self.assertIn("Open this page in your web browser", body)
        self.assertNotIn("<a ", body)
        self.assertNotRegex(body, r"<[^>!]* hidden[ >]")
        self.assertNotIn("http-equiv=\"refresh\"", body)
        self.assertNotIn("haven't been built", body)
        # From disk, the script still says when the pages aren't built.
        self.assertIn('location.protocol !== "file:"', text)
        self.assertIn("haven't been built", text)

    def test_masthead_has_a_logo_slot_the_theme_fills(self):
        js = (PAGES / "holon-pages.js").read_text(encoding="utf-8")
        self.assertRegex(js, r'HP\.el\("span", \{ "class": "masthead-logo", "aria-hidden": "true" \}\)')
        theme = (PLUGIN / "default-theme.css").read_text(encoding="utf-8")
        self.assertRegex(theme, r"\.masthead-logo \{[^}]*display: none")
        skill = (PLUGIN / "skills" / "create-theme" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn(".masthead-logo", skill)
        self.assertNotIn("give `.masthead-name` a background image", skill)

    def test_classes_are_documented_and_themed(self):
        documented = set(re.findall(r"`\.([a-z][a-z0-9-]*)`", (PAGES / "CLASSES.md").read_text(encoding="utf-8")))
        theme = (PLUGIN / "default-theme.css").read_text(encoding="utf-8")
        for name in sorted(classes_used()):
            self.assertIn(name, documented, f".{name} is used but not in CLASSES.md")
        for name in sorted(documented):
            self.assertRegex(theme, rf"\.{re.escape(name)}\b", f".{name} is not styled by default-theme.css")

    def test_links_from_data_go_through_the_safe_helpers(self):
        for path in page_files():
            text = path.read_text(encoding="utf-8")
            self.assertNotRegex(text, r"href:\s*(src\.|HP\.base\s*\+|path\b|f\.|url\b)", path.name)

    def run_hp(self, expression):
        script = (
            "const vm=require('vm'),fs=require('fs');const ctx={window:{},document:{}};"
            f"vm.runInNewContext(fs.readFileSync({json.dumps(str(PAGES / 'holon-pages.js'))},'utf8'),ctx);"
            "const HP=ctx.window.HP;console.log(JSON.stringify(" + expression + "))")
        return json.loads(subprocess.run(["node", "-e", script], capture_output=True, text=True, check=True).stdout)

    @unittest.skipUnless(shutil.which("node"), "needs node")
    def test_a_session_link_is_only_ever_a_session(self):
        self.assertEqual(self.run_hp('[HP.sessionHref({stand:{session:"local_1-a"}}),HP.sessionHref({stand:{session:"x/../y?z"}}),'
                                     'HP.sessionHref({})]'), ["claude://claude.ai/epitaxy/local_1-a", None, None])

    @unittest.skipUnless(shutil.which("node"), "needs node")
    def test_pages_anywhere_in_the_repo_find_the_data_and_the_menu(self):
        def where(src):
            script = (
                "const vm=require('vm'),fs=require('fs');"
                "const ctx={window:{},document:{currentScript:" + ("null" if src is None else
                "{getAttribute:()=>" + json.dumps(src) + "}") + "}};"
                f"vm.runInNewContext(fs.readFileSync({json.dumps(str(PAGES / 'holon-pages.js'))},'utf8'),ctx);"
                "const HP=ctx.window.HP;ctx.window.HOLON.data('runs',[{id:'demo:run/a'}]);"
                "console.log(JSON.stringify([HP.base,HP.pages,HP.href('demo:run/a')]))")
            return json.loads(subprocess.run(["node", "-e", script], capture_output=True, text=True,
                                             check=True).stdout)
        self.assertEqual(where(None), ["../../", "", "run.html?id=demo%3Arun%2Fa"])
        self.assertEqual(where("holon-pages.js"), ["../../", "", "run.html?id=demo%3Arun%2Fa"])
        self.assertEqual(where("../.imagineering/viewer/holon-pages.js"),
                         ["../.imagineering/viewer/../../", "../.imagineering/viewer/",
                          "../.imagineering/viewer/run.html?id=demo%3Arun%2Fa"])

    def test_todos_have_their_own_page_and_are_not_mixed_into_records(self):
        js = (PAGES / "holon-pages.js").read_text(encoding="utf-8")
        self.assertIn('"to-do": "todos.html"', js)
        records = (PAGES / "records.html").read_text(encoding="utf-8")
        self.assertIn("!HP.PAGE_OF_TYPE[d.type]", records)
        self.assertIn('"todos.html"]', (PAGES / "index.html").read_text(encoding="utf-8"))
        todos = (PAGES / "todos.html").read_text(encoding="utf-8")
        for part in ('HP.artifacts("to-do")', 'HP.masthead("todos.html")', 'id="owner"', "Overdue"):
            self.assertIn(part, todos)

    def test_menu_draws_itself_on_pages_that_ask(self):
        js = (PAGES / "holon-pages.js").read_text(encoding="utf-8")
        self.assertIn("data-masthead", js)
        self.assertIn('[".imagineering/pages.js", "own-pages", true]', js)

    def test_project_pages_are_kept_under_more(self):
        js = (PAGES / "holon-pages.js").read_text(encoding="utf-8")
        self.assertIn('HP.ownPages().filter', js)
        self.assertIn('"nav-more"', js)
        self.assertIn('"More"', js)

    def test_page_template_follows_the_rules(self):
        text = (PLUGIN / "project" / "page-template.html").read_text(encoding="utf-8")
        for needed in ('href="theme.css"', 'src="holon-pages.js"', "<body data-masthead>", 'class="page"',
                       '<meta name="viewport"'):
            self.assertIn(needed, text)
        for banned in ('type="module"', "import ", "fetch(", "XMLHttpRequest"):
            self.assertNotIn(banned, text)

    def test_home_and_about_link_the_projects_own_pages(self):
        for page in ("index.html", "about.html"):
            self.assertIn("HP.ownPages()", (PAGES / page).read_text(encoding="utf-8"), page)

    @unittest.skipUnless(shutil.which("node"), "needs node")
    def test_folder_tree_nests_and_counts(self):
        tree = self.run_hp(
            "(function(){const t=HP.folderTree([{id:'a',folder:'/'},{id:'b',folder:'Plans/2027'},"
            "{id:'c',folder:'/Plans'},{id:'d'},{id:'e',folder:'Plans/2027/'}]);"
            "return {top:t.docs.map(d=>d.id),count:t.count,plans:t.folders.Plans.count,"
            "plansDocs:t.folders.Plans.docs.map(d=>d.id),y:t.folders.Plans.folders['2027'].docs.map(d=>d.id)}})()")
        self.assertEqual(tree, {"top": ["a", "d"], "count": 5, "plans": 3, "plansDocs": ["c"], "y": ["b", "e"]})

    @unittest.skipUnless(shutil.which("node"), "needs node")
    def test_a_document_outside_any_process_links_to_its_file(self):
        out = self.run_hp(
            "[HP.docHref({files:[{path:'https://example.org/doc',title:'Open'}]}),HP.docHref({files:['notes/a.md']}),"
            "HP.docHref({files:[{path:'javascript:x'}]}),HP.docHref({})]")
        self.assertEqual(out, ["https://example.org/doc", "../../notes/a.md", None, None])

    @unittest.skipUnless(shutil.which("node"), "needs node")
    def test_a_document_sits_in_the_folder_of_the_file_it_opens(self):
        out = self.run_hp(
            "[HP.docFolder({files:['chapter3/a.pdf','Documents/Sources/a.md']}),"
            "HP.docFolder({files:['x/a.md','Research/bm/index.html']}),"
            "HP.docFolder({files:['Transcripts/fathom/']}),HP.docFolder({files:['top.md']}),"
            "HP.docFolder({files:[{path:'a/./b/../c/n.pdf'}]}),"
            "HP.docFolder({files:['https://example.org/d']}),HP.docFolder({})]")
        self.assertEqual(out, ["Documents/Sources", "Research/bm", "Transcripts", "", "a/c", None, None])

    def test_documents_page_is_one_line_a_document_with_details_beside(self):
        text = (PAGES / "documents.html").read_text(encoding="utf-8")
        for needed in ("HP.docFolder(d)", '"doc-info"', 'class="details"', "Not filed yet", "Needs an owner (",
                       '"Escape"', '"aria-expanded"'):
            self.assertIn(needed, text)
        row = text[text.index("function docRow"):text.index("function details")]
        # The purpose, the flows and the missing owner live in the details, not on the line.
        for kept_off in ("d.purpose", "processes(d)", "Who owns this?"):
            self.assertNotIn(kept_off, row)

    def test_documents_page_has_search_and_tree(self):
        text = (PAGES / "documents.html").read_text(encoding="utf-8")
        self.assertIn('type="search"', text)
        self.assertIn("HP.folderTree(", text)

    @unittest.skipUnless(shutil.which("node"), "needs node")
    def test_a_flow_says_where_it_is_what_holds_it_and_what_to_ask_for(self):
        steps = [{"id": "draft", "name": "Drafted", "job": "Draft it"},
                 {"id": "agree", "name": "Agreed", "job": "Go through it", "done_when": "Someone said yes"},
                 {"id": "live", "name": "Live", "job": "Review it", "stays": True}]

        def flow(name, at, **more):
            ids = [s["id"] for s in steps]
            return dict({"id": "d:run/" + name, "title": name.upper(), "process": "life", "band": "waiting", "step": at,
                         "steps": [{"id": s["id"], "name": s["name"], "band": "finished" if i < ids.index(at) else "waiting"}
                                   for i, s in enumerate(steps)]}, **more)
        runs = [flow("a", "agree", links=[{"kind": "waits-for", "to": "d:run/b", "step": "agree"},
                                          {"kind": "hands-to", "to": "d:run/c", "what": "a need"}]),
                flow("b", "agree", parent="d:run/a"), flow("c", "live", parent="d:run/b")]
        question = {"id": "d:question/q", "type": "question", "title": "Why?", "state": "open", "holds": True,
                    "runs": [{"run": "d:run/a", "step": "agree"}]}
        store = {"holon": [{"short": "d", "types": ["question"]}], "runs": runs, "artifacts/question": [question],
                 "catalogue": [{"kind": "process", "id": "life", "name": "A life", "names": "reached", "steps": steps}]}
        out = self.run_hp("(()=>{const s=" + json.dumps(store) + ";for(const k in s)ctx.window.HOLON.data(k,s[k]);"
                          "const g=i=>HP.get('d:run/'+i);return [HP.where(g('a')).text,HP.where(g('c')).text,"
                          "HP.heldBy(g('a')).map(x=>x.id),HP.above(g('c')).map(x=>x.id),"
                          "HP.lines(g('c')).map(l=>[l.kind,l.what,l.out]),HP.brief(g('a'))]})()")
        self.assertEqual(out[:5], ["Drafted, next: agreed", "Live", ["d:run/b", "d:question/q"], ["d:run/a", "d:run/b"],
                                   [["hands-to", "a need", False]]])
        for part in ("It is at: Drafted. Next: Agreed.", "Someone said yes", "- Why?", "give d:run/a agree"):
            self.assertIn(part, out[5])

    @unittest.skipUnless(shutil.which("node"), "needs node")
    def test_safe_links(self):
        script = (
            "const vm=require('vm'),fs=require('fs');const ctx={window:{},document:{}};"
            f"vm.runInNewContext(fs.readFileSync({json.dumps(str(PAGES / 'holon-pages.js'))},'utf8'),ctx);"
            "const HP=ctx.window.HP;console.log(JSON.stringify(["
            "HP.safeHref('javascript:alert(1)'),HP.safeHref(' JavaScript:x'),HP.safeHref('data:text/html,x'),"
            "HP.safeHref('https://example.org/a'),HP.safeHref('run.html#x'),"
            "HP.sourceHref({path:'synthesis/phases.md'}),HP.sourceHref({url:'javascript:x',path:'a.md'}),"
            "HP.sourceHref({url:'https://example.org/b'}),HP.fileHref('docs/x.pdf')]))")
        out = subprocess.run(["node", "-e", script], capture_output=True, text=True, check=True).stdout
        self.assertEqual(json.loads(out), [None, None, None, "https://example.org/a", "run.html#x",
                                           "../../synthesis/phases.md", None, "https://example.org/b", "../../docs/x.pdf"])

    def test_decisions_page_is_a_log_newest_first(self):
        text = (PAGES / "decisions.html").read_text(encoding="utf-8")
        self.assertIn('HP.artifacts("decision")', text)
        self.assertIn("d.decided_on || d.created", text)  # newest decided_on first, else when recorded
        for field in ("d.replaces", "replacedBy[d.id]", "d.source", "d.by", '"superseded"', '"proposed"'):
            self.assertIn(field, text)

    def test_conversations_sort_by_the_day_the_meeting_was_held(self):
        text = (PAGES / "conversations.html").read_text(encoding="utf-8")
        self.assertIn("HP.heldOn(b).localeCompare(HP.heldOn(a))", text)
        self.assertIn('" · held "', text)

    @unittest.skipUnless(shutil.which("node"), "needs node")
    def test_meeting_date_and_links_to_records_no_flow_made(self):
        out = self.run_hp(
            "(function(){ctx.window.HOLON.data('artifacts/decision',[{id:'demo:decision/a',type:'decision',runs:[]}]);"
            "ctx.window.HOLON.data('artifacts/meeting-notes',[{id:'demo:meeting-notes/n',type:'meeting-notes'}]);"
            "return [HP.heldOn({held_on:'2026-11-29',created:'2026-12-07'}),HP.heldOn({created:'2026-12-07T10:00'}),"
            "HP.href('demo:decision/a'),HP.href('demo:meeting-notes/n')]})()")
        self.assertEqual(out, ["2026-11-29", "2026-12-07", "decisions.html#demo%3Adecision%2Fa",
                               "conversations.html#demo%3Ameeting-notes%2Fn"])

    @unittest.skipUnless(shutil.which("node"), "needs node")
    def test_same_person_on_the_page_matches_the_command_line(self):
        out = self.run_hp(
            "(function(){const me={id:'vladimir-dolejs',name:'Vladimír Dolejš',github:'Vlad-A'};"
            "const id=p=>{const f=HP.samePerson(p,me);return f?f.id:null};"
            "return [id([{id:'v',name:'V',github:'vlad-a'}]),id([{id:'x',name:'Vladimir  Dolejs'}]),"
            "id([{id:'x',name:'Someone'}]),id([{id:'a',name:'Vladimir Dolejs'},{id:'b',name:'vladimír dolejš'}]),"
            "(HP.samePerson([{id:'h',name:'\u05e9\u05dc\u05d5\u05dd'}],{name:'\u05e9\u05c1\u05b8\u05dc\u05d5\u05b9\u05dd'})||{}).id]})()")
        self.assertEqual(out, ["v", "x", None, None, "h"])
        from holonlib import subprojects  # the command line folds the same Hebrew points away
        self.assertEqual(subprojects.same_person([{"id": "h", "name": "\u05e9\u05dc\u05d5\u05dd"}],
                                                 {"name": "\u05e9\u05c1\u05b8\u05dc\u05d5\u05b9\u05dd"})["id"], "h")

    @unittest.skipUnless(shutil.which("node"), "needs node")
    def test_what_waits_on_you_in_sub_projects(self):
        def sub_waiting(here=True, me="'vd'"):
            return self.run_hp(
                "(function(){ctx.window.HOLON.data('people',[{id:'vd',name:'Vladimír Dolejš',github:'Vlad-A'},"
                "{id:'zoe',name:'Zoe'}]);"
                "ctx.window.HOLON.data('sub-projects',[{about:true,source:'record',checked:'2026-12-18T10:00:00+00:00'},"
                "{name:'Fund',path:'Fund',listed:true,here:" + ("true" if here else "false") + ","
                "imagineering:{people:[{id:'v',name:'V',github:'vlad-a'}],waiting:["
                "{person:'v',run_title:'Q',step_name:'Draft',asked:'the questions',due:'2000-01-01'},"
                "{person:'other',run_title:'R',step_name:'Answer',asked:'answers'}]}}]);"
                "return HP.subWaiting(" + me + ").map(w=>[w.sub.name,w.item.run_title,w.overdue])})()")
        self.assertEqual(sub_waiting(), [["Fund", "Q", True]])
        self.assertEqual(sub_waiting(here=False), [])
        self.assertEqual(sub_waiting(me="null"), [])
        self.assertEqual(sub_waiting(me="'zoe'"), [])

    def test_home_and_sub_projects_page_draw_what_waits_in_sub_projects(self):
        index = (PAGES / "index.html").read_text(encoding="utf-8")
        self.assertIn("HP.subWaiting(", index)
        self.assertIn("In sub-projects", index)
        self.assertIn("Sub-projects last looked at", index)
        projects = (PAGES / "projects.html").read_text(encoding="utf-8")
        self.assertIn("HP.subWaiting(", projects)
        self.assertIn("waiting on you", projects)

    def test_sample_project_passes_check(self):
        from tests import make_sample

        with tempfile.TemporaryDirectory() as folder:
            out = make_sample.build(Path(folder) / "sample")
            self.assertEqual(check.check(out), [])
            self.assertTrue((out / ".imagineering" / "viewer" / "holon-pages.js").exists())


if __name__ == "__main__":
    unittest.main()

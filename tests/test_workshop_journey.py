"""A dry run of a workshop journey, end to end, on a sample project: State of the Nation from the questions to
an approved workshop page, the way the skills tell an assistant to do it. Text edits to the skills alone failed
twice (Emet's workshop on 15 December 2026, The Coherence Company's preparation on 16 December): this runs the
journey, so a skill, template or check that drifts apart from the others fails here.
"""

import html
import json
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests.support import PLUGIN, ProjectCase, cli

from holonlib import catalogue, publish, workshopready

RUN = "demo:run/state-of-the-nation-2026"
WORKSHOP = "demo:workshop/state-of-the-nation-2026-workshop"


def template_questions():
    """The five questions of the journey's questions template, filled for a sample year."""
    text = (PLUGIN / "processes" / "state-of-the-nation" / "templates" / "questions.md").read_text(encoding="utf-8")
    found = [line[3:].strip() for line in text.splitlines() if line[:3] in {f"{n}. " for n in range(1, 6)}]
    filled = [q.replace("[next year]", "2027").replace("[year]", "2026").replace("[project]", "Demo") for q in found]
    return [{"id": f"q{n}", "text": q} for n, q in enumerate(filled, 1)]


def fill(text, questions=()):
    """What an assistant does to a template: every {{...}} filled in, questions word for word."""
    for n, q in enumerate(questions, 1):
        text = text.replace(f"{{{{Question {n}, word for word from the questionnaire}}}}", html.escape(q["text"], quote=False))
    return re.sub(r"\{\{[^{}\n]*\}\}", "Filled in plain words", text)


class StateOfTheNationWorkshopDryRun(ProjectCase, unittest.TestCase):
    def setUp(self):
        self.make_project()
        shutil.copy(PLUGIN / "catalogue.js", self.root / ".imagineering" / "catalogue.js")
        (self.root / "Documents").mkdir(exist_ok=True)
        self.ok("documents-folder", "--set", "Documents", "--why", "where the project keeps its documents")
        # The theme sync gives every project (the default one, until create-theme makes the project's own).
        theme = self.root / ".imagineering" / "viewer" / "theme.css"
        theme.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(PLUGIN / "default-theme.css", theme)

    def tearDown(self):
        self.drop_project()

    def ok(self, *args, who="victor"):
        code, out, err = cli(self.root, *args, who=who)
        self.assertEqual(code, 0, out + err)
        return out.strip()

    def ready(self, command="sotn-ready"):
        return cli(self.root, command, RUN)

    def test_the_journey_from_answers_to_an_approved_workshop_page(self):
        # Start the flow, as start-run does.
        self.ok("start-run", "state-of-the-nation", "--title", "State of the Nation 2026", "--participants",
                "ana,ben", "--why", "our year")
        folder = self.ok("documents-folder", "--run", RUN, "--make")
        self.assertEqual(folder, "Documents/state-of-the-nation-2026")

        # 1. The questions, recorded word for word from the template; the invitation goes out.
        questions = template_questions()
        self.assertEqual(len(questions), 5)
        self.ok("add", "artifact", "--type", "questionnaire", "--title", "Our year, and where we're heading",
                "--run", RUN, "--step", "invite-and-prepare", "--set", f"questions={json.dumps(questions)}",
                "--why", "the five questions")
        self.ok("give", RUN, "invite-and-prepare", "--artifact", "demo:questionnaire/our-year-and-where-we-re-heading",
                "--why", "invitation sent")

        # 2. Everyone answers.
        for who in ("ana", "ben"):
            answers = json.dumps([{"question": q["id"], "text": f"{who.title()} on {q['id']}: we built it together."}
                                  for q in questions])
            self.ok("add", "artifact", "--type", "response", "--title", f"{who} answers", "--run", RUN, "--step",
                    "reflect", "--set", f"by={who}", "--set", f"answers={answers}", "--why", "answered", who=who)
            self.ok("give", RUN, "reflect", "--artifact", f"demo:response/{who}-answers", "--why", "answered", who=who)

        # 3. The theme map and report v1, from the templates.
        (self.root / folder / "theme-map.md").write_text(
            "| Theme | Who | How strongly | Best line | Against | Kind |\n|---|---|---|---|---|---|\n"
            "| A repair studio | record (team meeting, 3 Mar) | wish | — | none | emerging |\n"
            "| Regional networks | Ana; Ben | conviction | — | none | shared |\n", encoding="utf-8")
        self.ok("template", "state-of-the-nation/report.html", str(self.root / folder))
        self.ok("template", "state-of-the-nation/report-print.css", str(self.root / folder))
        report = self.root / folder / "report.html"
        report.write_text(fill(report.read_text(encoding="utf-8")), encoding="utf-8")
        self.ok("add", "artifact", "--type", "document", "--title", "State of the Nation 2026", "--run", RUN,
                "--step", "draft-report", "--set", 'readers=["public"]', "--set",
                f'files=["{folder}/report.html","{folder}/report-print.css"]', "--why", "v1")
        self.ok("give", RUN, "draft-report", "--artifact", "demo:document/state-of-the-nation-2026", "--why", "checked")
        self.assert_renders_with_the_theme(report)

        # Report v1 alone is not ready: there is no workshop without a prepared page.
        code, out, _ = self.ready()
        self.assertEqual(code, 1, out)
        self.assertIn("PASS  report", out)
        self.assertIn("TODO  workshop page", out)
        self.assertIn("Prepare the workshop with plan-workshop", out)

        # 4. plan-workshop: the page from the journey's kind, copied with holon template, recorded on the step.
        kind = self.ok("template", "state-of-the-nation/workshop-kind.md")
        self.assertIn("state-of-the-nation/workshop.html", kind)
        self.ok("template", "state-of-the-nation/workshop.html", str(self.root / folder / "workshop.html"))
        page = self.root / folder / "workshop.html"
        for name in ("workshop.css", "workshop-live.js"):  # what holon sync puts in the viewer
            shutil.copy(PLUGIN / "pages" / name, self.root / ".imagineering" / "viewer" / name)
        self.ok("add", "artifact", "--type", "workshop", "--title", "State of the Nation 2026 workshop", "--run", RUN,
                "--step", "workshop", "--set", f'files=["{folder}/workshop.html"]', "--why", "workshop planned with victor")

        code, out, _ = self.ready("workshop-ready")
        self.assertEqual(code, 1)
        self.assertIn("TODO  filled", out)
        self.assertIn("TODO  questions", out)  # still the template's placeholders

        # A page with its own wording of a question is caught.
        reworded = [dict(q) for q in questions]
        reworded[1]["text"] = "What is next for us?"
        page.write_text(fill(page.read_text(encoding="utf-8"), reworded), encoding="utf-8")
        code, out, _ = self.ready("workshop-ready")
        self.assertIn("not on the page word for word: q2", out)

        # Filled from the record, word for word.
        self.ok("template", "state-of-the-nation/workshop.html", str(self.root / folder / "workshop-2.html"))
        fresh = self.root / folder / "workshop-2.html"
        page.write_text(fill(fresh.read_text(encoding="utf-8"), questions), encoding="utf-8")
        fresh.unlink()
        code, out, _ = self.ready("workshop-ready")
        self.assertEqual(code, 1, out)
        for name in ("page", "filled", "questions", "theme", "slides", "review", "live"):
            self.assertIn(f"PASS  {name}", out)
        self.assertIn("5 question slides, each with a Said today slot per person; every step on 6 slides", out)
        self.assertIn("TODO  approved", out)
        self.assertIn("no workshop without it", out)
        self.assert_renders_with_the_theme(page)
        self.assert_held_live_in_claude(page)

        # A question slide without a Said today slot, or with the facilitator's round cards on screen, is caught.
        good = page.read_text(encoding="utf-8")
        page.write_text(good.replace('<div class="ws-said" data-said="Filled in plain words"></div>', "", 1),
                        encoding="utf-8")
        code, out, _ = self.ready("workshop-ready")
        self.assertIn("TODO  slides", out)
        self.assertIn("question-1: 1 of 2 people have no Said today slot", out)
        page.write_text(good.replace('<div class="ws-grid">', '<div class="card" data-round="analysis"><p>Ask Ben why</p></div>\n    <div class="ws-grid">', 1),
                        encoding="utf-8")
        code, out, _ = self.ready("workshop-ready")
        self.assertIn("round cards on screen", out)
        # The page sets the current step from the host's check-offs; the file never does.
        page.write_text(good.replace('<li class="ws-step" data-kind="discuss">', '<li class="ws-step is-current" data-kind="discuss">', 1),
                        encoding="utf-8")
        code, out, _ = self.ready("workshop-ready")
        self.assertIn("marked current or done in the file", out)
        # A step never asks the written question again word for word: it asks what the output needs.
        asked = re.search(r'class="ws-asked">We answered: (.*?)</h2>', good).group(1)
        page.write_text(re.sub(r'(<h3 class="ws-q">)[^<]*(</h3>)', lambda m: m.group(1) + asked + m.group(2), good, count=1),
                        encoding="utf-8")
        code, out, _ = self.ready("workshop-ready")
        self.assertIn("asks the written question again word for word", out)
        # Every slide has a focusable h2: the slide script moves to it.
        page.write_text(good.replace('<h2 id="brief-title" tabindex="-1">', '<h2 id="brief-title">', 1), encoding="utf-8")
        code, out, _ = self.ready("workshop-ready")
        self.assertIn("brief: no focusable h2", out)
        page.write_text(good, encoding="utf-8")

        # 5-6. The lead walks through it and approves it, one yes per item; now the journey is ready.
        self.ok("set", WORKSHOP, "approved=victor", "state=approved",
                "--why", "approved by victor: framing, scope, questions, readiness, gists, roles")
        code, out, err = self.ready()
        self.assertEqual(code, 0, out + err)
        self.assertIn("Ready: run the workshop on the approved page", out)
        code, out, _ = self.ready("workshop-ready")
        self.assertEqual(code, 0, out)

    def assert_renders_with_the_theme(self, page):
        text = page.read_text(encoding="utf-8")
        visible, _ = publish.page_text(text)
        # Nothing of the template's guidance on screen.
        self.assertEqual(workshopready.comment_leaks(text), [])
        self.assertNotIn("-->", visible)
        self.assertNotIn("holon template", visible)
        self.assertNotIn("{{", visible)
        # The theme link reaches the project's theme.
        link = workshopready.THEME_LINK.search(text)
        self.assertIsNotNone(link, page.name)
        self.assertEqual((page.parent / link.group(1)).resolve(),
                         (self.root / ".imagineering" / "viewer" / "theme.css").resolve())
        browser_render(self, page)

    def assert_held_live_in_claude(self, page):
        held_live_in_claude(self, page)


def held_live_in_claude(case, page, live=True):
    """The page is built for a workshop held live in Claude, in the design Victor approved: the question we
    answered as the one heading, the written answers with an empty Said today slot each, the steps to check
    off (each with its question as an h3, its icon, speaking order and an answer slot hidden until written
    in), edits swapped in over http with no reload, the look from the project's theme, and nothing on screen
    for the facilitator alone."""
    own = page.read_text(encoding="utf-8")
    visible, _ = publish.page_text(own)
    # The design and behaviour are shared, in the viewer: every page links them, so every page takes the latest.
    case.assertIn('/viewer/workshop.css"', own)
    case.assertIn('/viewer/workshop-live.js"', own)
    case.assertNotIn("<style>", own)
    text = own + "".join((PLUGIN / "pages" / name).read_text(encoding="utf-8")
                         for name in ("workshop.css", "workshop-live.js"))
    for needed in ('class="ws-asked">We answered:', '<h3 class="ws-q">', "Ready to publish?",
                   ".ws-said:empty { display: none; }", ".ws-a:empty { display: none; }", "position: sticky",
                   'id="ws-i-discuss"', 'class="ws-check"', "localStorage", "window.wsSteps",
                   "var(--accent", "var(--ink", "var(--serif", 'class="masthead-logo"', 'class="ws-head"',
                   'class="ws-org"', 'aria-label="Previous slide"', "<progress", 'class="ws-doc"', "<iframe",
                   'class="ws-parked"', 'Nothing parked yet.', 'id="celebrate"', "Congratulations",
                   "function confetti()", "prefers-reduced-motion: reduce", "addEventListener('hashchange'", "new EventSource('/_ws/events",
                   "fetch('/_ws/click'", "ws-held", "data-status"):
        case.assertIn(needed, text)
    case.assertEqual("data-workshop-live" in own, live, page.name)
    if live:  # the live swap leaves a document's frame alone; the frame is reloaded on its own
        case.assertIn("if (here.querySelector('.ws-doc'))", text)
        case.assertIn("querySelectorAll('.ws-doc iframe')", text)
    for gone in ("location.reload(", "text-wrap: balance", "rgba(", "is-current\"", "class=\"ws-step is-",
                 'class="lede"', 'id="report"', '<p class="ws-q">', "Shall we publish it?",
                 "Do you endorse the report as it now stands?"):
        case.assertNotIn(gone, text)
    for gone in ("For the facilitator", "Analysis", "Second round", "Round 1", "What we heard"):
        case.assertNotIn(gone, visible)


def browser_render(case, page):
    """With a headless browser on the computer, check the theme's accent really colours the page."""
    from holonlib import pdf

    browser = pdf.find_browser()
    if not browser:
        return
    theme = case.root / ".imagineering" / "viewer" / "theme.css"
    original = theme.read_text(encoding="utf-8")
    probe = page.with_name("probe-" + page.name)
    try:
        theme.write_text(original + "\n:root { --accent: #123456; }\n", encoding="utf-8")
        text = page.read_text(encoding="utf-8").replace(
            "</body>", "<script>document.addEventListener('DOMContentLoaded', function () {"
                       "document.body.setAttribute('data-probe', getComputedStyle(document.querySelector('h2 .number') || document.body).color + '|' + document.title);"
                       "});</script></body>")
        text = re.sub(r"<script>setTimeout\(function \(\) \{ location\.reload\(\); \}, 5000\);</script>", "", text)
        probe.write_text(text, encoding="utf-8")
        with tempfile.TemporaryDirectory() as profile:
            result = subprocess.run([browser, "--headless", "--disable-gpu", "--no-first-run", "--allow-file-access-from-files",
                                     f"--user-data-dir={profile}", "--dump-dom", probe.as_uri()],
                                    capture_output=True, text=True, timeout=60)
        found = re.search(r'data-probe="([^"]*)"', result.stdout)
        if not found:
            return  # the browser couldn't render headless here; the parser checks above still hold
        if "report" in page.name:
            case.assertIn("rgb(18, 52, 86)", found.group(1), "the report's accent should come from the project's theme")
    finally:
        theme.write_text(original, encoding="utf-8")
        probe.unlink(missing_ok=True)


KIND_SECTIONS = ["## Step", "## Outcome", "## Inputs", "## Questions", "## Agenda", "## Page", "## Readiness",
                 "## Outputs", "## After", "## Example"]


def journeys_with_a_workshop():
    """Every journey whose steps include a workshop (its skill is plan-workshop or run-workshop)."""
    found = []
    for entry in catalogue.build_catalogue(PLUGIN):
        if entry.get("kind") == "process" and any(
                s.get("skill") in ("plan-workshop", "run-workshop") for s in entry.get("steps") or []):
            found.append(entry)
    return found


class WorkshopKindsTest(unittest.TestCase):
    def test_every_journey_with_a_workshop_supplies_its_kind(self):
        journeys = journeys_with_a_workshop()
        self.assertIn("state-of-the-nation", [j["id"] for j in journeys])
        self.assertIn("workshop", [j["id"] for j in journeys])
        for journey in journeys:
            kind = PLUGIN / "processes" / journey["id"] / "templates" / "workshop-kind.md"
            self.assertTrue(kind.is_file(), f"{journey['id']} has a workshop step but no templates/workshop-kind.md")
            text = kind.read_text(encoding="utf-8")
            self.assertEqual(sorted(KIND_SECTIONS, key=text.index), KIND_SECTIONS, journey["id"])
            for section, body in zip(KIND_SECTIONS, re.split(r"^## .*$", text, flags=re.M)[1:]):
                self.assertTrue(body.strip(), f"{journey['id']}: {section} is empty")
            # Every template it names exists.
            for name in re.findall(r"`([a-z-]+/[a-z-]+\.(?:html|md))`", text):
                process, _, rest = name.partition("/")
                self.assertTrue((PLUGIN / "processes" / process / "templates" / rest).is_file(),
                                f"{journey['id']}'s kind names {name}, which isn't there")

    def test_a_journeys_workshop_step_goes_to_plan_workshop(self):
        for journey in journeys_with_a_workshop():
            skills = [step.get("skill") for step in journey["steps"]]
            self.assertIn("plan-workshop", skills, journey["id"])
            if "run-workshop" in skills:  # only after the step that prepares it
                self.assertLess(skills.index("plan-workshop"), skills.index("run-workshop"),
                                f"{journey['id']} goes to run-workshop before plan-workshop")

    def test_the_kind_contract_names_the_sections(self):
        contract = (PLUGIN / "processes" / "workshop" / "KINDS.md").read_text(encoding="utf-8")
        for section in KIND_SECTIONS:
            self.assertIn(f"`{section}`", contract)
        for gate in ("Say what you'll build before building it", "the evening before", "No approval, no workshop",
                     "word for word", "theme"):
            self.assertIn(gate, contract)

    def test_the_example_pages_are_complete_and_render_cleanly(self):
        for page in sorted((PLUGIN / "processes").glob("*/templates/*example*.html")):
            text = page.read_text(encoding="utf-8")
            self.assertNotIn("{{", text, page.name)
            self.assertEqual(workshopready.comment_leaks(text), [], page.name)
            self.assertTrue(workshopready.slide_check(text)["ok"], page.name)

    def test_every_workshop_page_is_built_to_be_held_live_in_claude(self):
        pages = sorted((PLUGIN / "processes").glob("*/templates/workshop.html"))
        self.assertGreaterEqual(len(pages), 2)
        for page in pages:
            held_live_in_claude(self, page)
            self.assertTrue(workshopready.slide_check(page.read_text(encoding="utf-8"))["ok"], page)
        for page in sorted((PLUGIN / "processes").glob("*/templates/workshop-example.html")):
            held_live_in_claude(self, page, live=False)  # the workshop is over: its live-edit script is gone

    def test_a_celebration_ends_on_celebration_never_planning(self):
        # Victor, 16 December 2026: "The last slide should be congratulations, celebrate, let's publish."
        for name in ("workshop.html", "workshop-example.html"):
            text = (PLUGIN / "processes" / "state-of-the-nation" / "templates" / name).read_text(encoding="utf-8")
            slides = re.findall(r'<section class="section workshop-slide[^"]*" id="([^"]+)"', text)
            self.assertEqual(slides[-1], "celebrate", name)
            self.assertNotIn("open-questions", slides, name)
            self.assertLess(text.index('class="ws-parked"'), text.index('id="celebrate"'))  # on the review slide
            celebration = text[text.index('id="celebrate"'):].split("</section>", 1)[0]
            self.assertNotIn("ws-step", celebration, name)  # pure celebration: no step, no checkbox
            self.assertNotIn("ws-check", celebration, name)
            # Questions, a break in which the report is written, then the report to review.
            self.assertIn("written in the break", text)

    def test_the_celebration_engine_is_one_shared_file_with_no_library(self):
        # #112: each closing workshop's celebration is a few choices over one shared engine, not a copied script.
        engine = (PLUGIN / "processes" / "workshop" / "templates" / "celebrate-engine.js").read_text(encoding="utf-8")
        for needed in ("window.WS_CELEBRATE", "prefers-reduced-motion", "cele-t", "ws-cele-intro", "ws-cele-canvas",
                       "document.body"):
            self.assertIn(needed, engine)
        for gone in ("import ", "export ", "THREE", "three.min", "http://", "https://"):
            self.assertNotIn(gone, engine)

    def test_a_workshop_s_celebration_is_a_few_lines_of_choices(self):
        choices = (PLUGIN / "processes" / "workshop" / "templates" / "celebrate.js").read_text(encoding="utf-8")
        self.assertLess(len(choices.splitlines()), 40)
        self.assertEqual(choices.count("WS_CELEBRATE("), 1)
        for placeholder in ("{{logo}}", "{{motif}}"):
            self.assertIn(placeholder, choices)

    def test_both_workshop_templates_load_the_celebration(self):
        for journey in ("workshop", "state-of-the-nation"):
            text = (PLUGIN / "processes" / journey / "templates" / "workshop.html").read_text(encoding="utf-8")
            self.assertIn("celebrate-engine.js", text, journey)
            self.assertIn("celebrate.js", text, journey)
            self.assertNotIn("Checking it fires", text, journey)

    def test_plan_workshop_makes_a_celebration_and_walks_it_live(self):
        plan = (PLUGIN / "processes/workshop/skills/plan-workshop/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("celebrate-engine.js", plan)
        self.assertIn("Never copy another workshop's `celebrate.js`", plan)
        walkthrough = plan[plan.index("### 5. Walkthrough"):plan.index("### 6. Approve")]
        self.assertIn("by the right arrow", walkthrough)
        self.assertIn("Frozen `?cele-t` frames are for screenshots only", walkthrough)

    def test_the_questions_are_designed_backwards_from_the_output(self):
        # The final learnings of 16 December 2026, from the State of the Nation's preparation.
        plan = (PLUGIN / "processes/workshop/skills/plan-workshop/SKILL.md").read_text(encoding="utf-8")
        for needed in ("design the short questions backwards from the output", "one slide at a time, in chat",
                       "No ranking or superlatives", "Never re-ask a written question word for word",
                       "The open prompt only where it adds something", "Split \"X and Y\" into two steps",
                       "slide by slide, at the served address", "anything\nnobody can explain is cut",
                       "focusable `h2`"):
            self.assertIn(needed, plan)
        # 17 December 2026: a workshop that decides judges proposals the assistant prepared.
        for needed in ("nobody writes from scratch in the room", "a proposal with options and a recommendation",
                       "strike out what is wrong, correct what is half right and choose", "two or three options to test"):
            self.assertIn(needed, plan)
        self.assertIn("rather than writes from scratch", (PLUGIN / "processes/workshop/PROCESS.md").read_text(encoding="utf-8"))
        run = (PLUGIN / "processes/workshop/skills/run-workshop/SKILL.md").read_text(encoding="utf-8")
        for needed in ("a terminal tab the host keeps open", "never the file path", "holon workshop serve",
                       "a break", "Ready to publish?"):
            self.assertIn(needed, run)


class TemplatesShowNoGuidanceTest(unittest.TestCase):
    def test_no_template_comment_ends_early(self):
        pages = sorted((PLUGIN / "processes").glob("*/templates/*.html")) + [PLUGIN / "project" / "page-template.html"]
        self.assertTrue(pages)
        for page in pages:
            text = page.read_text(encoding="utf-8")
            self.assertEqual(workshopready.comment_leaks(text), [], f"{page}: a comment holds another's opening")
            visible, _ = publish.page_text(text)
            self.assertNotIn("-->", visible, page)

    def test_journey_pages_take_the_project_theme(self):
        for page in sorted((PLUGIN / "processes").glob("*/templates/*.html")):
            text = page.read_text(encoding="utf-8")
            self.assertRegex(text, r'href="\.\./\.\./\.imagineering/viewer/theme\.css"', page.name)
            style = "".join(re.findall(r"<style>(.*?)</style>", text, flags=re.S))
            # A colour of the page's own only as the fallback for a theme variable.
            bare = re.sub(r"var\(--[a-z-]+,\s*#[0-9a-fA-F]{3,8}\)", "", style)
            self.assertNotRegex(bare, r"#[0-9a-fA-F]{3,8}\b", f"{page.name} has colours of its own")


OLD_RULES = ("never run question slides", "edits report v1", "editorial mode", "Editorial workshop",
             "editorial workshop",
             # The round cards (16 December 2026, the live-in-Claude learning): one discussion per slide now.
             "round line", "Round 1:", "Second round", "second round", "workshop-round-line",
             # The approved design (16 December 2026): steps with answer slots, edits swapped in, no reload.
             "What we heard", "workshop-heard", "workshop-said", "The page reloads every few seconds",
             "Where report v1 stands", "## Changing a document on screen",
             # The final learnings (16 December 2026): the open prompt only where it adds something, the
             # celebration without a step, publishing asked on the review slide.
             "step 1 is always the open discussion", "the open discussion first, then",
             "Shall we publish it?", "Do you endorse the report as it now stands?",
             # The workshop server (17 December 2026): the screen changes only through holon workshop, pushed.
             "python3 -m http.server 8765", "Every 2 seconds the page", "every 2 seconds, with no reload",
             "Write the agreed answer", "kept **in that browser**", "Set the speaker timer",
             "serves the page over http",
             # A celebration made for each workshop (#112, 19 December 2026), from the shared engine.
             "a project may add its own animation", "Checking it fires a short burst of confetti")


class NoOldRuleLeftTest(unittest.TestCase):
    """The conflict check (AGENTS.md): the 16 December learning replaced these rules everywhere."""

    def test_the_old_workshop_rules_are_gone(self):
        places = [p for p in PLUGIN.rglob("*") if p.is_file() and p.suffix in (".md", ".html", ".js", ".py", ".css")
                  and not {".git", ".claude", "docs", "tests"} & set(p.relative_to(PLUGIN).parts)
                  and p.name != "CHANGELOG.md"]
        for path in places:
            text = path.read_text(encoding="utf-8", errors="replace")
            for rule in OLD_RULES:
                self.assertFalse(rule in text, f"{path.relative_to(PLUGIN)} still says {rule!r}")

    def test_report_v1_is_written_from_the_members_own_words(self):
        # Issue 89: v1 written from summaries of summaries, quoting nobody, came out flat.
        sotn = PLUGIN / "processes" / "state-of-the-nation"
        prompts = (sotn / "templates" / "prompts.md").read_text(encoding="utf-8")
        self.assertFalse([l for l in prompts.splitlines() if "Quote nobody" in l])
        self.assertIn("data-by", prompts)
        self.assertIn("two drafts", prompts)
        for text in (prompts, (sotn / "PROCESS.md").read_text(encoding="utf-8"),
                     (sotn / "templates" / "report.html").read_text(encoding="utf-8")):
            self.assertIn("still owes their answers", " ".join(text.split()))  # the seal: no quotes while anyone owes theirs
        steer = (sotn / "skills" / "state-of-the-nation" / "SKILL.md").read_text(encoding="utf-8")
        self.assertNotIn("no sentence lifted word for word", steer)
        kind = (sotn / "templates" / "workshop-kind.md").read_text(encoding="utf-8")
        brk = next(l for l in kind.splitlines() if l.startswith("|") and "Break" in l)
        self.assertIn("answers log", brk)
        self.assertIn("transcript", brk)
        run = (PLUGIN / "processes/workshop/skills/run-workshop/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("-transcript.md", run)

    def test_the_journey_hands_its_workshop_to_plan_workshop(self):
        steer = (PLUGIN / "processes" / "state-of-the-nation" / "skills" / "state-of-the-nation" / "SKILL.md").read_text(
            encoding="utf-8")
        step4 = steer[steer.index("## 4. Workshop"):steer.index("## 5. Publish")]
        self.assertIn("Prepare it with `plan-workshop`", step4)
        self.assertLess(step4.index("plan-workshop"), step4.index("run-workshop"))
        self.assertIn("evening before", step4)
        self.assertIn("Say what you'll build before you build it", steer)


if __name__ == "__main__":
    unittest.main()


class WorkshopRoundAndPresenterRules(unittest.TestCase):
    """Issues 62 and 63: each question says what the round is; the page is made for a screen in a room."""

    def test_round_instruction_is_required_on_question_slides(self):
        bare = ('<section class="section workshop-slide" id="q1"><h2 id="q1-title" tabindex="-1" class="ws-asked">'
                'We answered: What must 2027 prove?</h2>%s<div class="ws-grid"></div></section>')
        missing = workshopready.slide_check(bare % "")
        self.assertFalse(missing["ok"])
        self.assertIn("no round instruction", " ".join(missing["lines"]))
        given = bare % '<p class="ws-round">Your own view first, about 2 minutes each, no replies yet</p>'
        self.assertNotIn("no round instruction", " ".join(workshopready.slide_check(given).get("lines", [])))

    def test_templates_carry_the_round_line_on_every_question_slide(self):
        for rel in ("processes/workshop/templates/workshop.html", "processes/state-of-the-nation/templates/workshop.html",
                    "processes/state-of-the-nation/templates/workshop-example.html"):
            page = (PLUGIN / rel).read_text(encoding="utf-8")
            self.assertEqual(page.count('class="ws-asked">We answered:'), page.count('class="ws-round">'), rel)

    def test_page_script_and_design_for_a_room(self):
        script = (PLUGIN / "pages" / "workshop-live.js").read_text(encoding="utf-8")
        design = (PLUGIN / "pages" / "workshop.css").read_text(encoding="utf-8")
        for needed in ("'PageDown'", "'PageUp'", "docview", "'Up next'", "'No answer'", "'updated '"):
            self.assertIn(needed, script)
        for needed in (".ws-round", "body.ws-docview", ".ws-up-next"):
            self.assertIn(needed, design)
        self.assertNotIn("'Waiting'", script)



class LookAtTheServedPage(unittest.TestCase):
    """17 December 2026: a page opened by file:// showed unstyled and looked broken. The assistant looks at the
    page only through holon workshop serve, and shows the lead the served address in its own browser pane."""

    def test_a_slide_that_does_not_fit_says_how_to_see_it(self):
        from unittest import mock
        dump = {"width": 1280, "height": 720, "slides": [{"slide": "q2", "over": 40, "scrolls": ["steps"]}]}
        out = '<pre id="ws-fit">%s</pre>' % html.escape(json.dumps(dump))
        with tempfile.TemporaryDirectory() as folder:
            page = Path(folder) / "workshop.html"
            page.write_text("<html></html>", encoding="utf-8")
            with mock.patch("holonlib.pdf.find_browser", return_value="chrome"), \
                    mock.patch("subprocess.run", return_value=subprocess.CompletedProcess([], 0, out, "")):
                result = workshopready.fit_check(page, screens=((1280, 720),))
        self.assertFalse(result["ok"])
        said = " ".join(result["lines"])
        self.assertIn("q2 at 1280x720", said)
        for needed in ("holon workshop serve", "#q2", "1280x720", "browser pane", "file://"):
            self.assertIn(needed, said)

    def test_plan_workshop_serves_the_page_before_the_walkthrough(self):
        skill = (PLUGIN / "processes" / "workshop" / "skills" / "plan-workshop" / "SKILL.md").read_text(encoding="utf-8")
        page = skill[skill.index("### 4. Page"):skill.index("### 5. Walkthrough")]
        walk = skill[skill.index("### 5. Walkthrough"):skill.index("### 6. Approve")]
        self.assertIn("holon workshop serve <run id>", page)
        self.assertIn("file://", page)
        self.assertIn("1280x720", page)
        self.assertIn("browser pane", walk)
        self.assertNotIn("in their own browser** as the room", walk)

    def test_no_walkthrough_in_the_lead_s_own_browser_is_left(self):
        for path in PLUGIN.rglob("*"):
            if (path.is_file() and path.suffix in (".md", ".html", ".js", ".py") and path.name != "CHANGELOG.md"
                    and not {".git", ".claude", "docs", "tests"} & set(path.relative_to(PLUGIN).parts)):
                text = " ".join(path.read_text(encoding="utf-8", errors="replace").split())
                for old in ("in their own browser** as the room", "in their own browser, as the room",
                            "slide by slide in their own browser", "look opened by double-click"):
                    self.assertNotIn(old, text, f"{path.relative_to(PLUGIN)} still says {old!r}")

    def test_run_workshop_shows_the_served_page_in_the_pane(self):
        skill = (PLUGIN / "processes" / "workshop" / "skills" / "run-workshop" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("browser pane", skill)
        self.assertIn("file://", skill)


class DocumentMode(unittest.TestCase):
    """17 December 2026, the Fractal marketing workshop: slides built on a big chunk of text show the document
    in the review layout, one frame per slide, often pointing at one section (#s3)."""

    def frame(self, src):
        return (f'<section class="workshop-slide" id="d1"><div class="ws-grid ws-review"><div class="ws-doc">'
                f'<iframe src="{src}" title="x"></iframe></div></div></section>')

    def test_a_frame_with_a_section_fragment_is_beside_the_page(self):
        with tempfile.TemporaryDirectory() as folder:
            page = Path(folder) / "workshop.html"
            (Path(folder) / "02-promise-and-offer.html").write_text("<main></main>", encoding="utf-8")
            for src in ("02-promise-and-offer.html#s3", "02-promise-and-offer.html?v=2#s3"):
                result = workshopready.review_check(page, self.frame(src))
                self.assertTrue(result["ok"], result["lines"])
                self.assertIn(src, " ".join(result["lines"]))

    def test_a_frame_below_a_carried_in_box_is_still_checked(self):
        with tempfile.TemporaryDirectory() as folder:
            page = Path(folder) / "workshop.html"
            (Path(folder) / "02-promise.html").write_text("<main></main>", encoding="utf-8")
            text = self.frame("02-promise.html#s2").replace(
                '<div class="ws-doc">', '<div class="ws-doc"><div class="ws-carried" data-from="a:1"></div>')
            result = workshopready.review_check(page, text)
            self.assertTrue(result["ok"], result)
            self.assertIn("02-promise.html#s2", " ".join(result["lines"]))

    def test_a_frame_never_shows_raw_markdown(self):
        with tempfile.TemporaryDirectory() as folder:
            page = Path(folder) / "workshop.html"
            (Path(folder) / "01-personas.md").write_text("# Personas", encoding="utf-8")
            result = workshopready.review_check(page, self.frame("01-personas.md"))
            self.assertFalse(result["ok"])
            self.assertIn("holon doc-page", " ".join(result["lines"]))

    def test_the_skills_describe_document_mode(self):
        plan = (PLUGIN / "processes/workshop/skills/plan-workshop/SKILL.md").read_text(encoding="utf-8")
        for needed in ("Document mode", "holon doc-page", "ws-review", "never the raw `.md`", "ws-round"):
            self.assertIn(needed, plan)
        kinds = (PLUGIN / "processes/workshop/KINDS.md").read_text(encoding="utf-8")
        self.assertIn("Document mode", kinds)
        for needed in ("always ends in a reflection, never a clean read-through", "they should find priorities",
                       "what's wrong?\" of\n  research the room can't check", "a table for numbers",
                       "how solid it is"):
            self.assertIn(needed, plan)
        self.assertNotIn("What do we strike out?", plan)
        run = (PLUGIN / "processes/workshop/skills/run-workshop/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("document mode", run)
        self.assertIn("Carry the reflection forward", run)
        self.assertIn("rerun `holon doc-page`", run)


class WorkshopFlow(unittest.TestCase):
    """17 December 2026, the Fractal marketing workshop: a slide asked "Which gap do we go after?" over six
    findings, and nothing carried the room's answers into the slides after it. Victor: "We should only ask
    questions which meaningfully affect what happens in following on slides or report", and "not ask humans to
    remember 6 things". Every question step names what its answer feeds; every later slide shows what it takes in."""

    @staticmethod
    def slide(sid, steps=("decide",), feeds=(None,), carried=None):
        box = f'<div class="ws-carried" data-from="{carried}"></div>' if carried is not None else ""
        items = "".join(
            f'<li class="ws-step" data-kind="{kind}"' + ('' if feed is None else f' data-feeds="{feed}"') + '>'
            f'<div class="ws-step-body"><p class="ws-label">Decide</p><h3 class="ws-q">Q {sid} {n}?</h3></div></li>'
            for n, (kind, feed) in enumerate(zip(steps, feeds), 1))
        return (f'<section class="section workshop-slide" id="{sid}"><h2 tabindex="-1">{sid}</h2>'
                f'<p class="ws-round">Read, then answer.</p>{box}<div class="ws-steps"><ol class="ws-list">{items}'
                f'</ol></div></section>')

    def check(self, *slides):
        brief = '<section class="section workshop-slide" id="brief"><h2 tabindex="-1">Why</h2></section>'
        return workshopready.flow_check(brief + "".join(slides))

    def test_a_flowing_workshop_passes(self):
        result = self.check(self.slide("market", feeds=("promise report",)),
                            self.slide("promise", feeds=("report",), carried="market:1"),
                            self.slide("readback", steps=(), feeds=()))
        self.assertTrue(result["ok"], result["lines"])

    def test_a_question_that_feeds_nothing_fails_by_slide(self):
        result = self.check(self.slide("market"), self.slide("promise", feeds=("report",), carried="market:1"))
        self.assertFalse(result["ok"])
        self.assertIn("market: step 1", " ".join(result["lines"]))
        self.assertIn("feeds nothing", " ".join(result["lines"]))

    def test_the_open_discussion_needs_no_feeds(self):
        result = self.check(self.slide("market", steps=("discuss", "decide"), feeds=(None, "report")))
        self.assertTrue(result["ok"], result["lines"])

    def test_a_target_must_be_a_later_slide_or_the_report(self):
        result = self.check(self.slide("market", feeds=("nowhere",)),
                            self.slide("promise", feeds=("market",), carried="market:1"))
        said = " ".join(result["lines"])
        self.assertFalse(result["ok"])
        self.assertIn("market: step 1 (Q market 1?) feeds nowhere, which is no slide on the page", said)
        self.assertIn("promise: step 1 (Q promise 1?) feeds market, which is not a later slide", said)

    def test_a_later_slide_carries_earlier_answers_in(self):
        result = self.check(self.slide("market", feeds=("promise",)), self.slide("promise", feeds=("report",)))
        self.assertFalse(result["ok"])
        self.assertIn("promise: nothing carried in", " ".join(result["lines"]))
        for exempt in ("readback", "open-questions"):
            result = self.check(self.slide("market", feeds=("report",)), self.slide(exempt, feeds=("report",)))
            self.assertTrue(result["ok"], (exempt, result["lines"]))

    def test_carried_in_names_an_earlier_step(self):
        result = self.check(self.slide("market", feeds=("promise",)),
                            self.slide("promise", feeds=("report",), carried="market:3 later:1"),
                            self.slide("later", feeds=("report",), carried="promise:1"))
        said = " ".join(result["lines"])
        self.assertIn("promise: carries in market:3, but market has no step 3", said)
        self.assertIn("promise: carries in later:1, but later is no earlier slide", said)

    def test_the_templates_flow(self):
        for rel in ("processes/workshop/templates/workshop.html", "processes/state-of-the-nation/templates/workshop.html",
                    "processes/state-of-the-nation/templates/workshop-example.html"):
            text = (PLUGIN / rel).read_text(encoding="utf-8")
            result = workshopready.flow_check(text)
            self.assertTrue(result["ok"], (rel, result["lines"]))
            self.assertIn("ws-carried", text)
            self.assertIn("data-feeds", text)

    def test_the_page_draws_the_flow_live(self):
        script = (PLUGIN / "pages" / "workshop-live.js").read_text(encoding="utf-8")
        design = (PLUGIN / "pages" / "workshop.css").read_text(encoding="utf-8")
        for needed in ("'Feeds: '", ".ws-carried[data-from]", "function drawCarried()", "drawCarried();",
                       "state.slides[id]", "dataset.title"):
            self.assertIn(needed, script)
        for needed in (".ws-feeds", ".ws-carried", "line-clamp: 2", ".ws-carried-many"):
            self.assertIn(needed, design)

    def test_plan_workshop_starts_stage_3_with_the_flow_map(self):
        plan = (PLUGIN / "processes/workshop/skills/plan-workshop/SKILL.md").read_text(encoding="utf-8")
        stage = plan[plan.index("### 3. Questions"):plan.index("### 4. Page")]
        self.assertLess(stage.index("Start with the flow map, before any page"), stage.index("Bring the questions in"))
        flat = " ".join(plan.split())
        for needed in ("Only ask questions whose answer changes a later slide or the write-up",
                       "Never put more than three findings in front of the room before asking for feedback",
                       "We should only ask questions which meaningfully affect what happens in following on slides or report",
                       "not ask humans to remember 6 things", "data-feeds", "ws-carried",
                       'not "Which gap do we go after?" over six findings'):
            self.assertIn(needed, flat)
        self.assertNotIn('"Which gap do we go after?", "What do we carry', flat)


class WorkshopLengthAndKeyPoints(unittest.TestCase):
    """The workshop of 18 December 2026 (the conflict check, AGENTS.md): a workshop is 30, 45, 60 or 90
    minutes and its slides fit in it; the readback leads with key points, not every yes; questions are on the
    page, not in the chat; and reviewing how a workshop ran is a skill of its own."""

    @staticmethod
    def page(minutes, rounds):
        slides = "".join(f'<section class="section workshop-slide" id="s{i}"><h2>S</h2><p class="ws-round">{m} min · go</p></section>'
                         for i, m in enumerate(rounds))
        attr = f' data-minutes="{minutes}"' if minutes else ""
        return (f'<main class="page"{attr}>{slides}<section class="section workshop-slide" id="readback"><h2>Key points</h2>'
                '</section></main>')

    def test_the_slides_fit_the_workshop_s_length(self):
        from holonlib import workshopready
        self.assertTrue(workshopready.length_check(self.page(45, [10, 10, 10]))["ok"])
        over = workshopready.length_check(self.page(45, [10, 15, 15]))
        self.assertFalse(over["ok"])
        self.assertIn("50 min planned for a 45-minute workshop", over["lines"][0])
        self.assertFalse(workshopready.length_check(self.page(120, [10]))["ok"])
        self.assertIn("no length set", workshopready.length_check(self.page(None, [10]))["lines"][0])

    def test_the_template_has_a_length_and_a_key_points_readback(self):
        page = (PLUGIN / "processes" / "workshop" / "templates" / "workshop.html").read_text(encoding="utf-8")
        self.assertIn('data-minutes="{{MINUTES: 30, 45, 60 or 90}}"', page)
        for card in ("agreed", "open", "todos", "more"):
            self.assertIn(f'data-card="{card}"', page)
        self.assertIn("Key points", page)

    def test_the_old_readback_and_chat_rules_are_gone(self):
        old = ("What we agreed</h2>", "agreed|decisions|todos", "agreed\\|decisions\\|todos",
               "Say the step's question in chat", "**Constraints:** time", "Put each direction\nagreed, decision")
        places = [p for p in PLUGIN.rglob("*") if p.is_file() and p.suffix in (".md", ".html", ".js", ".py")
                  and not {".git", ".claude", "docs", "tests"} & set(p.relative_to(PLUGIN).parts)
                  and p.name != "CHANGELOG.md"]
        for path in places:
            text = path.read_text(encoding="utf-8", errors="replace")
            for rule in old:
                self.assertNotIn(rule, text, f"{path.relative_to(PLUGIN)} still says {rule!r}")

    def test_every_workshop_skill_says_the_new_rules(self):
        skills = PLUGIN / "processes" / "workshop" / "skills"
        run = (skills / "run-workshop" / "SKILL.md").read_text(encoding="utf-8")
        plan = (skills / "plan-workshop" / "SKILL.md").read_text(encoding="utf-8")
        write_up = (skills / "write-up-workshop" / "SKILL.md").read_text(encoding="utf-8")
        for needed in ("One claim per proposal", "Build the readback as the workshop goes", "three things clearly agreed",
                       "announcement", "words and turns per slide", "the revision is the key", "Does this say what you said?",
                       "review-workshop"):
            self.assertIn(needed, run)
        for needed in ("30, 45, 60 or 90 minutes", "Name each slide for what it is", "Answerable by these members",
                       "data-minutes"):
            self.assertIn(needed, plan)
        self.assertIn("the key points", write_up)
        self.assertLess(write_up.index("the key points"), write_up.index("a summary: what was shared"))
        self.assertTrue((skills / "review-workshop" / "SKILL.md").is_file())

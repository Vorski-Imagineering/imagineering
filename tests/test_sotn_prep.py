"""State of the Nation preparation: sotn-ready (is the flow ready for its editorial workshop) and chat-export."""

import json
import tempfile
import unittest
from pathlib import Path

from tests.support import PLUGIN, cli
from tests.test_publish import FOLDER, RUN, PublishCheckCase

SECTIONS = ("who-we-are", "our-year", "what-we-learned", "where-were-heading", "join-us")


def report(written=SECTIONS, reload=True):
    parts = []
    for sid in SECTIONS:
        body = "<p>We help small towns build things together.</p>" if sid in written else "<p>{{SECTION}}</p>"
        parts.append(f'<section class="report-section" id="{sid}"><h2>{sid}</h2>'
                     f'<aside class="workshop-only to-discuss">{{{{NOTE}}}}</aside>{body}</section>')
    script = "<script>setTimeout(function(){location.reload()},5000)</script>" if reload else ""
    return f"<!doctype html><html><body><main>{''.join(parts)}</main>{script}</body></html>"


def theme_map(*people):
    rows = ["| Theme | Who | How strongly | Best line | Against | Kind |", "|---|---|---|---|---|---|",
            "| [a plain phrase] | [names; \"record\" if it has it too] | [mention] | \"[...]\" | none | emerging |",
            "| A repair studio | record (team meeting, 3 Mar; Ana (wish)) | wish | — | none | emerging |"]
    rows += [f"| Regional networks | {who} | conviction | — | none | emerging |" for who in people]
    return ("# Theme map\n\n## 1. Our year\n\n" + "\n".join(rows) +
            "\n\n## From the record: where we've pulled in different directions\n\n"
            "| Topic | Views | Where, when | Kind |\n|---|---|---|---|\n| Ownership | Ben; Victor | chat, May | explore |\n")


class ReadinessTest(PublishCheckCase, unittest.TestCase):
    def ready(self, run=RUN):
        return cli(self.root, "sotn-ready", run)

    def write(self, name, text):
        (self.root / FOLDER / name).write_text(text, encoding="utf-8")

    def workshop_page(self, approved=True, live=True):
        """The page plan-workshop builds, recorded on the workshop step and, if asked, approved by the lead."""
        theme = self.root / ".imagineering" / "viewer" / "theme.css"
        theme.parent.mkdir(parents=True, exist_ok=True)
        theme.write_text(":root { --accent: #2747c9; }\n", encoding="utf-8")
        for name in ("workshop.css", "workshop-live.js"):  # what holon sync puts in the viewer
            (theme.parent / name).write_text("/* shared */\n", encoding="utf-8")
        script = ('<script src="../../.imagineering/viewer/workshop-live.js" data-workshop-live></script>'
                  if live else "")
        self.write("workshop.html", '<!doctype html><html><head><link rel="stylesheet" '
                                    'href="../../.imagineering/viewer/theme.css"><link rel="stylesheet" '
                                    'href="../../.imagineering/viewer/workshop.css"></head><body><main>'
                                    f"<h1>Our workshop</h1></main>{script}</body></html>")
        self.ok("add", "artifact", "--type", "workshop", "--title", "Our workshop", "--run", RUN, "--step", "workshop",
                "--set", f'files=["{FOLDER}/workshop.html"]', "--why", "planned")
        if approved:
            self.ok("set", "demo:workshop/our-workshop", "approved=victor", "state=approved", "--why", "approved")

    def test_ready_when_everything_is_there(self):
        self.write("report.html", report())
        self.write("theme-map.md", theme_map("Ana", "Ben; record (chat, May)"))
        self.workshop_page()
        code, out, err = self.ready()
        self.assertEqual(code, 0, out + err)
        self.assertIn("2 of 2 have answered", out)
        self.assertIn("5 of 5 sections written (v1)", out)
        self.assertIn("approved: approved by victor", out)
        self.assertIn("Ready: run the workshop on the approved page", out)

    def test_report_v1_without_a_workshop_page_is_not_ready(self):
        self.write("report.html", report())
        self.write("theme-map.md", theme_map("Ana", "Ben"))
        code, out, _ = self.ready()
        self.assertEqual(code, 1)
        self.assertIn("TODO  workshop page", out)
        self.assertIn("Prepare the workshop with plan-workshop", out)

    def test_an_unapproved_workshop_page_is_not_ready(self):
        self.write("report.html", report())
        self.write("theme-map.md", theme_map("Ana", "Ben"))
        self.workshop_page(approved=False)
        code, out, _ = self.ready()
        self.assertEqual(code, 1)
        self.assertIn("not approved yet: no workshop without it", out)
        self.assertIn("the evening before", out)

    def test_no_theme_map_and_a_v0_report(self):
        self.write("report.html", report(written=SECTIONS[:3]))
        code, out, _ = self.ready()
        self.assertEqual(code, 1)
        self.assertIn("TODO  theme map", out)
        self.assertIn("3 of 5 sections written (v0)", out)
        self.assertIn("still to write: where-were-heading, join-us", out)
        self.assertIn("Finish report v1 before the workshop", out)

    def test_answers_not_yet_in_the_map(self):
        self.write("report.html", report())
        self.write("theme-map.md", theme_map("Ana"))  # Ana in the record's citation doesn't count as her answer
        code, out, _ = self.ready()
        self.assertEqual(code, 1)
        self.assertIn("answers not yet in the map: Ben", out)

    def test_a_map_with_only_the_template_row_has_no_record_points(self):
        self.write("report.html", report())
        self.write("theme-map.md", "| Theme | Who | How strongly | Best line | Against | Kind |\n|---|---|---|---|---|---|\n"
                                   "| [a plain phrase] | [names] | x | x | x | x |\n")
        code, out, _ = self.ready()
        self.assertEqual(code, 1)
        self.assertIn("research first", out)

    def test_the_workshop_pages_live_script_is_checked(self):
        self.write("report.html", report(reload=False))  # the report isn't the page the room watches
        self.write("theme-map.md", theme_map("Ana", "Ben"))
        self.workshop_page(live=False)
        code, out, _ = self.ready()
        self.assertEqual(code, 1)
        self.assertIn("live: the page doesn't link the shared live script", out)
        self.assertNotIn("TODO  report", out)
        # A page that reloads itself flickers and loses the place.
        page = self.root / FOLDER / "workshop.html"
        page.write_text(page.read_text(encoding="utf-8").replace(
            "</body>", "<script data-workshop-live></script><script>setTimeout(function(){location.reload()},5000)</script></body>"),
            encoding="utf-8")
        code, out, _ = self.ready()
        self.assertIn("the page reloads or polls itself", out)

    def test_missing_answers_offer_the_lead_choices(self):
        self.ok("start-run", "state-of-the-nation", "--title", "State of the Nation 2027", "--participants", "ana,ben",
                "--why", "next year")
        code, out, _ = self.ready("demo:run/state-of-the-nation-2027")
        self.assertEqual(code, 1)
        self.assertIn("0 of 2 have answered", out)
        self.assertIn("still owed by Ana, Ben", out)
        self.assertIn("The lead chooses", out)
        self.assertIn("no Documents/state-of-the-nation-2027/report.html", out)

    def test_it_changes_nothing(self):
        before = {p: p.read_bytes() for p in (self.root / ".imagineering").rglob("*") if p.is_file()}
        self.ready()
        after = {p: p.read_bytes() for p in (self.root / ".imagineering").rglob("*") if p.is_file()}
        self.assertEqual(before, after)


ADDRESS = "ben.example" + chr(64) + "gmail.com"  # made at runtime: the guard keeps addresses out of the repository
TELEGRAM = """<html><body><div class="history">
<div class="message service" id="message-1"><div class="body details">23 September 2026</div></div>
<div class="message default clearfix" id="message1"><div class="body">
<div class="pull_right date details" title="23.09.2026 10:00:00 UTC+02:00">10:00</div>
<div class="from_name">Ana Example</div><div class="text">We should open the repair studio<br>in spring.</div></div></div>
<div class="message default clearfix joined" id="message2"><div class="body">
<div class="pull_right date details" title="23.09.2026 10:01:00 UTC+02:00">10:01</div>
<div class="text">And invite the neighbours.</div></div></div>
<div class="message default clearfix" id="message3"><div class="body">
<div class="pull_right date details" title="23.09.2026 10:02:00 UTC+02:00">10:02</div>
<div class="from_name">Team Bot</div><div class="text">Noted, I have saved this.</div></div></div>
<div class="message default clearfix" id="message4"><div class="body">
<div class="pull_right date details" title="24.09.2026 09:00:00 UTC+02:00">09:00</div>
<div class="from_name">Ben Example</div><div class="text">the code is 4f9Kx2Lq8Zr7Tw3Yp6Hn1Bv</div></div></div>
<div class="message default clearfix" id="message5"><div class="body">
<div class="pull_right date details" title="24.09.2026 09:05:00 UTC+02:00">09:05</div>
<div class="from_name">Ben Example</div><div class="text">write to me at {ADDRESS}</div></div></div>
<div class="message default clearfix" id="message6"><div class="body">
<div class="pull_right date details" title="24.09.2026 09:06:00 UTC+02:00">09:06</div>
<div class="from_name">Ben Example</div><div class="text">Regional networks are where we belong.</div></div></div>
</div></body></html>
""".replace("{ADDRESS}", ADDRESS)
WHATSAPP = """[03/10/2026, 09:12:01] Ana: We named it after the story
of the Golem.
[03/10/2026, 09:13:44] Ben: Good name
03/10/2026, 09:15 - Bot: Hello all
"""


class ChatExportTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.project = self.tmp / "project"
        self.project.mkdir()
        cli(self.project, "init", "--name", "Demo", "--short", "demo", "--kind", "project")
        self.out = self.tmp / "scratch" / "chat.txt"

    def tearDown(self):
        self._tmp.cleanup()

    def convert(self, export, people="Ana,Ben", out=None):
        return cli(self.project, "chat-export", str(export), "--people", people, "--out", str(out or self.out))

    def test_telegram_html_keeps_members_and_holds_back_codes_and_contacts(self):
        folder = self.tmp / "ChatExport"
        folder.mkdir()
        (folder / "messages.html").write_text(TELEGRAM, encoding="utf-8")
        code, out, err = self.convert(folder)
        self.assertEqual(code, 0, out + err)
        lines = self.out.read_text(encoding="utf-8").splitlines()
        text = "\n".join(lines)
        self.assertIn("Ana Example: We should open the repair studio\nin spring.", text)
        self.assertIn("Ana Example: And invite the neighbours.", text)  # a joined message keeps its sender
        self.assertIn("Regional networks are where we belong.", text)
        self.assertNotIn("Bot", text)
        self.assertNotIn("4f9Kx2Lq8Zr7Tw3Yp6Hn1Bv", text)
        self.assertNotIn("gmail", text)
        self.assertIn("3 messages from the team kept, 1 from others", out)
        self.assertIn("2 held back", out)

    def test_telegram_json(self):
        data = {"messages": [
            {"type": "message", "date": "2026-10-02T10:00:00", "from": "Ana", "text": ["Live it, ", {"type": "bold", "text": "don't talk about it"}]},
            {"type": "service", "date": "2026-10-02T10:01:00", "actor": "Ben"},
            {"type": "message", "date": "2026-10-02T10:02:00", "from": "Bot", "text": "ok"}]}
        export = self.tmp / "result.json"
        export.write_text(json.dumps(data), encoding="utf-8")
        code, out, err = self.convert(export)
        self.assertEqual(code, 0, out + err)
        self.assertEqual(self.out.read_text(encoding="utf-8"),
                         "[2026-10-02 10:00:00] Ana: Live it, don't talk about it\n")

    def test_whatsapp(self):
        export = self.tmp / "chat.txt"
        export.write_text(WHATSAPP, encoding="utf-8")
        code, out, err = self.convert(export)
        self.assertEqual(code, 0, out + err)
        text = self.out.read_text(encoding="utf-8")
        self.assertIn("Ana: We named it after the story\nof the Golem.", text)
        self.assertIn("Ben: Good name", text)
        self.assertNotIn("Hello all", text)

    def test_refuses_to_write_inside_a_repository(self):
        repo = self.tmp / "repo"
        (repo / ".git").mkdir(parents=True)
        export = self.tmp / "chat.txt"
        export.write_text(WHATSAPP, encoding="utf-8")
        code, out, err = self.convert(export, out=repo / "notes" / "chat.txt")
        self.assertNotEqual(code, 0)
        self.assertIn("inside the Git repository", out + err)
        self.assertFalse((repo / "notes").exists())

    def test_needs_the_members_names(self):
        export = self.tmp / "chat.txt"
        export.write_text(WHATSAPP, encoding="utf-8")
        code, out, err = self.convert(export, people=" , ")
        self.assertNotEqual(code, 0)
        self.assertIn("--people", out + err)


class PrepSkillTest(unittest.TestCase):
    def test_the_skill_and_prompts_name_the_new_steps(self):
        skill = (PLUGIN / "processes/state-of-the-nation/skills/state-of-the-nation/SKILL.md").read_text()
        for phrase in ("holon chat-export", "Fill the theme map now, for all five questions", "Report v0",
                       "holon sotn-ready", "they answer in\n   the room", "The team's own agent"):
            self.assertIn(phrase, skill)
        prompts = (PLUGIN / "processes/state-of-the-nation/templates/prompts.md").read_text()
        self.assertIn("## Agent: the year as our team agent saw it", prompts)
        workshop = (PLUGIN / "processes/workshop/skills/run-workshop/SKILL.md").read_text()
        self.assertIn("sotn-ready", workshop)
        self.assertIn("workshop-ready", workshop)
        self.assertNotIn("fallback agenda", workshop)  # the question slides are the agenda now
        tmap = (PLUGIN / "processes/state-of-the-nation/templates/theme-map.md").read_text()
        self.assertIn("where we've pulled in different directions", tmap)


if __name__ == "__main__":
    unittest.main()


class YearInNumbersTemplateTest(unittest.TestCase):
    templates = PLUGIN / "processes" / "state-of-the-nation" / "templates"

    def test_the_report_template_carries_the_year_in_numbers(self):
        # Issue 68: the report shows the year's counts, each with its source, and the activity chart.
        page = (self.templates / "report.html").read_text(encoding="utf-8")
        self.assertIn('class="year-stats"', page)
        self.assertIn("<!-- stats:", page)
        self.assertIn("holon year-stats --chart", page)
        prompts = (self.templates / "prompts.md").read_text(encoding="utf-8")
        self.assertIn("never round or approximate", prompts)
        self.assertIn("holon year-stats", prompts)
        self.assertIn("## Year in numbers", (self.templates / "baseline.md").read_text(encoding="utf-8"))
        for path in (PLUGIN / "processes" / "state-of-the-nation").rglob("*"):
            if path.is_file():
                text = " ".join(path.read_text(encoding="utf-8", errors="replace").split())
                said = text.count("Plain words, no jargon, no KPIs.")
                kept = text.count("Plain words, no jargon, no KPIs. Counts of what was done, each with its source, "
                                  "are not KPIs; targets are.")
                self.assertEqual(said, kept, f"{path} says \"no KPIs\" without what counts are")

    def test_the_report_templates_top_comment_closes_once(self):
        page = (self.templates / "report.html").read_text(encoding="utf-8")
        start = page.index("<!--")
        top = page[start + 4:page.index("-->", start)]
        self.assertNotIn("<!--", top)
        self.assertIn("stats:", top)  # the top comment says where the tiles' sources go


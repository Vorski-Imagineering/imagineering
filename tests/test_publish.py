"""publish-check: what a State of the Nation report must pass before it goes public, and doc-page --pdf."""

import json
import shutil
import unittest
from pathlib import Path

from tests.support import PLUGIN, ProjectCase, cli
from holonlib import pdf, publish

RUN = "demo:run/state-of-the-nation-2026"
REPORT = "demo:document/state-of-the-nation-2026"
FOLDER = "Documents/state-of-the-nation-2026"
ANA_SAYS = "I would love us to open a small studio where neighbours can learn to repair their own bikes."
BEN_SAYS = "Honestly I think we should stop chasing conferences and go where the regional business networks meet."
PARKED = "Whether we should become a cooperative owned by its members is still a real question for us."

CLEAN = """<!doctype html><html><head><title>Demo</title><style>.changed{background:yellow}</style></head><body>
<main data-focus="">
<section class="report-section" id="who-we-are"><h2>Who we are</h2><p>We help small towns build things together.</p></section>
<section class="report-section" id="what-excites-us"><h2>What excites us</h2>
<p>We dream of places where neighbours repair, make and learn side by side.</p>
<p class="possibility">Some of us are exploring regional business networks as a home for this work.</p></section>
</main></body></html>
"""
NOTES = f"""# Exploration notes

## For future exploration

### Ownership

- **The views:** Ana: {PARKED}

## Workshop change log

| Time | Section | Who | What changed | Outcome |
|---|---|---|---|---|
| 10:05 | 4 | Ben | We dream of places where neighbours repair, make and learn side by side. | applied |
"""


class PublishCheckCase(ProjectCase):
    def setUp(self):
        self.make_project()
        shutil.copy(PLUGIN / "catalogue.js", self.root / ".imagineering" / "catalogue.js")
        self.ok("start-run", "state-of-the-nation", "--title", "State of the Nation 2026", "--participants", "ana,ben",
                "--why", "our year")
        self.ok("add", "artifact", "--type", "questionnaire", "--title", "What excites us", "--run", RUN,
                "--step", "invite-and-prepare", "--why", "the five questions")
        self.ok("give", RUN, "invite-and-prepare", "--artifact", "demo:questionnaire/what-excites-us", "--why", "sent")
        for who, said in (("ana", ANA_SAYS), ("ben", BEN_SAYS)):
            answers = json.dumps([{"question": "q1", "text": said}, {"question": "q2", "text": "Yes."}])
            self.ok("add", "artifact", "--type", "response", "--title", f"{who} answers", "--run", RUN, "--step",
                    "reflect", "--set", f"by={who}", "--set", f"answers={answers}", "--why", "answered", who=who)
            self.ok("give", RUN, "reflect", "--artifact", f"demo:response/{who}-answers", "--why", "answered", who=who)
        (self.root / FOLDER).mkdir(parents=True)
        self.write_report(CLEAN)
        (self.root / FOLDER / "exploration-notes.md").write_text(NOTES, encoding="utf-8")
        self.ok("add", "artifact", "--type", "document", "--title", "State of the Nation 2026", "--run", RUN,
                "--step", "draft-report", "--set", 'readers=["public"]',
                "--set", f'files=["{FOLDER}/report.html"]', "--why", "v1")
        self.ok("add", "artifact", "--type", "document", "--title", "Exploration notes", "--run", RUN,
                "--step", "draft-report", "--set", f'files=["{FOLDER}/exploration-notes.md"]', "--why", "kept")
        self.ok("give", RUN, "draft-report", "--artifact", REPORT, "--why", "checked")

    def tearDown(self):
        self.drop_project()

    def ok(self, *args, who="victor"):
        code, out, err = cli(self.root, *args, who=who)
        self.assertEqual(code, 0, err)
        return out.strip()

    def write_report(self, text):
        (self.root / FOLDER / "report.html").write_text(text, encoding="utf-8")

    def endorse(self, who, note="endorsed"):
        self.ok("give", RUN, "workshop", "--person", who, "--note", note, "--why", "in the workshop")

    def check(self, *extra):
        return cli(self.root, "publish-check", REPORT, *extra)


class PublishCheckTest(PublishCheckCase, unittest.TestCase):
    def test_a_clean_endorsed_report_is_ready(self):
        self.endorse("ana")
        self.endorse("ben", "endorsed with a change: section 4, name the towns")
        code, out, err = self.check()
        self.assertEqual(code, 0, out + err)
        self.assertIn("Ready to publish.", out)
        self.assertIn("2 of 2 endorsed", out)
        self.assertNotIn("FAIL", out)

    def test_it_changes_nothing(self):
        before = {p: p.read_bytes() for p in (self.root / ".imagineering").rglob("*") if p.is_file()}
        self.check()
        after = {p: p.read_bytes() for p in (self.root / ".imagineering").rglob("*") if p.is_file()}
        self.assertEqual(before, after)

    def test_silence_is_not_endorsement(self):
        self.endorse("ana")
        code, out, _ = self.check()
        self.assertEqual(code, 1)
        self.assertIn("FAIL  endorsements", out)
        self.assertIn("not endorsed: Ben: no answer yet", out)

    def test_an_objection_is_not_endorsement(self):
        self.endorse("ana")
        self.endorse("ben", "not yet: section 5, too promising")
        code, out, _ = self.check()
        self.assertEqual(code, 1)
        self.assertIn('Ben: said "not yet: section 5, too promising"', out)
        self.endorse("ben", "endorsed")  # reworded in the room: the new answer replaces the last
        self.assertEqual(self.check()[0], 0)

    def test_going_on_without_someone_is_the_leads_explicit_call(self):
        self.endorse("ana")
        code, out, _ = self.check("--without", "ben")
        self.assertEqual(code, 0, out)
        self.assertIn("going on without, on the lead's say-so: Ben", out)

    def test_a_sentence_from_a_response_is_caught(self):
        self.endorse("ana")
        self.endorse("ben")
        # Case and punctuation don't hide it.
        self.write_report(CLEAN.replace("</main>", "<p>" + ANA_SAYS.upper().replace(",", "") + "</p></main>"))
        code, out, _ = self.check()
        self.assertEqual(code, 1)
        self.assertIn("FAIL  word for word", out)
        self.assertIn("from demo:response/ana-answers", out)

    def test_a_parked_sentence_from_the_notes_is_caught(self):
        self.endorse("ana")
        self.endorse("ben")
        self.write_report(CLEAN.replace("</main>", f"<p>{PARKED}</p></main>"))
        code, out, _ = self.check()
        self.assertEqual(code, 1)
        self.assertIn(f"from {FOLDER}/exploration-notes.md", out)

    def test_the_change_log_and_short_sentences_are_not_internal_words(self):
        # The change log describes the public text; "Yes." is in an answer and could be anywhere.
        self.endorse("ana")
        self.endorse("ben")
        self.write_report(CLEAN.replace("</main>", "<p>Yes.</p></main>"))
        code, out, _ = self.check()
        self.assertEqual(code, 0, out)

    def test_the_guard_runs_on_the_page(self):
        self.endorse("ana")
        self.endorse("ben")
        address = "ana.lopez" + "@" + "acme-mail.org"
        self.write_report(CLEAN.replace("</main>", f"<p>Write to {address}</p></main>"))
        code, out, _ = self.check()
        self.assertEqual(code, 1)
        self.assertIn("FAIL  guard", out)
        self.assertIn("email", out)
        self.assertNotIn(address, out)

    def test_workshop_parts_left_on_the_page(self):
        self.endorse("ana")
        self.endorse("ben")
        page = (PLUGIN / "processes" / "state-of-the-nation" / "templates" / "report.html").read_text(encoding="utf-8")
        self.write_report(page.replace("{{", "").replace("}}", "").replace(
            "</body>", "<script>setTimeout(function () { location.reload(); }, 5000);</script></body>"))
        code, out, _ = self.check()
        self.assertEqual(code, 1)
        self.assertIn("FAIL  workshop parts", out)
        self.assertIn('class "workshop-only"', out)
        self.assertIn("the workshop's reload line", out)
        self.write_report(CLEAN.replace("</body>", "<script data-workshop-live>/* live */</script></body>"))
        self.assertIn("the workshop's live-edit script", self.check()[1])
        self.write_report(CLEAN.replace("<h2>Who", '<h2 class="changed">Who'))
        self.assertIn('class "changed"', self.check()[1])

    def test_unfilled_template_text_is_caught(self):
        self.endorse("ana")
        self.endorse("ben")
        self.write_report(CLEAN.replace("</main>", "<p>{{How to reach us}}</p></main>"))
        code, out, _ = self.check()
        self.assertEqual(code, 1)
        self.assertIn("unfilled from the template: {{How to reach us}}", out)

    def test_a_draft_is_checked_for_the_guard_and_internal_words_only(self):
        code, out, _ = self.check("--draft")  # nobody has endorsed yet, and that's expected
        self.assertEqual(code, 0, out)
        self.assertNotIn("  endorsements", out)
        self.assertNotIn("Ready to publish.", out)
        self.assertIn("The draft passes", out)
        self.write_report(CLEAN.replace("</main>", f"<p>{BEN_SAYS}</p></main>"))
        code, out, _ = self.check("--draft")
        self.assertEqual(code, 1)
        self.assertIn("from demo:response/ben-answers", out)

    def test_a_member_quoted_by_name_in_their_own_words_passes(self):
        # Issue 89: report v1 quotes two to five members by name, marked with who said it.
        self.write_report(CLEAN.replace("</main>", f'<p>Ana: <q data-by="ana">{ANA_SAYS}</q></p></main>'))
        code, out, _ = self.check("--draft")
        self.assertEqual(code, 0, out)
        self.assertIn("PASS  word for word", out)

    def test_a_quote_marked_with_someone_else_is_caught(self):
        self.write_report(CLEAN.replace("</main>", f'<p>Ben: <q data-by="ben">{ANA_SAYS}</q></p></main>'))
        code, out, _ = self.check("--draft")
        self.assertEqual(code, 1, out)
        self.assertIn("from demo:response/ana-answers", out)

    def test_a_parked_sentence_inside_a_quote_is_still_caught(self):
        self.write_report(CLEAN.replace("</main>", f'<p>Ana: <q data-by="ana">{PARKED}</q></p></main>'))
        code, out, _ = self.check("--draft")
        self.assertEqual(code, 1, out)
        self.assertIn(f"from {FOLDER}/exploration-notes.md", out)

    def test_a_quote_does_not_cover_the_same_words_copied_outside_it(self):
        self.write_report(CLEAN.replace("</main>", f'<p>Ana: <q data-by="ana">{ANA_SAYS}</q></p>'
                                                   f'<p>{ANA_SAYS}</p></main>'))
        code, out, _ = self.check("--draft")
        self.assertEqual(code, 1, out)
        self.assertIn("from demo:response/ana-answers", out)

    def test_a_few_quoted_words_do_not_cover_the_rest_of_the_sentence(self):
        start, rest = ANA_SAYS.split(" to open ", 1)
        self.write_report(CLEAN.replace("</main>", f'<p><q data-by="ana">{start}</q> to open {rest}</p></main>'))
        code, out, _ = self.check("--draft")
        self.assertEqual(code, 1, out)
        self.assertIn("from demo:response/ana-answers", out)

    def test_an_unclosed_quote_ends_with_its_paragraph(self):
        self.write_report(CLEAN.replace("</main>", '<p>Ana: <q data-by="ana">We built the barn ourselves.</p>'
                                                   f'<p>{ANA_SAYS}</p></main>'))
        code, out, _ = self.check("--draft")
        self.assertEqual(code, 1, out)
        self.assertIn("from demo:response/ana-answers", out)

    def test_a_line_break_inside_a_quote_keeps_it_open(self):
        start, rest = ANA_SAYS.split(" where ", 1)
        self.write_report(CLEAN.replace("</main>", f'<p>Ana: <q data-by="ana">{start}<br/>where {rest}</q></p></main>'))
        code, out, _ = self.check("--draft")
        self.assertEqual(code, 0, out)

    def test_json(self):
        self.endorse("ana")
        self.endorse("ben")
        code, out, _ = self.check("--json")
        result = json.loads(out)
        self.assertTrue(result["ok"])
        self.assertEqual(set(result["checks"]), {"guard", "word for word", "endorsements", "workshop parts", "stats"})

    def test_a_stat_without_a_source_is_caught(self):
        # Issue 68: every number tile names its source in the page's stats: comment.
        tiles = ('<div class="year-stats"><div class="stat" data-stat="changes"><span class="stat-number">312'
                 '</span><span class="stat-label">changes to our tools</span></div><div class="stat" '
                 'data-stat="meetings"><span class="stat-number">41</span><span class="stat-label">meetings'
                 '</span></div></div>')
        one = "<!-- stats:\n  changes: git log of the project, 2026\n-->"
        both = "<!-- stats:\n  changes: git log of the project, 2026\n  meetings: holon find --type meeting-notes\n-->"
        self.endorse("ana")
        self.endorse("ben")
        for extra in ((), ("--draft",)):
            self.write_report(CLEAN.replace("</main>", tiles + one + "</main>"))
            code, out, _ = self.check(*extra)
            self.assertEqual(code, 1, out)
            self.assertIn("FAIL  stats", out)
            self.assertIn("meetings", out)
            self.assertNotIn("changes:", out.split("FAIL  stats")[1].split("\n")[1])
            self.write_report(CLEAN.replace("</main>", tiles + both + "</main>"))
            code, out, _ = self.check(*extra)
            self.assertEqual(code, 0, out)
            self.assertIn("PASS  stats", out)
            self.write_report(CLEAN)
            code, out, _ = self.check(*extra)
            self.assertEqual(code, 0, out)
            self.assertIn("no stats on the page", out)
            # The template's own placeholder line is not a source.
            template_tile = tiles.replace('data-stat="changes"', 'data-stat="{{key}}"')
            self.write_report(CLEAN.replace("</main>", template_tile + "<!-- stats:\n  {{key}}: {{source and date}}\n"
                                            "  meetings: holon find --type meeting-notes\n-->" + "</main>"))
            code, out, _ = self.check(*extra)
            self.assertEqual(code, 1, out)
            self.assertIn("FAIL  stats", out)

    def test_a_document_outside_a_flow_is_refused(self):
        self.ok("add", "artifact", "--type", "document", "--title", "Loose", "--set",
                f'files=["{FOLDER}/report.html"]', "--why", "x")
        code, _, err = cli(self.root, "publish-check", "demo:document/loose")
        self.assertEqual(code, 1)
        self.assertIn("--run", err)
        code, out, _ = cli(self.root, "publish-check", "demo:document/loose", "--run", RUN)
        self.assertIn("FAIL  endorsements", out)


class SentencesTest(unittest.TestCase):
    def test_sentences_skip_short_ones_and_comments(self):
        found = publish.sentences("Yes. <!-- a comment with more than eight words in it here -->\n"
                                  "- We want to build a network of repair studios across the region.")
        self.assertEqual(found, ["We want to build a network of repair studios across the region."])

    def test_normalise_ignores_case_quotes_and_punctuation(self):
        self.assertEqual(publish.normalise("We’re  HERE, now!"), publish.normalise("we're here now"))


class PdfTest(unittest.TestCase):
    def test_count_pages(self):
        self.assertEqual(pdf.count_pages(b"<< /Type /Pages /Count 2 >> << /Type /Page >> <</Type/Page/X 1>>"), 2)

    def test_a_named_browser_wins_and_a_missing_one_is_none(self):
        self.assertEqual(pdf.find_browser(env={"IMAGINEERING_BROWSER": "/bin/sh"}), "/bin/sh")
        self.assertIsNone(pdf.find_browser(env={"IMAGINEERING_BROWSER": "/no/such/browser"}))

    def test_the_command_prints_without_headers(self):
        line = pdf.command("chrome", "/tmp/r.html", "/tmp/r.pdf", "/tmp/p")
        self.assertIn("--headless", line)
        self.assertIn("--no-pdf-header-footer", line)
        self.assertIn("--print-to-pdf=/tmp/r.pdf", line)
        self.assertTrue(line[-1].startswith("file:///") and line[-1].endswith("/r.html"), line[-1])

    def test_doc_page_pdf_wants_a_page(self):
        import tempfile

        with tempfile.TemporaryDirectory() as folder:
            code, _, err = cli(Path(folder), "doc-page", "--pdf", "notes.md", who=None)
        self.assertEqual(code, 2)
        self.assertIn("isn't an HTML page", err)

    @unittest.skipUnless(pdf.find_browser(), "no headless browser on this computer")
    def test_the_report_template_prints_within_two_pages(self):
        import tempfile

        with tempfile.TemporaryDirectory() as folder:
            templates = PLUGIN / "processes" / "state-of-the-nation" / "templates"
            shutil.copy(templates / "report-print.css", folder)
            page = Path(folder) / "report.html"
            page.write_text((templates / "report.html").read_text(encoding="utf-8"), encoding="utf-8")
            out, pages, _ = pdf.print_pdf(page)
            self.assertTrue(out.is_file())
            self.assertIn(pages, (1, 2))  # the empty template fits on one; a real report fills two


if __name__ == "__main__":
    unittest.main()

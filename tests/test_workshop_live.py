"""A workshop held live (17 December 2026): everything the room is asked to react to is on the screen, put
there only by `holon workshop`, pushed to the page with no reload, and logged with its time."""

import json
import os
import shutil
import tempfile
import threading
import time
import unittest
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

from tests.support import PLUGIN

from holonlib import workshoplive as live
from holonlib import workshopready

SLIDE = """
  <section class="section workshop-slide" id="q1" aria-labelledby="q1-title">
    <h2 id="q1-title" tabindex="-1" class="ws-asked">We answered: What must 2027 prove?</h2>
    <div class="ws-grid">
      <div class="ws-answers">
        <div class="ws-answer" data-speaker="ana" data-after="ben"><h3>Ana</h3><p class="ws-written">Three clients.</p><div class="ws-said" data-said="ana"></div></div>
        <div class="ws-answer" data-speaker="ben"><h3>Ben</h3><p class="ws-written ws-none">To say in the room</p><div class="ws-said" data-said="ben"></div></div>
      </div>
      <div class="ws-steps">
      <ol class="ws-list">
        <li class="ws-step" data-kind="discuss"><div class="ws-icon"></div><div class="ws-step-body"><h3 class="ws-q">Discuss.</h3><p class="ws-order">Speaking order: Ben, then Ana</p><div class="ws-a"></div></div><button class="ws-check"></button></li>
        <li class="ws-step" data-kind="decide"><div class="ws-icon"></div><div class="ws-step-body"><h3 class="ws-q">Which result?</h3><p class="ws-order">Speaking order: Ben, then Ana</p><div class="ws-a"></div></div><button class="ws-check"></button></li>
      </ol>
      </div>
    </div>
  </section>
"""


def page_with(slides):
    return ("<!doctype html><html><head><link rel=\"stylesheet\" href=\"viewer/workshop.css\"></head><body>"
            "<main>" + slides + "</main>\n<script src=\"viewer/workshop-live.js\" data-workshop-live></script>\n"
            "</body></html>")


class LiveStateTest(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.page = self.dir / "workshop.html"
        self.page.write_text(page_with(SLIDE), encoding="utf-8")

    def tearDown(self):
        shutil.rmtree(self.dir)

    def test_the_page_outline_comes_from_its_html(self):
        [slide] = live.outline(self.page)
        self.assertEqual(slide["id"], "q1")
        self.assertEqual(slide["steps"], 2)
        self.assertEqual(slide["speakers"], {"ana": "Ana", "ben": "Ben"})

    def test_a_proposal_is_on_screen_and_agreed_only_with_everyones_yes(self):
        live.propose(self.page, "One client renews in June.", step=1, slide="q1")
        state = live.load(self.page)
        self.assertEqual(state["slides"]["q1"]["steps"]["1"]["status"], "proposed")
        with self.assertRaisesRegex(live.Refused, "no yes yet from Ana"):
            live.agree(self.page, step=1, by=["ben"], slide="q1")
        live.agree(self.page, step=1, by=["ben", "ana"], slide="q1")
        step = live.load(self.page)["slides"]["q1"]["steps"]["1"]
        self.assertEqual((step["status"], step["done"]), ("agreed", True))

    def test_nothing_is_agreed_that_was_never_proposed_on_screen(self):
        with self.assertRaisesRegex(live.Refused, "propose it first, on screen"):
            live.agree(self.page, step=2, by=["ana", "ben"], slide="q1")

    def test_a_step_left_open_says_so(self):
        live.propose(self.page, "Two clients.", step=2, slide="q1")
        live.left_open(self.page, step=2, slide="q1", note="Ana wants two; Ben one.")
        step = live.load(self.page)["slides"]["q1"]["steps"]["2"]
        self.assertEqual(step["status"], "open")
        self.assertIn("Ben one", step["note"])

    def test_refuses_a_step_or_person_the_slide_does_not_have(self):
        with self.assertRaisesRegex(live.Refused, "no step 3"):
            live.propose(self.page, "x", step=3, slide="q1")
        with self.assertRaisesRegex(live.Refused, "no place on slide q1"):
            live.say(self.page, "zoe", "gist", "full", slide="q1")
        with self.assertRaisesRegex(live.Refused, "no slide"):
            live.ask(self.page, "x", slide="nope")

    def test_every_word_said_goes_to_the_log_and_the_answers_file(self):
        live.say(self.page, "ben", "Renewal, not signature.", "The proof is a renewal, not a signature.", slide="q1")
        log = live.read_log(self.page)
        self.assertEqual(log[-1]["kind"], "said")
        self.assertEqual(log[-1]["text"], "The proof is a renewal, not a signature.")
        self.assertIn("at", log[-1])
        answers = live.files(self.page)["answers"].read_text(encoding="utf-8")
        self.assertIn("## We answered: What must 2027 prove?", answers)
        self.assertIn("**Ben**", answers)
        self.assertIn("The proof is a renewal, not a signature.", answers)

    def test_questions_asked_and_points_parked_are_on_screen(self):
        live.ask(self.page, "Who owns renewals?", slide="q1")
        live.answer(self.page, "q1", "Ben.", slide="q1")
        live.park(self.page, "Pricing in year two", slide="q1")
        live.note(self.page, "todos", "Ben: call the clients.")
        state = live.load(self.page)
        self.assertEqual(state["slides"]["q1"]["asked"][0]["status"], "answered")
        self.assertEqual(state["parked"][0]["from"], "q1")
        self.assertEqual(state["readback"]["todos"][0]["text"], "Ben: call the clients.")

    def test_close_writes_the_state_into_the_page_before_its_script(self):
        live.say(self.page, "ben", "Renewal.", "Renewal.", slide="q1")
        live.close(self.page)
        text = self.page.read_text(encoding="utf-8")
        self.assertLess(text.index('id="ws-state"'), text.index("workshop-live.js"))
        live.close(self.page)  # a second close replaces it
        self.assertEqual(self.page.read_text(encoding="utf-8").count('id="ws-state"'), 1)

    def test_the_summary_counts_words_first_speakers_and_open_steps(self):
        live.click(self.page, "slide", "q1")
        live.say(self.page, "ben", "a", "one two three", slide="q1")
        live.say(self.page, "ana", "b", "one two", slide="q1")
        live.propose(self.page, "x", step=1, slide="q1")
        result = live.summary(self.page)
        self.assertEqual(result["words"], {"ben": 3, "ana": 2})
        self.assertEqual(result["spoke_first"], {"ben": 1})
        self.assertEqual(result["steps"]["proposed"], ["q1/1"])


class ServerTest(unittest.TestCase):
    """The server pushes a change to the page over server-sent events, and takes the host's clicks."""

    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.page = self.dir / "workshop.html"
        self.page.write_text(page_with(SLIDE), encoding="utf-8")
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), live.handler_for(self.dir))
        self.server.daemon_threads = True
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.base = f"http://127.0.0.1:{self.server.server_address[1]}"

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        shutil.rmtree(self.dir)

    def test_a_click_is_logged_and_a_change_is_pushed(self):
        request = urllib.request.Request(self.base + "/_ws/click", method="POST",
                                         data=json.dumps({"page": "/workshop.html", "action": "done", "slide": "q1",
                                                          "step": 1, "done": True}).encode(),
                                         headers={"Content-Type": "application/json"})
        self.assertEqual(urllib.request.urlopen(request, timeout=5).status, 200)
        self.assertTrue(live.load(self.page)["slides"]["q1"]["steps"]["1"]["done"])
        self.assertEqual(live.read_log(self.page)[-1]["kind"], "done")

        stream = urllib.request.urlopen(self.base + "/_ws/events?page=/workshop.html", timeout=5)
        first = stream.readline().decode()
        self.assertEqual(first.strip(), "event: state")
        stream.readline(), stream.readline()
        time.sleep(0.05)
        live.propose(self.page, "Pushed.", step=2, slide="q1")
        events = []
        for _ in range(12):
            line = stream.readline().decode().strip()
            events.append(line)
            if line.startswith("data:") and "Pushed." in line:
                break
        self.assertTrue(any("Pushed." in e for e in events), events)
        stream.close()

    def test_only_pages_in_the_project_are_served_as_state(self):
        with self.assertRaises(urllib.error.HTTPError):
            urllib.request.urlopen(self.base + "/_ws/state?page=/../etc/passwd", timeout=5)


class ReadyChecksTest(unittest.TestCase):
    def test_who_has_not_written_speaks_first(self):
        self.assertTrue(workshopready.order_check(page_with(SLIDE))["ok"])
        wrong = SLIDE.replace("Speaking order: Ben, then Ana", "Speaking order: Ana, then Ben")
        result = workshopready.order_check(page_with(wrong))
        self.assertFalse(result["ok"])
        self.assertIn("has no written answer", result["lines"][0])

    def test_the_written_answers_wait_for_who_has_not_written(self):
        result = workshopready.order_check(page_with(SLIDE.replace(' data-after="ben"', "")))
        self.assertFalse(result["ok"])
        self.assertIn("data-after", result["lines"][0])

    def test_with_everyone_written_the_opener_rotates(self):
        both = SLIDE.replace('<p class="ws-written ws-none">To say in the room</p>', '<p class="ws-written">One.</p>')
        same = both + both.replace('id="q1"', 'id="q2"')
        self.assertFalse(workshopready.order_check(page_with(same))["ok"])
        rotated = both + both.replace('id="q1"', 'id="q2"').replace("Ben, then Ana", "Ana, then Ben")
        self.assertTrue(workshopready.order_check(page_with(rotated))["ok"])

    def test_the_shared_design_and_script_are_in_the_viewer(self):
        for name in ("workshop.css", "workshop-live.js"):
            self.assertTrue((PLUGIN / "pages" / name).is_file(), name)
        script = (PLUGIN / "pages" / "workshop-live.js").read_text(encoding="utf-8")
        self.assertNotIn("location.reload(", script)
        self.assertNotIn("setInterval(function () { fetch", script)


class WorkshopLessonsTest(unittest.TestCase):
    """What the Spatial Futures workshop of 18 December 2026 taught: a check is everyone's yes, the assistant
    talks to the host on the page, and a slide never shows a document the room has already changed."""

    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.page = self.dir / "workshop.html"
        self.page.write_text(page_with(SLIDE), encoding="utf-8")

    def tearDown(self):
        shutil.rmtree(self.dir)


    def test_checking_off_a_proposal_means_everyone_agreed(self):
        live.propose(self.page, "One client renews in June.", step=2, slide="q1")
        live.click(self.page, "done", "q1", step=2, done=True)
        step = live.load(self.page)["slides"]["q1"]["steps"]["2"]
        self.assertEqual((step["status"], sorted(step["by"]), step["via"]), ("agreed", ["ana", "ben"], "check"))
        self.assertIn("agreed", [e["kind"] for e in live.read_log(self.page)])
        live.click(self.page, "done", "q1", step=2, done=False)
        step = live.load(self.page)["slides"]["q1"]["steps"]["2"]
        self.assertEqual((step["status"], step["by"], step["done"]), ("proposed", [], False))

    def test_checking_off_a_step_with_nothing_proposed_only_marks_it_done(self):
        live.click(self.page, "done", "q1", step=1, done=True)
        step = live.load(self.page)["slides"]["q1"]["steps"]["1"]
        self.assertTrue(step["done"])
        self.assertNotIn("status", step)

    def test_the_assistant_s_notice_is_on_the_page_and_the_host_clicks_it_away(self):
        live.notice(self.page, "Who said the last part: Ana or Ben?")
        self.assertEqual(live.load(self.page)["notice"]["text"], "Who said the last part: Ana or Ben?")
        live.click(self.page, "dismiss", "q1")
        self.assertIsNone(live.load(self.page)["notice"])
        live.notice(self.page, "Again.")
        live.notice(self.page, None)
        self.assertIsNone(live.load(self.page)["notice"])

    def test_the_readback_leads_with_three_agreed_and_three_open_each_with_its_type(self):
        """Victor, after the workshop: key points, not every yes; an announcement is not a decision."""
        for n in range(3):
            live.note(self.page, "agreed", f"Decision {n}", "decision")
            live.note(self.page, "open", f"Question {n}")
        with self.assertRaises(live.Refused):
            live.note(self.page, "agreed", "A fourth", "direction")
        with self.assertRaises(live.Refused):
            live.note(self.page, "open", "A fifth")
        with self.assertRaises(live.Refused):
            live.note(self.page, "more", "Futures take place.")
        live.note(self.page, "more", "Futures take place.", "announcement")
        state = live.load(self.page)["readback"]
        self.assertEqual([i["type"] for i in state["open"]], ["question"] * 3)
        self.assertEqual(state["more"][0]["type"], "announcement")

    def test_an_announcement_cannot_be_a_clearly_agreed_key_point(self):
        with self.assertRaises(live.Refused) as refused:
            live.note(self.page, "agreed", "Futures take place.", "announcement")
        self.assertIn("--card more", str(refused.exception))

    def test_the_summary_counts_words_and_turns_on_each_slide(self):
        live.say(self.page, "ana", "Two lines.", "one two three four", "q1")
        live.say(self.page, "ben", "Two lines.", "one two", "q1")
        talk = live.summary(self.page)["talk_per_slide"]["q1"]
        self.assertEqual((talk["words"], talk["turns"], talk["by"]), (6, 2, {"ana": 4, "ben": 2}))
        self.assertTrue(any("Talk per slide" in line for line in live.report_lines("summary", live.summary(self.page))))

    def test_the_page_draws_the_readback_by_card_and_warns_past_a_slide_s_minutes(self):
        script = (PLUGIN / "pages" / "workshop-live.js").read_text(encoding="utf-8")
        css = (PLUGIN / "pages" / "workshop.css").read_text(encoding="utf-8")
        for hook in ("data-card", "dataset.card", "ws-type", "ws-over"):
            self.assertIn(hook, script)
        self.assertIn(".workshop-timer.ws-over", css)

    def test_a_document_older_than_an_answer_agreed_for_it_is_shown_as_behind(self):
        feeding = SLIDE.replace('data-kind="decide"', 'data-kind="decide" data-feeds="plan"')
        doc_slide = ('<section class="section workshop-slide" id="plan" data-title="Plan"><h2 id="plan-title">Plan</h2>'
                     '<div class="ws-grid ws-review"><div class="ws-doc"><iframe src="plan.html#s2"></iframe></div>'
                     '<div class="ws-steps"><ol class="ws-list"><li class="ws-step" data-kind="decide"></li></ol></div></div></section>')
        self.page.write_text(page_with(feeding + doc_slide), encoding="utf-8")
        doc = self.dir / "plan.html"
        doc.write_text("<p>Five personas.</p>", encoding="utf-8")
        old = time.time() - 3600
        os.utime(doc, (old, old))
        self.assertEqual(live.view(self.page)["stale"], {})
        live.propose(self.page, "Three personas.", step=2, slide="q1")
        self.assertEqual(live.view(self.page)["stale"], {}, "a proposal alone changes no document")
        live.agree(self.page, step=2, by=["ana", "ben"], slide="q1")
        self.assertEqual(live.view(self.page)["stale"], {"plan": [{"from": "q1", "step": 2, "title": "q1"}]})
        doc.write_text("<p>Three personas.</p>", encoding="utf-8")
        later = time.time() + 5
        os.utime(doc, (later, later))
        self.assertEqual(live.view(self.page)["stale"], {})

    def test_the_page_draws_the_notice_and_the_documents_behind(self):
        script = (PLUGIN / "pages" / "workshop-live.js").read_text(encoding="utf-8")
        for needed in ("drawNotice", "drawStale", "action: 'dismiss'", "Updating from: "):
            self.assertIn(needed, script)
        css = (PLUGIN / "pages" / "workshop.css").read_text(encoding="utf-8")
        for needed in ("#ws-notice", ".ws-stale", ".ws-carried-item.is-open"):
            self.assertIn(needed, css)


if __name__ == "__main__":
    unittest.main()

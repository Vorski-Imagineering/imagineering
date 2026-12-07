#!/usr/bin/env python3
"""Build an invented sample project for checking pages and rehearsing skills.

    python3 tests/make_sample.py OUT_FOLDER

Everything goes through holon.py, as in real use. The people and organisations are made up.
"""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

PLUGIN = Path(__file__).resolve().parent.parent
RUN = "demo:run/chapter-2"
QRUN = "demo:run/goals-questionnaire"


def holon(out, when, *args, who="ana", stdin=None):
    env = dict(os.environ, HOLON_NOW=when, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
    tool = out / ".imagineering" / "holon.py"
    if not tool.exists():
        tool = PLUGIN / "tools" / "holon.py"
    result = subprocess.run([sys.executable, str(tool), *args, "--root", str(out), "--who", who], env=env,
                            input=stdin, capture_output=True, text=True)
    if result.returncode:
        raise SystemExit(f"holon.py {' '.join(args)} failed:\n{result.stderr}")
    return result.stdout.strip()


def build(out):
    out = Path(out)
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    subprocess.run(["git", "init", "-q", "-b", "main", str(out)], check=True)
    d = "2026-11-02T09:00:00+00:00"
    holon(out, d, "init", "--name", "Riverside Cooperative", "--short", "demo", "--kind", "project",
          "--description", "A cooperative bakery and community kitchen, planned by three partner organisations.",
          "--plugin", str(PLUGIN), "--why", "sample project")
    for name, org, role in (("Ana", "Acme Partners", "Leads the business plan and the partners' circle."),
                            ("Ben", "Bolt Studio", "Designs the space and the community programme."),
                            ("Chiara", "Riverside Council", "Advises on permits and public funding.")):
        holon(out, d, "add", "person", "--name", name, "--organisation", org, "--role", role, "--why", "sample")

    outline = [{"id": "what-are-we-doing", "heading": "What are we doing?", "points": ["Goals", "Definition of success"],
                "step": "goals"},
               {"id": "who-do-we-need", "heading": "Who do we need?", "points": [], "step": "people"},
               {"id": "business-model", "heading": "Business model review", "points": [], "step": "business-model"},
               {"id": "organisation", "heading": "The organisation we need",
                "points": ["Sales pipeline", "Partnerships"], "step": "organisation"}]
    holon(out, "2026-11-03T09:00:00+00:00", "start-run", "plan-a-chapter", "--title", "Chapter 2, spring 2027",
          "--slug", "chapter-2", "--participants", "ana,ben,chiara", "--deadline", "2027-01-31",
          "--outline", json.dumps(outline), "--why", "plan the spring opening")
    sections = [
        {"outline": "what-are-we-doing", "intended": "Open a test kitchen by October.",
         "happened": "The kitchen opened for four weekends in November; weekday use stayed low.",
         "carries_forward": "Weekday demand is the open question.", "evidence": "observed",
         "sources": [{"title": "Kitchen bookings, Nov 2026", "url": "https://example.org/bookings"}]},
        {"outline": "who-do-we-need", "intended": "Hire a head baker.", "happened": "",
         "carries_forward": "", "evidence": None, "sources": []},
        {"outline": "business-model", "intended": "Membership plus bread subscriptions.",
         "happened": "Forty people pre-registered; nobody has paid yet.",
         "carries_forward": "Test whether people will pay before the spring.", "evidence": "reported",
         "sources": [{"title": "Pre-registration sheet", "url": "https://example.org/prereg"}]},
    ]
    holon(out, "2026-11-04T09:00:00+00:00", "add", "artifact", "--type", "review", "--title",
          "The last chapter: May to October 2026", "--run", RUN, "--step", "look-back", "--state",
          "drafted, for the team to check", "--set", "sections=-", "--why", "sample look-back",
          stdin=json.dumps(sections))
    holon(out, "2026-11-04T09:05:00+00:00", "give", RUN, "look-back", "--artifact",
          "demo:review/the-last-chapter-may-to-october-2026", "--why", "review ready")
    holon(out, "2026-11-05T09:00:00+00:00", "step", RUN, "goals", "--why", "start on goals")

    holon(out, "2026-11-05T10:00:00+00:00", "start-run", "questionnaire", "--title", "Goals questionnaire",
          "--participants", "ana,ben", "--deadline", "2026-11-20", "--parent", RUN, "--why", "hear everyone first")
    questions = [{"id": "q1", "text": "What should the cooperative have done by the end of spring?",
                  "help": "One or two outcomes you'd be proud of."},
                 {"id": "q2", "text": "How will we know it worked?", "help": "Something we could count or see."}]
    holon(out, "2026-11-05T10:10:00+00:00", "add", "artifact", "--type", "questionnaire", "--title",
          "Goals for the spring", "--run", QRUN, "--step", "draft", "--set",
          'body="Before we meet, each of us says what spring should achieve."', "--set", "questions=-",
          "--why", "drafted", stdin=json.dumps(questions))
    holon(out, "2026-11-05T10:15:00+00:00", "give", QRUN, "draft", "--artifact", "demo:questionnaire/goals-for-the-spring",
          "--why", "questions ready")
    answers = [{"question": "q1", "text": "Weekday lunches running, with **twenty** regulars."},
               {"question": "q2", "text": "Members paying monthly, not just registered."}]
    holon(out, "2026-11-06T16:00:00+00:00", "add", "artifact", "--type", "response", "--title",
          "Ana's answers: Goals for the spring", "--run", QRUN, "--step", "answer", "--set",
          "for=demo:questionnaire/goals-for-the-spring", "--set", "by=ana", "--set", "answers=-",
          "--why", "Ana answered", stdin=json.dumps(answers))
    holon(out, "2026-11-06T16:01:00+00:00", "give", QRUN, "answer", "--artifact",
          "demo:response/ana-s-answers-goals-for-the-spring", "--why", "answered")

    holon(out, "2026-11-07T09:00:00+00:00", "add", "artifact", "--type", "decision", "--title",
          "Weekday lunches come first", "--run", RUN, "--step", "goals", "--state", "agreed", "--band", "finished",
          "--set", "outline=what-are-we-doing", "--set", 'by=["ana","chiara"]', "--set",
          'body="We open weekday lunches before weekend events, because the kitchen sits idle on weekdays."',
          "--why", "agreed on a call", who="chiara")
    holon(out, "2026-11-20T09:00:00+00:00", "add", "artifact", "--type", "meeting-notes", "--title",
          "Partners' call notes", "--set", "held_on=2026-11-18", "--set", 'attended=["ana","ben","chiara"]',
          "--set", 'body="Talked through the weekday lunches and who staffs them."', "--why", "logged a past call")
    holon(out, "2026-11-20T09:05:00+00:00", "add", "artifact", "--type", "decision", "--title",
          "Weekday lunches start in March", "--state", "agreed", "--set", "decided_on=2026-11-18",
          "--set", 'by=["ana","ben","chiara"]', "--set", "source=demo:meeting-notes/partners-call-notes",
          "--set", "replaces=demo:decision/weekday-lunches-come-first",
          "--set", 'body="Weekday lunches open in March, once the licence is through; weekends stay as they are."',
          "--why", "decided on the partners' call")
    holon(out, "2026-11-20T09:10:00+00:00", "add", "artifact", "--type", "decision", "--title",
          "Hire a part-time cook", "--state", "proposed", "--set", "decided_on=2026-11-18",
          "--set", 'by=["ana"]', "--set", "source=demo:meeting-notes/partners-call-notes",
          "--set", 'body="Proposed to the board: a part-time cook for weekday lunches."',
          "--why", "put to the board")
    holon(out, "2026-11-07T09:05:00+00:00", "add", "artifact", "--type", "to-do", "--title",
          "Ask the council about a food licence", "--run", RUN, "--step", "goals", "--set", "owner=chiara",
          "--set", 'due="2026-11-28"', "--why", "agreed on a call", who="chiara")
    holon(out, "2026-11-07T18:00:00+00:00", "checkin", "--did", "Drafted the goals questionnaire and answered it.",
          "--next", "Wait for Ben, then meet.", "--need", "Ben's answers by the 20th.")
    return out


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    print(build(sys.argv[1]))

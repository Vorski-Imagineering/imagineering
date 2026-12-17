#!/usr/bin/env python3
"""Outreach workload estimate: a plan (JSON) in, a dated week-by-week and day-by-day estimate (Markdown) out.

    python3 estimate.py plan.json [--days] [--out estimate.md]

The plan says who reaches out to which segment, how much, over which weeks, and who has how many hours.
Times and rates default to reference.md; a plan can override any of them. Standard library only.
"""

import argparse
import datetime as dt
import json
import math
import sys
from collections import defaultdict

# Minutes per item, (with AI help, by hand). From reference.md, "Time per task".
TIMES = {
    "list_per_100": (90, 195),        # build and check a target list, per 100 contacts
    "request": (7, 17),               # research an account and write the connection note
    "message_after_accept": (2.5, 5),
    "follow_up": (1.5, 4),
    "phone_attempt": (7, 10),
    "call": (55, 72),                 # discovery call: prep, call, notes
    "proposal": (90, 180),
    "post": (30, 68),
    "case_study": (120, 240),
    "testimonial": (25, 38),
    "metrics": (18, 52),              # weekly metrics update
}
# Funnel, as shares. From reference.md, "Benchmarks". low / mid / high.
RATES = {
    "accept": (0.18, 0.25, 0.30),
    "reply_of_accepted": (0.10, 0.15, 0.20),
    "calls_per_100_requests": (1, 2, 3),
    "phone_calls_per_attempt": (0.03, 0.05, 0.08),
    "proposals_per_call": (0.3, 0.5, 0.6),
}
FOLLOW_UPS = 2                        # touches after the first message
LIMIT = 100                           # LinkedIn connection requests per sender per week (unofficial)
MIN_TO_COMPARE = 130                  # contacts per segment before a difference between segments means much
# Channel rules, our reading (not legal advice); reference.md, "The law".
LAW = {
    ("email", "ES"): "cold email needs prior consent (LSSI art. 21)",
    ("email", "DE"): "cold email needs prior express consent, also B2B (UWG §7(2) no. 3)",
    ("email", "AT"): "cold email needs prior consent (TKG 2021 §174)",
    ("email", "PT"): "email to named people needs consent; companies only, after checking the opt-out list (Lei 41/2004)",
    ("phone", "DE"): "cold calls to businesses need at least presumed consent (UWG §7(2) no. 2)",
    ("phone", "AT"): "cold calls need prior consent (TKG 2021 §174)",
    ("phone", "ES"): "commercial calls need consent or another legal basis; check Lista Robinson (Ley 11/2022 art. 66)",
}
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri"]


def monday(d):
    return d - dt.timedelta(days=d.weekday())


def fmt(d):
    return f"{d.day} {d.strftime('%b')}"


def hours(m):
    return round(m / 60, 1)


class Estimate:
    def __init__(self, plan):
        self.plan = plan
        self.ai = plan.get("ai", True)
        self.times = {k: v[0 if self.ai else 1] for k, v in TIMES.items()}
        self.times.update(plan.get("times", {}))
        self.rates = dict(RATES)
        self.rates.update({k: tuple(v) for k, v in plan.get("rates", {}).items()})
        self.limit = plan.get("limit_per_sender_per_week", LIMIT)
        self.start = monday(dt.date.fromisoformat(plan["start"]))
        self.setup = plan.get("setup_weeks", 1)
        self.send = plan["send_weeks"]
        self.after = plan.get("decide_weeks", 1)
        self.weeks = self.setup + self.send + self.after
        self.holidays = {dt.date.fromisoformat(h) for h in plan.get("holidays", [])}
        self.people = plan.get("people", {})
        self.work = defaultdict(lambda: defaultdict(float))   # work[week][person] = minutes
        self.notes = defaultdict(lambda: defaultdict(list))   # notes[week][person] = [what]
        self.days = defaultdict(list)                          # days[(week, person)] = [(minutes, what, day or None)]
        self.requests = defaultdict(float)                     # requests[(week, sender)] = connection requests
        self.flags = []

    def add(self, week, person, minutes, what, day=None):
        if not person or minutes <= 0 or not 0 <= week < self.weeks:
            return
        self.work[week][person] += minutes
        self.notes[week][person].append(f"{what} {hours(minutes):g} h")
        self.days[(week, person)].append((minutes, what, day))

    def workdays(self, week):
        first = self.start + dt.timedelta(weeks=week)
        return [first + dt.timedelta(days=i) for i in range(5) if first + dt.timedelta(days=i) not in self.holidays]

    def build(self):
        t, r = self.times, self.rates
        send_weeks = range(self.setup, self.setup + self.send)
        per_sender = defaultdict(lambda: defaultdict(float))
        self.funnel, samples = [], []
        for seg in self.plan.get("segments", []):
            name, total = seg["name"], seg.get("requests", 0)
            sender = seg.get("sender")
            per_week = total / self.send if self.send else 0
            for w in send_weeks:
                per_sender[w][sender] += per_week
            # Lists: built in the last setup week, or each send week for that week's contacts.
            list_owner = seg.get("list_owner", sender)
            if seg.get("list_build", "setup") == "setup" and self.setup:
                self.add(self.setup - 1, list_owner, total / 100 * t["list_per_100"], f"list for {name}")
            else:
                for w in send_weeks:
                    self.add(w, list_owner, per_week / 100 * t["list_per_100"], f"list for {name}")
            acc = r["accept"][1]
            for w in send_weeks:
                self.requests[(w, sender)] += per_week
                self.add(w, sender, per_week * t["request"], f"{name}: requests")
                accepted = per_week * acc
                # The first message lands this week; follow-ups the next two weeks.
                self.add(w, sender, accepted * t["message_after_accept"], f"{name}: messages")
                for k in range(1, FOLLOW_UPS + 1):
                    self.add(w + k, sender, accepted * t["follow_up"], f"{name}: follow-ups")
            # Phone attempts, spread over the send weeks.
            attempts = seg.get("phone_attempts", 0)
            for w in send_weeks:
                self.add(w, seg.get("phone_owner", sender), attempts / self.send * t["phone_attempt"], f"{name}: phone")
            # Calls come a week after the requests; proposals a week after the calls.
            calls = total / 100 * r["calls_per_100_requests"][1] + attempts * r["phone_calls_per_attempt"][1]
            props = calls * r["proposals_per_call"][1]
            caller = seg.get("calls_owner", sender)
            for w in send_weeks:
                self.add(w + 1, caller, calls / self.send * t["call"], f"{name}: calls")
                self.add(w + 2, seg.get("proposal_owner", caller), props / self.send * t["proposal"], f"{name}: proposals")
            for _ in range(seg.get("samples", 0)):
                samples.append((seg.get("sample_owner"), seg.get("sample_hours", 12) * 60, name))
            lo = {k: v[0] for k, v in r.items()}
            hi = {k: v[2] for k, v in r.items()}
            mid = {k: v[1] for k, v in r.items()}
            self.funnel.append((name, total, attempts, [self._funnel(total, attempts, x) for x in (lo, mid, hi)]))
            if total and total < MIN_TO_COMPARE:
                self.flags.append(f"{name}: {total} contacts is under {MIN_TO_COMPARE}, too few to compare with other segments; only large differences will show.")
            for ch in seg.get("channels", ["linkedin"]):
                for c in seg.get("countries", []):
                    if (ch, c) in LAW:
                        self.flags.append(f"{name}, {ch} in {c}: {LAW[(ch, c)]}. Check with a lawyer first.")
        # Free samples (test views) go to their maker's least busy week, from the second send week on:
        # nobody makes one before a prospect has replied.
        eligible = list(range(self.setup + 1, self.setup + self.send + 1)) or [self.setup]
        for owner, minutes, name in samples:
            week = min(eligible, key=lambda w: (self.work[w].get(owner, 0), w))
            self.add(week, owner, minutes, f"{name}: free sample")
        for w, senders in per_sender.items():
            for s, n in senders.items():
                if n > self.limit:
                    self.flags.append(f"{self.week_label(w)}: {s} would send {math.ceil(n)} connection requests, over the {self.limit} a week LinkedIn tolerates. Add a sender or stretch the weeks.")
        # Content, set-up tasks and the weekly check.
        content = self.plan.get("content", {})
        for person, n in content.get("posts_per_week", {}).items():
            for w in range(self.weeks):
                self.add(w, person, n * t["post"], "posts")
        for cs in content.get("case_studies", []):
            self.add(cs["week"], cs["owner"], t["case_study"], "case study")
        tm = content.get("testimonials")
        if tm:
            self.add(tm.get("week", 0), tm["owner"], tm["count"] * t["testimonial"], "testimonials")
        for task in self.plan.get("setup_tasks", []):
            owners = task["owner"] if isinstance(task["owner"], list) else [task["owner"]]
            for o in owners:
                self.add(task.get("week", 0), o, task["hours"] * 60, task["task"])
        metrics = self.plan.get("metrics_owner")
        for w in range(self.setup, self.weeks):
            self.add(w, metrics, t["metrics"], "weekly metrics")
        check = self.plan.get("weekly_check", {"minutes": 15})
        for w in range(self.setup, self.weeks):
            for p in self.people:
                self.add(w, p, check["minutes"], "weekly check", day=-1)
        dec = self.plan.get("decision_meeting_minutes", 60)
        for p in self.people:
            self.add(self.weeks - 1, p, dec, "keep-or-drop decision", day=-1)
        for w in range(self.weeks):
            for p, m in self.work[w].items():
                cap = self.people.get(p, {}).get("hours_per_week")
                if cap and m / 60 > cap:
                    self.flags.append(f"{self.week_label(w)}: {p} has {hours(m):g} h of work against {cap} h available.")

    def _funnel(self, requests, attempts, r):
        accepted = requests * r["accept"]
        replies = accepted * r["reply_of_accepted"]
        calls = requests / 100 * r["calls_per_100_requests"] + attempts * r["phone_calls_per_attempt"]
        return accepted, replies, calls, calls * r["proposals_per_call"]

    def week_label(self, w):
        if w < self.setup:
            return f"Set up {w + 1}" if self.setup > 1 else "Set up"
        if w < self.setup + self.send:
            return f"Send {w - self.setup + 1}"
        return "Follow up and decide"

    def render(self, days=False):
        p, out = self.plan, []
        names = list(self.people) or sorted({q for w in self.work.values() for q in w})
        end = self.start + dt.timedelta(weeks=self.weeks - 1)
        decide = self.workdays(self.weeks - 1)[-1]
        out.append(f"# Outreach workload estimate: {p.get('title', 'outreach plan')}\n")
        out.append(f"{fmt(self.start)} to {fmt(end + dt.timedelta(days=4))} {end.year}: {self.setup} set-up, {self.send} sending and "
                   f"{self.after} follow-up week(s). Keep-or-drop decision on **{decide.strftime('%a')} {fmt(decide)}**. "
                   f"Times are {'with AI help for research and drafts' if self.ai else 'by hand'}; every number is an "
                   f"estimate from the skill's reference until the first two weeks replace it.\n")
        out.append("## Week by week (hours)\n")
        out.append("| Week | Dates | " + " | ".join(names) + " | Total |")
        out.append("|---|---|" + "---|" * len(names) + "---|")
        totals = defaultdict(float)
        for w in range(self.weeks):
            wd = self.workdays(w)
            dates = f"{fmt(wd[0])}–{fmt(wd[-1])}" if wd else "holiday"
            row = [hours(self.work[w].get(n, 0)) for n in names]
            for n in names:
                totals[n] += self.work[w].get(n, 0)
            out.append(f"| {self.week_label(w)} | {dates} | " + " | ".join(f"{x:g}" for x in row) + f" | {sum(row):g} |")
        out.append("| **Total** | | " + " | ".join(f"**{hours(totals[n]):g}**" for n in names) +
                   f" | **{hours(sum(totals.values())):g}** |\n")
        out.append("## What each week holds\n")
        for w in range(self.weeks):
            out.append(f"**{self.week_label(w)}**")
            for n in names:
                if self.notes[w].get(n):
                    out.append(f"- {n}: " + "; ".join(self._merge(self.notes[w][n])))
            out.append("")
        out.append("## Expected results (low / middle / high)\n")
        out.append("| Segment | Requests | Phone attempts | Accepted | Replies | Calls | Proposals |")
        out.append("|---|---|---|---|---|---|---|")
        for name, req, att, fs in self.funnel:
            cells = [" / ".join(f"{f[i]:.0f}" for f in fs) for i in range(4)]
            out.append(f"| {name} | {req} | {att} | " + " | ".join(cells) + " |")
        out.append("\nThe middle column drives the hours above. Calls and proposals are single digits: read them as "
                   "stories (log each reply's words), not as statistics.\n")
        out.append("## Checks\n")
        out.extend(f"- {f}" for f in self.flags) if self.flags else out.append("- Nothing over a limit.")
        out.append("")
        out.append("## Calendar\n")
        for w in range(self.weeks):
            wd = self.workdays(w)
            hol = sorted(h for h in self.holidays if monday(h) == self.start + dt.timedelta(weeks=w))
            extra = f" Holiday: {', '.join(fmt(h) for h in hol)}." if hol else ""
            last = f" {wd[-1].strftime('%a')} {fmt(wd[-1])}: weekly check." if wd and w >= self.setup else ""
            out.append(f"- **{self.week_label(w)}**, week of {fmt(self.start + dt.timedelta(weeks=w))}.{last}{extra}")
        out.append(f"- **{decide.strftime('%a')} {fmt(decide)}**: keep-or-drop decision.\n")
        if days:
            out.append("## Day by day\n")
            for w in range(self.weeks):
                wd = self.workdays(w)
                if not wd:
                    continue
                out.append(f"### {self.week_label(w)}\n")
                for i, d in enumerate(wd):
                    parts = []
                    for n in names:
                        m, what = 0.0, []
                        for minutes, label, day in self.days[(w, n)]:
                            if day == -1:
                                if i == len(wd) - 1:
                                    m += minutes
                                    what.append(label)
                            else:
                                m += minutes / len(wd)
                                what.append(label)
                        if m:
                            req = self.requests.get((w, n), 0)
                            req = f"{round(req / len(wd))} requests; " if req else ""
                            groups = dict.fromkeys(x.partition(": ")[0] for x in what)
                            parts.append(f"{n} {hours(m):g} h ({req}{', '.join(groups)})")
                    out.append(f"- **{d.strftime('%a')} {fmt(d)}**: " + "; ".join(parts))
                out.append("")
        return "\n".join(out)

    @staticmethod
    def _merge(items):
        """'Segment: activity 1.5 h' items -> 'Segment 4.2 h (activity, activity)'; others summed by name."""
        sums, parts = defaultdict(float), defaultdict(list)
        for it in items:
            what, h = it.rsplit(" ", 2)[0], float(it.rsplit(" ", 2)[1])
            group, _, act = what.partition(": ")
            sums[group] += h
            if act and act not in parts[group]:
                parts[group].append(act)
        return [f"{k} {round(v, 1):g} h" + (f" ({', '.join(parts[k])})" if parts[k] else "") for k, v in sums.items()]


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    a.add_argument("plan")
    a.add_argument("--days", action="store_true", help="add the day-by-day schedule")
    a.add_argument("--out")
    args = a.parse_args(argv)
    with open(args.plan, encoding="utf-8") as f:
        e = Estimate(json.load(f))
    e.build()
    text = e.render(days=args.days)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(text + "\n")
    else:
        sys.stdout.write(text + "\n")


if __name__ == "__main__":
    main()

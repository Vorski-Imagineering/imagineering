---
name: estimate-outreach
description: Turn an agreed outreach or marketing-test plan (segments or personas, channels, volumes, who sends, who has how many hours) into a dated workload estimate - hours per person week by week and day by day, a calendar with the decision date, expected results, costs, and checks against LinkedIn's limits, people's availability and the law on cold email and calls. Use when someone says "estimate the outreach", "how much work is this plan?", "make a workload estimate and calendar", "can we do this with our people?", "plan January's outreach week by week", or after a workshop agreed whom to contact and how; and again after the first weeks, to re-estimate with real numbers.
---

# Estimate outreach

An outreach plan is only real once everyone can see what it costs them, week by week, with dates. This skill
turns what was agreed into that estimate. It doesn't choose the segments, the hooks or the messages. If
nothing is agreed yet, say so, and offer a draft plan for the team to judge first.

The numbers come from `reference.md` in this skill's folder: LinkedIn's limits, funnel benchmarks, time per
task, the law per country and channel, tools and costs. They are mostly vendor data and estimates, and the
estimate says so. `estimate.py` does the arithmetic, so every total can be checked and rerun.

## 1. Find what was agreed

- **Where to look:** the workshop write-up, the decisions, or the outreach plan in the project's documents.
- **Note for each segment:**
  - the name;
  - the countries;
  - the channels (LinkedIn, phone, email, events);
  - the total requests;
  - who sends, who holds the calls and who writes the proposals;
  - any free samples (test views, mock-ups, audits): how many, who makes them and how long each takes.
- **Note for the plan as a whole:**
  - the content (posts a week, case studies, testimonials);
  - the set-up tasks;
  - who keeps the metrics.

Ask the person only for what is missing. These four are often missing:
- **Hours per person:** the hours each person can really give a week. Ask them; never assume full time.
- **Start date:** usually a Monday.
- **Length:** how many set-up, sending and follow-up weeks.
- **Public holidays:** look them up for each country where the senders work.

## 2. Write the plan as JSON

Copy `example-plan.json` from this skill's folder. Save the plan next to where the estimate will go, in the
project's documents folder (`python3 .imagineering/holon documents-folder` prints it), never in
`.imagineering/`. It can then be rerun later.

The plan fields:
- `start`, `setup_weeks`, `send_weeks`, `decide_weeks` and `holidays`.
- `ai`: whether AI does the research and first drafts.
- `people`, with `hours_per_week` each.
- `segments`: `requests`, `sender`, `calls_owner`, `proposal_owner`, `phone_attempts`, `phone_owner`, `countries`, `channels`, `samples`, `sample_owner`, `sample_hours`, `list_owner` and `list_build` (`setup` or `weekly`).
- `content`, `setup_tasks`, `metrics_owner`, `weekly_check`.
- `times` and `rates`, only to override the reference.

## 3. Run it

```bash
python3 "<this skill's folder>/estimate.py" "<plan.json>" --days --out "<documents folder>/<area>/outreach-estimate.md"
```

It writes:
- hours per person per week, and what each week holds;
- the expected results per segment (low, middle, high);
- the checks;
- a dated calendar with the weekly check and the keep-or-drop decision;
- with `--days`, a day-by-day schedule with each sender's requests per day.

## 4. Settle the checks with the person

Each check names a week and a person, or a segment and a channel. Never quietly change an agreed volume. Put
the options to the person and let them choose:
- **A sender over about 100 requests a week:** add a sender, stretch the weeks or cut the volume.
- **A person over their hours:** move work to someone with time, start a segment a week later, cap the free
  samples or give them only to people who have booked a call, or test fewer segments.
- **A segment under about 130 contacts:** it can't be compared with the others. Either give it more contacts
  or drop it from the comparison.
- **A legal check on email or phone:**
  - take the channel out for that country, or
  - keep it only after a lawyer confirms.

  Never plan cold email to people in Spain, Germany or Austria.

Rerun after each change.

## 5. Write the estimate up

Put a short top above the script's output:
- **What was agreed:** in two or three lines.
- **Where it's tight:** the checks that remain, and what the person chose.
- **Monthly cost:** tools from the reference, plus any one-off costs, such as a legal check.
- **Assumptions:** what the numbers rest on, and that the first two weeks will replace them.

Name segments and people in words. Use the `doc-page` skill if it is going to be sent. To-dos and decisions
(owners, dates) are recorded through `holon`, as the project's `AGENTS.md` says. This skill never writes
project data itself.

## 6. Re-estimate with real numbers

After the first two sending weeks, put the measured rates (`rates`: acceptance, replies, calls per 100
requests) and the real times per task (`times`, in minutes) into the plan. Then rerun and show the person what
changed. Keep the old estimate, so the two can be compared.

Do this again before the keep-or-drop decision. Apply the decision rule from `reference.md` that was written
down before the test.

## Never

- Never plan automated sending on LinkedIn. Automation tools break its terms.
- Never invent a rate or a time and present it as measured.
- Never plan an email list without the legal check for that country.

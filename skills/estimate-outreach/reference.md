# Outreach reference: limits, benchmarks, time per task, the law, tools

Researched 17 December 2026 for a small studio's first LinkedIn-led test in Portugal, Spain, Germany and
Austria. Refresh it when it is more than about six months old, or for other countries.

Tags:
- **[evidence]:** a primary source (the platform, the law, a regulator) or a dataset with a stated method.
- **[reported]:** a vendor or practitioner says so, with no checkable method.
- **[estimate]:** our judgement.

Most figures here are vendor data. LinkedIn publishes no limits and no acceptance rates, and nobody independent
measures reply rates. The legal section is not legal advice. `estimate.py` uses the defaults marked ▶.

## LinkedIn limits (unofficial)

| Item | Figure | Tag |
|---|---|---|
| ▶ Connection requests per sender | about 100 per rolling 7 days; 20–25 a day | [reported] Phantombuster, Taplio |
| Sales Navigator or high Social Selling Index | about 150–200 a week claimed | [reported] vendor, which sells automation |
| Note with a request | 200 characters free, 300 Premium; free accounts get about 3–5 notes a month | [reported], conflicting |
| Messages to existing connections | 100–150 a week said to be safe | [reported] |
| Sales Navigator Core | about €121 a month per seat, 50 InMail credits | [reported] LinkedIn compare-plans page via aggregators |
| Automation tools (PhantomBuster, HeyReach, Waalaxy, Expandi) | break the User Agreement §8.2 (items 2, 3, 4, 13) and the help-page ban on bots and AI agents | [evidence] linkedin.com/legal/user-agreement; LinkedIn help a1341387 |

Volume hurts acceptance. Senders sending fewer than 25 requests a week were nearly twice as likely to reach 40% or more acceptance [reported, vendor survey].

## Benchmarks (vendor data; ranges)

| Metric | Figure | ▶ Default low / mid / high | Tag |
|---|---|---|---|
| Acceptance | 26% (Expandi, 15.1M contacts); 18.7% (Belkins, 14,077) | 18% / 25% / 30% | [reported] belkins.io/blog/linkedin-outreach-study |
| Reply, of messages sent | 7.2% overall; 4.2–10.5% by sector; 17.6% of those who connected | 10% / 15% / 20% of accepted | [reported] same |
| Note vs no note | with a note: 25.3% accept, 8.2% reply; without: 27.6% accept, 5.3% reply | | [reported] same |
| AI-written vs not | 7.3% vs 7.0% reply: no real difference | | [reported] same |
| "Personalised 45% vs generic 15%" | no dataset found; do not plan on it | | [reported, weak] |
| Calls per 100 requests | not published; chained from the figures above | 1 / 2 / 3 | [estimate] |
| Cold phone, a call booked per attempt | not published | 3% / 5% / 8% | [estimate] |
| Proposals per call held | not published | 30% / 50% / 60% | [estimate] |
| Cold email reply | 0.74% (Smartlead median) to 3.4% (Instantly) to about 4.5% (Hunter) | plan on 1–4% | [reported], all email-tool vendors |
| Follow-ups | bring 40–58% of replies; 3–5 touches is the usual advice | ▶ 2 follow-ups after the first message | [reported] Woodpecker, Instantly, Saleshandy, Belkins |

**Cadence** [estimate]:
- Day 0: the request.
- Days 1–3: a message after they accept.
- Days 7–10: a follow-up with a visual or a case.
- Days 17–21: a last short nudge.

## Time per task

There are no independent time studies. Most published figures are for sales staff at large firms.

| Task | ▶ With AI help (min) | ▶ By hand (min) | Basis |
|---|---|---|---|
| Build and check a target list, per 100 contacts | 90 | 195 | [estimate] |
| Research an account and write the note | 7 | 17 | [reported] 10–20 min research (prospeo, salesmotion); [estimate] for AI |
| Message after acceptance | 2.5 | 5 | [estimate] |
| Follow-up | 1.5 | 4 | [estimate] |
| Phone attempt (dial, voicemail or talk, log) | 7 | 10 | [estimate] |
| Discovery call: prep, call, notes | 55 | 72 | [estimate] |
| Proposal | 90 | 180 | [estimate] |
| Free sample (a test view, a mock-up, a short audit) | by the craft. A standard exterior render is about 16 h; a simple one about 8 h | same | [reported] maverickframe.com |
| Social post | 30 | 68 | [estimate] |
| Case study | 120 | 240 | [reported] "a few hours"; [estimate] |
| Testimonial (ask, chase, edit) | 25 | 38 | [estimate] |
| Weekly metrics | 18 | 52 | [estimate] |

**Rough load** [estimate]: 15–20 hours a week per segment by hand, or 10–14 with AI help, for 100 requests a week.

Free samples are the largest single cost. Give them only to people who have replied or booked a call, 3–5 in the whole test.

## The law on cold outreach (our reading, not legal advice)

GDPR applies to every channel:
- a documented legitimate-interest assessment (recital 47; EDPB Guidelines 1/2024);
- an art. 14 notice at first contact, for data collected from LinkedIn;
- an objection to direct marketing honoured at once (art. 21(2));
- a record of each contact's source, date, legal basis and any opt-out.

| | LinkedIn | Cold email | Cold phone | Events |
|---|---|---|---|---|
| Portugal | allowed with conditions | to companies, after checking the opt-out list for legal persons; consent for named people (Lei 41/2004, arts. 13-A and 13-B) | allowed with conditions to companies | allowed |
| Spain | allowed with conditions | **needs prior consent**, even B2B (LSSI art. 21; AEPD report 2018-0164) | consent or another legal basis; Lista Robinson (Ley 11/2022 art. 66, Circular 1/2023) | allowed |
| Germany | unsettled; keep it low-volume and relevant | **needs prior express consent**, also B2B (UWG §7(2) no. 3) | needs at least presumed consent (UWG §7(2) no. 2) | allowed |
| Austria | unsettled | **needs prior consent** (TKG 2021 §174) | **needs prior consent** (TKG 2021 §174) | allowed |

For other countries, look the rules up before estimating, and add them to `LAW` in `estimate.py` if the skill will be used there again.

## Tools (prices change; confirm before buying)

| Tool | Use | Cost | Note |
|---|---|---|---|
| LinkedIn Sales Navigator Core | search, lists, alerts | about €121 / month / seat | one seat for the list-builder is enough |
| AI assistant (Claude, ChatGPT) | research briefs, drafts, translation, call notes, weekly metrics | about $20–30 / seat / month | use a business plan that doesn't train on inputs (GDPR art. 28) |
| HubSpot free CRM | contacts, deals | free: 2 users, about 1,000 contacts | [evidence] HubSpot FAQ |
| Apollo, Clay, Lusha, Lemlist | data and sequences | $37–495 / month | not worth it below a few hundred contacts |
| PhantomBuster, HeyReach, Waalaxy | LinkedIn automation | $19–79 / month | break LinkedIn's terms; don't |

**Typical budget for a first test** [estimate]: €120–170 a month.

## Measuring and deciding

**Track per segment, per week:**
- sent, accepted, replied and positive replies;
- calls booked and calls held;
- free samples given;
- proposals, won and value;
- hours spent.

**Decision rule** [estimate]: write it down before the test, and don't change it after seeing the numbers.
- **Keep:** at least 2 proposals or 5 calls held, and calls per 100 requests at least 1.5 times the others'.
- **Extend two weeks:** 2–4 calls held with good replies but few bookings. Change the message, not the list.
- **Drop:** under 1 call held per 100 requests after 100 or more requests and 4 weeks.
- **A win anywhere:** look at it before cutting.

**Sample size** [estimate; two proportions, 5% false alarm, 80% power]: the contacts needed in each segment to tell two rates apart.

| Rates to tell apart | Contacts per segment |
|---|---|
| Acceptance, 25% vs 40% | about 150 |
| Positive reply, 10% vs 20% | about 200 |
| Booking, 5% vs 15% | about 140 |

Halving the gap roughly quadruples the number needed. Below about 130 contacts per segment, only large differences show.

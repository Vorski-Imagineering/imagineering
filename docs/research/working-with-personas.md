# Research: working with personas for B2B marketing, outreach and advertising

- **Date:** 18 December 2026
- **For:** the `work-with-personas` skill's method (`skills/work-with-personas/method.md`), first written for a visualisation studio's marketing handover, 18 December 2026.
- **Researcher:** Claude (subagent), at Victor's request.
- **How far to trust it:** good on persona method (NN/g, Pruitt and Grudin, Revella read at source) and on the legal texts (GDPR, UWG, TKG, LSSI and the EDPB guidelines read at source). Weaker on B2B buying-group figures (Gartner pages refused access; figures second-hand) and on Portugal's rules (read through a commentary, not the consolidated law). Not legal advice.

**Marks:** **confirmed** = read on the source page itself in this run. **reported** = from a secondary source, a search summary, or a source not opened in full. **computed** = calculated in this run.

## Method

1. Read the originating project's context: its three chosen persona cards, one full persona research file, its January test plan, and its earlier outreach and law research (all in that project's repository).
2. Web searches (English, some Portuguese): NN/g persona types and failures; Alan Cooper origin of personas; Pruitt and Grudin; Revella five rings; Christensen jobs to be done; Chapman and Milham, Marsden and Haag critiques; Gartner and Forrester buying groups; LinkedIn B2B Institute 95-5 rule; LinkedIn ads audience size; Google Ads match types and budgets; ICP vs persona; Gothelf proto-personas; Lei 41/2004 arts. 13.º-A/B.
3. Pages read in full (fetched): the NN/g articles, Buyer Persona Institute page, Christensen Institute JTBD page, Pruitt and Grudin PDF (text extracted), Forrester press release, LinkedIn B2B Institute 95-5 page, LinkedIn User Agreement, LinkedIn targeting help, Google Ads help pages, GDPR recital 47 and arts. 14 and 21, EDPB Guidelines 1/2024 v2 PDF (text extracted), UWG §7, TKG 2021 §174, LSSI on BOE, Legiscope commentary on Lei 41/2004.
4. Failed or blocked: Gartner (403), HBR article (paywalled beyond the opening), Cooper's own essay "The Origin of Personas" (404), Indi Young on Medium (403), Lean Startup principles page (expired certificate), the Marsden and Haag and Chapman and Milham papers (no full text).
5. Computed 95% Wilson intervals for example outreach rates (Python, standard formula).

## Findings

### What a persona is

- NN/g defines a persona as "a fictional, yet realistic, description of a typical or target user of the product" and says personas "must be based on user research"; each detail should affect a decision. **confirmed** https://www.nngroup.com/articles/persona/
- NN/g names three types: proto-personas (2–4 hour workshop, no new research; cheap, often inaccurate, can reinforce wrong assumptions), qualitative (about 5–30 interviews; "the best approach"), statistical (survey of 100+, ideally 500+, then clustering; costly). **confirmed** https://www.nngroup.com/articles/persona-types/
- NN/g on personas vs JTBD: JTBD focuses on outcomes; personas add behaviour and attitudes; the two are "quite compatible", and a persona can reference existing jobs. **confirmed** https://www.nngroup.com/articles/personas-jobs-be-done/
- NN/g on personas vs analytics segments: a segment is a filter on real visitors matching a persona; use it to validate and revise the persona. **confirmed** https://www.nngroup.com/articles/analytics-persona-segment/
- Christensen Institute: a job is the progress a person wants to make in a particular circumstance; every job has functional, social and emotional dimensions; milkshake example (the real competitors were bananas and bagels). **confirmed** https://www.christenseninstitute.org/theory/jobs-to-be-done/
- HBR, "Know Your Customers' Jobs to Be Done", Christensen, Hall, Dillon, Duncan, September 2016. Only the opening was readable. **reported** https://hbr.org/2016/09/know-your-customers-jobs-to-be-done
- Revella's buyer persona: five rings (priority initiatives, success factors, perceived barriers, decision criteria, buyer's journey), from 30–40 minute interviews with recent buyers (past 12 months), at least 10 interviews or 6–8 per segment; a profile of titles and demographics is not a persona; avoid one persona per job role. **confirmed** https://www.buyerpersona.com/what-is-a-buyer-persona
- ICP describes the company, persona the person; definitions vary by vendor, no single standard. **reported** (HubSpot, Close, Qualtrics via search) https://blog.hubspot.com/customers/ideal-customer-profiles-and-buyer-personas-are-they-different

### Origin and critiques

- Alan Cooper introduced personas as a design tool in *The Inmates Are Running the Asylum* (dated 1998 by Wikipedia; 1999 elsewhere). His own essay places the first primitive persona in 1983, from informal interviews. One source says he advised at most three personas. **reported** https://en.wikipedia.org/wiki/Alan_Cooper_(software_designer) ; search summaries; Cooper's essay not reachable.
- Pruitt and Grudin (Microsoft, 2003): early persona efforts failed because characters were not believable ("designed by committee (not based on data)"), were badly communicated, nobody knew how to use them, and leaders didn't back them. Their fix: a "foundation document" per persona with footnotes and links to the research behind each claim; warning against "Persona mania" replacing other methods. **confirmed** https://www.microsoft.com/en-us/research/wp-content/uploads/2017/03/pruitt-grudinold.pdf
- NN/g, "Why Personas Fail": not used; no leadership buy-in; built in a silo; people don't know how to use them; wrong goal or scope. **confirmed** https://www.nngroup.com/articles/why-personas-fail/
- Marsden and Haag (CHI 2016): personas risk reinscribing stereotypes. **reported** (bibliographic record and citing papers; full text not read) https://doi.org/10.1145/2858036.2858151
- Chapman and Milham (2006) questioned personas' representativeness. **reported** (cited in a later paper; original not found). Not used in the method.

### B2B buying

- Forrester, 4 December 2024: on average 13 people inside an organisation take part in a buying decision; 89% of purchases involve two or more departments; 81% of buyers dissatisfied with their chosen provider. **confirmed** https://www.forrester.com/press-newsroom/forrester-the-state-of-business-buying-2024/
- Gartner: buying group for a complex B2B solution is 6 to 10 people; buyers spend 17% of buying time meeting suppliers (a Gartner press release elsewhere gives 24%). **reported** (Gartner pages returned 403; figures via secondary sources) https://www.gartner.com/en/sales/insights/b2b-buying-journey
- LinkedIn B2B Institute: "95% of your potential buyers aren't ready to buy today"; based on purchase-cycle examples from *How B2B Brands Grow* with Ehrenberg-Bass; ads don't move buyers in-market; 96% of B2B marketers expected main effects within 2 weeks. **confirmed** https://business.linkedin.com/it/it/advertise/resources/b2b-institute/b2b-research/trends/95-5-rule . Attribution to John Dawes and criticism from intent-data vendors: **reported**.

### Testing personas

- Proto-personas popularised by Jeff Gothelf in *Lean UX*: state team assumptions, test them, iterate; rank assumptions by confidence and by how much depends on them. **reported** (secondary summaries; book not read)
- Lean Startup build-measure-learn loop. **reported** (page not reachable; general knowledge of Ries 2011)
- 95% Wilson intervals: 0/100 → 0–3.7%; 1/100 → 0.2–5.4%; 2/100 → 0.6–7.0%; 3/150 → 0.7–5.7%; 6/150 → 1.8–8.5%; 25/100 → 17.5–34.3%. So at 150–200 contacts per persona, call rates of 2% and 4% cannot be told apart; compare personas on higher-funnel rates and qualitative signals. **computed**
- The originating studio's plan: 150–200 contacts per persona as minimum, keep/drop rule (≥2 calls held per 100 and one real date-and-budget conversation; drop under 1 per 100 after 100+), log first objection, first vs second touch. **confirmed** (project file `Documents/marketing-workshop/04-test-and-outreach-plan.md`)

### Channels: platforms

- LinkedIn User Agreement (effective 3 November 2025), section 8.2: forbids "bots or other unauthorized automated methods to access the Services", including to send messages (item 13), and software to scrape profiles (item 2). **confirmed** https://www.linkedin.com/legal/user-agreement
- LinkedIn ads targeting: job title, function, seniority, company size, industry, skills, Matched Audiences; minimum 300 member accounts per ad set; EEA reach may be limited for some attributes. **confirmed** https://www.linkedin.com/help/lms/answer/a424655
- LinkedIn suggests a minimum of 50,000 for results (300,000 for Sponsored Content and Messaging in one help page; 15,000 for message ads in another). **reported** (search summary of https://www.linkedin.com/help/lms/answer/a423690 and https://business.linkedin.com/advertise/ads/audience)
- Google Ads match types: broad (default, widest), phrase, exact ("the most control", fewest searches); negative keywords exclude searches. **confirmed** https://support.google.com/google-ads/answer/7478529
- Google Ads budgets: a campaign "might spend up to twice your average daily budget" on a day; no more than 30.4 times the daily budget in a month. **confirmed** https://support.google.com/google-ads/answer/2375423

### Channels: law

- GDPR recital 47: direct marketing "may be regarded as carried out for a legitimate interest". **confirmed** https://gdpr-info.eu/recitals/no-47/
- GDPR art. 21(2)–(4): right to object to direct marketing at any time; data then no longer processed for it; right brought to attention at the first communication, clearly and separately. **confirmed** https://gdpr-info.eu/art-21-gdpr/
- GDPR art. 14(3)(b): when data is used to communicate with the person, information due at the latest at the first communication; (a) otherwise within one month. **confirmed** https://gdpr-info.eu/art-14-gdpr/
- EDPB Guidelines 1/2024 v2, adopted 10 November 2026: three cumulative conditions (legitimate interest; necessity; balancing), assessed and documented before processing; recital 47 "does not mean that direct marketing always constitutes a legitimate interest"; where national law requires consent, legitimate interest cannot be used. **confirmed** https://www.edpb.europa.eu/system/files/2026-11/edpb_guidelines_202401_legitimateinterest_v2_en.pdf
- Germany UWG §7(2): phone ads to non-consumers need at least presumed consent; ads by automated call, fax or electronic mail need prior express consent; §7(3) existing-customer exception with four conditions. **confirmed** https://www.gesetze-im-internet.de/uwg_2004/__7.html
- Austria TKG 2021 §174: advertising calls and electronic mail (incl. SMS) need prior consent; existing-customer exception (4); no consumer/business distinction in the text. **confirmed** https://www.ris.bka.gv.at/eli/bgbl/i/2021/190/P174/NOR40238632
- Spain LSSI art. 21: advertising by email or equivalent electronic means forbidden unless requested or expressly authorised beforehand; exception for a prior contractual relationship, similar products, opt-out. **confirmed** https://www.boe.es/buscar/act.php?id=BOE-A-2002-13758
- Portugal Lei 41/2004 art. 13.º-A: prior express consent for unsolicited electronic marketing to natural persons; legal persons under an opt-out regime; art. 13.º-B national list of legal persons who object, kept by the DGC, which marketers must consult. **reported** (Legiscope commentary; consolidated law not read) https://www.legiscope.com/blog/marketing-eletronico-portugal-prova-oposicao.html ; law: https://diariodarepublica.pt/dr/detalhe/lei/41-2004-480710
- Whether a LinkedIn message counts as "electronic mail" under these laws is not settled. **reported** (the originating project's outreach research)

## Gaps and next steps

- Read the consolidated Lei 41/2004 and the DGC's list procedure; have a lawyer confirm the email and phone rules per country (already a to-do in the January plan).
- Get Gartner's figures from a primary Gartner page or report if they are to be quoted publicly.
- Read Cooper's own account and Gothelf's *Lean UX* chapter if the method is published as an article.
- The strongest upgrade to any persona is 6 to 10 interviews with recent buyers (Revella): consider it after the January test.

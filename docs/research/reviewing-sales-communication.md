# Reviewing sales and marketing material for its ability to sell

Research for a Claude skill that reviews landing pages, decks, one-pagers, brochures, sales emails and programme or workshop offers, and gives scored, actionable feedback. Written 17 December 2026.

**Labels.** Every substantive claim is marked **[evidence]** (a study, a measured test or a survey with a stated method) or **[opinion]** (practitioner experience, a book's argument, a vendor's own numbers). Where I could not reach a primary source I say so; "secondary" means I saw it only through summaries. Nothing here is copied at length; it is all summarised.

---

## 1. Summary

Material sells when a specific reader can answer, quickly and without effort, five questions: *Is this for me? Does it name a problem I have? What exactly will I get? Why should I believe it and why this one? What do I do next, and what is the risk?* Clever copy, vision and emotion help only after those are answered. The most solid evidence is that people scan rather than read (NN/g), that concise, scannable and plain (non-promotional) text measurably improves usability, and that B2B buying groups struggle with consensus, so material that helps several people agree beats material that flatters one. Much of what is popularly "known" about conversion (exact formula weights, "one CTA always wins", "headlines get 5x the readers", guarantee uplift percentages) is practitioner opinion or vendor data and should be used as a heuristic, not as a fact.

The user's pattern (vision, emotion and distinctiveness at 8-9; audience, problem recognition and practical benefits at 5) is the classic failure of purpose-driven offers: the *why* is rich, the *who, what pain and what I get* are thin. Every framework in section 2 (StoryBrand, Value Proposition Canvas, Dunford, JTBD, Schwartz awareness) asks for the thin half first. The skill should detect the gap explicitly and treat low scores on the "gate" dimensions (audience, benefits, next step) as capping the overall verdict.

### Proposed rubric (12 dimensions, 4 groups, each scored 0-10)

| # | Group | Dimension | Core question | From user's list? |
|---|---|---|---|---|
| 1 | Resonance | Audience clarity (gate) | Can the right reader tell in seconds "this is for me" and the wrong reader "this is not"? | yes |
| 2 | Resonance | Problem recognition | Does it name the reader's situation and pain in words they would use? | yes |
| 3 | Resonance | Emotional resonance | Does it make the reader feel something that moves them toward the offer, not just feel good? | yes |
| 4 | Clarity | Practical benefits (gate) | Can the reader say what they will be able to do, have or stop doing afterwards? | yes |
| 5 | Clarity | Offer specifics | Are what, how, who delivers, when, how long, where and price (or how to learn it) stated? | new |
| 6 | Clarity | Distinctiveness and positioning | Why this, not the alternatives (including doing nothing)? | yes |
| 7 | Clarity | Vision and philosophy | Is there a real "why" that is connected to the benefit, not a substitute for it? | yes |
| 8 | Conviction | Proof and credibility | What makes it believable: named people, results, numbers, track record? | new |
| 9 | Conviction | Objections and risk | Are the likely doubts (price, time, fit, "will it work for us", safety) answered, with risk reduced? | new |
| 10 | Action | Call to action and next step (gate) | Is there one obvious next step, small enough to take, with what happens after? | new |
| 11 | Form | Readability and scannability | Does it work for a scanner: hierarchy, short, plain, front-loaded? | new |
| 12 | Form | Coherence and message match | Do headline, body, visuals, CTA and the other materials say the same thing to the same person? | new |

Two derived checks: the **vision-gap flag** (mean of 3, 6, 7 minus mean of 1, 2, 4 is 2 or more) and the **gate cap** (if any of 1, 4 or 10 is 4 or below, the overall verdict cannot be "ready", whatever the average). These are my design proposals [opinion], not from the sources.

---

## 2. Frameworks

For each: what it judges, what it adds to a review. All framework descriptions below are secondary summaries unless noted; none is an empirically validated scoring system. Treat them as checklists of questions.

### AIDA (Attention, Interest, Desire, Action)
Judges the order of a persuasive piece: does it earn attention, build interest, create desire, then ask for action. Century-old advertising model [opinion]; no strong empirical validation of the stages as strictly sequential. Adds: a quick structure check, and the question "where does the piece stall?" (often at Desire: lots of Attention and Interest, no concrete payoff). Maps to dimensions 3, 4, 10.

### PAS (Problem, Agitate, Solution)
Judges whether the copy starts from the reader's problem, makes it felt, then offers the solution. Used by Copyhackers among others as one of the structures for organising research [opinion] (https://www.stfo.io/podcast/best-of-3-steps-to-write-copy-that-converts). Adds: a test for dimension 2. A piece that opens with the organiser's vision instead of the reader's problem fails PAS. Caution for transformational offers: "agitate" can feel manipulative; the review should ask for *recognition*, not fear.

### StoryBrand (Donald Miller)
Seven parts: a character with a problem meets a guide who gives a plan, calls them to action, helps them avoid failure and ends in success. The customer is the hero; the brand is the guide [opinion]. Sources: https://www.impactplus.com/blog/what-is-the-storybrand-framework , https://www.shortform.com/blog/storybrand-framework/ . Adds: the strongest single lens against vision-led material. Test: who is the grammatical and emotional subject of the page, "we" or "you"? Also the stakes (what happens if they do nothing) and a clear plan (3 steps). Maps to 1, 2, 4, 10.

### Schwartz: five stages of awareness and market sophistication (Breakthrough Advertising, 1966)
Awareness: unaware, problem-aware, solution-aware, product-aware, most aware. The message must start where the reader is. Sophistication: how many similar claims the market has already heard, which decides how much the message must differentiate rather than simply claim [opinion]. Secondary summaries: https://www.activecampaign.com/blog/marketing-stages-awareness-and-buyer-cycle , https://personalmba.com/levels-of-awareness/ . I did not read Schwartz's original, and sources disagree on how the two halves relate. Adds: the "who is this for" test gets a second axis. Material for purpose-driven offers often talks to the *unaware or problem-aware* reader in the language of a *product-aware* one (jargon, assumed context), or the reverse. Review question: what does the intended reader already know, and does the opening line start there?

### Jobs to Be Done (Christensen; Ulwick)
People "hire" a product to make progress in a situation. A job has functional, emotional and social dimensions (what I need done, how I want to feel, how I want to be seen) [opinion/theory; the milkshake case is an illustrative case study, not a controlled study]. Sources: https://www.christenseninstitute.org/jobs-to-be-done/ , https://www.library.hbs.edu/working-knowledge/clay-christensens-milkshake-marketing . I found nothing on Ulwick's outcome-driven method in this search. Adds: a way to judge dimension 4 and 6. Practical benefits should be phrased as progress in a situation; the real competitors are whatever else the reader would hire (including a book, a holiday, or doing nothing). Social jobs are especially important for workshops and programmes ("what will I be able to say to my team afterwards?").

### Value Proposition Canvas (Osterwalder, Strategyzer)
Customer profile: jobs, pains, gains for one segment. Value map: products and services, pain relievers, gain creators. Fit is the match between them, and is "a claim until customers confirm it" [opinion/tool]. Source: https://www.strategyzer.com/library/the-value-proposition-canvas . Adds: a direct mapping test: pick each pain and gain the material claims to address and find the sentence that does it. Orphan features (no pain or gain attached) and orphan pains (named, never relieved) are findings. Also reminds the reviewer that fit with a *named* segment is the unit; "everyone" has no fit.

### April Dunford, Obviously Awesome (positioning)
Positioning components: competitive alternatives (what customers would do if you didn't exist), unique attributes, the value those attributes enable (with proof), the target customers who care most, and the market category that frames it [opinion; from third-party summaries: https://www.nateliason.com/notes/obviously-awesome-april-dunford , https://www.outseta.com/posts/how-to-nail-product-positioning-so-buyers-get-it-buy-it-love-it , https://www.heinzmarketing.com/blog/five-components-of-effective-positioning-an-obviously-awesome-book-summary-part-2/ ]. Adds: the chain that dimension 6 should check: alternatives, then attribute, then value, then who cares. "Distinctive" is not enough; distinctive in a way that matters to a defined buyer. A high distinctiveness score with a low audience score is exactly Dunford's warning.

### Cialdini's principles of persuasion
Reciprocity, commitment and consistency, social proof, authority, liking, scarcity, plus unity (added 2016) [opinion/theory with experimental roots]. Source for the six: https://www.influenceatwork.com/principles-of-persuasion/ (names them only in passing); APA interview on origins and caveats: https://www.apa.org/monitor/2011/02/persuasion . The principles come from lab experiments and Cialdini's own participant observation of sales settings, not from a meta-analysis of their effect sizes (I found none) [evidence-limited]. Adds: a checklist for dimension 8 (authority, social proof) and 10 (commitment: a small first step; reciprocity: something given first). Warning for the review: scarcity or urgency that is invented damages trust, especially for purpose-driven or high-trust offers.

### Conversion heuristics: MECLABS, CXL, and others
MECLABS (MarketingSherpa) conversion sequence heuristic, usually written C = 4m + 3v + 2(i-f) - 2a: conversion probability depends on motivation (m, the reader's starting state, most weight), value proposition (v), incentive (i) minus friction (f), and anxiety (a). MECLABS describes it as a thinking tool, not a literal equation, and the coefficients are heuristic weights; I could not confirm the exact numbers in an official MECLABS publication [opinion]. Sources: https://ama.org/marketing-news/how-to-consistently-increase-conversion , https://marketingsherpa.com/article/how-to/websites . Adds: a priority order. The value proposition (v) outweighs incentives and friction; anxiety (a) is a penalty, so objection handling matters even when the offer is strong; friction can be reduced but "zero friction" is not the goal. It supports putting audience, benefits and risk before polish. CXL's wider heuristics (clarity, relevance, distraction, urgency, friction) are practitioner material [opinion]; see https://cxl.com/blog/voice-of-customer/ for their research-first stance.

### The five-second test
Show the material for about five seconds, then ask what it is, who it is for, and what the viewer would do next. Attributed to Christine Perfetti of User Interface Engineering, not NN/g (secondary: https://www.lyssna.com/en/guides/five-second-testing/ ). The "five seconds" is a convention; a Smashing Magazine case study calls the evidence behind the number thin (https://smashingmagazine.com/2023/12/five-second-testing-case-study) [opinion]. Adds: the review's first-impression pass. It is also easy for Claude to simulate in a limited way: read only the first screen or first page and write down what it can answer. Real-user five-second tests are better.

### Joanna Wiebe / Copyhackers: voice of customer
Research comes first: interviews, surveys, review mining, then copy that uses the customer's own words ("steal" the phrasing rather than invent it), then structured editing passes [opinion; practitioner]. Sources: https://copyhackers.com/2022/06/copywriting-research/amp , https://cxl.com/blog/voice-of-customer/ . Adds: a test for dimension 2: does the language match how the reader talks, and is there any trace of real customer words (quotes, reviews, interview phrases)? Organisation-speak ("holistic transformation", "unlock potential") is a flag.

### Ogilvy
Headline carries most of the weight; be specific and factual ("the more you tell, the more you sell"); appeal to the reader's self-interest; do not be tricky. The "five times as many read the headline as the body" figure is a print-era rule of thumb with no primary source found, and the wasted-money figure is quoted as 80% or 90% in different places [opinion]. Sources: https://referralcandy.com/blog/david-ogilvy-ads , https://copyblogger.com/lessons-from-david-ogilvy/ , https://www.socialmediatoday.com/news/how-to-write-powerful-headlines-for-your-online-content-infographic/554489/ . Adds: a headline test (is it specific and self-interested) and the specificity principle, which is also supported by NN/g's work on objective language (section 3).

### Made to Stick (Heath and Heath): SUCCESs
Simple, Unexpected, Concrete, Credible, Emotional, Stories [opinion; popular synthesis, called "a bit contrived" by one review]. Source: https://en.wikipedia.org/wiki/Made_to_Stick . Adds: a memorability check useful for dimensions 3, 6 and 7. Particularly "Concrete": vision statements fail it. A line the reader could repeat to a colleague tomorrow is the test.

---

## 3. What drives buying decisions

| Claim | Label | Basis and source |
|---|---|---|
| **People scan; they do not read.** In NN/g's study 79% of users scanned each new page and 16% read word by word. | [evidence] | NN/g, https://www.nngroup.com/articles/how-users-read-on-the-web/ . The study dates from the late 1990s; NN/g says the pattern persists on desktop and mobile (https://www.nngroup.com/articles/f-shaped-pattern-reading-web-content/). |
| **Concise, scannable, plain text beats promotional text.** Against a promotional baseline, half the words scored 58% better usability, scannable layout 47%, objective (non-boastful) language 27%, all three combined 124%. | [evidence] | Same NN/g article. Measures usability (task time, errors, memory, satisfaction), not sales conversion directly. |
| **Clarity over cleverness; say what it is quickly.** | [opinion], consistent with the NN/g evidence above | Ogilvy, Heath, StoryBrand all agree. Five-second-test numbers quoted by vendors are not verified. |
| **Specificity builds belief** (numbers, names, concrete outcomes). | [opinion] | Ogilvy; Made to Stick "Credible, Concrete". Supported indirectly by NN/g "objective language" finding. |
| **Visual design and visible real people drive first credibility.** Stanford Web Credibility Project (4,500+ participants over three years): people judge sites quickly on design; show a real organisation, easy contact, honest people, recent content, restrained promotion. | [evidence], older (early 2000s) | https://credibility.stanford.edu/guidelines , https://en.wikipedia.org/wiki/Stanford_Web_Credibility_Project . Treat the guidelines as dated but sound. |
| **Proof (testimonials, case studies, numbers) matters.** | [opinion] mostly. | Many trust-signal blog posts quote lifts, but I found no primary study of testimonial effects. Baymard survey (1,026 US adults, 2025) reports 19% abandoned a checkout because they did not trust the site with card details [evidence, secondary via https://www.digitalapplied.com/blog/social-proof-trust-signals-2026-conversion-placement-framework ; I did not open Baymard directly]. |
| **Risk reversal (guarantees, return policies) reduces anxiety.** | [opinion]; weak quantitative support | Quoted uplifts (1.5-5.5%) come from vendor case studies without published method (https://blog.2checkout.com/?p=15309). Theory fits MECLABS "anxiety". Use as a prompt: is the risk addressed at the point of decision? |
| **One clear call to action.** Unbounce's "attention ratio" (links divided by campaign goals; aim 1:1). | [opinion]/vendor data | Conference-slide figures (+40-50% from removing links) are unreplicated; Unbounce's own correlation data showed little difference between 2:1-4:1 and above-5:1 ratios (https://unbounce.com/?p=27315 , https://unbounce.com/cta-conf/Oli_Gardner_CTAConf2015.pdf). Keep the principle (one primary action), drop the precise ratio. |
| **Too many options demotivate** (the jam study). | Mixed [evidence]: a 2010 meta-analysis of 50 experiments (N=5,036) found a mean effect near zero with large variation, and a replication attempt failed | https://econpapers.repec.org/RePEc:oup:jconrs:v:37:y:2010:i:3:p:409-425 . So do not cite "choice overload" as established; say "offer one recommended path" as design judgment. |
| **Sales-email asks: low-commitment "interest" CTAs beat meeting requests on cold first touch; the reverse later in a deal.** | [evidence], vendor-published | Gong Labs, 304,174 cold emails: 30% vs 15% (specific meeting) vs 13% (open-ended) success; reversed in later-stage deal emails. Method not fully public (https://www.gong.io/blog/this-surprising-cold-email-cta-will-help-you-book-a-lot-more-meetings). |
| **Pitch decks are skimmed.** DocSend data: average investor time fell from 3m44s (2015, small sample) to under two minutes (2023). | [evidence], vendor-published | https://techcrunch.com/2015/06/08/lessons-from-a-study-of-perfect-pitch-decks-vcs-spend-an-average-of-3-minutes-44-seconds-on-them , https://techcrunch.com/2022/09/22/science-of-pitch-decks/amp . Investor decks differ from sales decks, but the skimming lesson transfers. |
| **Use the reader's own words.** | [opinion], strong practitioner consensus | Copyhackers, CXL (see section 2). |
| **Confidence and clarity of value predict satisfaction in B2B.** Gartner: buyers with high decision confidence are about twice as likely to report a high-quality deal; "value clarity" (how it improves outcomes in my role) is the stated goal. | [evidence], vendor survey; full reports paywalled | https://www.gartner.com/en/newsroom/press-releases/2026-03-09-gartner-sales-survey-finds-67-percent-of-b2b-buyers-prefer-a-rep-free-experience (public summary). |
| **Inconsistency across sources hurts.** 69% of B2B buyers report differences between a seller's website and what sellers tell them. | [evidence], vendor survey | https://www.gartner.com/en/newsroom/press-releases/2025-06-25-gartner-sales-survey-finds-61-percent-of-b2b-buyers-prefer-a-rep-free-buying-experience . Supports dimension 12. |
| **Price and offer framing** (anchoring, showing price, payment terms, what is included). | [opinion] in this research | I did not find a reliable primary source in the time available; the skill should check that price or "how to find out the price" is stated and that what is included is itemised, and not claim numeric effects. A follow-up search is worthwhile. |

**Reading of the table.** The hard evidence is about how people read (scan, prefer concise plain text) and about trust (design, real people, consistency). The more specific levers (testimonial counts, guarantees, CTA counts, awareness stages) are well-argued practitioner beliefs, not measured laws. The skill should say which kind of claim a recommendation rests on when it matters, and should never quote vendor percentages as universal.

---

## 4. Differences by offer type and by medium

### By offer type

**B2C, low price.** Decision is fast and personal; the page can lean on emotion, social proof and a single action. Failure: friction and distrust at the point of purchase.

**B2B.** The reader is rarely the decider. Gartner's 2025 survey of 632 buyers found 74% of buyer teams show "unhealthy conflict" in the decision; buying groups that reach consensus are 2.5 times more likely to report a high-quality deal; content aimed at one person's individual relevance can hurt consensus (59% negative impact reported), while messages tailored to the group or organisation help [evidence, vendor survey] (https://www.gartner.com/en/newsroom/press-releases/2025-05-07-gartner-sales-survey-finds-74-percent-of-b2b-buyer-teams-demonstrate-unhealthy-conflict-during-the-decision-process ; the page itself returned an access error to me, so these figures come from search summaries of the release). Group size figures vary by source and date (6-10, 5-16, median 11, 15-23); I could not verify a single primary figure, so say "several people" rather than a number. Review implications: identify the **reader** (the person who finds and forwards the material), the **decider** (budget, risk owner), and the **blockers** (IT, legal, finance, a sceptical peer). Ask whether the material is *forwardable*: can the reader paste it into an email to a decider and have it make sense without them? Check that it names the organisational outcome (not only the personal one), the cost and effort, and the risk.

**High-ticket and transformational offers (workshops, programmes, consulting, purpose-driven ventures).** [opinion; synthesis, no direct study found] Three differences. (1) **Trust and fit dominate**: the buyer is buying a person and an outcome that cannot be inspected beforehand, so proof, named people, a visible process and a low-commitment first step (a call, a sample, a pilot) carry more weight than features. (2) **Outcomes are soft, so specificity is harder and more necessary**: "deeper connection" fails; "your team leaves with a one-page agreed plan and three owners" passes. Review should ask for a concrete deliverable, an observable change, and a time frame. (3) **Vision is an asset, not the sell**: it attracts the aligned and repels the rest, which is good, but only if it sits next to who it is for, the problem, the format and the result. The user's observed pattern (high vision, low audience and benefit) is the characteristic failure. In JTBD terms, the social and emotional jobs ("be seen as someone who...") should be named but must sit beside a functional job.

### By medium

**Website or landing page.**
- Above the fold: can the five-second test be answered (what, for whom, what to do)? Headline states the outcome or the offer, not a slogan; a sub-headline names the audience; one primary CTA is visible without scrolling.
- Hierarchy: headline, sub-headline, proof, how it works, details, FAQ or risk, repeat CTA. Subheads that carry information (NN/g advice: front-load information-carrying words, https://www.nngroup.com/articles/f-shaped-pattern-reading-web-content/).
- Navigation: for a campaign page, few exits; for a home page, a menu a first-time visitor can predict. Attention ratio as a principle, not a number.
- Proof near the claim and near the CTA; real names and faces (Stanford credibility guidance).
- Mobile: same message above the fold on a phone.
- Page matches the ad, email or link that sent the reader (message match).

**Pitch deck.**
- Skim test: read only slide titles; do they tell the story in order (problem, solution, why now, proof, ask)?
- One idea per slide; the title is the claim, the slide is the evidence.
- For a sales deck (not an investor deck), the first minutes must state the buyer's problem in the buyer's terms, with their metrics.
- Standalone legibility: decks get forwarded and read without a presenter (DocSend skimming data).
- An explicit ask or next step on the last slide.

**One-pager or brochure.**
- It must work without a conversation: what, for whom, what outcome, proof, price or how to get it, next step with contact detail, all on one side.
- Scan pattern: the top third carries the answer. A brochure is read in fragments, so each panel should stand alone.
- Common failure: all identity, no offer (values, history, logo, no outcome or price).

**Sales email.**
- Subject line and first line decide the read; the first line must show the sender has understood the reader's situation (specific to them, not a template).
- Short, one idea, one ask. Gong's data suggests an interest-level ask for cold first contact, a specific time-bound ask later [evidence, vendor].
- No attachment-as-pitch; the email must carry its own point. Check the sender's credibility in one line.
- Reply cost: how little effort does it take to say yes?

**Social post.**
- First line is the hook and is read in a feed without any context; promise and specificity matter more than polish.
- One idea, one action, link or comment prompt. Native format (text, image, carousel, video) matched to the platform.
- Consistent with the destination page (message match) [opinion].

---

## 5. How to run a review (step by step)

Grounded mainly in heuristic-evaluation practice from NN/g plus the rubric-judging literature; the exact procedure is my synthesis [opinion].

1. **Fix the frame before reading.** State, or ask for, the medium, the goal (what action counts as a sale), the intended reader and decider, and what the reader already knows (awareness stage). If the brief does not say, record the assumption. A review without a target reader cannot be scored on audience fit.
2. **First-impression pass (the five-second pass).** Read only the first screen or page, or the subject line and first lines. Write, before reading further: what is this, who is it for, what would I do next, what do I feel. Save these as the "cold read". They are the most valuable finding, because the author can no longer see them.
3. **Read as the persona.** Adopt one specific reader (and, for B2B, then the decider and a sceptic). Write one sentence for each: what I want, what I fear, what I already know. Then read the whole piece in that role, noting the first place each question arises ("but what do I get?", "how much?", "who are you?") and whether it is answered.
4. **Detailed pass by dimension.** Score each of the 12 dimensions in turn (section 6). For every score, quote the exact words that justify it, and for any gap say what is missing, not just that it is. No quote means no score (mark "not assessable").
5. **Map claims to proof.** List every promise or superlative; mark each as supported (number, name, example), asserted or unsupported. Do the same for pains named and pains relieved (Value Proposition Canvas style).
6. **Check the gaps.** Compute the vision-gap flag and apply the gate cap (section 1). Also check the awareness fit and message coherence across any other materials supplied.
7. **Prioritise fixes by impact and effort.** Rank by (how many dimensions it lifts, how much it changes the reader's first answer, how cheap it is). A heading rewrite that fixes the five-second answer outranks a design overhaul. NN/g's practice of severity ratings is a good model: separate, independently rated severity levels, because single-evaluator severity is unreliable (https://www.nngroup.com/papers/heuristic/severityrating.html ; a CHI 2016 paper reports large discrepancies between expert severity ratings, https://cml.hci.uni-bamberg.de/~gross/publ/chi16_herr_et_al_severity_rating_scales__proceedings.pdf) [evidence].
8. **Give rewrite suggestions.** For the top three to five findings, supply a concrete replacement line or structure, clearly labelled as a suggestion in the reader's likely words and marked "needs the author's facts" wherever it requires a number or name the reviewer does not have. Never invent proof.
9. **State confidence.** For each dimension say how sure the score is (high when anchored on quoted text, low when it depends on facts or context the reviewer lacks). Recommend a real test (five real readers, five-second test, A/B) for the highest-stakes uncertainties.

### Known failure modes of reviews and how the skill avoids them

| Failure | Why it happens | Guard |
|---|---|---|
| Vague praise ("compelling, inspiring") | Easy to say, hard to check | Every positive and negative finding needs a quote and a reason |
| Scores without evidence | Anchoring on overall feel (halo effect: a beautiful vision lifts every score) | Score dimensions separately, quote first and score second; the vision-gap flag specifically counters halo |
| Reviewer's own taste | Style preference passes for judgment | Judge against the stated reader and goal; separate "does not work for this reader" from "I would write it differently" |
| Everything scored 7 | No anchors, fear of offence | Anchored scale points; require at least one finding rated as a serious problem if any gate is under 5 |
| Review of the author, not the text | Politeness or severity | Describe the effect on the reader ("a reader cannot tell the price") |
| Too many fixes | Completeness bias | Cap the headline list at five; rest in an appendix |
| False precision | Decimal scores, invented percentages | Integer scores; no invented conversion numbers; label evidence quality |
| LLM-specific: score drift between runs, scores unsupported by the text | Prompt wording changes, no required evidence | Locked rubric text, required extractive quotes, and calibration against a few human-scored examples. Research on LLM rubric judging argues the same: locked rubrics, evidence-anchored scoring and calibration (https://arxiv.org/html/2601.08654) and that decomposed, per-criterion scoring is more diagnostic than a single holistic score (https://arxiv.org/html/2603.00077) [evidence from preprints, not peer-reviewed; not tested on sales copy]. |

---

## 6. Proposed rubric in full

Scoring scale for every dimension (anchored): **0-2** absent or damaging; **3-4** present but the reader would likely misunderstand or miss it; **5-6** the basics are there, but generic or incomplete; **7-8** clear and specific, a reader acts on it with minor gaps; **9-10** exemplary: specific, evidenced, would be hard to improve for this reader. The anchors below give a concrete picture at about 3, 5 and 8. The skill should always quote the text that justifies the score.

### Group A. Resonance (does the reader see themselves?)

**1. Audience clarity ("Who is this really for?") [gate]**
- Question: can the intended reader recognise "this is for me" within seconds, and the wrong reader rule themselves out?
- Look for: a named role or situation in the headline or sub-headline; "for X who Y"; explicit "not for"; consistent person throughout; awareness-stage fit; for B2B, reader and decider both addressed.
- 3: "For everyone who wants to make a difference", or no audience named; reader must infer. 
- 5: Audience is hinted in the body ("leaders", "teams") but not in the first screen, or too broad ("organisations").
- 8: First screen names a specific role and situation ("For heads of department leading a merger") and the body keeps that person; has a line on who it is not for.
- Fixes: add a "For [role] who [situation]" line under the headline; add a "this is not for" line; write the opening for the reader's awareness stage; add a reader-to-decider forwarding paragraph for B2B.

**2. Problem recognition**
- Question: does it describe the reader's actual situation and pain in recognisable words?
- Look for: concrete symptoms and moments, the reader's own phrasing (quotes, reviews, interview language), stakes of inaction; ratio of "you/your" to "we/our"; a problem named before the solution.
- 3: Opens with the organiser's mission; problem is abstract ("the world needs change").
- 5: A problem is named but in general terms ("burnout", "lack of purpose") with no situation or consequence.
- 8: Specific situations the reader would nod at ("Monday meetings where nobody says what they think"), consequences, the language of real customers.
- Fixes: interview or mine reviews for exact words; replace abstractions with moments; swap the order (problem before vision); add stakes.

**3. Emotional resonance**
- Question: does the piece make the reader feel something that moves them toward acting, and is it the right feeling for this reader?
- Look for: story, concrete imagery, tone matched to the reader, hope tied to a path (not just inspiration); avoidance of manufactured urgency or fear.
- 3: Flat or generic; or emotional language disconnected from anything the reader faces.
- 5: Pleasant tone and some warmth, but the same emotion could belong to any offer.
- 8: A specific, believable emotional moment tied to the reader's situation and the outcome; the reader can imagine themselves in it.
- Fixes: add one short real story or scene; connect the feeling to the next step; remove generic uplift language.
- Caution: high emotion with low clarity scores here, but should not rescue the overall verdict.

### Group B. Clarity (does the reader know what they get and why this?)

**4. Practical benefits ("What do I get?") [gate]**
- Question: can the reader say what they will do, have or stop doing afterwards?
- Look for: outcomes (not activities); observable changes; deliverables; time frame; functional benefit as well as emotional/social; benefits for the organisation and for the individual.
- 3: Mostly process and values ("we will explore, connect, reflect"); no outcome.
- 5: Some outcomes, but vague ("greater clarity", "more alignment"), no deliverable or time frame.
- 8: Concrete outcomes and deliverables ("leave with an agreed one-page plan, three owners and a 90-day review date"); the reader can repeat what they will get.
- Fixes: rewrite each activity as "so that you can ..."; add deliverables; add a before and after; add who benefits (individual and organisation).

**5. Offer specifics**
- Question: are the practical facts present: what exactly, format, length, who leads, group size, dates, place, how to join, price or how to find it?
- Look for: a "what is included" list; price or a stated route to price; dates; effort required from the reader; what happens after.
- 3: Reader must contact the organiser to learn what is on offer; no price, dates or format.
- 5: Format and dates are present; price, group size or effort are missing, or buried.
- 8: All facts findable in one place within seconds; price (or range, or "from") is visible; effort and time are stated honestly.
- Fixes: add a fact box ("What / Who / When / Where / How long / Investment / How to join"); state price or a reason it is on request.

**6. Distinctiveness and positioning**
- Question: why this and not the alternatives, including doing nothing?
- Look for: named alternatives (explicit or implicit), a specific differentiator, who cares most about it (Dunford chain), a recognisable category, not just a different tone.
- 3: Reads like every similar offer; differentiators are values nearly everyone claims ("authentic", "transformational").
- 5: Something is different, but it is a style or a belief, not a reason to choose.
- 8: A clear difference that matters to the named buyer, stated plainly, with a category the reader can place it in.
- Fixes: write "unlike X, we Y, which matters because Z"; name the alternative the reader would otherwise choose; reduce adjectives and add mechanisms (how it works differently).
- Caution: distinctiveness that nobody asked for is not value; check against 1 and 4.

**7. Vision and philosophy**
- Question: is there a real "why" that attracts the right people and is connected to what they get?
- Look for: a stated belief or point of view, consistent with the offer; placement after (or woven with) benefit; a bridge from vision to method.
- 3: No point of view, or vision that contradicts the offer.
- 5: A mission statement present but generic or detached.
- 8: A clear, credible point of view that explains the method and draws the aligned reader; linked explicitly to the outcome.
- Fixes: add a "because we believe X, you will get Y" bridge; shorten and move below the benefit; make it concrete (a principle you apply, not a slogan).
- Reading note: a very high score here with low 1, 2, 4 triggers the vision-gap flag.

### Group C. Conviction (will the reader believe and feel safe?)

**8. Proof and credibility**
- Question: what makes the claims believable?
- Look for: named people with roles and faces; named clients or participants (with permission); specific results with numbers; case studies; track record; credentials relevant to the claim; real contact and organisation details; recent content; proof close to the claim it supports.
- 3: Assertions only; or anonymous praise ("a participant said it was life-changing").
- 5: Some testimonials or credentials but vague, unnamed, or not about the outcome promised.
- 8: Specific, attributable evidence of the stated outcome from people like the reader; credentials of the deliverer; a short case with before and after.
- Fixes: add two named, outcome-specific quotes; add one short case study; add numbers (participants, years, repeat rate) if true; show the facilitator; if proof does not yet exist, say so honestly and offer a lower-risk first step.
- Do not invent or inflate proof; mark "needs author's facts".

**9. Objections and risk**
- Question: are the reader's likely doubts met, and is the risk reduced?
- Look for: FAQ or a "will this work for us?" section; price justified against alternatives; time and effort cost; confidentiality or safety; guarantee, trial, pilot, refund or cancellation terms; how it handles sceptics and the decider's worries (cost, risk, fit with strategy).
- 3: No doubts addressed; price, time or fit raised nowhere.
- 5: Some FAQs or a generic guarantee; the biggest obvious objection is untouched.
- 8: The top three objections are named and answered where they arise; a visible risk reducer (pilot, refund, small first step, references).
- Fixes: list the reader's top five doubts and answer each near its trigger; add a risk reducer; add a decider-facing paragraph.
- Basis: MECLABS anxiety term and trust research (Baymard survey; Stanford guidelines) [opinion/evidence mix].

### Group D. Action and form (can the reader act, and is it easy to take in?)

**10. Call to action and next step [gate]**
- Question: is the next step obvious, small, and does the reader know what follows?
- Look for: one primary action, visible and repeated; clear verb and outcome ("Book a 20-minute fit call"); a lower-commitment alternative for cold readers; what happens after clicking; contact route; deadline only if real.
- 3: No call to action, or several competing ones; or "contact us" at the bottom.
- 5: One CTA exists but generic ("Learn more", "Submit") or too big for a cold reader.
- 8: One primary CTA, specific, repeated at decision points, with what happens next and a smaller option for the unsure.
- Fixes: choose the one action; rename the button to the outcome; add a micro-step; add "what happens next" in two lines.

**11. Readability and scannability**
- Question: does it work for a scanner, and is the language plain?
- Look for: headline and subheads that tell the story alone; short paragraphs; bullets for lists; front-loaded sentences; concrete rather than promotional language; reading level; visual hierarchy; mobile legibility; for decks, one idea per slide.
- 3: Walls of text; unexplained jargon; slogans; hierarchy absent.
- 5: Some structure, but long paragraphs and promotional wording; important points buried.
- 8: Can be understood by skimming headings only; plain words; important facts stand out.
- Fixes: cut by a third to a half (NN/g: concise text improved usability by 58% in their test); rewrite subheads as claims; replace adjectives with facts; break lists out.

**12. Coherence and message match**
- Question: do headline, body, visuals, CTA, price and other materials (ad, email, social, deck, website) tell the same story to the same person?
- Look for: same audience and promise at every touchpoint; no contradictions in price, dates or claims; a visual style that matches the promise; headline consistent with what is delivered; the page matches the link that sent the reader.
- 3: Different promises or audiences in different places; claims contradict.
- 5: Broadly consistent, with drift in tone or detail (for example the website speaks to leaders, the brochure to HR).
- 8: Every touchpoint repeats the same one-sentence promise for the same reader.
- Fixes: write the one-sentence promise and check each piece against it; align terms and numbers; update the oldest material first.
- Basis: Gartner reports 69% of B2B buyers saw inconsistencies between a seller's website and what sellers told them [evidence, vendor survey].

### Scoring, gates and output shape (proposal)

- Report **four group scores** (mean of dimensions in the group) and the 12 individual scores. Overall is the mean, capped at 5 if any gate (1, 4, 10) is 4 or below, and labelled with the reason.
- **Vision-gap flag:** mean(3, 6, 7) minus mean(1, 2, 4) at 2 or more yields the message "inspiring but the reader cannot tell if it is for them or what they get". Also flag the opposite (clear but flat: mean(1, 2, 4) minus mean(3, 6, 7) at 2 or more).
- **Output per dimension:** score; one-line verdict; quoted evidence (1-2 quotes); what is missing; one specific fix; confidence.
- **Top five fixes** ranked by impact, each with a suggested rewrite or structure.
- **Cold-read box** at the top (the first-impression answers: what, for whom, next step, feeling).
- **Medium checks** from section 4 appended as a short extra list, not scored (or scored in the form dimensions where relevant).
- **Notes on evidence:** which recommendations rest on measured findings versus practitioner convention, in one line each only where it affects the decision.

---

## 7. Sources

Primary or near-primary
- NN/g, How Users Read on the Web: https://www.nngroup.com/articles/how-users-read-on-the-web/
- NN/g, F-shaped pattern for reading web content: https://www.nngroup.com/articles/f-shaped-pattern-reading-web-content/
- NN/g, severity ratings for heuristic evaluation: https://www.nngroup.com/papers/heuristic/severityrating.html
- Stanford Web Credibility Project, guidelines: https://credibility.stanford.edu/guidelines
- Strategyzer, Value Proposition Canvas: https://www.strategyzer.com/library/the-value-proposition-canvas
- Christensen Institute, Jobs to Be Done: https://www.christenseninstitute.org/jobs-to-be-done/
- HBS Working Knowledge, the milkshake case: https://www.library.hbs.edu/working-knowledge/clay-christensens-milkshake-marketing
- Gartner, 74% unhealthy conflict (May 2025): https://www.gartner.com/en/newsroom/press-releases/2025-05-07-gartner-sales-survey-finds-74-percent-of-b2b-buyer-teams-demonstrate-unhealthy-conflict-during-the-decision-process
- Gartner, 61% rep-free (June 2025): https://www.gartner.com/en/newsroom/press-releases/2025-06-25-gartner-sales-survey-finds-61-percent-of-b2b-buyers-prefer-a-rep-free-buying-experience
- Gartner, 67% rep-free (March 2026): https://www.gartner.com/en/newsroom/press-releases/2026-03-09-gartner-sales-survey-finds-67-percent-of-b2b-buyers-prefer-a-rep-free-experience
- Scheibehenne, Greifeneder and Todd, 2010, choice overload meta-analysis: https://econpapers.repec.org/RePEc:oup:jconrs:v:37:y:2010:i:3:p:409-425
- Influence at Work (Cialdini): https://www.influenceatwork.com/principles-of-persuasion/
- APA Monitor interview on persuasion: https://www.apa.org/monitor/2011/02/persuasion
- Gong Labs, cold email CTA: https://www.gong.io/blog/this-surprising-cold-email-cta-will-help-you-book-a-lot-more-meetings
- DocSend via TechCrunch: https://techcrunch.com/2015/06/08/lessons-from-a-study-of-perfect-pitch-decks-vcs-spend-an-average-of-3-minutes-44-seconds-on-them and https://techcrunch.com/2022/09/22/science-of-pitch-decks/amp
- Unbounce attention ratio: https://unbounce.com/?p=27315 and https://unbounce.com/cta-conf/Oli_Gardner_CTAConf2015.pdf
- MECLABS / AMA: https://ama.org/marketing-news/how-to-consistently-increase-conversion ; MarketingSherpa: https://marketingsherpa.com/article/how-to/websites
- Copyhackers: https://copyhackers.com/2022/06/copywriting-research/amp ; CXL: https://cxl.com/blog/voice-of-customer/
- Rulers (LLM rubric judging): https://arxiv.org/html/2601.08654 ; Autorubric: https://arxiv.org/html/2603.00077
- CHI 2016, severity rating scales: https://cml.hci.uni-bamberg.de/~gross/publ/chi16_herr_et_al_severity_rating_scales__proceedings.pdf

Secondary summaries (used for framework descriptions)
- StoryBrand: https://www.impactplus.com/blog/what-is-the-storybrand-framework , https://www.shortform.com/blog/storybrand-framework/
- Schwartz awareness and sophistication: https://www.activecampaign.com/blog/marketing-stages-awareness-and-buyer-cycle , https://personalmba.com/levels-of-awareness/
- Dunford: https://www.nateliason.com/notes/obviously-awesome-april-dunford , https://www.outseta.com/posts/how-to-nail-product-positioning-so-buyers-get-it-buy-it-love-it , https://www.heinzmarketing.com/blog/five-components-of-effective-positioning-an-obviously-awesome-book-summary-part-2/
- Made to Stick: https://en.wikipedia.org/wiki/Made_to_Stick
- Ogilvy quotes: https://referralcandy.com/blog/david-ogilvy-ads , https://copyblogger.com/lessons-from-david-ogilvy/ , https://www.socialmediatoday.com/news/how-to-write-powerful-headlines-for-your-online-content-infographic/554489/
- Five-second test: https://www.lyssna.com/en/guides/five-second-testing/ , https://smashingmagazine.com/2023/12/five-second-testing-case-study
- Trust signals (vendor/secondary, Baymard figures): https://www.digitalapplied.com/blog/social-proof-trust-signals-2026-conversion-placement-framework , https://blog.2checkout.com/?p=15309

### Gaps and things not verified
- MECLABS exact coefficients; Gartner buying-group size (sources differ); Ogilvy's 5x headline claim; the NN/g and Baymard figures on trust seals and testimonials (not opened at the source); price and offer framing (no reliable source found); Ulwick's outcome-driven method; Cialdini effect sizes (no meta-analysis found); any direct test of this rubric on real material.
- The rubric, gates, vision-gap flag and the review procedure are proposals made from this research and my own judgment. They should be calibrated by having the skill and one or two people score three to five real pieces (including the user's already-scored example) and comparing.

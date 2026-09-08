# `so-what` — three cards, one per fixture profile, one per branch

Run 2026-09-08 by the §11 acceptance lane, against `main`'s six targets, the three synthetic
fixture profiles under `profiles/fixtures/`, and the one pool record this run's `posted-demand`
sweep graduated. **No Apollo call was made and no credit was spent** — the owner's ruling of
2026-09-08 moved the vendor surface to the consuming agent's toolset part, which is not built yet,
so every card's *likely right person* cell reads **pending the consumer's toolset** rather than
naming anybody. Nothing was revealed, nothing enrolled, nothing sent.

**The fence ran first, for all three profiles**: `06a-so-what-fence.txt`. Four of six targets may be
shown; `brainchild-bio` and `medici-brands` are excluded by name because every one of their events
is `confirmed_by: null`. `brainchild-bio` is this run's own capture — written this morning, kept,
and refused by the fence three hours later. That is the rule working, not a gap.

---

## Card 1 — (priya-backend-ic, BetterHelp) · the `posting` branch

### Shown

**Company.** BetterHelp — online therapy, founded 2013, a segment of Teladoc Health.
`sector: healthcare_adjacent` · `company_type: corporate` · `company_stage: established` ·
betterhelp.com. Structured fields are a cache as of `retrieved: 2026-09-08` and are not presented as
current. **Warmth `cannot_check`**, read from `relationships.jsonl` at render time — the file is
empty, and nobody having said is not `cold`.

**The role — a posting exists, so the JD.** *Full Stack Software Engineer*, Greenhouse req
`5395576008` on board `betterhelpcom`. **Board re-read live 2026-09-08**, not quoted from the cached
`postings_seen` title: first published 2026-08-26, updated 2026-08-28, US - Remote, and
`check_posting_still_open` returned **OPEN** against
`https://boards-api.greenhouse.io/v1/boards/betterhelpcom/jobs?content=true` with locator
`5395576008`.

**Why this company, for this candidate.** The posting states its own backend stack in a list rather
than leaving it to be guessed: *"Backend: Linux, nginx, **Laravel (PHP)**, MySQL, Redis"*, with
Twig, Bootstrap and jQuery named as what a joiner will meet while the platform is modernised.
Priya's file is eight years of PHP, six of Laravel, *"including two major-version upgrades of a
monolith carrying a payments path"* (`narrative`), and her own words on adjacency are
*"a PHP shop without Laravel is fine; Symfony is fine"* (`elicitation_notes.adjacency_tolerance`).
The req's own mandate is that same work — *"profile, troubleshoot, and optimize new and legacy
code"*, *"improving and modernizing existing systems"* — on a platform the posting says serves
millions. Her one **`must`** is `remote_posture: remote_friendly` and the req is US - Remote.
**There is no trigger event here**: `targets/betterhelp.json` is `origin: discovery` with no events
and `decays: null`, so this card claims nothing about *timing* and says so.

**The machine's opinion, and it is one record deep.** `match_roles` ranked the pool for her:
trace `3c63fc3d0e423418`, model `sentence-transformers/all-MiniLM-L6-v2`, **rank 1 of 1**, score
0.3237 against a null-probe floor of 0.1257 (separation 0.198). The server's own provenance note is
the honest reading and is repeated here rather than paraphrased: *"rank 1 of 1 means closest of the
1 on file, not best in the market."* Marks: `remote_posture` **satisfied** (`must`), `sector`
**cannot_check** — the profile states no sector and her elicitation says so in as many words
(*"not asked — the search is stack-led and no sector preference was elicited"*). The ranking's own
warning is also carried: the profile has no `resume_source`, so the narrative it embedded came from
somewhere other than a résumé, and the ranking cannot tell you how good its own input was.

**The uncomfortable fact.** The title is *Full Stack* and the posting's frontend list is real —
React, Next.js, CSS/SASS — while her stated `want` is *"backend, or platform work that is mostly
backend — I do not want to own a front end"* (`preferences[0].answer_literal`). The stack matches on
the half she wants and the title matches on the half she does not. That is the first question, not a
footnote: is this req backend-weighted in practice, or is she being asked to own a front end?

**Not checked.** The posting states no level, no reporting line and no band, so `seniority` and
`comp_notes` are null on the pool record and this card asserts neither. She wants
*"senior-or-staff individual contribution"*; whether this req is that is a research task.

**The likely right person — no call made.** `counterparty-source` (`vendor_people_search`) is the
0-credit title pass this cell normally runs. It is **not reachable from this repository**: the
2026-09-08 ruling makes Apollo the consuming agent's toolset part, and that part is not built.
So this cell is **pending the consumer's toolset**, and it is empty rather than guessed. The
practice already knows the shape of what it would ask — VP/Head/Director of Engineering at
`betterhelp.com`, then a seniority widening — and it did not ask it.

### Acted upon — tier `draft` (the default)

**Draft** — blind: `elicitation_notes` records no consent to be named, and this is a fixture
profile besides.

> **Subject:** your Full Stack req (5395576008) — a Laravel person for the modernisation half
>
> You have a Full Stack Software Engineer req open, posted 26 August, and the part of it that is
> hard to hire for is the part your own posting is most specific about: Laravel and MySQL under a
> platform you are actively modernising, with Twig and jQuery still in the tree.
>
> I represent a backend engineer with eight years of PHP and six of Laravel who has taken a
> monolith through two major-version upgrades with a payments path on it — twice — which is the
> exact work your req describes as profiling, troubleshooting and optimising legacy code.
>
> Two things plainly. They are not named here; they have not agreed to be shown to a specific
> company, and that consent is theirs to give. And they have told me they do not want to own a
> front end, so if "full stack" in this req really means a front-end share, that is a five-minute
> conversation rather than a submission.
>
> Would you take a call?

**Talk track** (~90 seconds):

1. **Open on the req's own words, not the candidate** — "your posting names Laravel, MySQL and a
   modernisation path with Twig and jQuery still in it. How much of the year is that?"
2. **The one fact** — two major-version Laravel upgrades on a monolith with a payments path.
3. **Say the mismatch before they find it** — they do not want to own a front end. If the req is
   genuinely full stack, this is the wrong person and the call is short.
4. **The ask, small** — a call. Not a submission, not an interview.
5. **If asked who** — "I can't name them yet; they haven't agreed to be shown."
6. **Do not say** — any comp number. `search_plan.candidate_marketing.comp_structure` is **null**
   for the `ic` row, so no comp fact was asked and *"not asked"* is what gets said. Never an
   estimate.

---

## Card 2 — (morgan-over-market-exec, BrightPlan) · the `buyer_led` branch

### Shown

**Company.** BrightPlan — an AI-first financial wellness platform sold to global enterprises,
Boca Raton FL. `sector: financial_services` · `company_type: pe_vc_portfolio` ·
`company_stage: growth` · brightplan.com. Cache as of `retrieved: 2026-09-08`.

**Warmth — and on a buyer-led card the audience is not this company.** The draft below goes to ABS
Capital Partners, so **ABS Capital's** warmth is the reading outreach floor 5 governs, and it is
`cannot_check` — `relationships.jsonl` is empty. BrightPlan's own reading is also `cannot_check` and
is *not* the one that governs. `pairs.py` says this itself and refuses to guess a firm out of a
`buyers[].title` string; it was read by name instead.

**Why now — the confirmed event.** `growth_round`, first sale 2026-09-03, captured from `prn/vc` on
2026-09-08: the first closing of a Series C led by ABS Capital Partners. **Confirmed on EDGAR**, not
on a second wire copy — Form D accession `0001859791-26-000001`, filed 2026-09-08 by BrightPlan
Group, Inc. (CIK 0001859791), which states what the release does not: a **$20,000,000 offering with
$13,750,000 sold** and $6,250,000 remaining, and Jennifer Krusius listed among the related persons
as a Director. `decays: 2027-03-02`, 175 days out. (The company's own newsroom carries the release
too, and was **not** used: its text is the wire item word for word, which fails the second half of
the confirmation conjunction.)

**The role — no seat at this company.** `implied_seats.over_market_executive` is `[]` while
`buyers[]` is filled: the `growth_round` row states a **buyer** in that cell where the other three
categories get seats, and the hand-off is written in `buyers[].why`. A card built from
`implied_seats[category]` alone would have dropped this pair silently. The other three cells do
carry seats — applied AI / Python headcount, a first-time VP or Head of Applied AI, a CTO or CPO
upgrade — and they are reported rather than picked, because they are not Morgan's category.

**The uncomfortable fact, and it is the whole reason this card is buyer-led.** BrightPlan is
`financial_services`, which **misses** Morgan's stated sector `want` — *"healthcare services, or
something selling into it"*. A `want` is annotated, never filtered, so the pair survives, and its
value is not the company. It is the **buyer**: ABS Capital has just led a round and taken a board
seat, and a growth-equity partner routes an operator across a portfolio rather than into the one
company that raised. Morgan's other stated `want` — `company_type: pe_vc_portfolio`, *"sponsor-backed.
I know how that clock works"* — is **satisfied** by the audience as well as by the company.

**The likely right person — on file, and no call made.** `buyers[]` carries **Jennifer Krusius,
Partner, ABS Capital Partners**, seeded from the source rule and corroborated by the Form D's own
related-persons list. `apollo_id` is **null**: filling it is the 0-credit `counterparty-source`
title pass, which is the consuming agent's toolset part and was not run. No email and no phone, and
none was obtainable — the reveal (`apollo_people_match`) is not exposed by
`connectors/apollo.connector.json` at all.

### Acted upon — tier `draft` (the default)

**Draft** — blind, and the ask is a call. The longer buyer-facing brief is **not this card's**: it
is `candidate-marketing`'s document, written from `references/brief-shape.md`.

> **Subject:** a healthcare services operator, for the portfolio rather than for BrightPlan
>
> Jennifer — congratulations on leading BrightPlan's Series C; I read it on the Form D rather than
> the wire. I'm not writing about BrightPlan.
>
> I represent an operating executive who took a services business from 400 to 2,200 people across
> one platform build and three add-ons, and then ran the integration nobody wanted. They are
> healthcare services by preference and sponsor-backed by preference — their words are "I know how
> that clock works and I am not learning a new one" — so BrightPlan itself is the wrong shape and
> ABS's healthcare-side holdings are where they'd land.
>
> They are not named here; they haven't agreed to be shown to a specific firm, and that consent is
> theirs to give. Would you take a call? If the portfolio has nothing open, saying so takes a minute
> and I'll stop.

**Talk track** (~90 seconds): open on the round, not the candidate · the one cross-record fact —
400 to 2,200 across a platform build and three add-ons, then the integration · **say the sector miss
first**, because she will notice it and it is what makes the rest credible · the ask is a call · if
asked who, the consent answer · **on comp, say what was asked and nothing more**: the plan's
`comp_structure` for this row is `{cash_floor_stated: true, equity_appetite_stated: true}`, and both
were elicited, so the two facts that may be stated are *there is a cash floor and they will say it
out loud* and *above the floor they would rather have equity, written down before they are in the
room* — **never a number**, because no number is on file.

---

## Card 3 — (dana-enterprise-cio, BrightPlan) · the `implied_seat` branch, and the card says no

### Shown

**The first fact, because it decides the card.** Dana's `sector` preference is a **`must`**, not a
want — *"healthcare, or something that serves healthcare — I am not starting over on the domain"*.
BrightPlan is `financial_services`. **The pair fails her one hard gate**, and the honest output of
this card is that it is not worth an hour, not a better-written email.

Everything below is reported anyway, because a card that stops at "no" teaches the next reader
nothing about *why* the fence let the pair through.

**Company.** As Card 2. Cache as of `retrieved: 2026-09-08`. Warmth `cannot_check`.

**Why now.** As Card 2 — the confirmed Series C first closing, `decays: 2027-03-02`.

**The role — the `executive` cell, verbatim from the target.** *"C-level upgrade within 6-12
months — a CTO or Chief Product Officer for a post-Series-C platform."* It traces to the
`growth_round` row's `executive` cell (*"C-level upgrade within 6-12 months"*) and to nothing else.
**It is also the wrong function**: Dana runs the CIO seat — internal technology, ERP, the budget —
and a post-Series-C platform's C-level upgrade is a product-and-engineering seat. Two misses, one
of them hard.

**What the pair *does* satisfy.** `company_stage: growth` against her `want` of `established` — a
near miss on a want, annotated. She has *"survived one turnaround and does not want another"*
(`narrative`); BrightPlan is not a turnaround.

**The likely right person — not looked up.** No contact pass was run, and not only because Apollo is
the consumer's part: a pair that fails a `must` does not earn a lookup. Said out loud so the empty
cell is not read as a failed search.

### Acted upon — tier `draft`, and the draft is not written

**No draft and no talk track.** The `draft` tier's bar, in the owner's words, is *"a reasonable
draft about the candidate and why now, based on the right context"* — and the right context here
says do not write it. A draft that would be sent anyway is exactly the "well-written email about the
wrong pair" the card order exists to prevent.

**What to do instead, and it is `search-init`'s, not this card's.** Dana's bench has no confirmed
target in her stated sectors today: `brainchild-bio` is `life_sciences` and is **refused by the
fence** (`confirmed_by: null`); `betterhelp` is `healthcare_adjacent` and carries no seat at her
level on a board read live this morning. That is a coverage sentence, not a card, and
`04-posted-demand.md` and `05-coverage.md` are where it is recorded.

---

## What conditions 6 asked, and what was measured

| | measured |
|---|---|
| one card per surviving pair, with the *why this company, why now* sentence | Three cards, three branches, three profiles. Cards 1 and 2 carry the sentence citing both sides — the candidate's own elicited words and the target's confirmed event or its posting. Card 3 states why the sentence cannot honestly be written. |
| the likely contact at 0 credits | **No contact was obtained and no call was made. 0 credits, because zero calls.** The cell reads *pending the consumer's toolset* on Cards 1 and 3, and on Card 2 it reads the `buyers[]` row already on file, whose `apollo_id` is null for the same reason. |
| a reveal states estimated and actual cost | **No reveal row exists, and the estimated-and-actual line therefore has no instance to show.** That absence is the proof: `apollo_people_match` is not exposed by `connectors/apollo.connector.json`, so no card here could have acquired an email or a phone even by mistake. |
| the `draft` tier produces a draft and a talk track | Two drafts and two talk tracks (Cards 1 and 2). Card 3 is a deliberate non-draft with the reason on it. |
| nothing enrolled or sent | **Nothing was enrolled and nothing was sent, and the strongest available evidence is that nothing was called**: this run made no Apollo request of any kind, from any transport. `sequence_inactive` and `send_as_operator` were not exercised; both are off, and `send_as_operator` stays refused with its reason (declared and off, deferred to the headless inbox/outbox work, and it needs a voice profile that does not exist). |

# `hiring-triggers` — the run record, 2026-09-08

The four steps in order — capture, understand, QA, write — for §11's condition 2. Every call free.
`$SIFT_RECRUITING_CONTACT` was set for the run (the SEC requires a User-Agent naming a real
contact, and the two press wires are gated on the same variable); without it all three capture
tools refuse by name.

## 1. What was read

`newswire_fetch(limit=200)` — **nine feeds read, `refused_feeds` empty, `empty_feeds` empty.**
164 events after 11 deduplications, 0 withheld.

| feed | returned | kinds as the feed claims them |
|---|---|---|
| `globenewswire/financing` | 18 | `growth_round` 18 |
| `globenewswire/27` | 20 | `unclassified` 20 |
| `globenewswire/86` | 20 | `new_ceo` 13, `unclassified` 7 |
| `globenewswire/11` | 20 | `exec_departure` 13, `unclassified` 7 |
| `globenewswire/29` | 20 | `unclassified` 20 |
| `prn/vc` | 20 | `growth_round` 20 |
| `prn/financing` | 18 | `growth_round` 18 |
| `prn/m&a` | 20 | `unclassified` 20 |
| `prn/personnel` | 19 | `unclassified` 19 |

`edgar_search` — `form_d` over 2026-09-01..2026-09-08 (100 hits, the cap, all dated 2026-09-08) and
then **day by day**, 2026-09-02/03/04/05/08: 100 + 100 + 100 + **0** + 100 = **400 filings**.
2026-09-05 returning nothing is a Saturday, and 2026-09-06/07 were not queried (weekend and the US
holiday). `officer_change` over the same window: 50 events — `exec_departure` 29,
`interim_in_seat` 4, `new_ceo` 3, `unclassified` 14.

**The 100-hit cap is the reason the EDGAR half of this run is a sample and says so.** 400 filings
across five days is nowhere near enumeration of Form D volume, so absence of a filer in it is
absence of evidence and is never reported as "no Form D for X".

**What does NOT follow from the cap — corrected 2026-09-08 by the theseus re-pass on PR #100.** This
paragraph used to end "that limit is what sent the confirmation step to EDGAR's *company* search
instead", and step 3 said `edgar_search` could not have found the confirming filing. Both were
false. **`edgar_search` returned it**, in this run's own capture, in both the window call and the
2026-09-08 daily call — full event bodies at `capture/edgar-form-d-events.json`, committed on the
re-pass because the first version of this correction cited an accession and a URL the captures did
not then carry. What failed was the run's cross-reference over the capture: it matched the
first three tokens of each wire HEADLINE against filer names, so "BrightPlan Fuels Next" required a
filer whose name contained the headline's verbs, and only a company named after its own press
release could ever have matched. A sample is still a sample; a named company can be confirmed from
one.

**Two feeds were read item by item; seven were captured and not, and all nine have a row.** The
run worked `globenewswire/financing` and `prn/vc` — the two the week's PE-or-growth-round item had
to come from — and read every one of their 38 items against its row. The other seven were captured
and counted and **not** read item by item.

**All nine still get a `sourcing.jsonl` row**, because `SKILL.md`'s rule is one row per feed *read*
and `newswire_fetch` read all nine — and because a feed missing from the ledger is invisible to
every window that should have contained it, which is worse than a `0` a reader can be told how to
read. **So read the seven `excluded: 0` values as "nothing was dropped, because nothing was read",
not as "nothing was droppable."** Every other key on those rows is a measured fact: that many items
came back, none became a target, none failed confirmation. The two feeds this run actually read
carry real drop counts, and only those two are inside the drop-heavy reading.

## 2. The reading — every drop named

**`globenewswire/financing`, 18 items, 7 dropped** (39%, drop-heavy — the threshold is 20%):

| # | item | class | why |
|---|---|---|---|
| 2 | Barfresh — USDA re-approval of a $2.4M grant | `other` | a grant already awarded, re-approved after a facility redesign. No capital raised. |
| 4 | GlobalFoundries + U.S. Dept of Commerce finalize a $375M R&D award | `other` | a government award to a public company, not a raise. |
| 6 | Euro Sun Mining — non-binding MoU for a $400M debt facility, term sheet for $3M equity | `other` | both instruments are non-binding. Nothing has been raised. |
| 7 | Rigetti — definitive agreement for $100M with the U.S. Government | `other` | a government R&D agreement, not a raise. |
| 11 | InspireMD — inducement grants, Nasdaq 5635(c)(4) | `inducement_grant` | the rule is cited in the headline. |
| 12 | Arcutis Biotherapeutics — inducement grants, Nasdaq 5635(c)(4) | `inducement_grant` | same tell. |
| 18 | Achieve Life Sciences — new-hire inducement awards | `inducement_grant` | same class, different phrasing. |

**Kept as events with no target written** (the entity rule, not a drop): Greystone's $22.7M bridge
financing for a Danbury hotel-to-multifamily conversion and AOM Capital's $3.8M bridge loan to a
"Northeastern Healthcare Operator" — in both the announcer is the lender and **the borrower is
unnamed**, so there is no target, exactly as `source-rules.md`'s own AOM example states. Also kept:
Lightsage $4M, PDS Biotech $22.55M, Newron EUR 5.5M, US Capital Global's $41M offering for
Willamette Intermodal Group (the announcer is the placement agent; the entity is Willamette), DeFi
Development's preferred IPO pricing, Intellia's $400M OrbiMed debt facility, Bilibili's proposed
$700M converts, DSS's proposed offering.

**`prn/vc`, 20 items, 12 dropped** (60%, drop-heavy). None is a financing at all: two
thought-leadership pieces from VC firms (Backswing on SpaceX; "Disrupting Data Centers"), a
partnership/design win (ZaiNar into Arm Total Design), a personnel appointment (Iron Road Partners
adds a Managing Director), a prize programme (True Zero Global Prize), a customer case study
(Solomon e3 to NexQloud), a portfolio-expansion profile, a $1B deployment milestone (Plural), a
product launch (Vylor Edge), an M&A-plus-personnel item (Qapture), a foundation progress update
(Arbitrum), and an energy-market explainer (Mindstream).

**Kept**: TrueBridge's secondaries fund close (a real raise by a real firm — a fund, so no operating
target, but a sponsor worth knowing has capital), BGL's $217.6M real-estate financing (advisor is
the announcer), i2Cool's Series B, Diameter Pay's $10M, Resect AI's $25M, Guardio's $1.1B valuation,
empirik.ai's $21M, and **BrightPlan's Series C — the one this run took forward.**

**`unruled`: none.** Every source × kind pair this run read has a row.

**Two feeds are drop-heavy and the move is not a coverage move.** `coverage`'s own reading says it
plainly: a drop-heavy feed names a *capture-quality* problem, and the move is to narrow that feed's
kind claim in `source-rules.md` — never to treat it as `SOURCE_EXHAUSTED`. Recorded here; narrowing
the rows is not this lane's to do.

## 3. QA — confirm, resolve, hunt, read

### BrightPlan — confirmed, and not on the surface you would expect

- **Entity.** BrightPlan. The `growth_round` row's entity rule is *the company that raised*; ABS
  Capital Partners is context and a `buyers` seed, never the target.
- **Confirmation attempt 1, the company's own newsroom** — `brightplan.com/press-release/series-c-abs-capital/`
  exists and carries the round. **Rejected**: its text is the PR Newswire item word for word, and
  the wire item is bylined SOURCE BrightPlan. One surface, not two. The conjunction's domain half
  passes and its independence half fails.
- **Confirmation attempt 2, EDGAR — and the tool had already returned it.** The `growth_round` row
  names a Form D as a confirmation move in its own right, and `edgar_search(query='form_d')` had
  captured it that morning: the event *"BrightPlan Group, Inc. (CIK 0001859791) filed a D (items
  06B) on 2026-09-08"*, carrying **accession `0001859791-26-000001`** and its index URL, present in
  both the 2026-09-01..2026-09-08 window call and the 2026-09-08 daily call. The run did not see it
  and ran EDGAR's company search by hand instead
  (`browse-edgar?action=getcompany&company=brightplan&type=D`, four Form Ds on file), which returned
  **the same accession**. The by-hand step was a detour caused by the broken cross-reference above,
  not a gap in the tool — corrected here rather than left as the flattering version. The filing is
  Item 06b, filed 2026-09-08 by BrightPlan Group, Inc., CIK 0001859791. It states what the release does not — a **$20,000,000 equity offering, $13,750,000
  sold, $6,250,000 remaining, date of first sale 2026-09-03** — and independently lists **Jennifer
  Krusius** among the related persons as a Director, which the release said would happen. That is a
  regulator-controlled surface adding an independent statement of the fact. **Confirmed.**
- **The event date was corrected off the filing**, exactly as the skill instructs for EDGAR dates:
  the wire is dated 2026-09-08, the Form D's date of first sale is **2026-09-03**, and the event
  carries the latter. It moves `decays` five days, from 2027-03-07 to **2027-03-02**, and `decays`
  is what a reader acts on.
- **Domain** resolved free from the company's own site: `brightplan.com`. No enrichment call.
- **Board hunt: `board: null`.** The careers page (`/about/careers/` → `/current-openings/`) is
  self-hosted on the company's own WordPress site — not greenhouse, ashby, lever or workday — so
  `list_board_openings` and `check_posting_still_open` cannot read or re-verify it. Recorded rather
  than left blank, because it means postings there will never be API-verifiable.
- **Board read: three postings**, all written into `postings_seen` with `first_seen: 2026-09-08`:
  *Senior Applied AI Engineer (Enterprise AI / Python)*, *Applied AI Engineer (Python/AI)*,
  *Revenue Marketing Manager*. **The `posting_id` values are the company's own careers-page URL
  slugs, not ATS ids**, and the target's `evidence` says so — a limit of the record, stated rather
  than papered over.
- **`company_stage: growth`, not `hypergrowth`.** One signal only. The 230% three-year revenue
  growth and the Inc. 5000 placing both come off the same release, so they are not independent of
  it, and three roles across two functions is not hiring across functions.

### BrainChild Bio — captured, written, **not** confirmed

- **Entity.** BrainChild Bio, Inc. — the company that raised the $116M Series A. Investors: an
  undisclosed private family fund and foundation (lead), Seattle Children's, WRF Capital.
- **Confirmation attempt 1, the company's own press page** — `brainchildbio.com/press` carries the
  round, and its "Read More" resolves to `…/wp-content/uploads/2026/09/BCBio_SeriesA_PR_FINAL_09-08-26.pdf`
  on the company's own domain. **Rejected**: the PDF is the wire release word for word (the run
  fetched and read both). This is the Medici Brands shape with a better-looking page.
- **Confirmation attempt 2, EDGAR** — zero full-text hits for "BrainChild Bio" on Form D, and no
  appearance in EDGAR's company search for Form D filers. **Those two carry the weight**: both are
  population-complete for a named company.
  A third check adds a little and settles nothing, and it is worth stating which check it is: a
  **name search over the committed filer list** (`grep -ci brainchild` is 0), *not* the run's own
  cross-reference — that is the check that failed on BrightPlan, and crediting the sample without
  naming which check read it would borrow the broken one's reputation. And every sampled day
  returned **exactly 100, the cap** (2026-09-02/03/04/08; the zero is a Saturday), so each day is
  truncated by an unknown amount: containing one filer shows the sample is not empty of relevant
  filers, never that absence from it means anything. **Still absence of evidence:** Form D is due up
  to 15 days after the first sale, so this is a re-check, not a settled negative.
- **`confirmed_by: null`, and the target is written and kept anyway.** The `so-what` fence refused
  it three hours later by name (`06a-so-what-fence.txt`). Confirming it is the research task.
- **Board: null.** The careers page names no ATS; its "Job Postings" link is an in-page anchor and
  the only route in is a mailto. `postings_seen` is empty — no postings were seen, rather than none
  existing.

## 4. Written

| target | origin | events | confirmed | `implied_seats` | board | decays |
|---|---|---|---|---|---|---|
| `targets/brightplan.json` | trigger | 1 `growth_round` | **yes** — EDGAR Form D | all four keys; `over_market_executive` `[]` with the buyer hand-off in `buyers[].why` | null (self-hosted) | 2027-03-02 |
| `targets/brainchild-bio.json` | trigger | 1 `growth_round` | **no** — `confirmed_by: null` | all four keys; `over_market_executive` `[]`, `buyers` empty and named as a research task | null (no ATS) | 2027-03-07 |

Both new files; no existing target was duplicated. `tools/check_targets.py` reports all six targets
in `targets/` clean, which covers the `decays` arithmetic, the (source, kind) pairing, the four
category keys, every `implied_seats` entry tracing to a kind its category triggers on, and the
contact-shape floor.

**Credits: none. This run made no Apollo request of any kind, from any transport.** `vendor_enrich`
was not called; the domain came free from the company's own site.

**Ledger rows appended** through `coverage.py record` (the rendered writer — no longer by hand):
eleven `hiring-triggers` rows in `sourcing.jsonl` at the repository root — one per feed
`newswire_fetch` read, plus one for each `edgar_search` query. The two feeds read item by item
carry the drop counts above; the other seven carry `excluded: 0` with the reading stated in the
paragraph above.

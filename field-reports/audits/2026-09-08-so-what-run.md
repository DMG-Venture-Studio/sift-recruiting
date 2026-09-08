# `so-what` run record — 2026-09-08

The evidence behind #23's three acceptance criteria, run against `main`'s four targets, the one
elicited profile, and the live paid Apollo key. Documentation, not a merge gate — nothing fails a
build on this folder's contents.

**Every third-party name below is the free surface's `last_name_obfuscated` value verbatim,
masking included. No email and no phone appears anywhere, and **none was obtained — the declared
surface offers none**: the reveal (`apollo_people_match`) is not exposed by
`connectors/apollo.connector.json` at all.**

**Two of the calls below are outside that declaration and are audit instruments, not practice
surfaces.** The connector declares seven transforms; neither a sequence list nor a credit-balance
read is among them. Both were made directly in the operator's own authorized Apollo session to
*evidence* AC-3 and the cost floor — read-only, and named here rather than folded in with the two
`counterparty-source` calls, which are the only ones the practice itself would make.

## Credit balance — stated before, measured after

| | lead credits consumed | left |
|---|---|---|
| Before | 135 of 3,170 | 3,035 |
| After | 135 of 3,170 | 3,035 |
| **Delta** | **0** | |

All free. **Two through the declared surface**: `counterparty-source` people-searches
(`vendor_people_search`). **Two outside it, as audit instruments**: the sequence list and the
balance reads, neither of which the connector exposes. **Nothing revealed, nothing enrolled, nothing sent.**

## The fence — `scripts/pairs.py` over `targets/`

`uv run --script skills/so-what/scripts/pairs.py pairs --profile profiles/matt-fili.json --targets targets/`

**3 of 4 targets may be shown.** Every branch and the exclusion are exercised by the four fixtures
already on `main`:

| target | verdict | branch(es) served |
|---|---|---|
| `betterhelp` | shown | `posting` (board `betterhelpcom`, 15 postings seen) |
| `hiddenlayer` | shown | `posting` at target level (board `hiddenlayer`, 12 postings seen); `implied_seat` for ic/functional_leader/executive; **`buyer_led`** for `over_market_executive` — the cell is empty and 3 buyers are on file |
| `medici-brands` | **NOT SHOWN** | its one event is `confirmed_by: null` — written and kept, never shown; confirming it is the research task |
| `netcapital` | shown | `implied_seat` for `executive` only; **no branch** for the other three, stated rather than silently empty |

`profiles/matt-fili.json` carries **no `category`**, so the reader reports every category's branch
and refuses to pick one — inferring a category from a title is what `categories.md` forbids, and
`search-init` (#24) is what writes it.

`warmth` read `cannot_check` for all three shown targets: `relationships.jsonl` is empty, and
nobody having said is not `cold`.

---

## Card 1 — (matt-fili, BetterHelp) · the `posting` branch

### Shown

**Company.** BetterHelp — online therapy, founded 2013, acquired by Teladoc Health (NYSE: TDOC) in
2015 and still run as a Teladoc segment. `sector: healthcare_adjacent` · `company_type: corporate` ·
`company_stage: established` · betterhelp.com. **Funding: no round — a segment of its parent**, not
a blank. All structured fields are a cache as of `retrieved: 2026-09-07` and are not presented as
current. **Warmth `cannot_check`**, read at render time.

**The role — a posting exists, so the JD.** *Manager, Business Analytics & Insights*, Greenhouse req
`5385506008` (`betterhelpcom`, requisition 387). **Board re-read live 2026-09-08** rather than
quoting the cached `postings_seen` title: US - Remote, first published 2026-08-13, updated
2026-08-28, base **$150,000–$200,000** plus performance bonus. Mandate in its own words: *"a
strategic thought partner to the CFO and executive leadership team"* — executive communication,
strategic analytics, analytics infrastructure (reusable datasets, automated pipelines, self-service
reporting), and AI-enabled analytical workflow.

**Why this company, for this candidate, given this trigger.**
`healthcare_adjacent` is one of his three stated sector wants — his own words,
`preferences[0].answer_literal`: *"Healthcare or healthcare adjacent (e.g., serving healthcare)"*,
elicited 2026-08-27. `US - Remote` satisfies his one **`must`** (`remote_posture: remote_friendly`,
`location_state: TN`). And the req's actual scope is the seat he has held twice
(`profiles/matt-fili.json#narrative`): he established the business intelligence department at a
Series-B palliative-care provider and carried it through the company's acquisition by Elevance,
including patient-vector-embedding triage indicators live in clinician workflows; then, in a
founding staff-engineer/VP seat at a healthcare analytics provider, founded a product skunk works
that shipped multiple data assets to ~$500K ARR. **No trigger event** — BetterHelp is an
`origin: discovery` target with no events, so this card claims nothing about *timing* and says so.

**The uncomfortable fact.** The title says **Manager** and the band tops out at $200K base, against
a most-recent founding-staff/VP seat. The scope reads a level above the title; the title and the
band do not. That is the first question, not a footnote.

**Not checked.** `requirements` states *expert SQL required*; the profile states SQL neither way.
That is a question for the reader, not an assumption — nothing marks a per-record gate.

**The likely right person — 0 credits**, `counterparty-source` (`vendor_people_search`) at
`betterhelp.com`, 2026-09-08, two passes:

| pass | who came back | read |
|---|---|---|
| **title** (VP/Head/Director of data · analytics · BI · data science · CDO) | Kevin Cl\*\*\*y and Jay Ol\*\*\*i, both *Director, Data Science*; Christopher Gi\*\*\*o, *Director, Data Engineering*; Matthew Ba\*\*\*r, *Analytics & Insights* | **4 rows, and none of them owns an Insights seat reporting toward the CFO — the title pass did not find this req's principal.** A finding, not a blank. |
| **seniority widening** (`c_suite`, `vp`) | 16 rows, including **Christian He\*\*\*m, Chief Financial Officer**, `apollo_id 66f57c9223e82c00016a904e` | The req's own words make him the principal. The two Directors of Data Science are the adjacent bench. |

`has_email: true` and `has_direct_phone: "Yes"` came back on these rows. **They are availability
flags — not values, not permission.** No email and no phone is in this card.

### Acted upon — tier `draft` (the default)

**Draft** — blind: `elicitation_notes` records no consent to be named.

> **Subject:** your Business Analytics & Insights req — someone who has built that function twice
>
> Christian — you have the Manager, Business Analytics & Insights req open (387, posted 13 August),
> and it reads as a thought-partner seat rather than a reporting one. I represent someone who has
> stood that function up from nothing twice, both times in healthcare and both times through a
> transaction: they established the BI department at a Series-B palliative-care provider and carried
> it through the company's acquisition by Elevance — including patient-vector-embedding triage
> indicators running live in clinician workflows — then led analytics at a healthcare analytics
> provider, where a product skunk works they founded shipped multiple data assets to about $500K ARR.
>
> Two things plainly. They are not named here — they have not agreed to be shown to a specific
> company, and that consent is theirs to give. And the req is titled Manager at $150–200K base while
> their last seat was a founding staff/VP one, so either the title understates the scope you actually
> want or this is the wrong level for them. That is the five-minute question.
>
> Would you take a call about this person?

**Talk track** (~90 seconds):

1. **Open on the ambiguity, not the candidate** — "the Insights req: is it genuinely a thought
   partner to you, or a reporting seat with a good paragraph?"
2. **The one fact** — built the BI function from zero twice in healthcare, both through a transaction.
3. **Why you and not your recruiter** — the level. The scope in the req is a director's; the title
   and the band are not.
4. **The ask, small** — a call. Not a submission, not an interview.
5. **If asked who** — "I can't name them yet; they haven't agreed to be shown. If the call goes well
   I'll go get that."
6. **Do not say** — any comp number for the candidate. There is no `search_plan` on file, so
   `comp_structure` is **not asked**, and "not asked" is what gets said. Never an estimate.

---

## Card 2 — (matt-fili, HiddenLayer) · the `buyer_led` branch

### Shown

**Company.** HiddenLayer — AI security. `sector: cybersecurity` · `company_type: pe_vc_portfolio` ·
`company_stage: hypergrowth` · hiddenlayer.com. Cache as of `retrieved: 2026-09-07`.

**Warmth — and on a buyer-led card the audience is not this company.** The draft below goes to
Delta-v Capital, so **Delta-v Capital's** warmth is the reading outreach floor 5 governs, and it is
`cannot_check` — `relationships.jsonl` is empty, and nobody having said is not `cold`. HiddenLayer's
own reading is also `cannot_check`, and it is *not* the one that governs here. Both were read by
name; `pairs.py` will not guess a firm out of a `buyers[].title` string and neither did this run.

**Why now — the confirmed event.** `growth_round`, 2026-09-02, `prn/vc`: a **$100M Series B led by
Delta-v Capital** with Ten Eleven Ventures, Morgan Stanley, M12 and Booz Allen Ventures, funding
the enterprise platform, Agentic Runtime Security and a new Agent Harness Security module.
**Confirmed on HiddenLayer's own newsroom** (`hiddenlayer.com/news/hiddenlayer-100m-series-b-ai-security`),
not a second wire copy. `decays: 2027-03-01`, 175 days out.

**The role — no seat at this company.** `implied_seats.over_market_executive` is `[]` while
`buyers[]` is filled: the `growth_round` source rule states a **buyer** in that cell where the other
three get seats, and the hand-off is written in `buyers[].why`. A card built from
`implied_seats[category]` alone would have silently dropped this pair. The other three cells do
carry seats (AI-security detection engineering headcount; a first-time VP/Head of Engineering; a
CTO or CISO upgrade in 6–12 months) and two are posted live on the board — reported, because the
category was never elicited and picking one would be a guess.

**The uncomfortable fact, and it is the whole reason this card is buyer-led.** HiddenLayer is
**cybersecurity**, which **misses** his one stated sector want (healthcare / healthcare_adjacent /
life_sciences). A `want` is annotated, never filtered — so the pair survives, and its value is not
the company. It is the **buyer**: Delta-v Capital has just placed $100M, and an operating partner
routes people across a portfolio rather than into the one company that raised.

**The likely right person — 0 credits, and already on file.** `targets/hiddenlayer.json`'s
`buyers[]` was filled by `candidate-marketing` on **2026-09-07** at 0 credits, so it is read as the
dated cache it is rather than re-searched: **Sean Im, Operating Partner, Delta-v Capital**
(`apollo_id 653e82e7cd7e9d0001f232bb`), found by the title pass; **Dan Wi\*\*\*s** and **Colin
Ba\*\*\*y**, both *Partner*, found by the seniority widening pass because Delta-v carries no talent
seat in the index at all. No email, no phone.

### Acted upon — tier `draft` (the default)

**Draft** — blind, and the ask is a call. The longer buyer-facing brief is **not this card's**: it
is `candidate-marketing`'s document, written from `references/brief-shape.md`, and this card hands
off to it rather than duplicating it.

> **Subject:** a healthcare data leader, for the portfolio rather than for HiddenLayer
>
> Sean — congratulations on the HiddenLayer round; I saw it on your own newsroom rather than the
> wire. I'm not writing about HiddenLayer. I represent a healthcare data and analytics leader who
> has built the function from nothing twice and handed it over intact both times — once through an
> acquisition by Elevance — and cybersecurity is the one sector they've told me they don't want.
> Delta-v's healthcare-side holdings are where they'd land.
>
> They aren't named here; they haven't agreed to be shown to a specific firm, and that consent is
> theirs to give. Would you take a call about this person? If the portfolio has nothing open, saying
> so takes a minute and I'll stop.

**Talk track** (~90 seconds): open on the round, not the candidate · name the cross-record fact —
stood the function up from zero twice, both through a transaction · **say the sector miss first**,
because he will notice it and it is what makes the rest credible · the ask is a call · if asked who,
the consent answer · **do not say**: any comp number (not asked), and do not describe HiddenLayer's
own open seats as if they were the pitch.

---

## What the acceptance criteria asked, and what was measured

| | measured |
|---|---|
| **AC-1** — the card carries the *why this company, why now* sentence and the likely contact at zero credits, on the §11 fixtures | Both cards above. Both *why* sentences cite both sides — the profile field or the candidate's own words, and the target's confirmed event or discovery evidence. Contacts at **0 credits, measured 135 → 135**. |
| **AC-2** — a reveal's row states estimated and actual cost; no card shows an email or a phone before such a row exists | **No `reveal:` row exists and neither card holds an email or a phone.** The reveal is not exposed by the connector at all, so none was obtainable. The row's exact shape is declared in `references/card-shape.md`. |
| **AC-3** — the default tier produces a draft and a talk track, and nothing is enrolled or sent, proven by the Apollo account's sequences and sent-mail being unchanged | Two drafts and two talk tracks above. **Account checked read-only 2026-09-08: 5 sequences, every one created before today (newest 2026-09-02), every one `active: false`, every one reporting `unique_scheduled: 0`, `unique_delivered: 0`, `unique_replied: 0`.** No sequence was created, updated or enrolled by this run; nothing was sent. |

## Ledger rows written

Two, both through `skills/recruiting-support/scripts/record.py`, both `--unlisted` — there is no
`pool/` on `main`, so the machine has no ranking opinion and the row records that rather than
implying one (spec §4.7's own `--unlisted`-style honesty).

| candidate | role side | judgment | note opens |
|---|---|---|---|
| `matt-fili` | `5385506008` — `postings_seen[].posting_id` off `targets/betterhelp.json`, because that row's `pool_id` is still `null`. **Read off the target, not derived**: applying the slug rule is `posted-demand`'s job, and a second unchecked implementation of it produces a join key that silently never joins | `floated` | `draft:` |
| `matt-fili` | `hiddenlayer` — the target id, because the pair judged is (candidate, target) and there is no seat at that company | `floated` | `draft:` |

**No `reveal:` row and no `float:` row**, because neither act happened. That absence is the proof.

## Reader

Run by the `so-what` lane (#23) against the live paid key, 2026-09-08. The board read is public and
free (`boards-api.greenhouse.io`); the two people-searches and the sequence list are the operator's
own authorized Apollo session, per the #31 ruling — nothing mounts Apollo on any machine.

---
name: hiring-triggers
description: Turn a press item or an SEC filing into a company worth approaching — capture the event, apply its source rule, confirm it on a surface the company or a regulator controls, hunt the ATS board, and write a target with implied seats for all four categories. Use when the user asks what is happening in the market, wants companies to approach without a posting, mentions a funding round, a CEO change, a carve-out or a PE deal, or asks which companies to approach this week. Not for postings that already exist — that is posted-demand's job.
capability_slots:
  - name: record-source
    intent: returns press and regulator events, and one company's open postings
    cardinality: many
    required: true
  - name: record-enrichment
    intent: resolves a named company to a domain and its shape
    cardinality: one
    required: false
generated_from: hand-built 2026-09-07 (#19, wave 4). Implements spec §0 steps 1-3 and §4.3 of the recruiting v2 spec; the understanding layer is references/source-rules.md and the record is references/target-contract.md.
---

# Hiring triggers — capture, understand, QA, write

One run turns public events into **targets**: companies with evidence that a seat may exist, with
or without a posting. Four steps, in order, none optional. The whole value is in step 2 and step 3
— capture is mechanical and anybody can do it, and a target written without the understanding and
the QA is a plausible sentence about a company that is not hiring.

**The division of labor.** The tools fetch; **you decide**. `newswire_fetch` and `edgar_search`
hand you items with a `kind` already on them, and **that kind is a claim about the feed, not about
the item**. Measured on 2026-09-07: all 19 items on `globenewswire/financing` came back
`growth_round`, and among them were two Nasdaq inducement-grant notices, a distribution agreement
and a mining company paying its annual BLM claim fees. None of those is a raise. Reading the item
against its row is your job and it is the reason this skill exists.

## Step 1 — Capture

Three free tools, and the `source` string each emits is the one in the source-rules table's own
first column, so an event lands on a row without anyone re-deriving the map.

| Tool | Reads | Emits |
|---|---|---|
| `newswire_fetch(feeds=None, limit=200)` | every feed declared in `connectors/newswire.feeds.json` (all of them when `feeds` is omitted) | events, plus `feeds_read`, `refused_feeds`, `empty_feeds`, `counts`, `deduplicated`, `withheld` |
| `edgar_search(query, since, until, limit)` | `form_d` (raises) and `officer_change` (8-K Item 5.02) | events, plus `counts` |
| `list_board_openings(board, slug)` | one company's own ATS API | that board's open postings |

**Read `refused_feeds` and `empty_feeds` before you read the events.** A wire that was down and a
wire with nothing on it are different facts, and both differ from a quiet market. Say which you
got.

Two limits worth knowing, because neither announces itself:

- **`edgar_search` returns at most 100 hits per call and does not paginate.** Form D volume is
  above 100 a day, so any multi-day window is a **sample, not an enumeration** — never report "no
  Form D for X" from it. Absence of a hit is absence of evidence.
- **`edgar_search`'s `date` is the *filing* date.** The contract wants the date the event
  happened, and the two differ: Netcapital's two 8-Ks were filed 2026-08-25 and 2026-09-03 for
  resignations dated 2026-08-19 and 2026-08-27. **Open the filing and correct the date** — it
  moves `decays` by a week, and `decays` is what a reader acts on. EDGAR full-text search returns
  no document body, so `text` is only EDGAR's own metadata; the filing itself is one fetch away.

Nothing in capture classifies. A source the table gives several rows arrives `unclassified`,
carrying `candidate_kinds` and the reason, waiting for you.

## Step 2 — Understand: apply the source rule

`references/source-rules.md` is the authority and the only place this domain's judgment lives.
Read the row for this event's **source × kind** and take four things from it: the **entity**, the
**implied seats by category**, the **confirmation move**, and the **decay window**.

### The entity rule is the one that silently ruins a target

A rule that does not name the entity builds a plausible target file, with plausible implied seats,
for a company that is not hiring — and nothing downstream can tell. Three live examples from the
2026-09-07 run:

- **The investor is not the entity.** The Form D for Superluminal Medicines' $60M Series B was
  filed by `Gaingels Superluminal 2026 LLC` — the investor's special-purpose vehicle. Keying on
  the filer would have built a target for an SPV that has never hired anyone.
- **The announcer is not the entity.** "AOM Capital Group Provides $3.8 Million Bridge Loan to
  Northeastern Healthcare Operator" names the lender and not the borrower. The entity of interest
  is unnamed, so **there is no target** — say so in the report rather than targeting AOM.
- **The recipient of money is not always a raiser.** "Azenta Receives Full Repayment of $35
  Million Vendor Loan" arrived from `prn/financing` marked `growth_round`. Azenta was repaid; it
  did not raise. The row's entity rule is "the company that raised", and nobody did.

### Four outcomes, and they are not interchangeable

| Outcome | When | What you write |
|---|---|---|
| **a kind** | the row fits and the item's own text supports it | the event, with that kind |
| **`unclassified`** | the table gives this source **several rows** and only the item's text can choose | the event, kind `unclassified`, its `candidate_kinds` and the reason. An `unclassified` you read and still cannot place **stays** `unclassified` |
| **`unruled`** | the table has **no row** for this source × kind at all | the event as captured, `implied_seats: {}`, `decays: null`, named in the report so the table gains a row or an explicit decision not to have one |
| **dropped, with a line in the report** | the table **has** a row for this source, and the item's own text does not support it — the inducement grants, the BLM fees, the loan repayment | **no event and no target.** The report names the item and why, exactly as the `agency_posting` row drops a posting whose employer cannot be identified |

The fourth is the common one and it has no field on the record, on purpose: it never becomes a
target, so the only place it can be honest is the run report. **Never silently drop.** A quiet
report and a genuinely quiet week are the same shape, and only one of them is true.

### `implied_seats` comes from the row and from nowhere else

Write the four category keys — `ic`, `functional_leader`, `executive`, `over_market_executive` —
so the fan-out across the bench is a lookup, not a re-derivation (`references/target-contract.md`;
the categories are `../recruiting-support/references/categories.md`). Every entry traces to its
row's cell.

**An `implied_seats` written without a source rule does not count** (spec §11). If you cannot point
at the cell, do not write the seat.

**A category with an empty list is information, not a gap — and it is not the motion being
skipped.** The `growth_round` row's fourth cell reads "the sponsor's talent team is the buyer, not
the company" — that states a *buyer*, not a seat. So `over_market_executive` is `[]` and the
sponsor is seeded into `buyers` instead. The row is honoured, not skipped.

**Say what the empty list hands off to, because a reader cannot infer it.** `growth_round` is one
of `over_market_executive`'s own trigger kinds
(`../recruiting-support/references/categories.md`), and its buyers there are exactly
`portfolio_talent_teams` and `vc_talent_partners` — so an over-market executive **is** served by a
growth round; the deliverable is a candidate brief aimed at the sponsor, not a hypothesized seat at
the funded company. Empty here means "no seat at this company", never "no opportunity". A card
built from `implied_seats[category]` alone would silently drop this pair, so the target states the
hand-off in `buyers[].why` and `so-what` reads it there.

## Step 3 — QA: confirm, resolve, hunt, read

Three moves in order, none optional, all free.

### Confirm — on a surface the company or a regulator controls

The row names the move. In preference order: **the company's own newsroom on its own domain**; **an
EDGAR filing** (a Form D for a raise, the 8-K itself for an officer change); **the sponsor's own
release** on the sponsor-led rows.

**Confirmation is a conjunction, not a single test: the surface must be one the company or a
regulator controls, AND its content must not be a republished copy of the wire item the event
already cites.** A page can pass the first half and still fail the second — a company newsroom that
republishes the funding release verbatim, word for word, is the company's own domain and still
confirms nothing, because the text adds no independent statement of the fact beyond the wire it
already cites. Check both halves before writing `confirmed_by`; the domain half alone is not enough,
and two operators checking only the domain will read the same newsroom and reach opposite answers.

**What does not confirm, and both cases are live:**

- **A second wire copy of the same release.** The row says so by name.
- **A wire release bylined "News provided by \<the company\>".** That is the company issuing the
  same wire item the event already cites — one surface, not two. Medici Brands' $250M Series B is
  exactly this: the release is the company's, and `medicibrands.com` is a single-page brand
  portfolio whose text contains no occurrence of "million", "Series B", "funding" or "press", with
  `/news`, `/newsroom`, `/press` and `/blog` all 404. Confirmation failed.

**`confirmed_by: null` is a real state and it is load-bearing.** Write the target anyway, keep it,
and **never let `so-what` surface it** — it is a research task, exactly like a `cannot_check` mark
on a ranking. Never fill the field with the press item the event already cites.

An 8-K Item 5.02 is **self-confirming**: the `exec_departure` row says a regulator-controlled
surface needs no second source. Point `confirmed_by` at the filing's own document and say why.

### Resolve the domain

**From the newsroom URL first — it is free.** HiddenLayer's newsroom gave `hiddenlayer.com` at
zero cost. Only when the company's own surface does not yield a domain do you reach for
enrichment, and then it is `vendor_org_lookup` (free) before `vendor_enrich` (1 credit, stated
before you spend it).

### Hunt the board

**The company's careers page names its own ATS in its apply link.** That is the fastest hunt and it
is authoritative: `patientiq.io/careers` links to `apply.workable.com/patientiq`, which settles it
in one fetch. Endpoints and slugs: `../sourcing-sweep/SKILL.md`'s board table — do not restate them
here, and re-verify against it, because board content rots in days.

`board.kind` takes the ATS kinds `references/target-contract.md` declares, and nothing else. **Of
those, only the kinds `list_board_openings` and `check_posting_still_open` actually serve can be
read or re-verified here** — ask the tools, and expect a `board.kind` the contract allows but the
tools refuse to be as unverifiable in practice as no board at all. Say which you got.

**A company on any other ATS gets `board: null`** — PatientIQ is on Workable, so its postings will
never be verifiable through an API this repository trusts, and that is worth recording rather than
leaving blank. So is a hunt that simply failed: Medici Brands and Netcapital both 404 on every slug
tried.

### Read the postings

`list_board_openings(board, slug)`, then write every posting into `postings_seen` with the day you
first saw it. Record **all** of them, not only the ones matching an implied seat: without the full
read, a posting that appears next month is indistinguishable from one that was there all along,
and "the seat we predicted landed" is the claim this field exists to support.

The board read does a second job. Hiring across many functions is one of the two independent
signals `company_stage: hypergrowth` needs
(`../recruiting-support/references/company-research-moves.md`); the round is the other. One signal
alone is `growth`.

A posting that conforms to the JD input contract and belongs in this practice's segments graduates
into `pool/`, and its `pool_id` is written onto its existing row here. Most will not, and that is
normal.

## Step 4 — Write the target

One JSON file per company in `targets/`, named `<company-slug>.json`, shaped by
**`references/target-contract.md`** — read the record against it by eye before you save it.
Nothing machine-checks a target today: `validate_record` refuses one for having no `narrative`,
because it checks pool records and profiles. Say out loud that you read it.

Always `"origin": "trigger"`. That is how a reader knows this record's whole claim is its events.

### The two mechanical steps, because both fail silently

**`decays` is the event's date plus its row's window — computed, never typed from memory.** Read
the window out of the row's decay column each time; that table is the only place the numbers live,
and a copy of one here would be the edit that does not take effect. **Where a target carries
several events, the latest decay wins**, recomputed
every time an event is added. Netcapital's two departures dated 2026-08-19 and 2026-08-27 decay
from the later: 2027-02-23. An `unruled` event states no window, so `decays` is `null` and nothing
may infer one.

**A company that already has a target is updated, never duplicated.** Before writing, look for the
slug. If the file exists: append the event, recompute `decays`, refresh `retrieved`, merge
`postings_seen` by `posting_id` — and **do not touch a `first_seen` already recorded**, which is
the one field on the record that cannot be recovered if you overwrite it. Two files for one
company splits its evidence in half and neither half looks wrong.

## Where Apollo fits, and where it does not

**Apollo cannot tell you a raise happened, and asking it to is how this motion quietly returns
nothing and reads as a thin market.**

- **Detection is the free press and regulator sources** — GlobeNewswire Financing Agreements, PR
  Newswire's VC and Financing categories, and Form D on EDGAR. Those are where a raise first
  becomes a public fact.
- **Apollo enriches a company the press or EDGAR already named.** `vendor_enrich` fills stage,
  headcount, funding and the canonical domain for one domain you hand it — 1 credit when found, 0
  when not, and you state the cost before the call.
- **The funding filters are hidden on purpose.** `latest_funding_date_range`,
  `latest_funding_amount_range` and `total_funding_range` exist on Apollo's `organizations_lookup`
  and are hidden in `connectors/apollo.connector.json` with the reason on each: Apollo's funding
  record is assembled after the fact and lags the wire — a company measured on 2026-09-07 carried a
  latest round thirteen months stale. **A request for a funding-date filter is refused naming this
  correction**, whichever endpoint offers it.
- **`organization_headcount_growth_range` on people-search is the closest live proxy for "who is
  scaling", and it is a proxy, not a detection.**

Apollo runs from the operator's own session through its connector; nothing here mounts it. The
served declaration in `connectors/apollo.connector.json` — tags and cost per surface — is how this
skill knows which surface it is calling and what it costs (#31, ruled 2026-09-07).

## Honesty rules

These are the ones that decide whether a run counts. The first two are spec §11's does-NOT-count
list, enforced here rather than downstream.

- **Never show a target whose `confirmed_by` is null.** Write it, keep it, work it as a research
  task — do not surface it and do not let a card be built from it.
- **Never write an `implied_seats` entry you cannot trace to a cell in `source-rules.md`.**
- **Never invent an entity.** If the release names two candidates and does not settle which is
  obligated, the event is `unruled`, not a coin flip.
- **Never infer a decay, a date, or a structured field.** Sourced or null. A field the source does
  not support is `null`, and if it matters to a candidate's stated preferences, that is a research
  task, not a guess.
- **Never drop an item silently.** Dropped, `unruled` and `unclassified` are three different facts
  and every one of them is named in the report.
- **Never spend a credit without saying so first**, and never reveal — no email and no phone
  reaches a target file.
- **Say what you did not check.** A board you could not hunt, a newsroom you could not reach, a
  window you sampled rather than enumerated.

## After the run — the report

Say all of it, in this order:

1. **What was read**: which feeds and queries, which windows — and `refused_feeds` and
   `empty_feeds` by name. A run that read six of nine feeds is a six-feed run.
2. **Events by kind**, including the `unclassified` share.
3. **Items dropped, each with its reason**, and every `unruled` source × kind, so
   `source-rules.md` gains a row or an explicit decision not to have one.
4. **Targets written and targets updated**, separately — an update is the motion working, not a
   quiet run.
5. **Targets with `confirmed_by: null`**, named. These are the research queue.
6. **Boards hunted, found and not found.**
7. **Credits spent**, stated against what was declared.
8. **Append the sourcing ledger**: one `sourcing.jsonl` row per feed `newswire_fetch` read this
   run, exactly nine keys — `sweep` (this run's own ISO timestamp, the same value on every row of
   the run), `motion: "hiring-triggers"`, `source` (the feed id), `query` (the feed's declared
   `kind` — this row is about the feed's own claim, not a search string), `returned` (events this
   run whose `sources` include the feed), `new_to_pool` (targets written from that feed's events
   this run), `dead_on_verify` (events from that feed that failed confirmation in Step 3),
   `excluded` (events from that feed dropped by reading — point 3 above already named each one and
   its reason; this row carries the count, never the reason), `scope` (the candidate ids the run
   was for, or `[]` for an unscoped sweep, stated as such). Shape, from 2026-09-07's count on
   `globenewswire/financing`:
   ```json
   {"sweep": "2026-09-07T09:00Z", "motion": "hiring-triggers", "source": "globenewswire/financing",
    "query": "growth_round", "returned": 19, "new_to_pool": 11, "dead_on_verify": 0, "excluded": 4,
    "scope": []}
   ```
   Append it the way `../posted-demand/references/agency-domains.md` appends its own rows: through
   `coverage.py record --ledger sourcing.jsonl --motion hiring-triggers --source <feed id> --query
   <declared kind> --returned <n> --new-to-pool <n> --dead-on-verify <n> --excluded <n> --scope
   <candidate id>` once #25 renders that verb, and by hand until then — one line, sorted keys,
   never a tenth key or a renamed one of these nine.

Then `so-what` takes the confirmed targets and the bench, and `coverage` reads whether the window
turned up what this practice expected — including, per feed, the share this step's own `excluded`
count kept out (`../coverage/SKILL.md`).

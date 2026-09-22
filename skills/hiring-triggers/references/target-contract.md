# The target contract

One company with evidence that a seat may exist, with or without a posting. One JSON file, in
`targets/`. File name: `<company-slug>.json`.

A target is **not** a pool record and nothing ranks it — ranking stays candidate ↔ role. It is a
third directory the skills own, which is why it needs no archetype change and no entry in
`config.corpus` (verified against the generator's own config models, 2026-09-03). What reads it:
the sourcing motions that write it, `so-what`'s fence (`../../so-what/scripts/pairs.py` — the one
reader the `confirmed_by: null` rule below is enforced through, never a rule a caller restates,
#78) when a candidate/target pair survives, and `verify.py` for two dates.

It graduates: the day a posting appears on this company's board and conforms to the JD input
contract, that posting becomes a `pool/` record and its id is written into that posting's row in
`postings_seen` here. The row itself is written earlier — the day the posting is first seen on the
board — because the day a predicted seat appeared is not recoverable after the fact and the
`pool_id` is. The target does not disappear when it graduates — the event that predicted the seat
is the evidence for why this company, and `so-what` reads it.

## The whole record

```json
{
  "id": "acme-health-systems",
  "company": "Acme Health Systems",
  "domain": "acmehealth.com",
  "origin": "trigger",
  "events": [
    {"kind": "growth_round", "date": "2026-09-03", "source": "globenewswire/financing",
     "url": "https://www.globenewswire.com/news-release/…",
     "summary": "Bain Capital $120M growth investment",
     "confirmed_by": {"url": "https://acmehealth.com/news/…", "note": "company newsroom"}}
  ],
  "implied_seats": {
    "ic": ["backend engineering headcount"],
    "functional_leader": ["VP Engineering", "Head of Data"],
    "executive": ["CIO/CTO upgrade within 12 months"],
    "over_market_executive": ["COO/President if this is a platform play"]
  },
  "discovery_key": {"kind": "stack", "value": ["php", "laravel"], "evidence": [{"url": "https://engineering.acmehealth.com/…", "note": "engineering blog, 2025"}]},
  "sector": "healthcare",
  "company_type": "pe_vc_portfolio",
  "company_stage": "growth",
  "board": {"kind": "greenhouse", "slug": "acmehealth"},
  "postings_seen": [{"posting_id": "4736521003", "title": "VP Engineering", "first_seen": "2026-09-10", "pool_id": "acme-health-systems--vp-engineering"}],
  "buyers": [{"name": "…", "title": "Operating Partner, Bain Capital", "counterparty_id": "…", "firm": "Bain Capital", "why": "sponsor's portfolio talent lead"}],
  "warmth": "cannot_check",
  "decays": "2027-03-02",
  "evidence": [{"url": "https://…", "note": "what this URL supports"}],
  "retrieved": "2026-09-03"
}
```

## Required

| Field | Type | What it holds |
|---|---|---|
| `id` | string | Stable company slug, same as the file name without `.json`. `verify.py` refuses a record with neither an `id` nor a filename to fall back to. |
| `company` | string | The company's name as it states it. |
| `origin` | `trigger` \| `discovery` \| `marketing` | **Which motion created this record.** `hiring-triggers` writes `trigger`, `company-discovery` writes `discovery`, `candidate-marketing` writes `marketing`. It is not a quality mark; it is how you read the rest of the file — a `discovery` target has `stack.evidence` and may have no events at all beyond the discovery itself, while a `trigger` target's whole claim is its events. |
| `events` | array | **At least one when `origin: trigger`** — a trigger target's whole claim is its events. Resolved 2026-09-07 (#45): a `discovery` target may have none, per the `origin` row above; a `marketing` target is held to the same floor by the same reasoning — its whole claim is the candidate, not a market event — though `candidate-marketing` has not shipped a writer yet to confirm it against. The array key itself is always present. See below. |
| `implied_seats` | object keyed by category | See below. |
| `retrieved` | ISO date | When this file was last written. `verify.py` reads this key by name and reports anything past 60 days as stale — the same key and the same window a pool record uses. |

## `id` — the company-slug rule

Nowhere stated before this ticket, and three targets on file derived it three ways by hand — this is
the one rule, and it is now the only place it lives. Derive it from `company`: lowercase the name,
drop one trailing legal suffix — `inc`, `incorporated`, `corp`, `corporation`, `llc`, `ltd`, `co`,
`plc`, `llp`, `lp` (case-insensitive, with or without a trailing period or comma before it) — then
join what is left with hyphens.

- `HiddenLayer` → `hiddenlayer` (one word, no suffix).
- `Medici Brands` → `medici-brands` (two words, no suffix).
- `Netcapital Inc.` → `netcapital` (the suffix drops; the file is `netcapital.json`, never
  `netcapital-inc.json` — a second spelling of the same company is the two-files-for-one-company
  failure `SKILL.md` forbids, produced by following it without this rule).

`../../recruiting-support/references/jd-input-contract.md`'s `<company-slug>` is the same
derivation, so a company's target and its postings never fork onto two spellings.
`tools/check_targets.py` derives this same slug from `company` and reds when a target's `id` (and so
its filename) disagrees with it.

## The event

Every entry in `events` is one thing that happened, with its evidence:

| Key | Type | What it holds |
|---|---|---|
| `kind` | one of the event kinds | The vocabulary is `references/source-rules.md`'s: `growth_round`, `pe_platform`, `pe_add_on`, `new_ceo`, `exec_departure`, `interim_in_seat`, `carve_out`, `erp_or_transformation_program`, `post_incident`, `ipo_prep`, `expansion`, `partnership`, `agency_posting`. |
| `date` | ISO date | When the event happened — not when you found it. |
| `source` | string | The surface it came off, in the source-rules table's own words (`globenewswire/financing`, `edgar/8-k`, `prn/personnel`, `posted-demand`). |
| `url` | string | The item itself. |
| `summary` | string | One sentence, the event in plain words. Not the headline — headlines say "transformational partnership" and mean nothing. **A person the filing or release names — an officer, a director, a departing executive — is context and belongs here, in prose, never in `buyers`** (ruled 2026-09-09, #131): "CFO Jane Cho resigns" is what the summary says; who to approach about the resulting seat is a separate, the connector-sourced question, below. |
| `confirmed_by` | `{url, note}` \| **null** | The QA step: the same event on a surface the company or a regulator controls — its own newsroom, an EDGAR filing, the sponsor's own release. |

**`confirmed_by: null` is a real and common state, and it is load-bearing.** A target whose event is
unconfirmed is written, kept, and **never shown by `so-what`** — it is a research task, exactly like
a `cannot_check` mark on a ranking. Never delete it and never fill the field with the same press
item the event already cites: a wire release confirming a wire release confirms nothing.

## `implied_seats` — keyed by category, and only from a rule

```json
"implied_seats": {"ic": [...], "functional_leader": [...], "executive": [...], "over_market_executive": [...]}
```

The four keys are the four categories (`../../recruiting-support/references/categories.md`), so the
fan-out across the bench is a **lookup, not a re-derivation** — one target is read once per profile
and the profile's category says which list to read.

Every entry comes from the row in `references/source-rules.md` for this event's (source × kind).
**An `implied_seats` written without a source rule does not count** — that is the whole understanding
layer being skipped, and what is left is a plausible sentence with no provenance. If the rule has no
row for that source × kind, the event is marked `unruled` and surfaced; write the four keys with
**empty lists** and say so rather than inventing seats for it. The four keys are always present —
`tools/check_targets.py` reds a bare `{}`, so "no seats" is four empty lists, never an empty
object (measured 2026-09-18, `company-discovery`'s first run).

A category with no implied seat under this event kind carries an empty list, and that is
information — but it is **not** the motion being skipped for that category. Where the row states a
buyer instead of a seat (the `growth_round` row's `over_market_executive` cell), the empty list
means "no seat at this company" and the pair is served from `buyers` instead; a reader that builds
a card from `implied_seats[category]` alone would silently drop it, so the hand-off is stated in
`buyers[].why`.

**Where the row states a seat but the item under-determines it**, write the row's own words and put
the under-determination in `evidence`. Never write prose about not knowing into `implied_seats`:
that list is read per category by every profile on the bench, and a sentence explaining an absence
becomes a seat the moment somebody reads it as one. Two different cases, two different fields — an
empty list says the row named no seat; a row's words plus an `evidence` note says the row named one
and the item did not say where it lands.

## Continued in

- `references/target-decay-and-fields.md` — `decays` and the sourced-or-null structured fields
- `references/target-growth-and-ownership.md` — growth (`postings_seen`, `buyers`), warmth, owned versus cached fields, and what `verify.py` does with a target

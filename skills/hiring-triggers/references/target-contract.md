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
  "buyers": [{"name": "…", "title": "Operating Partner, Bain Capital", "apollo_id": "…", "firm": "Bain Capital", "why": "sponsor's portfolio talent lead"}],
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
| `summary` | string | One sentence, the event in plain words. Not the headline — headlines say "transformational partnership" and mean nothing. **A person the filing or release names — an officer, a director, a departing executive — is context and belongs here, in prose, never in `buyers`** (ruled 2026-09-09, #131): "CFO Jane Cho resigns" is what the summary says; who to approach about the resulting seat is a separate, Apollo-sourced question, below. |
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

## `decays` — this record's own expiry

`decays` is an ISO date, or `null`. The merged `verify.py` reads this key by name (dmg-sift #509)
and reports every target whose decay date is inside its window — a date already passed shows as a
**negative** number of days rather than being hidden, because an expired target still sitting in
`targets/` is the more urgent case, not a lesser one.

The rules, and they are the same rules `closes` has on a pool record:

- **Stated or absent. Never inferred by anything that reads this record.** `closes` is a deadline the
  outside world set; `decays` is the date this record's own claim stops being worth acting on.
- **The value is stated by the source rule that created the event**, and by nothing else. The row in
  `references/source-rules.md` for that (source × kind) carries a decay window — 180 days for
  `growth_round`, 365 for `pe_platform` — and the writer sets `decays` to the event's `date` plus
  that window. That is a *stated* value: this domain wrote the window down, in one table, where it
  can be argued with. It is not something the machinery guessed, and the machinery may not guess it:
  a generator that decided a growth round is worth six months would be carrying this domain's
  judgment.
- **A row may state a date instead of a window**, and then that date is the value. `agency_posting`
  is the case: its decay is the posting's own life, so `decays` is whatever closing date the posting
  states and `null` when it states none. Still never inferred — a posting with no stated close is a
  target the board check settles, not one a typical window expires.
- **Multiple events: the latest decay wins**, recomputed whenever an event is added — on **every**
  event that carries a ruled decay window, not only ones that add an `implied_seats` entry. `decays`
  tracks the company being in motion, not the specific seat an event implied; a company that raised
  in March and replaced its CEO in September decays from September. A zero-implication event is
  exactly this case, not an exception to it: `exec_departure`'s director-only branch
  (`references/source-rules.md`) adds nothing to `implied_seats`, but it still carries that row's
  180-day window, and a target's `decays` still moves to its date plus that window — Netcapital's
  board departure, eight days after its CEO's, moved the target's `decays` a week even though it
  added no seat. Whether an event added a seat is a question for `implied_seats`; whether it moves
  `decays` is a question for its row's window, and the two are decided separately.
- **No ruled decay means `null`**, which means nothing expires it and a human has to look. An
  `unruled` event is exactly this case.

**What a reader does once `decays` has passed (#72) — stated once here rather than left silent for
two readers to resolve two different ways.** A passed date suppresses the two branches whose claim
*is* the event — `implied_seats`, and the `buyers` a source rule seeded from it — because the event
that grounded them has aged out of its own stated window. It does **not** suppress the
`postings_seen` branch, which has its own life: a live board's freshness is answerable by re-reading
it, decay or no decay. And it never suppresses the record itself — a reader **reports** the decay
rather than hiding it, because an expired target still on file is the more urgent case, not a lesser
one, exactly as the negative-days rule two paragraphs up already treats the date. `verify.py`'s
negative-`days_until_close` reporting and `so-what`'s branch suppression (`../../so-what/scripts/
pairs.py`) are both instances of this one rule, named as such rather than as two readers who happened
to agree.

## Structured fields — sourced or null, never vibes

The JD input contract's discipline **verbatim**, and the same enums, so a target and a pool record
never disagree about what `growth` means:

| Field | Values | Notes |
|---|---|---|
| `domain` | string \| null | The company's own domain, resolved — from the newsroom URL, or by enrichment once the company is named. It is what every later lookup keys on. |
| `sector` | string \| null | Same vocabulary as the JD contract: `healthcare`, `life_sciences`, `industrial`, snake_case, consistent across the pool. |
| `company_type` | `pe_vc_portfolio` \| `corporate` \| `consulting` \| `other` \| null | Ownership/operating shape, not industry. |
| `company_stage` | `hypergrowth` \| `growth` \| `established` \| `turnaround` \| null | Two independent signals before `hypergrowth`; one signal is `growth` (`../../recruiting-support/references/company-research-moves.md`). |
| `discovery_key` | `{kind, value: [...], evidence: [{url, note}]}` \| null | **The company attribute this record was found by**, and the evidence for it. `kind` is `stack`, `enterprise_system`, `segment` or `ownership` (`../../company-discovery/SKILL.md`'s step 0). **The evidence is the field** — a key claimed without it is the guess `company-discovery` exists to avoid, and on `kind: stack` it is the one thing an `ic` fan-out turns on. Replaced the `stack`-only field on 2026-09-18 (`field-reports/2026-09-18-company-discovery-generalization-audit.md`): three of four categories state `stack: null`, so a stack-shaped field described one candidate shape and excluded three. |
| `board` | `{kind, slug}` \| null | `kind` is `greenhouse` \| `ashby` \| `lever` \| `workday`; `slug` is what the ATS API takes. Null when the slug hunt failed — which is itself worth recording, because it means postings here will never be verifiable through an API. |
| `evidence` | array of `{url, note}` | The research trail behind every structured claim above, exactly as a JD record carries it. |

A field the source does not support is `null`, and if it matters to a candidate's stated
preferences, that is a research task, not a guess.

## Growth — what accretes on a target

| Field | Type | What it holds |
|---|---|---|
| `postings_seen` | array of `{posting_id, title, first_seen, pool_id}` | Every posting this target has seen on **this company's own board**, whether or not it graduated. `first_seen` is the day it first appeared in a board read: it is the unrecoverable fact and the whole point of the field, because it is what makes "we predicted this seat" checkable after the fact. **`posting_id` has two legal forms, chosen by `board` (#102):** the board API's own id — the locator `connectors/boards.declaration.json`'s `liveness_check` re-reads — when `board` names a slug; else the posting's own URL, a stable locator that still carries `first_seen` for a company with no ATS this repository trusts, and is **never** treated as a board-API id. `pool_id` is `null` until that posting is formatted to the JD input contract and enters `pool/`, and is filled then. **`title` is a copy taken on `first_seen` and may be stale** — re-read the board, never present it as current. Recording every posting and not only the matching ones is deliberate: without the full read, a posting that appears next month is indistinguishable from one that was there all along, and "the seat landed" is exactly the claim this field exists to support. |
| `buyers` | array of `{name, title, apollo_id, firm, why}` | Who decides, and why you think so. Seeded by the source rule (a growth round names its investor; a carve-out names its sponsor) — **that seed is which firm to search, never a person to write down.** The row itself always comes from Apollo people search on the organization, at 0 credits (`references/apollo-fit.md` states the lookup); **a name lifted from the filing or release itself does not count as a buyer, ever** (ruled 2026-09-09, #131), and `tools/check_targets.py` refuses a `buyers` row with no `apollo_id` for exactly this reason. When the lookup finds nobody, `buyers` stays empty for that seed — an empty list is the honest state, not a name typed from the event's own text. **`firm` is the buyer's own organisation, as that free surface returns it** — its own field on the same 0-credit result that fills `name`/`title`/`apollo_id`, never a second call to derive it. A buyer row written before this field existed is backfilled by reading it off that row's own `title` (e.g. "Operating Partner, Delta-v Capital" → `Delta-v Capital`) rather than spending a fresh call for a fact already on disk (#73: a buyer-led card looks warmth up by `firm`, and a title string cannot be joined on mechanically). **Contact details are never here** — email and phone appear only after a recorded reveal, which is the one step that spends. |

## `warmth` — read, never stored

`warmth` is read from `relationships.jsonl` at render time and **never stored as fact**. It appears
in the example above because a rendered card carries it, not because a writer fills it. An empty
relationships ledger reads `cannot_check`, which is not `cold` — nobody has said.

## What this record owns, and what it merely caches

**A store owns what cannot be re-fetched; everything else is a dated convenience nobody may trust
stale.** That rule is the practice's and not this contract's — it governs every store in this
repository and lives as **C11 in `docs/architecture/conventions.md`**, so the three motions that
write `targets/` inherit it rather than each re-deciding (chair's ruling 2026-09-07, established as
a convention by the architecture review the same day). What follows is only its application to a
target.

**The three rows themselves now live in the manifest, not here.** `mcp/state_contract.json` —
served as the `state://contract` resource — carries the **Owned**, **Cached** and **Read, never
stored** rows with their reasons, verbatim as they stood on this page until #62, at
`expected_from_agent` → the `targets` block → `fields`. Read them there; this file cites them and
no longer states them, so there is one source of truth for what a store owns rather than one per
contract document, and an agent holding only the wire can read the rows at all (#62, resolving
dmg-sift#609 and closing the move #59 asked for).

**No served tool writes this directory — and since #61 no served tool writes anything at all.**
`targets/` is written by the skills through the filesystem, and the served write surface is not this
file's to describe: read it off `../../recruiting-service/references/tool-contract.md`, which is
where what the server serves is stated. The ruling this contract depends on is the owner's of
2026-09-07, recorded verbatim on #13: *the served surface owns no durable state; every served tool
is read-only or pure compute* — so a deployment holding the résumés never becomes a state owner
(see `deploy.md`).

**This paragraph said "read-only apart from the ledger append" until #62, and it had been wrong
since the day #61 landed.** That append became `make_judgment`, which returns the row for the
practice to append in its own repository, so the count of served writes went from one to **zero**
while this sentence went on claiming one (and on 2026-09-17 `make_judgment` itself was retired
with the judgment ledger, so the served surface now shapes no row at all). The trigger underneath it — *if `tool-contract.md` ever
lists a second write, this paragraph is the one that went stale* — could only fire upward, and the
change that actually falsified the paragraph went the other way. **A trigger stated as a
one-directional inequality is half a trigger.** So, as an equality: the number of writes
`tool-contract.md` lists is **zero**, and this paragraph is stale the moment it is anything else,
in either direction. Nothing mechanical enforces the count; the check that can actually fail is the
two greps in `../../deployment-audit/SKILL.md`, which read the served code rather than this
sentence.

## What `verify.py` does and does not do with a target

It reads two dates: `retrieved` for staleness and `decays` for decay. It cannot check liveness on a
target and should not be believed if it tries — a target carries no `verifier`, because there is no
board API that can be asked whether an event is still true, and a target may carry no `source_url`
at all. Read the decay and staleness sections of its report for a target directory; the liveness
section is about postings.

# Source rules — the understanding layer

One row per **source × event kind**. Capture is mechanical; this is where a captured item becomes a
claim about a company. The shape of the table is fixed — and fixed for a reason worth naming, since
prose saying "fixed" is not what keeps it so: **`mcp/server.py`'s `_source_map_check()` parses this
table by COLUMN POSITION**, taking column 1 as the sources and column 2 as the kind, to refuse a
connector declaration that claims a kind for a source this table does not place there. Reorder or
insert a column and that check reads the wrong cells while still exiting 0. Add columns at the end,
or change the reader in the same edit. Every value in the table is this domain's judgment
and can be argued with here, in one place, rather than re-derived by whoever is reading a feed that
morning.

Each row says four things: **which entity** the event is about, **what seats it implies** for each
of the four categories, **what move confirms it**, and **how long the implication lives**.

**The confirmation-move column is closed on one point (#101).** A kind whose row states that no
move is needed at all — the event itself is the whole confirmation, `agency_posting`'s case — writes
the single token `` `none_needed` `` rather than describing the absence in free prose. `tools/
check_targets.py` reads this column and reds a row whose cell is neither a stated move nor that
token, and `so-what`'s fence (`skills/so-what/scripts/pairs.py`) reads it to show a target whose
every event is of such a kind rather than hiding it behind the `confirmed_by: null` rule written for
a press event. Everything else in the cell stays free prose — this closes only the "no move at all"
case, the one a parser cannot otherwise tell from a row nobody has filled in yet.

## The table

| source | kind | entity rule | implied seats by category | confirmation move | decay |
|---|---|---|---|---|---|
| `globenewswire/financing`, `prn/financing`, `prn/vc`, `edgar/form-d` | `growth_round` | **The company that raised.** The investor is context and a `buyers` seed — never the target. Four classes on `globenewswire/financing` are not raises at all — see "What a financing feed carries that is not a financing" below. | **ic**: headcount in the function the round names · **functional_leader**: first-time VP/Head of that function · **executive**: C-level upgrade within 6–12 months · **over_market_executive**: the sponsor's talent team is the buyer, not the company | The company's own newsroom, **or a Form D on EDGAR** — **and the newsroom copy must not be a verbatim republish of the wire item**: the surface must be one the company controls AND its content must add an independent statement of the fact, both halves checked (carried here 2026-09-09, #103, from the conjunction stated in full at `qa-confirm-resolve-hunt-read.md`'s Confirm section, so a writer reading this row alone has both). Not a second wire copy of the same release. | 180d |
| PE firm press pages, `prn/m&a`, `globenewswire/27` | `pe_platform` | **The platform company.** The sponsor is a `buyers` seed. | **ic**: consolidation engineering · **functional_leader**: buy-and-build operations heads · **executive**: the function leadership the sponsor installs in year one · **over_market_executive**: the sponsor's operating-partner bench is the buyer | The sponsor's own release, then the platform's ATS slug. | 365d |
| PE firm press pages, `prn/m&a`, `globenewswire/27` | `pe_add_on` | **The platform that acquired**, not the business acquired. The seat is at the platform, integrating. | **ic**: none — `categories.md`'s `ic` row does not watch `pe_add_on` (corrected 2026-09-22 to agree with the category table, the move #51 made for `exec_departure`) · **functional_leader**: an integration lead per shared service · **executive**: only when the add-on is large relative to the platform | The sponsor's or the platform's own release. | 270d |
| `prn/personnel`, `globenewswire/86`, `globenewswire/11`, `edgar/8-k` (Item 5.02) | `new_ceo` | The company. | **ic**: follows the functional leader, not the CEO — do not fan out to ICs on this alone · **functional_leader**: the new CEO's own function first · **executive**: C-suite restaffing across year one | The company's newsroom; the 8-K if it files. **The 8-K moved into this row's source column on 2026-09-07**: #14's AC-2 rules that an Item 5.02 naming a CEO appointment IS this event, not merely its confirmation, and three were captured live that day (Sprouts Farmers Market, AETERNUM HEALTH, Niki BioSolutions). It stays a confirmation move for the press sources. | 365d |
| `edgar/8-k` (Item 5.02), `prn/personnel`, `globenewswire/11`, `globenewswire/86` | `exec_departure` | **The filer**, and specifically the named **officer's** seat. **Item 5.02 covers "Departure of Directors OR Certain Officers", and this row is only the officer half — clarified 2026-09-07 (#19), after a live filing made the gap load-bearing.** A departure that names only a board director vacates a board seat, which is not a seat in any of the four categories (`executive` is C-suite and EVP/SVP, `../../recruiting-support/references/categories.md`). So a director-only Item 5.02 is captured and kept as evidence, and it implies **no** seat under this row: `implied_seats` gains nothing from it and the run report names it. Whether this practice wants a row for board seats at all is an open question for this file, not something a writer settles per record. | **ic**: none · **functional_leader**: none — `categories.md`'s `functional_leader` row does not watch `exec_departure` (ruled 2026-09-09, #51: the category table is the one home and this row is corrected to agree with it) · **executive**: that seat, now, at the departed level — the "whom" is never this row's; it comes from the Apollo lookup `references/apollo-fit.md` states, scoped to the seat (#131) | **The 8-K is itself authoritative** — a regulator-controlled surface needs no second source. Press-only departures still need the company's own page. | 180d |
| `globenewswire/86`, `prn/personnel`, `edgar/8-k`, the company's own leadership page | `interim_in_seat` | The company; the seat the interim holds. | **ic**: none · **functional_leader**: none — `categories.md`'s `functional_leader` row does not watch `interim_in_seat` (corrected 2026-09-22, the #51 move; the interim's vacated prior seat is a fact for `evidence`, not a ruled seat) · **executive**: the permanent seat, on a clock — an interim is a stated intention to hire | The company's own leadership page still reading "interim". Re-check it: an interim made permanent closes the seat rather than opening it. | 270d |
| `prn/m&a`, `globenewswire/27`, deal releases, `edgar` Form 10 | `carve_out` | **The entity being spun**, not the parent. | **ic**: separation engineering · **functional_leader**: every shared-service head the parent used to provide · **executive**: standalone CIO/CFO/CHRO — the whole function, from nothing | The deal release; a Form 10 on EDGAR when the spin is public. | 365d |
| Press, `globenewswire/29`, the integrator's own release | `erp_or_transformation_program` | **The company running the program** — never the systems integrator and never the software vendor, both of whom issue the release and neither of whom is hiring for this. | **ic**: platform engineers and analysts for the named stack · **functional_leader**: program and delivery leadership · **executive**: only when the program is board-visible, e.g. a CIO hired to run it | The company's own release or its careers page naming the program. | 270d |
| Press, `edgar/8-k` (Item 1.05), regulator actions | `post_incident` | The company disclosing. | **ic**: remediation engineering · **functional_leader**: security and compliance leadership · **executive**: the CISO or CIO seat, often inside two quarters | The filing, or the company's own disclosure. | 180d |
| Press, `edgar` S-1 | `ipo_prep` | The filer. | **ic**: reporting and data engineering · **functional_leader**: SOX/controls and financial systems · **executive**: CFO first, then the control functions; a CIO with public-company experience | The S-1 itself. | 365d |
| Press, `globenewswire/29`, the company's newsroom | `expansion` | The company expanding — a new site, market or facility. | **ic**: headcount at the named site or function · **functional_leader**: a local or functional head · **executive**: rarely; do not imply one | The company's own newsroom, and a posting on its board at the named location. | 180d |
| `globenewswire/29`, `prn` partnerships | `partnership` | **The party whose delivery obligation the release describes.** Both names appear; only one of them has to staff something. If the release does not make that clear, the event is `unruled` — say so rather than picking. | **ic**: delivery and integration engineering at the obligated party · **functional_leader**: alliance or partnership leadership · **executive**: none | Both parties' own releases; a posting naming the partner. | 90d — the thinnest signal in this table, and it should expire first |
| `posted-demand` | `agency_posting` | **The employer**, if it can be identified from the description. If it cannot, there is no target: the posting is dropped with a line in the sweep report. | The posted seat, for the matching category — **read off the posting itself**, not from this row. | `none_needed` — the posting *is* the evidence: identifying the employer is the work, confirming the event is not. | The posting's own life. `decays` is the date the posting states, or `null` — never inferred. The board check is what settles it. |

**A leadership-change feed carries every shape of leadership change (2026-09-22).** GlobeNewswire's
subject 86 (Management Changes) and subject 11 (Directors and Officers) were each placed on one row,
and the first two live items off them were the other shapes: Truveta's CEO retirement with interim
co-CEOs arrived on 86, Velocity Clinical Research's CEO appointment on 11. Both sat `unruled` with no
implied seats until the feeds were placed on every row a leadership item can land on; the feed
declaration now names them `unclassified` with their candidate kinds, and the item's own text
settles it.

## What a financing feed carries that is not a financing (2026-09-07)

A feed's declared `kind` is a claim about the feed, not the item — the entity-rule cell above still
has to be read against the item's own text. Measured on `globenewswire/financing`: nineteen items
returned, every one stamped `growth_round` by feed subject, and four were not financings
(`field-reports/audits/2026-09-07-hiring-triggers-run.md`). Four classes, one tell each, so the next
reader drops the same way rather than re-deriving it from the item text cold:

- **`inducement_grant`** — tell: the release cites Nasdaq Listing Rule 5635(c)(4) or otherwise
  grants equity to a new hire as an inducement. Two seen live 2026-09-07.
- **`distribution_agreement`** — tell: the release describes a commercial distribution or supply
  arrangement between two named companies; no capital changes hands into either.
- **`fee_notice`** — tell: a regulatory fee filing, e.g. a mining company's annual BLM
  unpatented-mining-claim fee — a payment obligation, not a raise.
- **`other`** — tell: none of the above fits, and it is still not a raise; name the actual reason in
  the run report rather than filing it here unstated.

A dropped item is `excluded` on that feed's `sourcing.jsonl` row (`../SKILL.md`, "After the run —
the report") with its class as the reason. **A class here is never a new event `kind`** — it
explains why an item was dropped from `growth_round`, and the rows above are still the only place a
`kind` is assigned.

## The correction: `growth_round` is detected by press and EDGAR, not by Apollo

The v2 spec's first draft had `growth_round` detected through Apollo people-search on
`latest_funding_date_range` / `latest_funding_amount_range`. **That path does not exist.** Verified
against the live paid key (2026-09-03): people-search is free and returns the employer set as a side
effect — the free workhorse holds — **but the funding filters are not on people-search.**

**Amended 2026-09-07, against the same paid key.** The 2026-09-03 line read "not on the Apollo MCP
surface", and that is too broad: `latest_funding_date_range`, `latest_funding_amount_range` and
`total_funding_range` are absent from people-search (still true, re-verified) but **present on
`organizations_lookup`**, the free organization-discovery endpoint. The ruling below does not
change, and the reason it does not is worth stating: Apollo's funding record is assembled after the
fact and lags the wire — the company measured that day carried a latest round dated thirteen months
earlier — so it is enrichment, not detection, whichever endpoint offers the filter. The three
filters are therefore hidden in `connectors/apollo.connector.json`, with that reason on each,
rather than left available.

So the wire is moved, and this is the shape to build:

- **Detection is the free press and regulator sources**: GlobeNewswire Financing Agreements,
  PR Newswire's VC and Financing categories, and Form D on EDGAR. Those are the surfaces on which a
  raise first becomes a public fact.
- **Confirmation is the company's own newsroom or the Form D**, per the row above.
- **Apollo enriches after the company is named.** `organizations/enrich` fills stage, headcount,
  funding and resolves the domain — once you have a name to hand it. It cannot tell you that a raise
  happened, and asking it to is how a motion quietly returns nothing and reads as a thin market.
  `organization_headcount_growth_range` on people-search is the closest live proxy for "who is
  scaling", and it is a proxy, not a detection.

No motion is lost; one wire moves from Apollo to a feed. Anything in this repository that still
implies Apollo can *find* a funding event is wrong and should be corrected against this paragraph.

## Which declaration reads which source (capture, since 2026-09-14 — #156)

This table names sources; three declarations name them in turn, and the `source` string each one
states is the one in the table's first column, so an event lands on a row without anyone
re-deriving the map. Nothing on this served surface fetches any of them (#156 — the same move #95
already made for Apollo): the consuming agent's own toolset builds the call, against its own
contact and its own rate budget, never a shared one this machine held.

| Source in the table | Declared in | Fetched by |
|---|---|---|
| `edgar/form-d`, `edgar/8-k` | `connectors/edgar.openapi.json`'s `x-sift-queries` (`form_d` \| `officer_change`) | the consuming agent, paced to the SEC's stated ceiling |
| `globenewswire/financing`, `globenewswire/27`, `globenewswire/86`, `globenewswire/11`, `globenewswire/29`, `prn/vc`, `prn/financing`, `prn/m&a`, `prn/personnel` | `connectors/newswire.feeds.json`'s `feeds` | the consuming agent |
| the ATS surfaces the confirmation moves name | `connectors/boards.declaration.json`'s `boards` | the consuming agent |
| enrichment once a company is named | `connectors/apollo.connector.json` — not in the consumer's part today | the consuming agent's own Apollo toolset part |

The feed list is `connectors/newswire.feeds.json`; the two EDGAR queries and their text test are
`connectors/edgar.openapi.json`'s `x-sift-queries`. Both files read their kinds off THIS table and
state so; if you change a row's `source` column, change them with it.

### `unclassified` is capture's word; `unruled` is this file's

They look alike and they are not the same fact, so the tools use different words on purpose.

- **`unclassified`** — the capture layer's. This table gives that source SEVERAL rows and only the
  item's own text can choose between them. `prn/personnel` sits on both the `new_ceo` row and the
  `exec_departure` row, and an arrival and a departure are opposite implied seats; `globenewswire/27`
  and `prn/m&a` sit on `pe_platform`, `pe_add_on` and `carve_out`, whose entity rules point at three
  different companies. So the event arrives carrying `kind: "unclassified"`, its `candidate_kinds`,
  and the reason. It is a question this table has already answered several ways, waiting for a
  reader.
- **`unruled`** — this file's, defined in the section below. This table has NO row for that source ×
  kind at all. `implied_seats` is `{}`, `decays` is `null`, and the sweep report names it so this
  file gains a row or an explicit decision not to have one.

They do not convert into one another. An `unclassified` event the understanding layer reads and
still cannot place **stays `unclassified`**, and the sweep report names it; `unruled` is reserved
for the no-row case, exactly as the section below defines it. Neither is ever silently
interpreted, and neither is ever dropped.

## The entity rule, and why every row has one

**A rule that does not name the entity will eventually target the wrong company**, and the failure
is silent: a plausible target file, with plausible implied seats, for a company that is not hiring.
The three ways it happens, each closed by a row above:

- **The announcer is not the entity.** "Bain Capital invests $120M in Acme Health" is an event about
  **Acme**. A rule that keyed on the first named company would build a target for Bain, whose talent
  team is a *buyer* and never a seat.
- **The vendor is not the entity.** A systems integrator's release about a transformation program is
  about **the client running it**. The integrator staffs from a bench it already has.
- **The acquirer is not always the entity.** On a `pe_add_on` it is the platform; on a `carve_out`
  it is the thing being spun, not the parent that spun it.

When a release genuinely names two candidates and does not settle which is obligated — the
`partnership` case — the answer is `unruled`, not a coin flip.

## `unruled` — a source × kind with no row

Captured, written, **marked `unruled`, and surfaced.** Never silently interpreted. Concretely:

- The event goes onto the target with its `kind` and its evidence, exactly as captured.
- `implied_seats` is `{}` — an implied seat written without a row in this table does not count. That
  is the understanding layer being skipped, and what is left is a plausible sentence with no
  provenance behind it.
- `decays` is `null`. Nothing in this table stated a window, so nothing may state one on its behalf.
- The sweep report names it, so this file gets a new row or an explicit decision not to have one.

## Decay — where the number in the target's `decays` comes from

The decay column is the **only** place this repository states how long an implication lives. A
target's `decays` is the event's `date` plus its row's window, and where a target carries several
events the latest decay wins (`target-contract.md`).

They are judgments, and they are meant to be argued with here rather than adjusted per record: 180
days for a raise because that is roughly when the funded hiring plan is either running or abandoned;
365 for a platform deal or a carve-out because standing up a function takes a year; 90 for a
partnership because most partnership press never becomes a seat at all. Change one and every target
written afterwards changes with it — which is the point of writing it down once.

Nothing infers a decay from anything else. The merged `verify.py` reads `decays` as a stated date and
reports what is expiring; it has no opinion about what a growth round is worth, and must not — that
judgment is this file's, and this file is in this repository because the judgment is this domain's.

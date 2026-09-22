# Reading the source rules

Continues `references/source-rules.md`: the leadership feeds, the financing feed's non-raises, the growth-round correction, the entity rule, `unruled`, and decay.

## Leadership feeds carry every shape of leadership change (2026-09-22)
GlobeNewswire's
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

## The correction: `growth_round` is detected by press and EDGAR, never by enrichment

The v2 spec's first draft had `growth_round` detected through the connector people-search on
`latest_funding_date_range` / `latest_funding_amount_range`. **That path does not exist.** Verified
against the live paid key (2026-09-03): people-search is free and returns the employer set as a side
effect — the free workhorse holds — **but the funding filters are not on people-search.**

**Amended 2026-09-07, against the same paid key.** The 2026-09-03 line read "not on the connector MCP
surface", and that is too broad: `latest_funding_date_range`, `latest_funding_amount_range` and
`total_funding_range` are absent from people-search (still true, re-verified) but **present on
`organizations_lookup`**, the free organization-discovery endpoint. The ruling below does not
change, and the reason it does not is worth stating: the connector's funding record is assembled after the
fact and lags the wire — the company measured that day carried a latest round dated thirteen months
earlier — so it is enrichment, not detection, whichever endpoint offers the filter. The three
filters are therefore hidden in `connectors/apollo.connector.json`, with that reason on each,
rather than left available.

So the wire is moved, and this is the shape to build:

- **Detection is the free press and regulator sources**: GlobeNewswire Financing Agreements,
  PR Newswire's VC and Financing categories, and Form D on EDGAR. Those are the surfaces on which a
  raise first becomes a public fact.
- **Confirmation is the company's own newsroom or the Form D**, per the row above.
- **the connector enriches after the company is named.** `organizations/enrich` fills stage, headcount,
  funding and resolves the domain — once you have a name to hand it. It cannot tell you that a raise
  happened, and asking it to is how a motion quietly returns nothing and reads as a thin market.
  `organization_headcount_growth_range` on people-search is the closest live proxy for "who is
  scaling", and it is a proxy, not a detection.

No motion is lost; one wire moves from the connector to a feed. Anything in this repository that still
implies the connector can *find* a funding event is wrong and should be corrected against this paragraph.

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

# Reading the targets — which ones hand off a buyer

Read `targets/*.json` and keep the ones whose events name a buyer for **this candidate's category**.

**Where the hand-off is stated, and why it is not `implied_seats`.** A `growth_round` target's
`implied_seats.over_market_executive` is `[]` — and that empty list is this motion's entry point, not
a gap. The row states a *buyer* in that cell rather than a seat, so the target carries the hand-off in
`buyers[].why` instead (`../../hiring-triggers/references/target-contract.md`). A reader that built a
card from `implied_seats[category]` alone would silently drop the pair; you read `buyers` and the
row's cell together.

**Buyer-bearing is read off `source-rules.md`'s cell for the category, never assumed from the kind** —
and which kinds carry a cell, which carry none, and what to do in each case is the `seeded by` column
and the gap section of `buyer-classes.md`. Read them there. Where the two tables disagree
this skill reads what each says and resolves nothing, and every crossing is named in that section
rather than settled here.

**An unconfirmed target's buyers may be filled and may never be named in a brief.** `confirmed_by:
null` is a research state (`../../hiring-triggers/SKILL.md`'s honesty rules): filling `buyers` is
research and costs nothing; showing that buyer to anyone is what the rule forbids. Both halves hold at
once — fill it, and keep it out of the brief.

**When nothing on file is buyer-bearing** (AC-2): say so plainly, **write nothing**, and propose the
trigger motion by name — `hiring-triggers` over the financing feeds
(`connectors/newswire.feeds.json`'s `globenewswire/financing`, `prn/financing`, `prn/vc`) and Form D
(`connectors/edgar.openapi.json`'s `form_d` query).
A bench holding only an `exec_departure` target and a `discovery` target is exactly this case. Do not
manufacture a buyer from a target that names none.

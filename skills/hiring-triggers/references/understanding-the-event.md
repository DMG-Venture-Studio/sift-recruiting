# Step 2 — Understand: apply the source rule

`source-rules.md` is the authority and the only place this domain's judgment lives.
Read the row for this event's **source × kind** and take four things from it: the **entity**, the
**implied seats by category**, the **confirmation move**, and the **decay window**.

## The entity rule is the one that silently ruins a target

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

## Four outcomes, and they are not interchangeable

| Outcome | When | What you write |
|---|---|---|
| **a kind** | the row fits and the item's own text supports it | the event, with that kind |
| **`unclassified`** | the table gives this source **several rows** and only the item's text can choose | the event, kind `unclassified`, its `candidate_kinds` and the reason. An `unclassified` you read and still cannot place **stays** `unclassified` |
| **`unruled`** | the table has **no row** for this source × kind at all | the event as captured, `implied_seats: {}`, `decays: null`, named in the report so the table gains a row or an explicit decision not to have one |
| **dropped, with a line in the report** | the table **has** a row for this source, and the item's own text does not support it — the inducement grants, the BLM fees, the loan repayment | **no event and no target.** The report names the item and why, exactly as the `agency_posting` row drops a posting whose employer cannot be identified |

The fourth is the common one and it has no field on the record, on purpose: it never becomes a
target, so the only place it can be honest is the run report. **Never silently drop.** A quiet
report and a genuinely quiet week are the same shape, and only one of them is true.

## `implied_seats` comes from the row and from nowhere else

Write the four category keys — `ic`, `functional_leader`, `executive`, `over_market_executive` —
so the fan-out across the bench is a lookup, not a re-derivation (`target-contract.md`;
the categories are `../../recruiting-support/references/categories.md`). Every entry traces to its
row's cell.

**An `implied_seats` written without a source rule does not count** (spec §11). If you cannot point
at the cell, do not write the seat.

**A category with an empty list is information, not a gap — and it is not the motion being
skipped.** The `growth_round` row's fourth cell reads "the sponsor's talent team is the buyer, not
the company" — that states a *buyer*, not a seat. So `over_market_executive` is `[]` and the
sponsor is seeded into `buyers` instead. The row is honoured, not skipped.

**Say what the empty list hands off to, because a reader cannot infer it.** `growth_round` is one
of `over_market_executive`'s own trigger kinds
(`../../recruiting-support/references/categories.md`), and its buyers there are exactly
`portfolio_talent_teams` and `vc_talent_partners` — so an over-market executive **is** served by a
growth round; the deliverable is a candidate brief aimed at the sponsor, not a hypothesized seat at
the funded company. Empty here means "no seat at this company", never "no opportunity". A card
built from `implied_seats[category]` alone would silently drop this pair, so the target states the
hand-off in `buyers[].why` and `so-what` reads it there.

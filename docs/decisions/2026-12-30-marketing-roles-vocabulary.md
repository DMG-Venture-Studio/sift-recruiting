# Marketing and partner roles: the values the contract could not express

**Date:** 2026-12-30
**Why:** a marketing or partner role could not be recorded truthfully. `functional_focus` had no
marketing value, `seniority` stopped at `director`, and `industry` enforced 4 of the 13 values that
`2026-09-16-industry-vocabulary.md` ruled, so a manufacturer or software company became `other`.

## What was added

- **`functional_focus`:** `brand_product_marketing`, `channel_partner_marketing`,
  `partner_management`, `shopper_trade_marketing`.
- **`seniority`:** `manager` and `senior_manager`, below `director`. Existing distances are unchanged.
- **`industry`:** the nine values already ruled on 2026-09-16 and missing from `contract.json`.

Additive only: no value is retired, so no record or profile migrates.

## What stays as it was

- **`vertical` is healthcare-only.** Leave it null elsewhere; null marks `cannot_check`.
- **Salary floor and travel ceiling are not dimensions.** Nothing marks them, so read them by hand.
- **A hands-on marketer has no `stack`,** which the `ic` category requires. `functional_leader` is the
  category whose plan fits, with the wanted titles stated on the profile.

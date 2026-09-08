# Candidate-marketing run evidence — 2026-09-07

PR #53's body carried this inline ("Live evidence — the paid vendor key, 2026-09-07"). #54 gives
it a durable home so `buyer-classes.md`'s citation can point here instead of a pull-request body
that disappears the day #53 is squashed — the same shape #33 gave the vendor-credit-cost measurement
(`2026-09-07-vendor-credit-cost.md`, cited below rather than restated). This is documentation, not
a merge gate — nothing fails a build on this folder's contents.

## Credit balance

Before: 136 of 3,170 lead credits consumed (3,034 left).
After: 135 consumed (3,035 left). Delta: −1.

## Calls

Nine calls, every one on a `cost:free` surface. `counterparty-source` / `record-enrichment`'s free
half (`vendor_people_search`, `vendor_org_lookup`).

| Call | Arguments | Declared cost (connectors/apollo.connector.json) | Charged | Result |
|---|---|---|---|---|
| `org_lookup` | "Delta-v Capital" | `cost:free` | 0 | → `deltavcapital.com` |
| `people_search` | title pass at `deltavcapital.com` | `cost:free` | 0 | 1 — Sean Im, Operating Partner |
| `people_search` | seniority pass, same domain | `cost:free` | 0 | 6 — 2 partners, 1 operating partner, COO/CFO, 2 VPs |
| `org_lookup` | "Greenoaks" | `cost:free` | 0 | → `greenoaks.com` |
| `people_search` | title pass at `greenoaks.com` | `cost:free` | 0 | 0 — no talent or operating seat in the index |
| `people_search` | seniority pass, same domain | `cost:free` | 0 | 8 — 6 partners, IR director, CCO |
| `org_lookup` | "Valor Equity Partners" | `cost:free` | 0 | → `valorep.com` |
| `people_search` | title pass at `valorep.com` | `cost:free` | 0 | 1 — Philippe Kh\*\*\*n, Operating Partner |
| `credit_usage_stats` | ×2, before and after | not declared — not a transform in `connectors/apollo.connector.json`; a direct vendor usage-stats read | 0 | balance figures above |

No reveal called (`apollo_people_match` is not exposed by the connector declaration at all). No
sequence created, updated or enrolled. Nothing sent. No `email` and no `phone` field appeared in
any response; last names came back masked (`last_name_obfuscated`).

**The −1, read honestly:** every call above ran on a surface the connector declaration tags
`cost:free`, and nothing in this run can refund a credit. The reading, not a certainty: the
vendor's ledger reversed the single `vendor_enrich` charge measured earlier that same day
(`field-reports/audits/2026-09-07-vendor-credit-cost.md`, 135 → 136), landing this run's own
before-balance at 136 and its after-balance at 135 — the same −1, on the same day, on a meter this
run's calls cannot move.

## Reader

Measured against the live paid key by the #21 lane, 2026-09-07 (PR #53); carried into this durable
record, unchanged, by #54.

# Vendor credit-cost measurement — 2026-09-07

The paid-key evidence PR #28's body carried inline ("Live evidence — the paid vendor key"). #33
gives it a durable home so `bindings.json`'s `record-source` and `record-enrichment` `basis`
fields can point here instead of restating it, and so a future PR body can point here too rather
than re-measuring or re-quoting. This is documentation, not a merge gate — nothing fails a build
on this folder's contents the way `sift/checks/served_acceptance.py` does for the generator's
`docs/epics/consumer-contract/audits/`.

## Credit balance

Before: 135 of 3,170 lead credits consumed (3,035 left).
After: 136 consumed (3,034 left). Delta exactly 1.

**Annotated 2026-09-07:** a later run the same day — the candidate-marketing lane's nine calls,
every one on a `cost:free` surface — read the balance at 136 consumed before and 135 after, so the
delta of exactly 1 this record measured was reversed on the meter afterwards. See
`field-reports/audits/2026-09-07-candidate-marketing-run.md` for the full run.

## Calls

| Call | Arguments | Declared cost (connectors/apollo.connector.json) | Charged |
|---|---|---|---|
| `vendor_people_search` | technology filter: Laravel; page 1 of 100,712 total results | `cost:free` | 0 |
| `vendor_enrich` | domain: `innovaccer.com` (returned 1,800 headcount, $735.2M total funding, Series F) | `cost:per_call` | 1 |

No reveal called (`apollo_people_match` is not exposed by the connector declaration at all). No
sequence created, updated or enrolled. Nothing sent. The 100-result people-search returned person
ids and employers with no `email` and no `phone` field anywhere, last names masked
(`last_name_obfuscated`).

## Reader

Measured against the live paid key by the connectors cluster lane, 2026-09-07 (PR #28); carried
into this durable record, unchanged, by #33.

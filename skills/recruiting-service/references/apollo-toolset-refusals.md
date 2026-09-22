# The connector's refusals, and what this repository verifies

Continues `references/apollo-toolset.md`: the refusals the declaration states, and what this repository can and cannot verify about it.

## Refusals this declaration states, restated by citation

Every refusal below is the connector declaration's own, at `connectors/apollo.connector.json` —
read it there before citing it; this table only points at it:

- **A funding-date, funding-amount or total-funding filter on `apollo_org_lookup`** (not in the
  consumer's part today) — hidden by schema (no runtime message; the argument is simply gone).
  Cite: `connectors/apollo.connector.json`'s `apollo_organizations_lookup.arguments`.
- **`apollo_people_bulk_match` (the batch reveal)** — not declared, so no name reaches it. Cite:
  `connectors/apollo.connector.json`'s `$not_exposed`.
- **`run_waterfall_email` / `run_waterfall_phone` on `apollo_people_enrich`** — hidden by schema:
  Apollo's own tool description refuses to quote a fixed credit cost for either, and this
  practice's reveal floor requires an estimate stated before the gate. Cite:
  `connectors/apollo.connector.json`'s `apollo_people_match.arguments` (the declaration's own key
  for this transform; Tower registers it as `apollo_people_enrich`).
- **Any of the five `hitl: gate` transforms** (`apollo_sequence_create`, `apollo_sequence_update`,
  `apollo_sequence_add_contacts`, `apollo_email_send`, `apollo_people_enrich`) — enabled, but held
  for a human before they act: the consumer's own gate asks the person, never this practice. Cite
  each transform's own `hitl` field.

## What this repository verifies, and what it cannot

The tools named above are never called from this repository (#95: `mcp/server.py` mounts Apollo by
no transport, holds no Apollo credential, and reads no Apollo-shaped variable). The live proof that
the declared surface behaves as declared — the one free people-search, at zero credits — is the
consuming agent's own to run and re-run; the one measurement on record is
`field-reports/2026-09-07-fly-headless-apollo-session.md`, Part 5, over Apollo's REST API
(`api.apollo.io`), the surface this practice's costs and refusals describe. A cost or a refusal
named above that this practice has not itself re-measured is the declaration's claim, not this
repository's — say so before restating it as fact.

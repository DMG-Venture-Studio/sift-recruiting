# The Apollo toolset — served by the consuming agent, not by this server

**This server does not serve these tools. The consuming agent's own toolset does.** Apollo I/O
lives on that agent's own machine, as its own toolset part with its own key — the owner's ruling,
2026-09-08 (`field-reports/2026-09-07-fly-headless-apollo-session.md`, "Recommendation").
`connectors/apollo.connector.json` is this practice's declaration of the vendor surface: the
tools, their tags, their cost, and the funding filters and the reveal it refuses. This file is the
practice's working knowledge of that surface — which of the part's tools each motion calls, by the
flat name the part serves them under, at what cost, and under which refusal — never a tool this
repository can list or call.

## Reading this file

Every tool below is named the way the consuming agent's own part serves it — `apollo_<transform>`,
the connector declaration's own `name` field for that transform — never this repository's old
`vendor_` mount prefix. That prefix died with `mount_apollo()` (#95): nothing here mounts Apollo
under any namespace, so there is no served name to defer to. `connectors/apollo.connector.json` is
the source of truth for cost and enabled state; this table restates it for the reader and never
overrides it — re-read the declaration before citing a cost or a refusal as current.

| Flat name | Declaration transform | Slot(s) | Cost | State |
|---|---|---|---|---|
| `apollo_people_search` | `apollo_mixed_people_api_search` → `people_search` | `record-source`, `counterparty-source` | free | live |
| `apollo_org_lookup` | `apollo_organizations_lookup` → `org_lookup` | `record-enrichment` | free | live |
| `apollo_job_postings` | `apollo_organizations_job_postings` → `job_postings` | `record-source` | 1 credit/request | live |
| `apollo_enrich` | `apollo_organizations_enrich` → `enrich` | `record-enrichment` | 1 credit when found, 0 when not | live |
| `apollo_sequence_create` | `apollo_sequences_create` → `sequence_create` | `outreach-channel` | free | live, creates inactive |
| `apollo_sequence_update` | `apollo_sequences_update` → `sequence_update` | `outreach-channel` | free | live |
| `apollo_sequence_add_contacts` | `apollo_emailer_campaigns_add_contact_ids` → `sequence_add_contacts` | `outreach-channel` | free, irreversible once dispatch starts | held for a human before it acts |
| `apollo_email_send` | `apollo_emailer_messages_send_now` → `email_send` | `outreach-channel` | free | held for a human before it acts (declared and disabled) |

**Not declared at all, by any name.** `apollo_people_match` and `apollo_people_bulk_match` — the
reveal, the only step that spends at it — are absent from `connectors/apollo.connector.json`'s
`transforms`, so no name reaches them from this declaration. Opening the reveal is `so-what`'s tier
ruling's to make, as its own reviewed change to the declaration, never a call worked around here.

**Two funding filters are hidden on `apollo_org_lookup`, by schema, not by refusal message.**
`latest_funding_date_range`, `latest_funding_amount_range` and `total_funding_range` are removed
from the argument list the declaration exposes — asking the vendor which companies raised is
DETECTION, and detection is `edgar_search` / `newswire_fetch`, never Apollo. See
`connectors/apollo.connector.json`'s own reason on each hidden argument.

## Per motion

**`company-discovery`** (#20) calls `apollo_people_search`'s technology filter
(`currently_using_any_of_technology_uids`, plus the domain once known) to *confirm* a company a
public surface already named — free, and never the only evidence: `stack.evidence` still needs the
surface citation. Never calls `apollo_enrich`; a stage or headcount fact this motion cannot get for
free is left `null` or filled from public research and cited.

**`candidate-marketing`** (#21) resolves a firm's domain from the release itself first, and only
falls back to `apollo_org_lookup` (free) when the release names no domain — never `apollo_enrich`
for that (1 credit to learn what the press already printed). It then calls `apollo_people_search`
under `counterparty-source` (0 credits) by title at that domain, widening by seniority when the
title pass is thin. The reveal is not reachable from here at all.

**`so-what`** (#23) calls `apollo_people_search` under `counterparty-source` (0 credits) as the
default `draft` tier's contact lookup — no bound tool needed for the draft itself. The opt-in,
off-by-default `sequence_inactive` tier is `apollo_sequence_create`, live and free, creating a
sequence inactive; enrolling it is `apollo_sequence_add_contacts`, **held for a human before it
acts** — irreversible once the first email dispatches, confirmed by the operator every time. The
`send_as_operator` tier is `apollo_email_send`, **held for a human before it acts**: declared and
off, the tier itself opt-in and deferred (spec §9), never called from here. Never calls
`apollo_enrich` to fill a card cell — an unsupported cell is written as the absence, not a guess.

## Refusals this declaration states, restated by citation

Every refusal below is the connector declaration's own, at `connectors/apollo.connector.json` —
read it there before citing it; this table only points at it:

- **A funding-date, funding-amount or total-funding filter on `apollo_org_lookup`** — hidden by
  schema (no runtime message; the argument is simply gone). Cite:
  `connectors/apollo.connector.json`'s `apollo_organizations_lookup.arguments`.
- **`apollo_people_match` / `apollo_people_bulk_match` (the reveal)** — not declared, so no name
  reaches it. Cite: `connectors/apollo.connector.json`'s `$not_exposed`.
- **`apollo_email_send`** — declared and disabled; the tier is opt-in and waits on `so-what`'s tier
  ruling. Cite: `connectors/apollo.connector.json`'s `apollo_emailer_messages_send_now`.
- **`apollo_sequence_add_contacts`** — live, but held for a human before it acts: irreversible once
  dispatch starts, confirmed by the operator every time. Cite:
  `connectors/apollo.connector.json`'s `apollo_emailer_campaigns_add_contact_ids`.

## What this repository verifies, and what it cannot

The tools named above are never called from this repository (#95: `mcp/server.py` mounts Apollo by
no transport, holds no Apollo credential, and reads no Apollo-shaped variable). The live proof that
the declared surface behaves as declared — the one free people-search, at zero credits — is the
consuming agent's own to run and re-run; the one measurement on record is
`field-reports/2026-09-07-fly-headless-apollo-session.md`, Part 5, over Apollo's REST API
(`api.apollo.io`), the surface this practice's costs and refusals describe. A cost or a refusal
named above that this practice has not itself re-measured is the declaration's claim, not this
repository's — say so before restating it as fact.

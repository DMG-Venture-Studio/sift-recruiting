# The Apollo toolset — served by the consuming agent, not by this server

**This server does not serve these tools. The consuming agent's own toolset does.** Apollo I/O
lives on that agent's own machine, as its own toolset part with its own key — the owner's ruling,
2026-09-08 (`field-reports/2026-09-07-fly-headless-apollo-session.md`, "Recommendation").
`connectors/apollo.connector.json` is this practice's declaration of the vendor surface: the
tools, their tags, their cost, and the funding filters and the reveal it refuses. This file is the
practice's working knowledge of that surface — which of the part's tools each motion calls, by the
flat name the part serves them under, at what cost, and under which refusal — never a tool this
repository can list or call.

## The contract with the consuming agent's part — thin, and this is all of it

Ruled by the owner on 2026-09-09: the contract between this practice and the consuming agent's Apollo
part is **a name and a description per tool, and nothing else.** `connectors/apollo.connector.json`
is the whole of it — one entry per Apollo API surface, keyed by the vendor's own tool name, carrying
`name` (the short alias the skills use), `description` (what it does, what it costs, what it must
never do), `tags` (which capability surface it serves), `enabled`, and `hitl: gate` on the five that
act on the world. The consumer's inspector reads that file and resolves each entry by name and
description into its own tool call; "the gate" is the consumer asking the person before one of the
five gated tools runs. No bindings file, no mapping table, no rename layer on either side — if a
skill's short alias does not match the consumer's call id, the description is what resolves it, and
the fix is a better description here, never a new file. `bindings.json` is this practice's own slot
map for its rendered scripts and is not part of this contract.

## Reading this file

Every tool below is named the way the consuming agent's own part serves it — `apollo_<transform>`,
the connector declaration's own `name` field for that transform — never this repository's old
`vendor_` mount prefix. That prefix died with `mount_apollo()` (#95): nothing here mounts Apollo
under any namespace, so there is no served name to defer to. `connectors/apollo.connector.json` is
the source of truth for cost and enabled state; this table restates it for the reader and never
overrides it — re-read the declaration before citing a cost or a refusal as current.

| Flat name | Declaration transform | Slot(s) | Cost | Gate | State |
|---|---|---|---|---|---|
| `apollo_people_search` | `apollo_mixed_people_api_search` → `people_search` | `record-source`, `counterparty-source` | free | — | live |
| `apollo_org_lookup` | `apollo_organizations_lookup` → `org_lookup` | `record-enrichment` | free | — | live |
| `apollo_job_postings` | `apollo_organizations_job_postings` → `job_postings` | `record-source` | 1 credit/request | — | live |
| `apollo_enrich` | `apollo_organizations_enrich` → `enrich` | `record-enrichment` | 1 credit when found, 0 when not | — | live |
| `apollo_people_match` | `apollo_people_match` → `people_match` | `record-enrichment` | per Apollo's own metering at call time — no fixed number, see below | `hitl: gate` | live (opened 2026-09-09, #130) |
| `apollo_sequence_create` | `apollo_sequences_create` → `sequence_create` | `outreach-channel` | free | `hitl: gate` | live, creates inactive |
| `apollo_sequence_update` | `apollo_sequences_update` → `sequence_update` | `outreach-channel` | free | `hitl: gate` | live |
| `apollo_sequence_add_contacts` | `apollo_emailer_campaigns_add_contact_ids` → `sequence_add_contacts` | `outreach-channel` | free, irreversible once dispatch starts | `hitl: gate` | live |
| `apollo_email_send` | `apollo_emailer_messages_send_now` → `email_send` | `outreach-channel` | free | `hitl: gate` | live (opened 2026-09-09, #129) |

**Five gated transforms, and the gate is the consumer's.** `hitl: gate` on the declaration means
the consuming agent's own toolset (Tower's part) holds the call for a human before it acts —
`deploy.md` states this practice's own machine never sends and never gates; it only declares.

**Not declared at all, by any name.** `apollo_people_bulk_match` — the reveal's batch form — is
absent from `connectors/apollo.connector.json`'s `transforms`, so no name reaches it. The single-
person reveal, `apollo_people_match`, was the same kind of absence until the owner's ruling of
2026-09-09 (#130) opened it, gated, one person at a time: this practice reveals from a card the
operator is already looking at, never a batch nobody has read yet.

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
title pass is thin. The reveal is declared now (#130), but this motion does not call it — an
outreach draft to a buyer does not need it, and the buyer-facing brief is not the card.

**`so-what`** (#23) calls `apollo_people_search` under `counterparty-source` (0 credits) as the
`draft` tier's contact lookup — no bound tool needed for the draft itself. `apollo_people_match`
is the reveal (#130): a card's own step, gated, capped by `practice.json`'s `reveal.per_session_cap`,
never the default. The `sequence_create_and_run` tier is `apollo_sequence_create` and
`apollo_sequence_update` (free, creates inactive), then `apollo_sequence_add_contacts` to enrol —
**every one held for a human before it acts**, irreversible once the first email dispatches,
confirmed by the operator every time. The `send_via_email_cc` tier is `apollo_email_send`, **held
for a human before it acts**, with the operator in copy — declared and gated rather than declared
and off, since #129 superseded the spec §9 deferral. Never calls `apollo_enrich` to fill a card
cell — an unsupported cell is written as the absence, not a guess.

## Refusals this declaration states, restated by citation

Every refusal below is the connector declaration's own, at `connectors/apollo.connector.json` —
read it there before citing it; this table only points at it:

- **A funding-date, funding-amount or total-funding filter on `apollo_org_lookup`** — hidden by
  schema (no runtime message; the argument is simply gone). Cite:
  `connectors/apollo.connector.json`'s `apollo_organizations_lookup.arguments`.
- **`apollo_people_bulk_match` (the batch reveal)** — not declared, so no name reaches it. Cite:
  `connectors/apollo.connector.json`'s `$not_exposed`.
- **`run_waterfall_email` / `run_waterfall_phone` on `apollo_people_match`** — hidden by schema:
  Apollo's own tool description refuses to quote a fixed credit cost for either, and this
  practice's reveal floor requires an estimate stated before the gate. Cite:
  `connectors/apollo.connector.json`'s `apollo_people_match.arguments`.
- **Any of the five `hitl: gate` transforms** (`sequence_create`, `sequence_update`,
  `sequence_add_contacts`, `email_send`, `people_match`) — live and enabled, but held for a human
  before they act: the consumer's own gate asks the person, never this practice. Cite each
  transform's own `hitl` field.

## What this repository verifies, and what it cannot

The tools named above are never called from this repository (#95: `mcp/server.py` mounts Apollo by
no transport, holds no Apollo credential, and reads no Apollo-shaped variable). The live proof that
the declared surface behaves as declared — the one free people-search, at zero credits — is the
consuming agent's own to run and re-run; the one measurement on record is
`field-reports/2026-09-07-fly-headless-apollo-session.md`, Part 5, over Apollo's REST API
(`api.apollo.io`), the surface this practice's costs and refusals describe. A cost or a refusal
named above that this practice has not itself re-measured is the declaration's claim, not this
repository's — say so before restating it as fact.

# The JD input contract

One role, one JSON file, in the pool directory. File name: `<company-slug>--<role-slug>.json`.
`<company-slug>` is the same derivation `../../hiring-triggers/references/target-contract.md`'s `id`
row states (lowercase, one trailing legal suffix dropped, hyphens between words), so a company's
target and its postings never fork onto two spellings.
This document is the authority on what each field means and how to fill it honestly — and, since
the round-5 promotion retired the hand-built `validate` verb, it is also the only authority on the
structured vocabulary (dmg-sift #465). **Read a record against this file before it enters the
pool.** The MCP
server's `validate_record` checks what the rendered scripts require (a `narrative` to rank on that
matches its own three sources; the living-pool contract's `id`/`source_url`/`retrieved`/`verifier`/
`closes` shapes) and names what it did not check.

**Readers, so an edit here is not a silent break somewhere else** (convention C2, and C12 for the
two that cross a directory boundary):

- `../scripts/match.py` — reads `narrative` off every pool record and nothing else
  (`TEXT_FIELD = 'narrative'`, `:82`); `id` is read only to name a record in a refusal (`:895`),
  because the id a ranking reports comes from the FILE NAME. That is why the file-name rule above
  is load-bearing rather than a convention.
- `../scripts/verify.py` — the living-pool half: `id`, `source_url`, an ISO `retrieved`, and the
  `verifier`/`closes` shapes. The served `validate_record` reaches this through it, so it cannot
  drift from what the script accepts.
- **`mcp/state_contract.json`'s `pool` block (#118, #123) — the one COPY, and the one to check
  first.** It carries this document's `required_fields`, its `id_rule` sentence, and — since #123 —
  the Owned/Cached table above as `fields.owned`/`fields.cached`, so a cold agent reading
  `state://contract` off the wire learns the shape without fetching a skill. It is a copy across a
  boundary the lock cannot see, and worse than the usual case: this file's directory carries a
  180-day staleness window, and `mcp/state_contract.json` lives outside `skills/` and so carries
  **none at all** — `tools/relock.py` never hashes it. Nothing will ever tell you that copy went
  stale. **Edit the required-field list or the Owned/Cached table here and edit that block in the
  same change.**
- `tools/check_targets.py`'s `check_pool_record` (#123) — reads `mcp/state_contract.json`'s `pool`
  block, never this document directly, and refuses a record missing an owned field or carrying an
  undeclared top-level key.
- `../../posted-demand/` — the `poster` rule and the agency diversion, taken as the whole
  authority rather than copied.
- `pool/README.md` — names this file as the contract, and copies nothing from it.

Two families of fields, and the split is the design:

- **Narrative fields** feed the embedding. Write them as prose faithful to the source material —
  they are what similarity ranks.
- **Structured fields** feed preference annotation. They are compared against the candidate's
  stated preferences — a missing one turns that comparison into "cannot be checked," which the
  agent is told to treat as a reason to enrich the file.

## Required

| Field | Type | What it holds |
|---|---|---|
| `id` | string | Stable slug, same as the file name without `.json`. |
| `title` | string | The role title as the company states it. |
| `company` | string | Company name. |
| `mandate` | string | Narrative: what this executive is actually being hired to do — the first-year mission in the company's own framing. The single most important embedding field; 2–6 sentences. |
| `context` | string | Narrative: the situation around the role — why open, what precedes it, reporting line, team shape. 2–6 sentences. |
| `narrative` | string | **Derived, not authored**: exactly `"<title>. <mandate> <context>"`. This is the field the ranking embeds — one field name on both record classes, because a ranking reads one key off the query and the pool alike. Rewrite it whenever you edit any of the three fields it comes from; a record without it is refused by `match.py rank`. |
| `source_url` | string | Where the JD came from. |
| `retrieved` | string | ISO date the JD was captured. Staleness is real in executive search — `verify.py` reads this key by name and reports anything past 60 days. |
| `first_seen` | string | ISO date this posting was first observed on the company's own board — carried over unchanged from the target's `postings_seen[].first_seen` (`target-contract.md`) the day the posting is formatted into this contract and entered into `pool/`. The unrecoverable fact: a board read three weeks from now cannot tell you when a posting first appeared. |

## Structured (fill what the source supports; null what it does not)

| Field | Values | Notes |
|---|---|---|
| `company_type` | `public_company` \| `private_company` \| `pe_backed` \| `vc_backed` \| `bootstrapped` \| `nonprofit` \| `government` \| `academic_research_lab` \| `corporate_research_lab` \| `consulting_firm` \| `other` \| null | Who owns it. **Only where the record's evidence says** — a subsidiary takes its listed parent's value; null otherwise. See `docs/decisions/2026-09-17-company-type-vocabulary.md`. |
| `company_size` | `1_50` \| `51_200` \| `201_1000` \| `1001_5000` \| `5001_10000` \| `10001_plus` \| null | Headcount band, the `search_plan` bands. Sourced (the connector, board page, LinkedIn) and cited in `evidence`; null otherwise. |
| `company_stage` | `pre_seed_seed` \| `series_a` \| `series_b_c` \| `late_stage_private` \| `established` \| null | **A rung only where the record cites a round.** A round with no letter ("a round led by General Atlantic") is not a rung — write null. `established` means not on the venture ladder at all: public, PE-controlled, a subsidiary, or a nonprofit. **Null is a result, not a gap** — it marks `cannot_check`, where any real value would assert a stage the record does not support. See `docs/decisions/2026-09-17-company-stage-vocabulary.md`. |
| `first_of_function` | `true` \| `false` \| null | **Is this seat the first or founding leader of its function?** `true` only where the record's own text states it — "first dedicated leader", "build the function from scratch", "greenfield seat", a "newly created seat" with a build-the-function mandate — with the sentence quoted in `evidence`. `false` only where the text states a successor or backfill seat. An existing team is not an existing leader, and the capture's own inference ("effectively the first", "reads as newly consolidated") is not a source: both are null. **Null is a result, not a gap** — it marks `cannot_check`, where a guessed `false` would tell the operator the seat is not a build seat on the strength of text that never said so. The record-side field for a build-then-run seat, which title and stage cannot express. See `docs/decisions/2026-09-17-first-of-function.md`. |
| `sector` | string \| null | **Superseded by `industry` + `vertical` (2026-09-16); kept readable for one cycle, then removed.** It marked satisfied on 17 of 17 pool records — every sweep pulled healthcare — so it carried no information. |
| `industry` | enum \| null | The broad market: `healthcare`, `life_sciences`, `health_insurance`, `fintech`, `insurance`, `industrial`, `energy`, `retail_consumer`, `media`, `public_sector`, `technology`, `professional_services`, `other`. `docs/decisions/2026-09-16-industry-vocabulary.md`. |
| `vertical` | list of enum \| null | The sub-segment within that market, up to 3, stated for the **company** and not the seat: `payer`, `provider`, `pharma_biotech`, `medtech_devices`, `pharmacy_pbm`, `health_tech_saas`, `rwd_data_analytics`, `clinical_research_cro`, `digital_health`, `care_delivery_value_based`, `health_services_consulting`, `serves_healthcare` (a company *outside* healthcare whose customers are in it — the honest replacement for the retired `healthcare_adjacent`, which was being used for health-tech companies that are squarely inside it). `docs/decisions/2026-09-16-vertical-vocabulary.md`. |
| `functional_focus` | list \| null | Up to three values from `contract.json`'s vocabulary, most central first, e.g. `channel_partner_marketing`, `data_platform_engineering`. |
| `seniority` | `c_suite` \| `evp_svp` \| `vp` \| `head_of` \| `senior_director` \| `director` \| `senior_manager` \| `manager` \| null | As the role reports, not as the title flatters. |
| `remote_posture` | `remote_friendly` \| `hybrid` \| `onsite` \| null | |
| `location` | string \| null | City/region if stated. |
| `comp_notes` | string \| null | Whatever the source states — never inferred. |
| `poster` | `employer` \| `agency` \| `confidential` \| `aggregator` \| null | **Who placed this posting**, not who the job is for. Evidence-backed like every other structured field, and the one whose value decides whether the record may enter `pool/` at all — see below. |
| `fixture` | `true` \| absent | **This record is an example, not a live opening.** Set it on anything seeded for demos, tests or worked examples. The served ranking reads it and puts a warning in the payload naming every fixture it ranked, so a caller cannot report one as a real role \u2014 see below. |
| `evidence` | array of `{url, note}` | Research trail: the PE press release, the funding announcement, the acquisition article that supports `company_type`/`company_stage`. See the research-moves reference. |

## Continued in

- `references/jd-poster-fixture-liveness.md` — `poster` and the agency rule, `fixture`, and the liveness fields `verify.py` reads
- `references/jd-ownership-and-requirements.md` — owned versus cached fields, `requirements`, query-relative values, honest filling, and the worked examples

# v2 wave 2: the generated contracts — the domain vocabulary written down

Hand-authored domain judgment in sift-recruiting (all of it this repo's content, no vendor noun
outside bindings/worked-examples). One PR. The direction is docs/field-reports/2026-09-03-recruiting-v2-spec.md;
the factory shapes these reference are MERGED and real — reference them exactly:

- The query-side contract (dmg-sift #510, merged): `contract.json` now takes `query_fields` beside
  `fields`, and a field rule may declare `shape` for a nested object. Category and search_plan are
  `query_fields` with a `vocabulary` (category) and a `shape` (search_plan). Read the merged
  sift/render/tiny_corpus_artifact/ validate work for the exact rule grammar before writing the
  contract — do not guess the keys.
- `decays` (dmg-sift #509, merged): the target contract's decay field is the `decays` key verify
  now reads. ISO date, null = no expiry, never inferred.
- The coverage row (dmg-sift #508, merged): sourcing.jsonl's row shape is what coverage_report
  reads — match it exactly (sweep, motion, source, query, returned, new_to_pool, dead_on_verify,
  agency, candidate_scope).

## The documents (spec sections in parens)

1. `skills/recruiting-support/references/categories.md` (§4.1, §2): the four categories — ic,
   functional_leader, executive, over_market_executive — each with its three properties (demand
   visibility, market thickness, buyer) and the DEFAULT per-motion parameters. One table. This is
   the enum #510's query_fields validates against.
2. Profile additions (§3.1): `category` (multi-valued, elicited) and `search_plan` (derived) added
   to `skills/recruiting-support/references/candidate-profile-contract.md`, with the shape §3.1
   shows. The elicitation-playbook gains the category step + category-specific probes (§3.1 end).
3. The target contract (§3.2): `skills/hiring-triggers/references/target-contract.md` — the record
   at `targets/<slug>.json`, fields per §3.2, `implied_seats` keyed by category, `origin`,
   `decays`, evidence discipline reused from the JD contract.
4. `poster` field (§3.3) added to the JD input contract; the agency rule (agency records never
   enter pool/, become agency_posting events); `skills/posted-demand/references/agency-domains.md`
   seeded per §3.3.
5. `skills/hiring-triggers/references/source-rules.md` (§5.2): the table, source × event kind →
   entity rule, implied seats by category, confirmation move, decay. **CORRECTION from verify-first
   (docs/field-reports/2026-09-03-recruiting-v2-verify-first.md): growth_round is detected by
   press/EDGAR, NOT Apollo — Apollo has no funding-detection filters, only enrichment-after-naming.
   The confirmation move for growth_round is the company newsroom or Form D; Apollo enriches once
   the company is named.** Every rule names the entity so a VC's announcement never targets the VC.
6. `skills/company-discovery/references/ecosystem-surfaces.md` (§4.4): per-stack ecosystem surfaces.

## Rules

Domain content, hand-authored. No new capability, no code. Every structured field sourced-or-null,
evidence-backed, the JD contract's discipline verbatim. Where a doc names a factory shape, it must
match the merged code, not the spec's illustration (the spec predates the merge; the code is truth).
Commit as you go, push, open a PR in DMG-Venture-Studio/sift-recruiting, do not merge.

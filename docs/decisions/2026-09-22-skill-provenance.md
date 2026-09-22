# Skill provenance: one line each, the paragraphs kept here

**Date:** 2026-09-22
**Why:** the promotion ladder (`field-reports/2026-09-16-live-run-directive.md` §11) reads
`generated_from` to tell a hand-written skill (gated by `skills-lock.json` and its staleness window)
from a rendered one (gated by render parity against the generator), and an artifact is under exactly
one of the two. Eleven skills carried a provenance *paragraph* — date, ticket, spec section, what it
implements — and `recruiting-support`, the one skill that owns every rendered script, carried none.
§10.1 fixes the field to one line, `hand-built` or `rendered@<generator-sha>`, and
`tools/check_skill_budgets.py` reds anything else. The paragraphs are history, so they live here.

## The rule

- `generated_from: hand-built` — the skill's prose is written in this repository and the lock hashes it.
- `generated_from: rendered@<sha>` — the skill is emitted by the generator at that commit; render
  parity is its gate and the lock does not stamp it (none today).
- A skill whose `scripts/` are rendered while its prose is hand-written (`recruiting-support`) is
  `hand-built`: the lock excludes the `scripts/` subtree (`tools/relock.py`'s `GENERATED_SUBTREES`) and
  `tools/render_scripts.py` gates those files instead.

## What each skill said before, verbatim

| skill | `generated_from` on 2026-09-22, before this change |
|---|---|
| `candidate-marketing` | hand-built 2026-09-07 (#21, wave 4). Implements spec §4.5 of the recruiting v2 spec, against the #31 ruling and the live paid Apollo key. The framing rules it inverts are ../role-brief/SKILL.md; the buyer classes are references/buyer-classes.md; the deliverable's shape is references/brief-shape.md. |
| `company-discovery` | hand-built 2026-09-07 (#20, wave 4), against the #31 ruling and the live paid Apollo key. Generalized off the stack 2026-09-18 — `field-reports/2026-09-18-company-discovery-generalization-audit.md`, the operator's call: `categories.md` sets `stack: null` for three of four categories, so a stack-only entry switched this motion off for three quarters of the bench. |
| `coverage` | hand-built 2026-09-07 (#22, recruiting v2 wave 4, cycle 8). The factory's `coverage.py` module (dmg-sift #508) is rendered into this repository as `skills/recruiting-support/scripts/coverage.py`; `scripts/read_coverage.py` imports it in-process for the reading itself (#65 ended the earlier vendored-copy interim) and keeps only its own CLI role. |
| `deployment-audit` | hand-built 2026-09-04 from a live access audit that refuted one claim, confirmed two, and established that caller attribution is impossible on this deployment |
| `hiring-triggers` | hand-built 2026-09-07 (#19, wave 4). Implements spec §0 steps 1-3 and §4.3 of the recruiting v2 spec; the understanding layer is references/source-rules.md and the record is references/target-contract.md. |
| `mcp-local-test` | hand-built 2026-09-18 from the session that found the live server's 401 was an empty bearer, not a stale one — Claude Code had been launched without Doppler, so the config's `${SIFT_RECRUITING_MCP_TOKEN}` expanded to nothing. |
| `posted-demand` | hand-built 2026-08-28 (the #405 worked-example reflection; the field runs' third re-improvised brief, made durable); revised 2026-09-01 by the round-5 promotion for the verifier and closes capture (#425, #431) and bench-derived segments (#432); renamed from sourcing-sweep and rebuilt onto each profile's search_plan by #18 (recruiting v2 wave 4, cycle 8, 2026-09-07 — spec §4.2) |
| `recruiting-service` | hand-built 2026-09-04, from the access audit that found three judgment rows written for a candidate with no profile — a call that succeeded, returned a row, and produced nothing any reader will ever join |
| `recruiting-support` | (none — the skill carried no provenance at all) |
| `role-brief` | hand-built 2026-09-01 from one worked example — `assets/Scott_Greenhagen_Role_Brief_2026-09-01.pdf`, the brief the practice's owner judged right — distilled per `field-reports/2026-09-01-role-brief-skill-plan.md`. Every rule below quotes the passage that earned it. |
| `search-init` | hand-built 2026-09-08 (#24, recruiting v2 wave 4, cycle 8 — spec §4.1 and §8's lifecycle). Runs last in the wave because it orchestrates the other six (spec §12). The ticket's open question — whether the categories → parameters derivation is prose or earns a rendered script — was ruled `scripts/plan.py` on the owner's bundled-script rule: a five-block table lookup done by hand produces a plausible wrong plan rather than an error. |
| `so-what` | hand-built 2026-09-08 (#23, wave 4). Implements spec §4.7 and §0 step 5 of the recruiting v2 spec, against the #31 ruling and the live paid Apollo key. The card's cells are references/card-shape.md; the fence and the branch table are scripts/pairs.py; the framing rules are ../role-brief/SKILL.md, inverted for a buyer by ../candidate-marketing/references/brief-shape.md, and neither is rewritten here. |

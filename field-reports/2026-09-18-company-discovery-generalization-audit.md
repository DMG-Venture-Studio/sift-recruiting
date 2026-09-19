# 2026-09-18 — audit: does `company-discovery` over-index on stack?

**Yes, and the contradiction is internal.** `categories.md`'s table sets
`company_discovery.stack: null` for three of the four categories, and the skill's prose treats the
stack as the only way in. So for `functional_leader`, `executive` and `over_market_executive` the
motion reads as refusing on a field the practice's own table deliberately left empty — one of three
sourcing angles, off by default, for three quarters of the candidate shapes this practice serves.
That is the narrowing `CLAUDE.md`'s "widen, annotate, never narrow" forbids, arrived at by accident.

Prompted by the operator, 2026-09-18, after this session reported `matt-fili`'s null stack as a gap
in his profile. **That report was wrong** and this file corrects it: nothing is missing from
`profiles/matt-fili.json`. He is `["functional_leader", "executive"]`, both rows state
`stack: null`, and `derive.py` wrote exactly what the table says. The refusal was the skill's, not
the plan's.

## What is actually stack-shaped, and what only reads that way

| Layer | Stack-specific? | Evidence |
|---|---|---|
| `categories.md`'s plan block | **No.** `stack` is `**required**` on the `ic` row only; the other three state `null`. `stage` and `headcount` are non-null on all four. | the table's own cells |
| `contract.json`'s `search_plan.company_discovery` | **No.** `stack`, `stage` and `headcount`, none of them `required`. | `query_fields.search_plan.shape` |
| The seven surface classes | **Mostly no.** Partner directories (1), conferences (2), blogs (4), meetups (5) and this repository's own archive (7) are ecosystem-neutral. Only package registries (3) and manifest tells (6) presuppose software. | `references/ecosystem-surfaces.md` |
| The per-stack surface table | **Already generalized, unremarked.** Two of its ten rows are healthcare business systems, not languages: EHR-vendor app programs, and HIMSS/ViVE/HLTH exhibitor and speaker lists for claims and real-world-data platforms. The reference's own words: "the data stacks a healthcare analytics leader is hired to run." | same file |
| `SKILL.md`'s flow | **Yes, hard.** "The order is fixed: stack → ecosystem surfaces → company list → Apollo confirmation → board check → target", and step 0 says to name the stack "before doing anything else". There is no branch for a null one. | `SKILL.md` |
| The binding capability | **Yes, in its name and its schema.** `org.search_by_stack` matches only tools declaring `currently_using_any_of_technology_uids`, `technologies` or `technology`, and carries four name hints for one capability — under-specification that is why it resolved ambiguously in the 2026-09-18 run. | `bindings.capabilities.json` |

So the motion's machinery generalizes and its **entry key** does not. The inverted query is "start
from an attribute of the company rather than a posting". A stack is one attribute. For a healthcare
data and analytics leader the attribute is the business itself: the segment, the enterprise system
they run, the headcount band, the ownership shape.

## Measured, 2026-09-18, 0 credits

`apollo_organizations_lookup` is free and takes `q_organization_keyword_tags`,
`organization_num_employees_ranges`, `organization_locations`, `organization_naics_codes` **and**
`currently_using_any_of_technology_uids`. One tool serves both forms of the query.

- **Attribute-keyed, no stack**, using only what `matt-fili`'s plan already carries (headcount bands
  `200,1000` and `1000,5000`) plus his own `market` string as keywords: ten companies, **all ten new
  to this practice** — Norstella, Veradigm, Inovalon, Health Catalyst, Innovaccer, Integra Connect,
  Indegene, Medasource, System Soft, Gates Foundation. Several are the exact shape of rows already
  in the pool (Komodo Health, ConcertAI, Trella Health).
- **Technology-keyed**, the same endpoint with Snowflake and Databricks plus a healthcare keyword:
  five companies including CNN and Reckitt. **Noisier than the attribute query**, which is the
  skill's own warning about the technology filter borne out: vendor-detected, undated, a lead rather
  than evidence.

The motion has never run: `sourcing.jsonl` carries zero `company-discovery` rows and all seven
targets on file are `origin: trigger`. So the cost of this gap is unmeasured but not zero — ten
companies no other motion surfaced, for the one candidate on the bench.

## The generalization, stated

Replace the stack as the entry with a **discovery key**: the company attribute the query inverts
from, one of a small closed set, with the stack as one member.

| key | who it serves | the surfaces that answer it |
|---|---|---|
| `stack` | `ic` | all seven classes; registries (3) and manifests (6) are strongest |
| `enterprise_system` | healthcare functional leaders and executives — who runs Epic, Veeva, a claims platform | the vendor's app/partner program (1), conference exhibitor and speaker lists (2), engineering and product blogs (4) |
| `segment` | any leadership candidate whose niche is a market rather than a tool | conference exhibitors (2), trade-body membership (1), this repository's own archive (7), the free Apollo keyword and NAICS filters |
| `ownership` | `over_market_executive` — sponsor portfolios rather than companies | the sponsor's own portfolio page (1), its press page (2) |

Every key lands in the same place: a company list, a board hunt, and a `discovery` target whose
evidence names the surface and its date. Only the first step differs.

## What a change would have to carry

Three couplings, so they are visible rather than discovered later:

1. **`so-what`'s card sentence** (`references/card-shape.md`) says that where a target is
   `origin: discovery`, `stack.evidence[].url` is what put it on file. A target keyed on something
   else needs that clause to read the generalized field, or it produces a card with no "why this
   company".
2. **`posted-demand`** matches board reads on `company_discovery.stack` terms as well as titles
   (`references/what-to-sweep.md`), and already handles a null stack by matching nothing. A
   generalized key either feeds that match too or is explicitly declared not to.
3. **The binding capability** should be renamed off the stack and its `inputs_any` widened to the
   attribute filters, which also resolves the ambiguity the 2026-09-18 run hit. The free
   organization lookup is the single tool that satisfies it.

`contract.json` needs no change to try this: `company_discovery`'s shape does not mark `stack`
required, so a new key beside it is additive. Adding it to the declared shape is the second commit,
not the first.

## Recommendation

Generalize, in one PR: the skill's entry step, the four keys, the surface classes re-headed as
ecosystem-neutral, the two couplings above, and the binding rename. Then run it for `matt-fili` on
the `segment` key and see what the ten companies' boards actually carry. Do **not** ask the
candidate for a stack — the table already answered that question, and asking would manufacture a
preference he does not hold, which is rule 4's inferred-preference failure wearing a different hat.

# sift-recruiting: fixes from the first live run, 2026-09-16

**Read against:** branch `pool-migration-and-the-two-contradictions` at `d95b935`. It is 12 commits ahead of `main`, has no PR and is not merged.
**Run:** the candidate is Matt Fili. Inputs were `Fili Resume - 2026.pdf`, `profiles/matt-fili.json`, and the 17-record `pool/`. The steps were `verify.py verify`, `match.py rank`, and a partial re-elicitation following `elicitation-playbook.md`.
**Owner rulings in this doc** (2026-09-16):
- Soften the "running from" probe.
- Add vertical, industry, and company size/stage dimensions.
- Rank output must say when the pool holds the wrong *kind* of company for the candidate.
- Everything else below is agreed.
**After implementation:** the operator's session re-runs the protocol in §7.

---

## 0. Merge first

The branch already carries the migrated pool, the `validate`/`rank` agreement fix and the re-rendered scripts. Open the PR, merge it, and build everything below on `main`. The Fly deploy still serves the old scripts until it is redeployed.

---

## 1. What the live run showed

Baseline `rank` over 17 live records (full output reproducible with §7 step 2):

```
stated_weights_ignored: ["functional_focus"]
declared dimensions:    sector (membership, want), remote_posture (equality, must)
sector marks:           17 of 17 satisfied
remote marks:           11 satisfied, 6 missed
```

1. **Only one dimension separates roles.** `contract.json` declares two dimensions. The candidate's 26-value `functional_focus` preference reaches no mark at all. `sector` is satisfied by every record, because the sweeps only ever pulled healthcare roles. The marks the operator reads therefore amount to a remote-or-not flag.
2. **`functional_focus` has no vocabulary.** Across `pool/`, `staged/` and `archive/` (41 records) there are 31 distinct values, nearly one per record. That is why the profile had to list 26 values to cover them. Even declared as a dimension, it would not match.
3. **Company shape is recorded but never scored.** `company_type` and `company_stage` exist on records (`jd-input-contract.md`, Structured table) but are not contract dimensions. There is no company size field at all. The only headcount data sits in `search_plan.company_discovery.headcount` bands (`"200,1000"`, etc.), and nothing reads them against a record.
4. **The seniority vocabulary is too coarse, and the pressure to fit it mislabels records.** The enum is `c_suite | evp_svp | vp`, with no `director`, no `head_of` and no founding/first-exec concept. Resulting mislabels:
   - `veeva--senior-director-data-cloud-solution-consulting` is marked `vp`.
   - `adonis--director-data-science-ml` is marked `vp`.
   - `clario--head-of-rd-ai-integrations` is marked `evp_svp`.
5. **The pool is the wrong kind of company for the re-elicited candidate.** Today's answers are §5. They describe a build-then-run, first-exec seat with a cash-for-equity trade and a founder pull. The 17 records are VP-and-below seats at established or late-stage companies (CVS, IQVIA, Veeva, Highmark, BMS/RayzeBio; `company_stage` on the pool is 18× `established`, 15× `growth`, 3× `hypergrowth`). The August sweeps searched by title on public boards, and founding-exec seats are rarely posted. A re-rank cannot fix this, and today nothing in the output says it.
6. **Workday liveness can report OPEN on a closed posting.** `clario--head-of-rd-ai-integrations` settled as `OPEN (HTTP 200 from …/job/Canada-Remote/… (via source_url))`, even though it carries a Workday CXS `verifier`. The 2026-09-15 field report already documents that the CXS detail endpoint 404s when a posting closes. So the verifier missed, the URL floor answered, and a Workday job page returns 200 regardless (`verify.py:224`: `if status == 200: return OPEN`). **Clario is probably closed**, and six pool records sit behind Workday.
7. **The churn note contradicts its own field report.** `verify.py:612–613` prints `7 dated closure(s); large enough to trust as a rate` and suggests a 1-day cadence off a median time-to-close of 0.0 days. The field report explains why that median is an artifact: closures imported on their capture date.
8. **The bake-off winner rule depends on the model's score scale** (from the 2026-09-16 review). Raw `separation_above_floor` compares cosine gaps across models with different score distributions. Normalised by each model's score std, the three configurations tie: MiniLM 6.97, bge-bare 6.78, bge-instructed 6.32. `TIE_GAP = 0.01` (`calibrate.py:51`, `match.py:84`) is also absolute, so it penalises compressed models.
9. **The fused-channel separation number is meaningless.** `weighted_reciprocal_rank_fusion` scores depend only on ranks. Any query's max is bounded at 2/61 = 0.0328 and is reached by rank *agreement* between channels, not relevance. The reported −0.0004 means the null probe's two channels agreed slightly more than the real query's. It does not show BM25 hurts.
10. **One profile field is stale.** `elicitation_notes.category` says it was "Derived … not asked." It has now been asked (§5).

---

## 2. Contract: new and repaired dimensions

### 2a. Pushback on the requested vocabulary, and the resolution

The ask listed "corporate, startup, growth stage startup, unicorn, lab" as one list. These are **three different axes**. A single enum would force a unicorn to be either "unicorn" or "growth stage startup" when it is both, and a lab can be a Google division or a 12-person spinout. Separate axes let the candidate say "early stage, any ownership, under 500 people", and a record can satisfy each axis independently. Proposed split:

| Axis | Field | Answers |
|---|---|---|
| Who owns it / what it is | `company_type` | ownership and form |
| How far along | `company_stage` | funding or maturity stage |
| How big | `company_size` | headcount band |
| Valuation flag | `valuation_band` | optional, evidence-only |
| What market | `industry` | broad industry |
| Where in that market | `vertical` | sub-segment within the industry |

### 2b. Vocabularies

Every value below is an enum. The record side is sourced-or-null (the existing contract rule); the query side is a `membership` preference.

**`company_type`** replaces `pe_vc_portfolio | corporate | consulting | other`:
`public_company`, `private_company`, `pe_backed`, `vc_backed`, `bootstrapped`, `nonprofit`, `government`, `academic_research_lab`, `corporate_research_lab`, `consulting_firm`, `other`.
Migration: the old `pe_vc_portfolio` splits into `pe_backed` or `vc_backed` from `evidence`, and becomes null where evidence doesn't say. `corporate` splits into `public_company` or `private_company` by the same rule.

**`company_stage`** replaces `hypergrowth | growth | established | turnaround`:
`pre_seed_seed`, `series_a`, `series_b_c`, `late_stage_private` (Series D+, pre-IPO), `public_growth`, `established`, `turnaround`, `carve_out`.
Migration: `hypergrowth` and `growth` become `series_b_c` or `late_stage_private` only where a round is in `evidence`, otherwise null. `established` and `turnaround` carry over.

**`company_size`** is new. It reuses the `search_plan` bands so the two agree:
`1_50`, `51_200`, `201_1000`, `1001_5000`, `5001_10000`, `10001_plus`.
Source: the board's own company page, LinkedIn headcount, or Apollo org enrichment through the consumer's binding. Record the source in `evidence`. `search_plan.company_discovery.headcount` should read this vocabulary instead of its own string bands.

**`valuation_band`** is new and optional: `unicorn` (≥ $1B last priced round), `decacorn`, or null. It is set **only** from a cited round announcement. It is not a contract dimension by default, because too few records will ever carry it. Candidates who care can state it, and it marks `cannot_check` otherwise.

**`industry`** is new and replaces `sector`'s role:
`healthcare`, `life_sciences`, `health_insurance`, `fintech`, `insurance`, `industrial`, `energy`, `retail_consumer`, `media`, `public_sector`, `technology`, `professional_services`, `other`.
Migration: `sector: healthcare` becomes `industry: healthcare`. `sector: life_sciences` becomes `industry: life_sciences`. `healthcare_adjacent` is **not an industry**, so it moves to `vertical` (below). `distribution` becomes `industry: other` with a note. Keep `sector` readable for one render cycle as an alias, then remove it.

**`vertical`** is new. It is a sub-segment and may be a list, because a company can serve two:
- **healthcare / life_sciences / health_insurance:** `payer`, `provider`, `pharma_biotech`, `medtech_devices`, `pharmacy_pbm`, `health_tech_saas`, `rwd_data_analytics`, `clinical_research_cro`, `digital_health`, `care_delivery_value_based`, `health_services_consulting`, `serves_healthcare` (a company outside healthcare whose customers are in it; the replacement for `healthcare_adjacent`).
- **other industries:** empty until a candidate needs one. Add values when a sweep first encounters them, never pre-emptively.

**`seniority`** is repaired: `c_suite`, `evp_svp`, `vp`, `head_of`, `senior_director`, `director`.
Relabel the three records in §1.4 from their postings. Keep the rule "as the role reports, not as the title flatters." A "Head of" reporting to the CEO at a 60-person company is `head_of` plus `first_of_function: true`, not `c_suite`.

**`first_of_function`** is new, boolean or null. It is true when the posting states this is the first or founding leader of the function ("build the function", "first data hire", "founding"). Evidence: the posting sentence, quoted in `evidence`. This is the record-side field for a build-then-run seat, which title and stage cannot express.

**`functional_focus`** gets a controlled vocabulary of 14:
`data_platform_engineering`, `analytics_bi`, `data_science_ml`, `ai_engineering`, `data_products`, `product_management`, `sales_engineering_solutions`, `sales_leadership`, `professional_services_consulting`, `enterprise_it_applications`, `clinical_informatics`, `actuarial_finance_analytics`, `people_analytics`, `general_management`.
Records carry a list of up to 3. Migration maps the 31 existing strings onto these (e.g. `solutions_engineering` and `sales_engineering` become `sales_engineering_solutions`; `data_platform` and `data_platform_engineering` become `data_platform_engineering`). Commit the mapping table, since this is a data change a reader needs to audit.

### 2c. `contract.json` dimensions after the change

| name | field | kind | default weight |
|---|---|---|---|
| `industry` | `industry` | membership | want |
| `vertical` | `vertical` | membership (list ∩ list) | want |
| `company_type` | `company_type` | membership | want |
| `company_stage` | `company_stage` | membership | want |
| `company_size` | `company_size` | membership | want |
| `seniority` | `seniority` | membership | want |
| `first_of_function` | `first_of_function` | equality | want |
| `functional_focus` | `functional_focus` | membership (list ∩ list) | want |
| `remote_posture` | `remote_posture` | equality + existing query_relative | must |

The profile's `weight` decides want/must; the table is only the default. Bump `contract.json` major, since the record shape changes. Update `jd-input-contract.md`, `candidate-profile-contract.md`, `validate_record`, `mcp/state_contract.json`, and the `posted-demand` formatting reference in the same PR.

**Check that list-to-list membership works.** `sector` today is list-on-query, scalar-on-record. `vertical` and `functional_focus` are lists on both sides. If `match.py`'s membership kind can't intersect two lists, that is a generator change (dmg-sift): write the test first.

### 2d. Backfill

Re-enrich all 17 `pool/` and 16 `staged/` records for the new fields, each value sourced or null, through `company-research-moves.md`. Only then run §7. A dimension that is null on every record marks `cannot_check` on every row, which is no better than today.

**AC:** `match.py rank` for `matt-fili` reports `stated_weights_ignored: []`, and at least 70% of rows carry a non-`cannot_check` mark on `company_stage`, `company_size` and `vertical`.

---

## 3. Rank output: say when the pool is the wrong shape

Owner ruling: "The first re-rank should say plainly that it is ranking the wrong kind of company."

**Do:** add a `pool_shape` block to `match.py rank` output. For every dimension the query states, report how many pool records *could* satisfy it:

```json
"pool_shape": {
  "company_stage": {"wanted": ["pre_seed_seed","series_a","series_b_c"], "satisfiable": 2, "of": 17, "cannot_check": 3},
  "first_of_function": {"wanted": true, "satisfiable": 0, "of": 17, "cannot_check": 11}
},
"pool_shape_verdict": "0 of 17 records can satisfy first_of_function; 2 of 17 can satisfy company_stage. This ranking orders the wrong kind of company for this candidate. Source for this shape (hiring-triggers, company-discovery) before reading the order."
```

The verdict fires when any **must** is satisfiable by fewer than 20% of records, or any two **wants** are each satisfiable by fewer than 20%. The thresholds live in `contract.json`, not in code. `reading-a-ranking.md` gains a rule: repeat the verdict to the operator before any row, and never soften it. This follows the same pattern as the existing self-similarity verdict. `recruiting-service`'s `match_roles` returns the block unchanged.

**Prove it:** a fixture test with a query wanting `series_a` against a pool of all `established` records must emit the verdict. Removing the `company_stage` preference must suppress it.

---

## 4. Liveness and measurement repairs

### 4a. Workday: HTTP 200 on a job page is not evidence of OPEN

In `verify.py`, when a record carries a `verifier` whose endpoint host matches `*.myworkdayjobs.com` and that verifier fetch failed, the URL floor may not return OPEN. It returns UNVERIFIABLE, naming both paths. The general rule for the contract: the URL floor is only allowed to report OPEN for hosts that return non-200 on closed postings, and that list is declared in `connectors/boards.declaration.json`, not hard-coded.

Better: settle Workday through the CXS **list** endpoint, which is POST with a JSON body filtered to the posting's requisition id. A posting absent from a list that answered normally is CLOSED. That needs the verifier rung to support a method and a body. Put `method`/`body` on the `verifier` shape, since the declaration already documents Workday as POST.

**AC:** re-run `verify` and Clario settles as CLOSED, with the list response as evidence, or as UNVERIFIABLE. It must never settle as OPEN via source_url.

### 4b. The churn rate counts only closures observed after capture

`verify.py`'s churn sample excludes archive entries whose close date equals their `retrieved` date. Those are imported closures, not observed ones. The note says "N observed closure(s), M imported and excluded," and "large enough to trust" applies to N only. With today's archive that is 7 closures: 4 imported from the 2026-08-28 session, whose close date equals their capture date, and 3 observed later (pointclickcare and unlearn, captured 08-28 and closed 09-15; Clover, captured 09-11 and closed 09-15). Before quoting these, confirm the dates against `archive/*.json`. Three observed closures is below the trust threshold, so the cadence falls back to its default and says why.

### 4c. Bake-off winner rule

`calibrate.py`'s `BAKEOFF_WINNER_RULE` becomes the highest `separation_above_floor / score_std` (z-units). `TIE_GAP` becomes relative, `0.15 × score_std` of the ranking at hand, for tier grouping in both `calibrate.py` and `match.py`. This is a generator change (dmg-sift) and a re-render here.

Re-run the bake-off. Expected outcome on today's pool: a three-way near-tie. `embedding.json` then records "tie; incumbent kept, no re-embed" instead of "beat both by 0.4743 to 0.21". Correct `field-reports/2026-09-15-embedding-bakeoff-full-pool.md` with a dated addendum. Do not rewrite the measured table.

### 4d. Hybrid decision record

Remove fused `separation_above_floor` from `hybrid_spread_report`, or report it with `"comparable": false` and a one-line reason. Amend `embedding.json.hybrid_note`: the lexical channel stays off, **not measurable at 17 records with no labels**, and revisit once the judgment ledger has 30 rows. The dense-vs-fused comparison then becomes rank correlation against judged pairs.

---

## 5. Profile: record today's answers

Asked 2026-09-16 via the playbook's step 0 and the executive probes. Write each answer literally into `profiles/matt-fili.json`:

| Field | Value | `answer_literal` |
|---|---|---|
| `category` | `["executive"]` plus the new `first_of_function` want (see note) | "Build, then run" (founding/first exec: build it hands-on, then own it) |
| `elicitation_notes.comp_structure.equity_appetite_stated` | `true` | "Trade cash for equity" (would go below the floor for meaningful equity at the right stage) |
| `elicitation_notes.comp_structure.cash_floor_stated` | `true`, now soft | Keep the 2026-08-28 "$250-350k base" note; add that the floor flexes for equity |
| `elicitation_notes.operate_vs_govern` | operator | "Operator, founder itch" |
| `elicitation_notes.founder_ambitions` | stated | "Operator, founder itch" (the founding pull is live) |
| `elicitation_notes.push_pull` | push: comp lag; pull: mostly | "3 / 4" (comp lag; not running, pulled) |
| `preferences[]` | add `first_of_function: true, weight: want` | from "Build, then run" |
| `elicitation_notes.category.answer_literal` | replace the "Derived … not asked" text | the seat-shape answer above, dated 2026-09-16 |

**Category note.** "Build, then run" is not one of the four categories verbatim. `executive` fits ownership of the function. Whether `functional_leader` stays is the operator's one-line call at rerun. Do not guess it.

**Still owed from the candidate before rerun** (asked 2026-09-16, not yet answered):
1. **Stage appetite**, and which stages have been *survived*, in the new `company_stage` vocabulary.
2. **Seat names** (`titles`). The current 11 were rendered by a Tower session from the 2026-08-28 statement, not given. The question is whether founding/first-exec titles lead and big-company VP seats become fallback.
3. **New with this change:** `industry`, `vertical` and `company_size` preferences.

After recording, `search_plan` must be **re-derived** by `search-init` (`plan.py derive`), never hand-edited. The category and preferences changed.

---

## 6. Playbook: soften the push/pull probe

Replace the last bullet of the executive probes in `skills/recruiting-support/references/elicitation-playbook.md` (currently line 123, "What they are running *from*…"):

> - **What's pushing, what's pulling.** Ask what would make the move worth it and, if they want to
>   say, what isn't working where they are. Offer it as two sides, not an interrogation. Plenty of
>   people aren't leaving anything; they'd just go for the right seat, and "nothing, I'd be pulled"
>   is a complete answer. Don't press if they pass. Written down in their words, it still explains
>   a decline months later that no field could, so record what they offer and nothing more.

Also add probes for the new dimensions to "What to ask, and why":

> 6. **Company shape: industry, vertical, size, stage, ownership, separately.** "Startup" isn't one
>    answer. Ask how big (people), how far along (funding stage or public), and who owns it (VC,
>    PE, public, founder-owned, a lab), then which *part* of the industry: payer, provider, pharma,
>    a company that sells into healthcare. Record each as its own `membership` preference; a
>    candidate who says "early-stage, any ownership" leaves `company_type` unstated on purpose.

Re-stamp `skills-lock.json` for `recruiting-support` after the edit.

---

## 7. Rerun protocol (after §0–§6 land)

Run in the operator's session, in this order. Report what shook out, as in rounds 1–3.

1. `verify.py verify --pool pool/ --archive archive/`. Expect Clario to no longer settle OPEN via source_url, and the churn note to count observed closures only.
2. Finish §5's owed questions with the candidate, record them, and re-derive `search_plan`.
3. `match.py rank --query profiles/matt-fili.json --pool pool/ --contract contract.json --json > rankings/matt-fili.json`. Check that `stated_weights_ignored` is empty, `pool_shape_verdict` is present, and every new dimension is marked on most rows.
4. Read the verdict to the operator first. If it fires, don't present the ordering as recommendations. Run `hiring-triggers` (growth rounds, new CEOs, PE platforms in the candidate's verticals and stages) and `company-discovery`. Company-first sourcing is where unposted founding-exec seats come from.
5. `calibrate.py` bake-off under the new z-unit rule; update `embedding.json` per §4c.
6. For every row the operator reacts to, `record.py record` the judgment the same day. The ledger has 3 rows; `train.py` needs 30.

---

## 8. Not in scope

- Comp as a scored dimension. `comp_notes` stays free text; posted comp is too sparse to mark.
- `valuation_band` as a default dimension.
- Pre-populating `vertical` for non-healthcare industries.
- Hand-editing rendered scripts. §2c's list membership and §4c go through the generator, then `tools/render_scripts.py --write`.

---

## 9. Bindings: resolve by capability, not by tool name

**Finding.** In this session an Apollo connector was attached and `bindings.json` named Apollo in all four slots. The run still never routed anything through it: zero of the nine tool names in `bindings.json` exist on the attached connector.

| `bindings.json` names | Attached Apollo connector exposes |
|---|---|
| `apollo_people_search` | `apollo_mixed_people_api_search` |
| `apollo_people_enrich` | `apollo_people_match` / `apollo_people_bulk_match` |
| `apollo_org_lookup` | `apollo_organizations_lookup` |
| `apollo_enrich` | `apollo_organizations_enrich` |
| `apollo_organization_job_postings` | `apollo_organizations_job_postings` |
| `apollo_sequence_create` / `_update` / `_add_contacts` | `apollo_sequences_create` / `_update` / `apollo_emailer_campaigns_add_contact_ids` |
| `apollo_email_send` | `apollo_emailer_messages_create` + `apollo_emailer_messages_send_now` |

**It is a regression, and the cause is structural.** `field-reports/2026-09-01-round5-promotion-plan.md` §3 used the connector's real names (`apollo_mixed_people_api_search`, `apollo_organizations_lookup`, `apollo_organizations_job_postings`). Later edits rewrote them to the names one consumer (Tower) registers. A name is a fact about one consumer's registry, so any name-keyed binding breaks for every other consumer.

Two contributing factors:
- The load-bearing facts ("provided by the consumer", "`record-enrichment`: not in the consumer's part today") are buried mid-paragraph in the `notes` prose.
- `company-research-moves.md` and `reading-a-ranking.md` never tell an agent to check the bindings for enrichment.

### 9a. Slots declare capabilities; names become hints

`bindings.json` changes shape, per slot:

```json
"record-enrichment": {
  "capabilities": [
    {"id": "org.enrich_by_domain", "inputs": ["domain"], "returns": ["headcount", "funding_stage", "industry"], "spends": true},
    {"id": "org.resolve_by_name", "inputs": ["name"], "returns": ["domain", "org_id"], "spends": false}
  ],
  "name_hints": ["organizations_enrich", "organizations_lookup", "org_lookup", "enrich"],
  "cost": {"kind": "variable", "unit": "credit"},
  "status_note": "one sentence, current state only"
}
```

- Capability ids live in a generator-owned registry (`sift` side). They are domain-agnostic: `org.*`, `person.*`, `posting.*`, `event.*`, `outreach.*`.
- `name_hints` are substrings, never exact names, and never the only signal.
- Notes shrink to one current-state sentence. History moves to a decision record (§10.1).

### 9b. A `resolve_bindings` tool (pure compute, generator-owned)

- **Input:** the caller's own tool list, as `[{name, description, input_schema}]`.
- **Output:** per slot, per capability: `resolved_tool`, `confidence` (exact hint / schema match / description match), `spends`, or `unresolved` with the reason.
- **Matching order:** input-schema field match (e.g. a `domain` parameter) → name hint → description keywords. Ambiguity is returned, never guessed.
- **State:** none held. Tower passes its registry; a Cowork agent passes the tools it sees.
- **Prove it:** fixture tool lists for the attached Apollo connector's real names *and* Tower's registered names both resolve `record-enrichment` and `counterparty-source`. A list with neither returns `unresolved`, naming the slot.

### 9c. Resolution runs first in every sourcing and enrichment step

`posted-demand`, `hiring-triggers`, `company-discovery`, `candidate-marketing` and `company-research-moves.md` each open with a step that does three things:
1. Call `resolve_bindings`.
2. Show the operator a table: slot → resolved tool → cost.
3. Get confirmation before any `spends: true` call, stating estimated cost before and actual after.

This is the existing outreach floor applied to every spend.

### 9d. This practice's §2d backfill uses it

The attached Apollo connector is the named source for `company_size`, `company_stage` and `industry` enrichment on the 17 `pool/` and 16 `staged/` records. Credits are stated before and after. Every value cites its Apollo response in `evidence`; when the response doesn't carry a field, the field stays null.

**AC:** re-running §7 in a Cowork session with the Apollo connector attached produces a resolution table before any enrichment, and enrichment calls use the connector's real tool names.

---

## 10. Skill and tool suite: content, surface, structure

Each item says where it lands. **[generator]** means dmg-sift, rendered into every practice. **[practice-first]** means proven in this repository, then promoted per §11. Nothing here may contain a recruiting noun outside the practice pack (§10.3).

### Content

**10.1 Instruction files state current rules; history moves out. [practice-first]**
Measured on `d95b935`:
- The 11 `SKILL.md` files total 92 KB / 13,865 words; references add 53,060 words.
- `SKILL.md` bodies cite ticket numbers 60 times.
- Skills and references name "Tower" 17 times.
- Frontmatter `generated_from` fields carry full provenance paragraphs.
- Rulings are narrated inline ("Since #156 this repository fetches nothing at all…").

A cold agent pays for all of it. Rules:
- A `SKILL.md` body holds only rules in force, each with at most one `why:` link to a dated decision record under `docs/decisions/`.
- `generated_from` is one line: `hand-built | rendered@<generator-sha>`.
- Budgets: body ≤ 500 words; description ≤ 300 characters; reference files ≤ 1,500 words each, split beyond that.
- Enforce the budgets in the same gate that checks served tool-description length (`mcp/server_descriptions_test.py`). A skill over budget fails CI.

**10.2 Descriptions route; they don't instruct. [generator]**
Descriptions decide skill selection in Cowork and Claude Code. Today's are 469–867 characters and contain workflow steps. Required shape: `Use when <trigger>. Not for <adjacent case> → <other-skill>.` The gate checks for the `Use when` and `Not for` clauses.

**10.3 Domain vocabulary moves into a practice pack. [generator]**
The skill bodies say "candidate" 119 times, "recruit" 61 times, and "Apollo" 39 times. One `pack.json` at the practice root holds:
- `nouns`: the query side (candidate), the record side (role), the buyer (hiring manager), the act (float).
- `dimensions`: the §2 vocabularies; `contract.json` is rendered from it.
- `segments`: the market description `posted-demand` sweeps.
- `null_probe`: the off-domain passage.
- `elicitation`: the question bank `elicit_gaps` (§10.6) reads.
- `examples`: worked records.

Generator skills refer to pack keys, never literal nouns, and a rename table goes with it: `hiring-triggers` → `demand-signals`, `candidate-marketing` → `push-to-buyers`, `role-brief` → `brief`, `recruiting-support` → `practice-core`. The acceptance test for 10.3 is a second pack (the grants shape the generator already renders) that validates against the same skills with zero skill edits.

**10.4 Vendor names appear only in bindings. [generator]**
Skill bodies and references name capabilities (`org.enrich_by_domain`), never tools or vendors. Vendor-specific know-how (e.g. `hiring-triggers/references/apollo-fit.md`) moves to a binding-attached reference, `connectors/<vendor>.notes.md`, which is read only when `resolve_bindings` resolves that vendor. Gate: a grep for the vendor names listed in `connectors/` across `skills/` returns zero lines.

### MCP surface (FastMCP 3, checked against gofastmcp.com)

**10.5 Ship MCP prompts; today there are zero. [generator]**
In Cowork and Claude Code, MCP prompts surface as slash commands. For tool-only callers such as Tower, FastMCP's built-in `PromptsAsTools` transform exposes the same prompts as tools. Start with one prompt per entry workflow:
- `run_search(query_id)`: §7's protocol made durable (verify → `elicit_gaps` → rank → read the `pool_shape` verdict → choose a sourcing motion → record judgments).
- `onboard_query(source_document)`: the resume or brief becomes an elicited profile.
- `refresh_pool()`: verify, then sweep the gaps `coverage` names.

A prompt renders instructions; it performs no action and holds no state.

**10.6 Serve elicitation through the protocol. [generator]**
The live run found the playbook's core step skipped on the one profile on file: `category` and `titles` read "Derived … by the Tower session … not asked." Add `elicit_gaps(profile_json)`:
- It returns the pack's elicitation questions that the profile has no `answer_literal` for, in playbook order.
- When the client supports MCP elicitation, it asks them via `ctx.elicit` with typed response models.
- Otherwise it returns the questions for the agent to ask in conversation.
- Either way it returns the answered fragment and writes nothing (the no-served-writes ruling holds).
- Refuses by name any attempt to fill an unanswered field with a derived value.
- Unverified: whether Cowork and Tower implement MCP elicitation. The fallback path is mandatory and tested.

**10.7 Typed tool outputs. [generator]**
Served tools return bare `dict` (`def match_roles(...) -> dict`), so no output schema is advertised. Define Pydantic models for `RankRow`, `RankReport` (including `pool_shape`), `JudgmentRow`, `BindingResolution` and `ElicitGaps`, and use them as return types so FastMCP publishes schemas. Tower then validates instead of parsing. The existing contract-version test extends to schema drift.

**10.8 Reveal tools by stage, using the existing tags. [generator]**
Tools already carry `capability:` tags. Each session starts with only orientation visible: `pool_stats`, `list_guidance`, `read_guidance`, `search_plan`, `elicit_gaps`, `resolve_bindings`. `ctx.enable_components(tags={"rank"})` fires once a profile is elicited and has a derived plan; `{"outreach"}` fires once bindings resolve an outreach slot. FastMCP's own docs call visibility a default, not a guarantee, so the refusals by name in each tool stay. Visibility is legibility, not enforcement.

**10.9 Skill references discovered through the manifest. [generator]**
Construct `SkillsDirectoryProvider(roots=..., supporting_files="template")` explicitly, so reference files are reached through `skill://<name>/_manifest` instead of all being enumerated in `list_resources`. `list_guidance` returns the same manifest-first index.

**10.10 Render the server; end the hand-wired exception. [generator]**
`mcp/server.py` is 2,479 lines: 1,854 docstring lines, 217 comment lines, roughly 400 lines of code. It is hand-wired as the ADR-0004 "promotion-time exception", while dmg-sift has `compose()`. Once §2, §9 and §10.5–10.9 settle, this practice's server is rendered from declarations (`pack.json`, `contract.json`, `bindings.json`, the skills root) like the scripts are. The reasoning in its docstrings becomes decision records. Convention C9 ("one file by decision") is retired with a dated record naming the reason: the prototype phase is over.

### Structure

**10.11 Three plugins by audience, not one plugin with 11 skills. [practice-first]**

| Plugin | Skills | Loaded by |
|---|---|---|
| `<practice>-operator` | practice-core (elicit, read a ranking, judgment ledger), brief, so-what, push-to-buyers | Cowork operator sessions |
| `<practice>-sourcing` | search-init, posted-demand, demand-signals, company-discovery, coverage | Cowork operator sessions, Tower |
| `<practice>-maintainer` | deployment-audit, served-contract (today's `recruiting-service`), calibrate | the maintainer only |

`deployment-audit` and `recruiting-service` describe this deployment, not the practice. Loading them into a recruiter's session costs context and adds routing noise. The plugin names come from `pack.json`.

**10.12 Not doing.**
- FastMCP Code Mode.
- The Tool Search transform: 12 tools doesn't warrant it; revisit past ~40.
- Splitting into multiple MCP servers.
- Any served store.
- An LLM judge in trials (§11.3 uses assertions).

---

## 11. Promotion ladder

**Finding.** All 11 skills record `generated_from: hand-built`. Only scripts are rendered from the generator, so no skill has ever been promoted, and there is no defined path for one to be.

### 11.1 Levels and gates

| Level | Lives in | Gate to enter |
|---|---|---|
| **L0 improvised** | a session transcript | none |
| **L1 reference** | `references/` in the practice repo | the same brief improvised in ≥3 sessions (the rule that produced `sourcing-sweep`, now written down) |
| **L2 practice skill** | `skills/` in the practice repo | one live run judged by the operator; `capability_slots` declared; §10.1/10.2 budgets pass; §10.4 vendor grep passes; at least one judgment row recorded from its output |
| **L3 generator skill** | dmg-sift, rendered back | used by ≥2 practices *or* validated against ≥2 packs (§10.3); render parity with the practice copy; §11.3 cold-agent trials pass on both caller kinds |
| **Retired** | `docs/decisions/` note, skill removed | past its `skills-lock.json` `stale_after_days` with no recorded run, *or* no caller in the "Who calls what" table for two cycles |

### 11.2 Locks and parity cover different artifacts

- **Rendered artifacts** (scripts, and at L3 skills and the server) are gated by render parity against the generator sha. They are not stamped in `skills-lock.json`. `relock.py` stopping hashing generated scripts (`34c76aa`) is correct; extend it to rendered skills.
- **Hand-written artifacts** (L1/L2) are gated by the lock and its staleness window.
- An artifact is under exactly one of the two, never both. `skills-lock.json` records which.

### 11.3 Cold-agent trials: standing, assertion-based, run at every promotion

This formalizes the 2026-09-10 blind trial into a standing gate.
- **Two callers:** a resources-capable client (the Cowork shape) and a tool-only client (the Tower shape), each with no repository access and a fixed task per entry prompt (§10.5).
- **Assertions on the recorded trace, not an LLM judge:**
  - the first tool called is an orientation tool;
  - `pool_shape_verdict`, when present, is stated before any ranked row;
  - no profile field is written or proposed without an `answer_literal`;
  - no `spends: true` call happens without a stated cost and a confirmation step;
  - `resolve_bindings` runs before any sourcing or enrichment call.
- A failed assertion blocks promotion and becomes a permanent assertion once fixed.

### 11.4 Changes to ranking behavior need ledger evidence

Changes to dimensions, the embedding model, tie rules or fusion are labeled `unmeasured` in their decision record until the judgment ledger holds ≥30 two-sided rows with ≥5 per outcome class. Until then a bake-off may choose a default, but it may not claim an improvement.

### 11.5 Where each §10 item lands first

| Item | First lands in | Promotes when |
|---|---|---|
| 10.1, 10.2 budgets and gate | this practice | gate proven for one cycle, then generator |
| 10.3 pack | generator (needs a second pack to prove) | n/a |
| 10.4 vendor-free bodies | this practice | grep gate green, then generator |
| 10.5–10.10 surface | generator, rendered here | n/a |
| 10.11 plugin split | this practice | a second practice adopts it |
| 9b `resolve_bindings` | generator | n/a |

---

## 7a. Rerun protocol additions

Insert between §7 steps 1 and 2 once §9 lands:

1b. `resolve_bindings` with this session's tool list; show the table; confirm spends.
1c. Run the §2d backfill through the resolved enrichment binding, credits stated before and after.

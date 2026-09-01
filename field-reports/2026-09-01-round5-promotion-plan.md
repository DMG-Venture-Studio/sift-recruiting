# Round-5 promotion plan: the generator's nine scripts replace the hand-built five

Written 2026-09-01 by the sift dev session, on the owner's direction: carry the whole round into
this repository, with Apollo integrated as suggested bindings — the practice works without them
and gets sharper with them. Execution follows this plan on a branch; the plan is committed first
so the session that types is following a decision, not making one.

## The one structural fact that shapes everything

The hand-built `match.py` carries its own `record` subcommand. The rendered set has `record.py`
as the single validated write path, and `float.py` and `board.py` write **through** it. Landing
the rendered scripts beside the hand-built ones would create two writers into `judgments.jsonl`
— the exact fork the whole round was built to prevent. So this is a **replacement**, not an
addition: the five hand-built scripts retire, the nine rendered ones land, and everything that
called the old surface is rewired.

## What lands

**1. The nine rendered scripts** into `skills/recruiting-support/scripts/`, generated from the
generator's own render functions — never hand-copied — parameterized by this repository's real
contract:

| knob | value | source |
|---|---|---|
| model | `sentence-transformers/all-MiniLM-L6-v2`, no query prefix | field report 4's bake-off verdict |
| record date key | `retrieved` | the JD contract |
| null probe | the recruiting-register off-domain passage (write one; see below) | Finding 13's second half |
| elicitation status key | `elicitation_status` | #432's default; profiles gain the field |
| candidate market key | `market` | #432's default |
| standing market | healthcare data & analytics leadership | the practice's own stated market |
| closing-soon window | 14 days | #431's default |
| board surface | enabled, candidates: all, label field `title` | #428, the operator's two-candidate board |

The null probe must be **recruiting-register but off-domain** — a passage that sounds like the
corpus's world and is about something else — so every floor (calibrate, bake-off, match) is
finally the same number. Write one, use it in every rendered script, and record it in the skill.

**2. `embedding.json`** — the decision record `match.py` already reads:
`{"model": "sentence-transformers/all-MiniLM-L6-v2", "query_prefix": ""}` plus a provenance note
naming field report 4 as the measurement (a 15-of-35 stratified subset; the full-pool re-run is
field test 5's first item, under the resumable mode). Do not claim a measurement this checkout
never ran.

**3. `bindings.json`** — Apollo as suggested bindings, the ruled schema exactly
(slot → `{tools, notes, cost}`), from #429's own investigation:

- `counterparty-source`: `apollo_people_match`, `apollo_mixed_people_api_search`,
  `apollo_contacts_create` — cost `{kind: variable, unit: credit, basis: "plan-dependent
  waterfall cascade per match; enriched people become contacts, and only contacts can be
  sequenced"}`
- `outreach-channel`: `apollo_sequences_create`, `apollo_emailer_campaigns_add_contact_ids` —
  cost `{kind: free}`, notes: sequences are created inactive; enrollment is a separate confirmed
  act and irreversible once emails dispatch
- `record-source`: `apollo_organizations_lookup`, `apollo_organizations_job_postings` — cost
  `{kind: per_call, amount: 1, unit: credit}`, notes: org-scoped "watch these target companies"
  sweeps; complements the board APIs, never replaces them

Deleting this file must leave every skill valid — that removability is the generator-side test;
state in the PR that it holds here too.

**4. `relationships.jsonl`** — created empty. Zero lines means no relationship anyone stated,
which reads as `cannot_check` everywhere, never as cold. The skill documents the line shape
(`entity, warmth, basis, recorded`).

**5. Skill updates, paired with the surface they describe:**
- `recruiting-support/SKILL.md`: the reading rules gain the cross-model sentence (scores and
  tiers compare only within one embedding config; marks and judgment carry across; the output
  names the active model). Command examples move to the new nine-script surface. The outreach
  floors section (five numbered non-optional steps) and the warmth record's shape land here.
- `sourcing-sweep/SKILL.md`: the formatting step captures `verifier` (endpoint + locator, from
  the evidence the sweep already records) and `closes` (ISO date, only when the posting states
  one) onto each record.
- The three pool records gain `verifier` fields where their evidence already names an ATS
  endpoint, as the worked demonstration of #425.

**6. `mcp/server.py`** rewired to the new surface: rank from `match.py`, record through
`record.py`'s write path, calibrate unchanged in spirit. Same tools, same no-infra posture.

**7. Profiles**: `matt-fili.json` gains `elicitation_status: "elicited"` (his profile is the
elicited one) and `market`. Templates gain both fields so the next profile carries them.

## The verification that makes replacement safe

1. **Marks must agree before the old scripts retire.** Run the hand-built `match.py match` and
   the rendered `match.py rank` over the same profile and pool; every preference mark must be
   identical. A difference is a finding to file, not a silent improvement.
2. **The rendered scripts run end to end here**: rank → float (gated: the profile must carry
   its elicitation status) → a two-sided row in a fresh `judgments.jsonl` → track reads it back
   → board build renders both the judged pair and the unjudged remainder → gaps/train still
   refuse by name with the new ledger's counts.
3. **verify.py settles the three records** — through their new `verifier` fields where present,
   the URL floor otherwise.
4. **`tools/relock.py --refresh`** after the skill edits, so the drift lock matches.
5. **Deleting `bindings.json` changes nothing** in any skill's validity — demonstrated, then
   restored.

## What this plan deliberately does not do

- No live Apollo call, no sequence, no enrollment — #429's judged half stays the operator's.
- No invented corpus data: the 35-role pool and second profile live in the operator's connected
  copy; this repo's 3-and-1 stay as the committed example. Field test 5 pulls this repo's
  machinery onto that data.
- No second write path, even temporarily: the hand-built scripts leave in the same change the
  rendered ones arrive.

## Anything the hand-built scripts know that the rendered ones do not

Diff each retired script against its replacement. Anything the hand-built version handled that
the rendered one does not is either carried into the generator as a ticket (one finding, one
ticket) or shown to be already covered. Nothing gets silently dropped — the hand-built five are
the worked example the whole generator generalized from, and this diff is the final audit of
that generalization.

---
name: recruiting-support
description: Support a niche-executive recruiting practice — elicit a candidate's real preferences, hunt job descriptions and format them to the pool's input contract, validate and add them, rank a candidate against the pool, float a pair, and record the judgment. Use when the user mentions a candidate search, a resume to place, job descriptions to gather or score, executive placement, outreach to a hiring manager, or asks "which of these roles fit this person".
---

# Recruiting support — niche-executive matching, in process

This practice places senior, niche executives — the CIO who ran enterprise systems in life
sciences, not one of a thousand interchangeable senior engineers. At this end of the market the
pool is hundreds of roles, not thousands, and a candidate's preferences carry as much weight as
their history. The scoping interview for this domain concluded (see `no-infra.md` at the plugin
root) that a pool this size needs no service and no vector store: embeddings still do the
matching, but they live in a script you run, not behind a network call.

**The division of labor is the whole design.** You — the agent — do everything that takes
judgment: reading a resume, eliciting what the candidate actually wants, hunting job descriptions,
deciding whether a company is really "PE-backed in hypergrowth," and interpreting match results
for a recruiter. The bundled scripts do exactly one thing judgment cannot: compute embeddings and
similarity, where a plausible-looking guess would be silently wrong. Never estimate a similarity
yourself; never let a script decide what a candidate wants.

**The scripts are generated, not authored** — nine verbs, three groups, rendered from the
generator's own tested modules. `references/verb-index.md`.

## What to do, by situation

| The user wants | Do |
|---|---|
| To place a candidate / "here's a resume" | Build the candidate profile: read the resume yourself, then **elicit preferences** — read `references/elicitation-playbook.md` first, every time. Shape per `references/candidate-profile-contract.md`. |
| Job descriptions gathered or added | Read `references/jd-input-contract.md`, format each JD to it (one JSON file per role), check it against the contract **by reading it** — see `references/what-nothing-checks.md` — then place it in the pool directory. |
| "Which roles fit this candidate?" | `scripts/match.py rank --query profiles/<id>.json --pool pool/ --contract contract.json` — add `--json > rankings/<id>.json` when a float or a board will consume it. Then interpret: see `references/reading-a-ranking.md`. |
| A role opened — "who's worth floating?" | `scripts/match.py rank --query pool/<role>.json --pool profiles/ --contract contract.json`. Same reading rules, **plus one caveat**: marks are computed record-against-query, so a role's query-relative remote eligibility (the remote-from-states override) cannot fire in this direction (dmg-sift #466). Read remote posture off the candidate direction, or off the record. |
| To act on one pair | `scripts/float.py float --ledger judgments.jsonl --candidates profiles/ --roles pool/ --ranking rankings/<id>.json --candidate <id> --role <id> [--dry-run]` — one reviewable package (the role's record, the fit as the ranking read it, contact, warmth) and then the judgment, recorded. `--dry-run` writes nothing. |
| The whole bench at a glance | `scripts/board.py build --candidates profiles/ --roles pool/ --rankings rankings/ --ledger judgments.jsonl --json` — per person, the roles nobody has judged them on in best-fit order beside the pairs already settled. It emits data; you draw the page. Actions a surface captured go back through `scripts/board.py sync --actions <file>`. |
| A float, pass, placement, or decline happened outside a float or board | `scripts/record.py record --ledger judgments.jsonl --candidates profiles/ --roles pool/ --candidate <id> --role <id> --judgment floated\|passed\|placed\|declined --machine <snapshot>` — **the day it happens**; see `references/judgment-ledger.md`. |
| To know where everything stands | `scripts/track.py track --ledger judgments.jsonl --current-roles pool/` |
| The pool checked for life | `scripts/verify.py verify --pool pool/ --archive archive/` — settles each record through its own `verifier` endpoint first, the URL fetch after, and never calls a record closed on a fetch failure. Reports stale records against the 60-day window and roles closing within 14 days. |
| "Which embedding setup should this pool use?" | `scripts/calibrate.py --query <text file> --pool <dir of text files> --bakeoff --decision-date YYYY-MM-DD` — compares model and query-instruction configurations label-free over the real pool; chunked and resumable. Write the winner to `embedding.json`, commit the comparison table, then re-render the scripts. |
| A judgment disagrees with the marks | **Run `scripts/gaps.py gaps` before overriding either.** The report joins every judgment against its machine snapshot and proposes exactly one route per disagreement — re-elicit, add a dimension, or a finer annotation kind. It proposes; the human disposes. |
| "Can I trust this ranking?" — or the pool changed materially | `scripts/calibrate.py --query <text> --pool <dir> --ablate <domain terms>` — **you choose the domain terms** (that is judgment); the script measures against `references/comparison-floor.md`'s passage. |
| A JD's company vetted | Read `references/company-research-moves.md` and do the research yourself — the contract has fields for what you find. |

Run scripts with `uv run --script` from the plugin root. The pool directory is `pool/` at the
plugin root — pass `--pool <dir>` explicitly to point a script anywhere else; there is no
environment variable that changes it any more (#157 removed `RECRUITING_POOL_DIR` along with
every other directory `mcp/server.py` used to resolve on its own). The first run downloads the
local embedding model (~100 MB, once). The input contract itself is load-bearing:
`references/input-contract.md`.

## Outreach floors

Every act toward reaching a person follows these steps, in order, and none of them is optional:

1. **Draft first.** Write the message set as prose for the operator to review before anything
   reaches a bound tool.
2. **Inactive on creation.** Whatever the bound channel creates from that draft is created
   inactive — nothing sends because it was created.
3. **Confirm before enrolling or activating.** Adding anyone to what step 2 created, or turning it
   on, is a separate, explicitly confirmed act — never implied by drafting or creating.
4. **Cost stated, before and after.** State the binding's declared estimated cost before the
   spending step runs, and the actual spend once it settles. `bindings.json` at the plugin root
   declares what each bound slot costs; enrichment is a variable per-match waterfall, sequence
   creation is free.
5. **Warmth stated, never inferred.** Read the audience's warmth from the relationship record —
   never from anything a bound tool returns.

Audience — hiring manager, company recruiting, firm intro — flavors what gets drafted and carries
no floor of its own. Only warmth does.

## The warmth record

`relationships.jsonl` at the plugin root, one JSON object per line, four fields, all required:

    {"entity": "Meridian Bio", "warmth": "warm", "basis": "placed their VP Data in 2024; the CEO knows the firm", "recorded": "2026-09-01"}

`warmth` is `warm` or `cold` and nothing else. **An entity with no line reads `cannot_check` —
never `cold`.** "We have no relationship here" and "nobody has said" are different claims, and only
a person may make the first. `basis` is required precisely so a `warm` reading can never be a bare
assertion: whoever wrote the line states why. Only a person's own statement may put a line in this
file; a CRM's data about a company is not the same fact as someone at this firm knowing someone
there.

`bindings.json` is suggested, never required, and this practice's scoping outgrows this shape past
roughly 10,000 roles or ~10 queries/second. `references/bound-tools-and-scope.md`.

## Who calls what

The scripts and contracts below are this skill's own; every other served skill — `../so-what/SKILL.md`,
`../role-brief/SKILL.md`, `../search-init/SKILL.md` among them — reads or runs one of
them rather than re-implementing it. Built from the call sites (`grep -rn
"recruiting-support/scripts\|recruiting-support/references" skills/*/SKILL.md skills/*/references/*.md`),
never from memory.

| Script or contract | Called by | Moment |
|---|---|---|
| `scripts/match.py rank` | `../recruiting-service/SKILL.md` (`match_roles`/`match_bench`, served); `../role-brief/SKILL.md` (gather, Step 2) | ranking a candidate or a role |
| `scripts/record.py record` | `recruiting-service` (`make_judgment`, served); `../so-what/SKILL.md` (the ledger, Step 4); `role-brief` (deliver, Step 5); `../candidate-marketing/SKILL.md` (after the buyer answers) | whenever a float, pass, placement, decline, reveal or draft happens |
| `scripts/board.py build`/`sync` | `role-brief` (gather, Step 2) | the bench at a glance |
| `scripts/track.py track` | `role-brief` (gather, Step 2) | where a pair already stands |
| `scripts/verify.py verify`/`admit` | `role-brief` (gather, Step 2) | liveness and staleness before quoting a record |
| `scripts/calibrate.py` | `recruiting-service` (`calibrate`, served) | before trusting a ranking |
| `scripts/gaps.py gaps` | `recruiting-service` (`gaps_report`, served) | a judgment disagrees with its marks |
| `scripts/float.py`, `scripts/train.py` | no served or skill caller yet — `float` is not exposed on the served surface (spec §3); `train` runs once the ledger clears 30 two-sided judgments | — |
| `references/jd-input-contract.md` | `../posted-demand/SKILL.md` (format the survivors); `recruiting-service` (the input contract) | before a record touches `pool/` |
| `references/candidate-profile-contract.md` | `../search-init/SKILL.md`, `candidate-marketing`, `../coverage/SKILL.md`, `../company-discovery/SKILL.md`, `recruiting-service` | building or reading a profile or a `search_plan` |
| `references/categories.md` | `search-init` (derive), `candidate-marketing`, `../hiring-triggers/SKILL.md`, `so-what`, `coverage` | deriving or reading a candidate's category |
| `references/elicitation-playbook.md` | `search-init` (entry condition); `candidate-marketing` (operate-vs-govern weighting) | before any category or plan is set |
| `references/company-research-moves.md` | `posted-demand`, `hiring-triggers`, `company-discovery` | enriching a company fact |

## Read next

- **`references/verb-index.md`** — the nine verbs, three groups.
- **`references/input-contract.md`**, **`references/what-nothing-checks.md`** — read before any JD
  touches the pool.
- **`references/reading-a-ranking.md`**, **`references/comparison-floor.md`** — read before
  interpreting any `rank` output.
- **`references/judgment-ledger.md`** — read before the first `record.py` call.
- **`references/bound-tools-and-scope.md`** — read once, for the standing disclaimers.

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

**The scripts are generated, not authored.** Everything in `scripts/` is rendered by sift from the
generator's own tested modules (`tools/render_scripts.py` is the parameterization; run it with
`--write` after a generator bump, never edit a script by hand — the tool's default mode names any
that drifted). Nine verbs, three groups:

| Verb | What it does |
|---|---|
| `match.py rank` | orders a pool for one query record and says why: score, tier, and a mark per contract dimension |
| `float.py float` | packages one pair for action and records the judgment, in one command |
| `board.py build` / `sync` | the whole bench's state as data; `sync` writes captured actions to the ledger |
| `record.py record` | the one validated write path into `judgments.jsonl` |
| `track.py track` | where every judged pair stands: live vs settled, day counts |
| `calibrate.py` | does this ranking mean anything? spread, ties, the off-domain floor, ablation, `--bakeoff` |
| `verify.py verify` / `admit` | liveness, archiving, staleness, closing-soon, cadence |
| `gaps.py gaps` | judgments that disagree with their marks, routed to a proposed edit |
| `train.py train` | a learned ranker over the ledger, once there is enough of it |

## What to do, by situation

| The user wants | Do |
|---|---|
| To place a candidate / "here's a resume" | Build the candidate profile: read the resume yourself, then **elicit preferences** — read `references/elicitation-playbook.md` first, every time. Shape per `references/candidate-profile-contract.md`. |
| Job descriptions gathered or added | Read `references/jd-input-contract.md`, format each JD to it (one JSON file per role), check it against the contract **by reading it** — see "What nothing checks for you" below — then place it in the pool directory. |
| "Which roles fit this candidate?" | `scripts/match.py rank --query profiles/<id>.json --pool pool/ --contract contract.json` — add `--json > rankings/<id>.json` when a float or a board will consume it. Then interpret: see "Reading a ranking" below. |
| A role opened — "who's worth floating?" | `scripts/match.py rank --query pool/<role>.json --pool profiles/ --contract contract.json`. Same reading rules, **plus one caveat**: marks are computed record-against-query, so a role's query-relative remote eligibility (the remote-from-states override) cannot fire in this direction (dmg-sift #466). Read remote posture off the candidate direction, or off the record. |
| To act on one pair | `scripts/float.py float --ledger judgments.jsonl --candidates profiles/ --roles pool/ --ranking rankings/<id>.json --candidate <id> --role <id> [--dry-run]` — one reviewable package (the role's record, the fit as the ranking read it, contact, warmth) and then the judgment, recorded. `--dry-run` writes nothing. |
| The whole bench at a glance | `scripts/board.py build --candidates profiles/ --roles pool/ --rankings rankings/ --ledger judgments.jsonl --json` — per person, the roles nobody has judged them on in best-fit order beside the pairs already settled. It emits data; you draw the page. Actions a surface captured go back through `scripts/board.py sync --actions <file>`. |
| A float, pass, placement, or decline happened outside a float or board | `scripts/record.py record --ledger judgments.jsonl --candidates profiles/ --roles pool/ --candidate <id> --role <id> --judgment floated\|passed\|placed\|declined --machine <snapshot>` — **the day it happens**; see "The judgment ledger". |
| To know where everything stands | `scripts/track.py track --ledger judgments.jsonl --current-roles pool/` |
| The pool checked for life | `scripts/verify.py verify --pool pool/ --archive archive/` — settles each record through its own `verifier` endpoint first, the URL fetch after, and never calls a record closed on a fetch failure. Reports stale records against the 60-day window and roles closing within 14 days. |
| "Which embedding setup should this pool use?" | `scripts/calibrate.py --query <text file> --pool <dir of text files> --bakeoff --decision-date YYYY-MM-DD` — compares model and query-instruction configurations label-free over the real pool; chunked and resumable, so a killed shell resumes rather than restarting. Write the winner to `embedding.json`, commit the comparison table as a decision record, then re-render the scripts. |
| A judgment disagrees with the marks | **Run `scripts/gaps.py gaps` before overriding either.** The report joins every judgment against its machine snapshot and proposes exactly one route per disagreement — re-elicit, add a dimension, or a finer annotation kind. It proposes; the human disposes. |
| "Can I trust this ranking?" — or the pool changed materially | `scripts/calibrate.py --query <text> --pool <dir> --ablate <domain terms>` — **you choose the domain terms** (that is judgment); the script measures spread, ties, the off-domain floor, and whether the ranking survives losing the domain vocabulary. |
| A JD's company vetted | Read `references/company-research-moves.md` and do the research yourself — the contract has fields for what you find. |

Run scripts with `uv run --script` from the plugin root. The pool directory is `pool/` at the
plugin root unless `RECRUITING_POOL_DIR` says otherwise. The first run downloads the local
embedding model (~100 MB, once).

## The input contract is load-bearing

Every JD enters the pool as one JSON file conforming to `references/jd-input-contract.md`. The
contract exists because the *narrative* fields (title, mandate, context) feed the embedding while
the *structured* fields (company type, stage, sector, remote posture) feed preference annotation —
a JD with a rich narrative and empty structured fields will rank on similarity but can never be
checked against what the candidate asked for. Never invent field values the source material does
not support — leave them null and say so.

**`narrative` is derived, not authored.** Both record classes are ranked on one field name, and a
role's is `"<title>. <mandate> <context>"`. Rewrite it whenever you edit any of those three. The
MCP server's `validate_record` catches a `narrative` out of step with its own sources; nothing
else does.

**`contract.json` is what turns a preference into a mark.** It declares the dimensions compared on
every ranked row — the field, the kind (`equality`, `membership`, `gate`, `ordinal_within`), the
weight the mark carries into the ledger, and any query-relative override. A candidate states the
same values flat on their own profile (`sector`, `remote_posture`), because a ranking reads the
wanted value at `query[field]`; `preferences[]` stays the elicitation record — the candidate's own
words, weight and kind — and the two must agree (dmg-sift #472).

## What nothing checks for you

The retired hand-built script validated a JD against this practice's field vocabulary. Nothing
rendered does (dmg-sift #465). Until that comes back, these are yours to check by reading, and to
say out loud when you have not:

- **The structured enums** (`company_type`, `company_stage`, `seniority`, `remote_posture`) and the
  required narrative fields — against `references/jd-input-contract.md`.
- **A role's `requirements`** — the gates a role states about a candidate. `rank` does not mark
  them: the matching contract is per-corpus and a requirement is per-record, so a credential gate
  only one role states cannot be expressed as a dimension (dmg-sift #464). **Read every top row's `requirements`
  off the record and say what they demand and whether this candidate can answer.** The sharpest
  failure the 2026-08-28 field run found was a role that looked like the best fit and was the one
  role the candidate could not hold.

## Reading a ranking

`rank` returns the pool ordered by embedding similarity of the narrative field, and for each row
an **annotation of which of the candidate's stated preferences it satisfies, misses, or cannot be
checked against** (missing data). Six rules:

0. **Ties are ties, and tier 1 is the only tie group the output names.** A tier integer here is
   two-valued (dmg-sift #468): tier 1 is the top group whose adjacent gaps are under `TIE_GAP`, and tier 2 is
   everything else. Tier 2 means "not in the top tied group" — **never "second"**, and never a
   statement that two tier-2 rows are close to each other. Read the scores for that.
   `calibrate` also reports the pool's own self-similarity, and when the best match scores below
   the pool's nearest-neighbor mean it states the verdict in words — repeat that verdict to the
   user; never soften it. A **gated-out** row stays in the list: "ranked but not viable" is exactly
   the information a recruiter needs, and a gate marked `cannot_check` means "could not verify,"
   never "cleared."
1. **Always state the denominator.** The output says how many records were ranked and that rank 1
   means "closest of what is on file, not best in the market" — repeat that to the user in your
   own words every time. A self-assembled pool is self-selected; the ranking cannot see what
   nobody found. And an **unstated** preference produces **no mark at all** — absence means
   "never asked," so a two-preference profile is ranked almost purely on narrative similarity,
   and you say so.
2. **Scores and tiers compare only within one embedding configuration.** Every report names the
   model that produced it. A score from one model and a score from another are not comparable, and
   neither are their tiers — a role that sat tier 2 under one model can sit tier 8 under the next
   with nothing about the role having changed. **Marks and recorded judgments do carry across**:
   they are computed from stated values, not from vectors. When you compare a ranking to an older
   one, check the model line first and say so if it moved.
3. **Similarity ranks the story, not the deal.** A high score means the mandate reads like the
   candidate's history. It knows nothing about money, title inflation, or whether the CEO is a
   nightmare — that stays recruiter judgment.
4. **Preferences annotate; they never silently filter.** A role that misses a stated preference
   still appears, marked. The recruiter decides what is disqualifying — often "misses one
   preference" is exactly the conversation worth having with the candidate.
5. **"Cannot be checked" is a finding, not a blank.** It means the file lacks that structured
   field — go enrich it (see the research moves reference) rather than guessing.

Present results to the user as a short ranked list in plain language: role, company, score, which
preferences hold, which miss, which are unknown — and your own one-line read of why each is or is
not worth floating. Never paste raw JSON at a recruiter.

## The comparison floor

Every verb that reports how far a match sits above nothing measures against the same passage — a
job posting in this corpus's own register, about work this practice will never place:

> Grounds Supervisor, Parks and Recreation. The department is hiring a grounds supervisor to run
> day-to-day turf and tree care across eleven municipal parks: schedule the seasonal crews, keep
> the mowing and irrigation equipment serviced, and coordinate field closures with the youth
> leagues that book them. The post is on site year-round, reports to the parks superintendent, and
> carries a weekend rotation through the growing season.

It is register-matched on purpose. A domain-neutral probe (a cooking class, a weather report) sits
far from *every* job posting, so the floor it reports is flattering and the same statistic means
different things in different verbs. This one is the same number in `rank`, in `calibrate` and in
the bake-off. If you change it, re-render every script and re-run the bake-off: old floor numbers
do not compare to new ones.

## The judgment ledger

Every float, pass, placement, or decline is one row of ground truth, recorded **the day it
happens** — it outlives every model choice, and it only accumulates if captured. Entries are
two-sided by construction: the row carries the machine's opinion of the pair (score, rank, tier,
pool size, model, marks) beside the human's verdict, because roles close, files get enriched, and
models change — without the snapshot the machine's side of every past judgment is
unreconstructable.

**`record.py` is the only path in.** `float` writes through it; `board sync` writes through it;
the MCP server writes through it. Ids must exist in the bench and pool; a typo is refused by name,
naming the side, the identifier, the directory searched and how many records were there.
`--unlisted` is the explicit escape for a pair outside the corpora, and its row records that the
machine has no opinion. Never backfill a judgment from memory without saying so in the note.

**Floating a candidate whose profile states no elicitation refuses by name.** Run the playbook
first, or pass `--unelicited` — which lifts the refusal and writes the escape into the row's own
note, so the ledger says what it cost.

**At 30 two-sided judgments with at least 5 in each outcome class**, this practice's own data
starts outranking the defaults: `scripts/train.py train` fits a ranker over the snapshots and
prints its ordering beside the heuristic one — adoption is an explicit choice, never a silent
replacement, and below the threshold it refuses naming exactly how many more of which class are
needed.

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

## Bound tools

`bindings.json` says which of the operator's own tools fill which capability slot. It is
suggested, never required: **delete it and every instruction in this skill still holds** — a slot
with no binding simply falls to the next rung (an offered-but-not-adopted session MCP, then this
repo's own server, then web research), and the outreach floors above are unchanged because they
are floors on the act, not on the tool.

## When this stops being the right shape

The scoping verdict expires past roughly 10,000 roles, sustained queries above ~10/second, or
when more than one application needs the same index. If the practice grows into that, re-run the
sift scoping interview — the same machinery that produced this plugin provisions the full service.

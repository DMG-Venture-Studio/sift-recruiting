---
name: recruiting-support
description: Support a niche-executive recruiting practice — elicit a candidate's real preferences, hunt job descriptions and format them to the pool's input contract, validate and add them, and match a candidate profile against the pool. Use when the user mentions a candidate search, a resume to place, job descriptions to gather or score, executive placement, or asks "which of these roles fit this person".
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

## What to do, by situation

| The user wants | Do |
|---|---|
| To place a candidate / "here's a resume" | Build the candidate profile: read the resume yourself, then **elicit preferences** — read `references/elicitation-playbook.md` first, every time. Shape per `references/candidate-profile-contract.md`; validate it like any record. |
| Job descriptions gathered or added | Read `references/jd-input-contract.md`, format each JD to it (one JSON file per role), validate with `scripts/match.py validate <file>`, then place it in the pool directory. |
| "Which roles fit this candidate?" | `scripts/match.py match --profile <profile.json> [--k 10]` against the pool. Then interpret: see "Reading a match result" below. |
| A role opened — "who's worth floating?" | `scripts/match.py match --jd <jd.json>` against the bench (`profiles/`). The recruiter's primary motion; same reading rules apply. |
| A float, pass, placement, or decline happened | `scripts/match.py record --candidate <id> --role <id> --judgment floated\|passed\|placed\|declined [--note …]` — **the day it happens**; see "The judgment ledger" below. |
| To know what's on file | `scripts/match.py stats` — pool, bench, staleness, judgment tallies. |
| The top tier is a tie and an order is needed | `scripts/match.py match … --rerank-top-tier` — a cross-encoder reorders tier 1 only, both scores shown. **Cosine shrank the pool, the reranker ordered the finalists, the marks still gate** — present all three layers as themselves. |
| "Which embedding setup should this pool use?" | `scripts/calibrate.py bakeoff` (rendered by the generator) — compares model and query-instruction configurations label-free over the real pool; the winner is written to `embedding.json`, which match.py reads, and the comparison table is committed as a decision record. `calibrate.py --hybrid` measures the lexical channel the same way. |
| A judgment disagrees with the marks | **Run `scripts/gaps.py gaps` before overriding either.** The report joins every judgment against its machine snapshot and proposes exactly one route per disagreement — re-elicit, add a dimension, or a finer annotation kind. It proposes; the human disposes. |
| "Can I trust this ranking?" — or the pool changed materially | `scripts/match.py calibrate --profile <p.json> --ablate <domain terms>` — **you choose the domain terms** (that is judgment); the script measures spread, ties, the off-domain floor, and whether the ranking survives losing the domain vocabulary. Run it before presenting a ranking from a new or grown pool. |
| A JD's company vetted | Read `references/company-research-moves.md` and do the research yourself — the contract has fields for what you find. |

Run scripts with `uv run --script` from the plugin root. The pool directory is `pool/` at the
plugin root unless `RECRUITING_POOL_DIR` says otherwise. The first run downloads the local
embedding model (~100 MB, once).

## The input contract is load-bearing

Every JD enters the pool as one JSON file conforming to `references/jd-input-contract.md`. The
contract exists because the *narrative* fields (title, mandate, context) feed the embedding while
the *structured* fields (company type, stage, sector, remote posture) feed preference annotation —
a JD with a rich narrative and empty structured fields will rank on similarity but can never be
checked against what the candidate asked for. `validate` refuses a nonconforming file by name;
never add a file that failed validation, and never invent field values the source material does
not support — leave them null and say so.

## Reading a match result

`match` returns one side ranked by embedding similarity of the narrative fields, and for each
result an **annotation of which of the candidate's stated preferences it satisfies, misses, or
cannot be checked against** (missing data) — the marks read the same direction whichever side
queried. Five rules:

0. **Ties are ties, and the output already says so.** Every ranking carries tier integers; a
   tier is one bucket, presented as one. `calibrate` also reports the pool's own self-similarity,
   and when the best match scores below the pool's nearest-neighbor mean it states the verdict in
   words — repeat that verdict to the user; never soften it. A **[GATED OUT]** row stays in the
   list: "ranked but not viable" is exactly the information a recruiter needs, and a gate marked
   `cannot_check` means "could not verify," never "cleared."
1. **Always state the denominator.** The output says how many records were ranked and that rank 1
   means "closest of what is on file, not best in the market" — repeat that to the user in your
   own words every time. A self-assembled pool is self-selected; the ranking cannot see what
   nobody found. And an **unstated** preference produces **no mark at all** — absence means
   "never asked," so a two-preference profile is ranked almost purely on narrative similarity,
   and you say so.

2. **Similarity ranks the story, not the deal.** A high score means the mandate reads like the
   candidate's history. It knows nothing about money, title inflation, or whether the CEO is a
   nightmare — that stays recruiter judgment.
3. **Preferences annotate; they never silently filter.** A role that misses a stated preference
   still appears, marked. The recruiter decides what is disqualifying — often "misses one
   preference" is exactly the conversation worth having with the candidate.
4. **"Cannot be checked" is a finding, not a blank.** It means the JD file lacks that structured
   field — go enrich the file (see the research moves reference) rather than guessing.

Present results to the user as a short ranked list in plain language: role, company, score, which
preferences hold, which miss, which are unknown — and your own one-line read of why each is or is
not worth floating. Never paste raw JSON at a recruiter.

## The judgment ledger

Every float, pass, placement, or decline is one row of ground truth, recorded **the day it
happens** — it outlives every model choice, and it only accumulates if captured. The entry is
two-sided by construction: `record` snapshots the machine's opinion of the pair (score, rank,
pool size, model, marks) beside the human's verdict, because roles close, files get enriched,
and models change — without the snapshot the machine's side of every past judgment is
unreconstructable. Ids must exist in the bench and pool; a typo is refused by name, and
`--unlisted` is the explicit escape for a pair outside the corpora (its entry says the machine
has no opinion). Never backfill a judgment from memory without saying so in the note.

**At 30 two-sided judgments with at least 5 in each outcome class, this practice's own data
starts outranking the defaults**: `scripts/train.py train` fits a ranker over the snapshots and
prints its ordering beside the heuristic one — adoption is an explicit choice, never a silent
replacement, and below the threshold it refuses naming exactly how many more of which class are
needed.

## When this stops being the right shape

The scoping verdict expires past roughly 10,000 roles, sustained queries above ~10/second, or
when more than one application needs the same index. If the practice grows into that, re-run the
sift scoping interview — the same machinery that produced this plugin provisions the full service.

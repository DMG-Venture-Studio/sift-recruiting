# Field report 2: the rerun, and the next round

To: dmg-sift maintainers
From: Matt Fili, via a Claude Cowork session, 2026-08-28 (evening)
Follows: field-reports/2026-08-28-cowork-tiny-corpus.md — same pool (19 live JDs), same profile
(the author's own resume), rerun against the fixed artifact at sift-recruiting 5a543c3 with
dmg-sift #392–#399 merged.
Concerns: the worked example's record and calibrate, sift/render/tiny_corpus_artifact.py,
sift/scoping/exit_ramp.py's baseline, and one argument about sequencing #389.

Preserved verbatim below as delivered on 2026-08-28. Disposition, same day: Findings 5–9 fixed in
this repository (two-sided id-validated record, pool self-similarity with named verdict,
structural tie tiers on every surface, convergence fixes, and the sift.matching vocabulary
hand-adopted — membership, requirement gates, query-relative values); generator classes filed as
dmg-sift #400 (two-sided ledger contract), #401 (structural tiers), #402 (self-similarity), #403
(implementation convergence).

---

## What the rerun confirms fixed

Verified against the same 19-JD pool, two runs each: the embedding cache is a sibling file and
nothing writes inside pool/; the phantom REJECTED entry is gone from every output; validate
auto-detects and names both contracts; every ranking carries its denominator and provenance note.
calibrate reproduces the first report's hand-rolled controls within rounding — spread
0.5937–0.7129 / std 0.0344 / top gaps 0.0026, 0.0046, 0.0005 against the hand measurements
0.594–0.713 / 0.034 / 0.0026, 0.0047, 0.0005 — and its register-matched null probe is stricter
than the first report's (floor at 0.5793 vs 0.544, shrinking claimed separation from 0.169 to
0.1336), which is the tool being more honest than its auditor. The ablation verdict fires
correctly on live data: rho 0.712, top score +0.0237 under domain removal, "similarity is ranking
register, not domain."

Round one is closed. Everything below is new, and each finding was measured on the live pool
before it was written down.

## Finding 5 (the urgent one): the judgment ledger captures only one side of the disagreement it exists to adjudicate

judgments.jsonl is the right idea recorded in an unusable shape. Two defects, both proven:

1. The entry records the human's side and nothing of the machine's. The full shape written by
   cmd_record is `{"candidate", "role", "judgment", "note", "recorded"}` — no score, no rank, no
   pool size at judgment time, no model id. The whole point of this ledger — the commit that
   introduced it says so — is that each judgment is ground truth the ranking will later be
   measured against. That measurement needs "what did the tool say about this pair on the day the
   human decided." Roles close and leave the pool, files get enriched, the model constant can
   change — the moment any of that happens, the machine's side of every past judgment is
   unreconstructable. Every judgment recorded before this fix is permanently degraded ground
   truth, and the ledger only has value if capture is right from day one — the repo's own
   argument for shipping record early, applied one level up.

2. record accepts ids that exist nowhere. Run live: `record --candidate nobody-real --role
   role-that-does-not-exist --judgment placed` → recorded, no lookup, no warning. At an N where
   every judgment matters, an orphaned row — a typo'd role slug, a candidate id spelled two
   ways — is a row that never joins to anything, silently. The artifact's whole ethos is refusals
   by name; its ground-truth channel is the one input that accepts anything.

Fix (artifact, now): cmd_record resolves both ids against the bench and pool and refuses unknowns
by name (an --unlisted escape hatch covers roles that never entered the pool, but it must be
explicit); on success it snapshots the machine's current opinion into the entry — score, rank,
ranked_from, MODEL, and the preference marks — by running the same _rank the match command uses.
Cost: one in-process embed against a warm cache, milliseconds.

Fix (generator class): when #389 renders a match artifact with a judgment ledger, the ledger
contract is two-sided by construction: human verdict plus machine state at verdict time, ids
validated against the corpora they reference. A one-sided ledger should not be renderable.

## Finding 6: nothing measures the corpus against itself — and this pool fails that test

calibrate requires --profile; the generator's _spread_report requires a query vector. Both answer
"does this query's ranking mean anything." Neither asks the prior question: does this corpus have
internal structure at all? That takes no query, no labels, and one matrix multiply over embeddings
that are already cached.

Measured on the live pool of 19:

| | |
|---|---|
| Pool off-diagonal similarity | mean 0.666, std 0.044, max 0.822 |
| Per-record nearest-neighbor similarity | mean 0.742 (min 0.664, max 0.822) |
| The real profile's best match | 0.713 |

Read the middle row against the bottom one: the average JD's nearest neighbor within the pool
scores higher (0.742) than the best candidate-to-JD match the tool has ever produced (0.713). The
pool items resemble each other more than the best query resembles any of them. That is the
one-register-blob diagnosis from the first report, made corpus-side and query-free — and it is
the number that would have flagged this pool's ranking as noise at scoping time, before any
profile existed, before any preferences were elicited.

Fix (artifact): calibrate reports the pool self-similarity distribution (off-diagonal
mean/std/max, nearest-neighbor mean) alongside the query-side numbers, and the read compares
them: a best-match score below the pool's own nearest-neighbor mean is a stated, named verdict,
not something an agent must infer.

Fix (generator): the same block belongs in tiny_corpus_artifact._spread_report (it already holds
the normalized pool matrix — the self-similarity is one line from there) and in the scoping-time
baseline the exit ramp now runs, where it can shape the recommendation before the artifact
exists. Self-similarity is also the honest denominator for separation_above_floor: a 0.134
separation means something different over a pool whose internal band is 0.044 wide than over one
spread across 0.3.

## Finding 7: ties are a floor in calibrate and a suggestion everywhere else

The skill's rule zero says sub-0.01 gaps are one tier. TIE_GAP is enforced in exactly one place —
cmd_calibrate — and the surfaces that actually deliver rankings ignore it: cmd_match's output
prints a strict order at three decimals (the rerun shows two roles at 0.663 as distinct ranks 10
and 11, separated by 0.0002), and the MCP server's match tool serves the same strict order to
machine callers — an MCP client is precisely the consumer that never reads SKILL.md. For it, rule
zero does not exist. This is a floor-by-omission: the honesty rule lives in prose, and only the
one consumer that happens to be a skill-reading agent applies it.

Fix: cmd_match computes tiers with the same shared TIE_GAP and emits them structurally — a tier
integer per result in the JSON payload, and visual grouping in the text output. The MCP tool
inherits it for free. The skill's rule zero then describes what the output already does, which is
the correct direction of travel for every honesty rule in this design.

## Finding 8: the anti-drift module has drifted from the worked example it generalized

tiny_corpus_artifact.py's stated reason for existing is that splicing tested source via
inspect.getsource leaves "no second, hand-copied implementation free to drift out of sync." Two
spots where the two implementations of the same stat already disagree:

1. ties_in_top_10 is off by one between them. The worked example counts
   gaps[:min(9, len(gaps))] — nine gaps, the correct count for ten items. The generator's
   _tie_count counts gaps[:10] — ten gaps span eleven items. Same key name, different definition.
2. The null-probe report differs in shape: min–max in the worked example, max only in
   _spread_report.

Also in this family: cmd_stats computes staleness from the configurable STALE_DAYS but names the
key stale_over_60_days — proven live with RECRUITING_STALE_DAYS=-1, all 19 files listed under a
key that still says 60. And the ablation verdict's rho > 0.7 cut is a bare literal in both
implementations — the same class of constant TIE_GAP was already promoted out of.

Fix: the worked example adopts the generator's tested functions verbatim, _tie_count gets the
nine-gap definition with a test pinning "top 10 means 10 items," the stale key carries its
threshold, and the rho cut becomes a named, shared constant beside TIE_GAP.

## Finding 9 (sequencing argument, not a defect): the worked example should adopt sift/matching/ by hand, now

sift/matching/ landed with the four annotation kinds — gate, equality, membership,
ordinal-within, query-relative — and the first report's three failures as test fixtures. The
worked example still runs equality-only annotate(), and the plan of record parks adoption behind
#389's renderer. Meanwhile, on the only real deployment in existence, tonight's rerun still
shows: Swoop marked sector:missed against the candidate's literal stated preference ("healthcare
or healthcare-adjacent — serving healthcare counts"), and Highmark reading satisfied, satisfied
on a role the candidate cannot hold (ASA + MAAA required, no field to say so).

The worked example was hand-built; that was the point — it demonstrates the pattern the generator
will render. Right now it demonstrates the old pattern while the new one sits tested and uncalled
in sift/. Waiting for the renderer means the reference deployment keeps mis-marking the user's
own preferences for however long #389 takes, and every conversation the skill has in the meantime
inherits the wrong shape. Hand-adopting sift.matching's vocabulary in the worked example is a
bounded change and converts #389's job from "design the annotation surface" to "render what the
worked example already proves."

## Suggested ticket cut

In urgency order — 5 first because data written today is degraded until it lands: (1) two-sided
judgment capture with id validation; (2) pool self-similarity in calibrate, _spread_report, and
the scoping baseline; (3) structural tie tiers via the shared TIE_GAP; (4) re-converge the two
calibrate implementations; (5) hand-adopt sift/matching/ in the worked example ahead of #389.

Reproduction: all numbers come from the committed pool and profile plus three commands —
calibrate --ablate with the healthcare term list from report 1, record with two garbage ids, and
stats under RECRUITING_STALE_DAYS=-1; the self-similarity block is one matrix multiply over
pool.embeddings.json.

Everything measured 2026-08-28 against sift-recruiting 5a543c3 (match.py unmodified) and dmg-sift
413d050, pool of 19 live JDs from report 1, BAAI/bge-base-en-v1.5.

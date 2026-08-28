# Field report: first real run of a tiny-corpus exit-ramp artifact

To: dmg-sift maintainers
From: Matt Fili, via a Claude Cowork session, 2026-08-28
Concerns: sift/scoping/exit_ramp.py (the TINY_CORPUS path), the in-process artifact it recommends,
and the input contract that artifact carries.
Companion: a published shortlist artifact (claude.ai/code/artifact/cdb04ff4-1166-4adb-a54d-15993b610f08)
— the recruiter-facing output of the run described here. The candidate profile behind it is the
owner's own resume, passed in as the query — a real user with a real stake in the answer, not a
fixture.

Preserved verbatim below as delivered on 2026-08-28. Upstream tickets: filed the same day in
DMG-Venture-Studio/dmg-sift (Findings 1-4, one ticket each). The Finding 4 bug is fixed in this
repository (cache moved to a sibling file, dotfiles excluded from record loading, STALE_DAYS
overridable); Finding 1's calibration ships here as `match.py calibrate` — the worked example the
generator ticket generalizes.

---

## What was run

DMG-Venture-Studio/sift-recruiting is the hand-generated worked example of the tiny-corpus exit
ramp (dmg-sift#389): the scoping interview fired Probe 0's second disqualifier and produced
no-infra.md, a match.py implementing brute-force in-process cosine, and a JD input contract. Until
this run its pool was empty — the machinery had never ranked anything real.

This session exercised it end to end:

- Sourced 19 live executive postings (healthcare data / analytics leadership, VP-and-above), every
  one fetched from the employer's own ATS on 2026-08-28 and confirmed open.
- Formatted each to references/jd-input-contract.md; all 19 passed match.py validate.
- Built the candidate profile from the owner's resume plus an elicitation pass (two stated
  preferences: sector healthcare at weight want, remote_posture remote_friendly at weight must).
- Ran match.py match, then ran controls the artifact does not ship, because the score spread
  looked wrong.

The infrastructure verdict held. 19 items embedded and ranked in one process in seconds, cache
worked, nothing needed a store or a service. Both halves of the ramp's no-infra.md claim about
infrastructure were correct, and firing the ramp at all remains the best thing the tool does.
Everything below is about what the ramp did not check.

## Finding 1: the ranking was mostly noise, and nothing in the artifact could have said so

Raw result: scores spanned 0.594-0.713 (std 0.034). The gaps between ranks 1-4 were 0.0026,
0.0047, 0.0005 — a tie presented as an order. The machine's #1 pick for a claims/clinical-data
career was a people analytics (HR data) role; it won on vocabulary density ("data strategy",
"stewardship", "AI readiness"), not domain.

Two controls, same pool, same model (BAAI/bge-base-en-v1.5):

| Query | Score range | Note |
|---|---|---|
| Real profile | 0.594-0.713 | |
| Same profile, every healthcare word removed | 0.595-0.746 | Ablating the domain raised the top score |
| A pastry chef's profile (off-domain floor) | 0.472-0.544 | |

Spearman rho between the real ranking and the domain-ablated ranking: 0.751. Ten of nineteen roles
moved by two places or fewer. The embedding was ranking the register of senior-leadership prose,
not the content. Total usable range between "a completely wrong person" and "the right person" was
0.169, and the within-pool ordering spent almost none of it on domain.

The correct conclusion for this corpus is roughly: similarity shrinks the pool; structured-field
annotation does the actual discriminating. That is a materially different artifact than "cosine
in-process," and nothing in the generated repository could have discovered it, because the
tiny-corpus exit ships no calibration of any kind.

### Where this lives in the generator

The classification disqualifier is measurement-obsessed by construction: Phase0Log raises
TargetRecordedLate if the target arrives after the baseline exists, TargetNotRecorded in the other
direction, TooFewLabelledExamples under 20 samples, and may_propose_infrastructure blocks even
BaselineNotMeasured. The module docstring says the classification exit "ends with a measured
number rather than an estimate of what a corpus size implies."

The tiny-corpus exit is the estimate. In run_exit_ramp:

    if disqualifier is Disqualifier.TINY_CORPUS:
        return NoServiceNeeded(...)      # before the target check, no baseline of any kind
    if log.target is None:
        raise TargetNotRecorded          # classification only

The receipt is in the worked example's own scoping/session.json:

    "exit_ramp": {
      "fired": true,
      "disqualifier": "tiny_corpus",
      "outcome": "success",
      "recommendation": "in_process_cosine",
      "target": null,
      "baseline": null
    }

A success outcome with target: null, baseline: null is exactly the shape the classification path
makes unrepresentable.

### Proposed fix

Give the tiny-corpus path its own Phase0Log discipline. A target first — "what does the reader do
with the ranking, and what separation do they need?" — then a measured baseline that needs no
labels and costs seconds with the same local embedding model the artifact already ships:

- score spread and top-k gap statistics over the real (or a sampled) corpus;
- one off-domain null probe (the pastry chef): the floor the ranking must clear;
- one domain-ablation probe: if removing the domain vocabulary does not materially reorder the
  ranking, similarity is ranking register, and the page should say so.

If the measured separation is noise, the honest no-infra.md recommends structured-field annotation
with the embedding demoted to tie-break — a different generated artifact, same exit, same success.
Note the current page already hedges "it does not settle which embedding model to use," but the
worked example then hardcodes MODEL and a prose narrative() anyway: the open question gets
silently answered by the template. The calibration should ship in the generated artifact (a
calibrate subcommand beside validate/match/stats) so it re-runs as the corpus grows, not only at
scoping time.

## Finding 2: Probe 0 fires before the corpus sniff, so corpus shape never informs the exit

The generated session contains no corpus_sniff key: the tiny-corpus disqualifier short-circuits
before Phase 1 runs. So corpus size — an ops number — currently decides two different questions:
where the vectors live (which it answers correctly) and what representation carries similarity
(which it never examines).

This run got away with it because job descriptions genuinely are prose. The next tiny corpus will
not. Concrete counterexample from our own roadmap: patient-similarity over ~160-line claims
extracts in an episodes-of-care framework. Hundreds of patients, a few queries a day —
TINY_CORPUS fires identically, and the stamped artifact would embed ICD/CPT-dense structured text
with an English prose model. It would produce numbers that look like a ranking and mean nothing,
which is precisely the "confident results built from nothing" the README promises sift refuses to
return. The right artifact there is feature-vector similarity over structured dimensions (code-set
overlap, utilization, cost bands), with text embedding minor or absent.

The machinery to detect this already exists and is already dependency-free by design:

- sift/scoping/sniff.py measures structured_prose_ratio, acronym_code_density, and length
  distribution — the three numbers that separate a claims extract from a JD — in milliseconds,
  with no model call for any of them.
- sift/field_discrimination.py lives at sift/ root specifically so scoping scripts can count
  field cardinality without paying for psycopg.

The ramp bypasses both.

### Proposed fix

Run the sniff on the tiny-corpus path before rendering the page, and route the recommendation on
its output: high structured_prose_ratio (or high acronym/code density) means the in-process
artifact is generated around structured-feature similarity, not text embedding. The page's "What
this does not say" section should then carry the measured ratio rather than a generic disclaimer.
Cost is a few milliseconds against a recommendation someone ships.

## Finding 3: the generated annotation vocabulary is equality-only, and three real failures came through in one run

The artifact's annotate() is, in full: str(record[dimension]).lower() == str(value).lower(), with
cannot_check for a null field. One run produced three distinct failures of that vocabulary:

1. **Disjunctive stated preferences are flattened.** The stated sector preference was literally
   "healthcare or healthcare-adjacent (serving healthcare counts)." The contract forced it to
   sector == healthcare, so two roles at healthcare-serving companies (a pharma-engagement data
   platform; a real-world-data vendor) were marked missed against the candidate's own words. The
   profile carries answer_literal verbatim — the machine never consults it; only the interpreting
   agent can notice the contradiction.

2. **Annotation is query-relative and the contract cannot express that.** One posting was hybrid
   as posted (3 days/week in Philadelphia for local employees) but explicitly permits remote work
   from a list of states including the candidate's. For this candidate it is remote; for a
   Philadelphia candidate it is hybrid. The only way to record that was to mutate the corpus
   record — encoding a fact about the query into the pool, which corrupts the record for every
   other query.

3. **Hard gates are unrepresentable, and they invert the annotator's confidence.** A $209-372k
   remote healthcare analytics VP role satisfied both stated preferences — the annotator's
   strongest possible row — and requires ASA designation and MAAA membership, a credential gate
   no field carries. The most confidently "satisfied" row in the output was the one role the
   candidate cannot have. Nothing in the artifact can say "ranked but not viable."

For the episodes-of-care use case these are not edge cases, they are the entire problem:
same-episode-type is a gate, comorbidity overlap is set-membership, age and cost are banded
ordinals. An equality-only annotator over patient records would be wrong in its most confident
rows, silently.

### Proposed fix

The generator already knows matching dimensions are richer than equality:
sift/evals/permutation.py models an Axis as ordered levels with adjacency — "the near-miss is the
same posting one level up" — to manufacture hard negatives. The generated contract should carry
the small version of that same shape. Concretely, four annotation kinds in the contract generator:
gate (disqualifying when unmet; refuses to present the row as clean when the field is null),
equality, membership (a stated preference may be a set), and ordinal-within (a value inside a
stated band, with distance). And annotation must evaluate the corpus record against the query
side's stated values — including query-relative fields like location-dependent remote
eligibility — rather than assuming a record has one truth for all queries.

## Finding 4: the generated artifact writes its own state into the corpus directory

match.py caches embeddings at pool/.embeddings.json, then load_pool globs the same directory with
pathlib.Path.glob("*.json") — which, unlike shell glob, matches dotfiles. From the second run
onward, every invocation reports:

    REJECTED: .embeddings.json -> ["missing required field 'id'", "missing required field 'title'"]

Harmless to the ranking; fatal to the signal. rejected is the one output whose contract is "a
file you need to go fix," and the artifact's own docstring stakes its honesty on "the skipped are
always named." A permanent phantom entry teaches the operator to ignore exactly the channel the
design leans on.

The worked example was generated by hand, but the pattern is the template's to fix, and the
generator already has the enforcement surface: the sift/checks/ battery (declared_writes.py is
the nearest neighbor). Proposed invariant, checkable mechanically: a generated artifact never
writes derived state inside a corpus directory it reads. Cache beside the pool, or under a state
dir — never in it.

Same family, smaller: STALE_DAYS = 60 is a domain judgment hardcoded in the artifact's Python.
sift-spec §4 forbids hardcoded prompts in Python; hardcoded domain thresholds are the same sin
one type over. Sixty days is defensible for executive JDs and meaningless for a claims extract.
It is an interview answer, and it belongs in the config the interview writes.

## Suggested ticket cut

Four tickets, roughly independent, in dependency-safe order:

1. Tiny-corpus exit: target-then-measured-baseline discipline (exit_ramp.py; new label-free
   calibration: spread, null probe, domain ablation; calibrate subcommand in the generated
   artifact). Finding 1.
2. Run the corpus sniff on the tiny-corpus path; route representation on structured_prose_ratio
   (exit_ramp.py, sniff.py, page template). Finding 2. Touches the same page as #1; whoever lands
   second rebases the template.
3. Contract generator: gate / equality / membership / ordinal-within annotation kinds,
   query-relative evaluation (contract template + generated annotate(); reuse the Axis shape from
   permutation.py). Finding 3. Independent of #1/#2.
4. Check: generated artifacts never write state into a corpus directory; hoist STALE_DAYS into
   config (sift/checks/, artifact template). Finding 4. Independent of all.

A useful acceptance fixture for #1-#3 exists already: the 19-JD pool and profile from this run
reproduce every number in this report (match.py match --profile profiles/matt-fili.json), and the
episodes-of-care corpus is the natural adversarial fixture for #2 the moment one exists.

All numbers above were measured on 2026-08-28 against BAAI/bge-base-en-v1.5 with the artifact's
own match.py unmodified, plus a ~60-line control script that embeds the two probe narratives and
computes spread, gaps, and rank correlation.

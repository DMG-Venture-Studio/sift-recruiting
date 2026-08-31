# Field report 4: the round-3 machinery, on the operator's own machine

To: the sift-recruiting / dmg-sift dev session
From: Matt Fili, via the Cowork session behind field reports 1–4, 2026-08-28
Follows: field-reports/2026-08-28-cowork-rerun.md (report 2) and the round-3 directive
(2026-08-28-cowork-round3-directive.md). Run against this repo at 5a9f13c, through the connected
folder on the operator's machine — real network, real board APIs.

Preserved verbatim below as delivered in the round-5 handoff on 2026-08-28. Disposition,
2026-08-31: the handoff's full eleven-ticket cut is filed in dmg-sift — Finding 11 was already
filed as #422 (kept, per the handoff's dedupe-by-title rule); the other ten are #424 (the
recorded/retrieved date-key fix and the vocabulary drift gate, Finding 10), #425 (the verifier
slot wired into verify, Finding 12), #426 (chunked/resumable heavy verbs and the per-domain null
probe, Finding 13), #427 (cross-model score semantics in the reading rules), #428 (the shortlist
board as a stateful capture surface), #429 (operator-MCP bindings for enrichment and outreach,
Apollo as the worked example), #430 (float and track pipeline verbs), #431 (a closes field and
deadline alerting), #432 (the elicitation gate and bench-derived segments), #433 (the
headless-operation floor).

---

Setup: repo at 5a9f13c, run through the connected folder on the operator's machine (real network,
real board APIs). Operator data this run added: the 30-role pool from run 2/3, a second bench
profile (Charan Mann, resume-only, deliberately unelicited), sales-engineering leadership folded
into the owner's preferences as a functional_focus membership, 5 new roles from a skill-conformant
sweep (2 SE-leadership, 3 enterprise-IT for the new bench candidate), and the archive seeded with
the four known-closed roles. Final corpus: 35 roles, 2 candidates.

## What worked

- The whole loop ran through the repo's own scripts on the operator's machine. 37 records
  validate; both match directions, calibrate, rerank, verify, gaps, train, stats all exercised.
- The #408 chain closed end-to-end, and it changed the answer. Bakeoff → decision record →
  embedding.json → match reads the config. The winner (all-MiniLM-L6-v2, bare) cleared every
  pathology the calibration machinery was built to catch, on the full 35-role pool: the register
  VERDICT no longer fires (best match 0.6865 > pool NN mean 0.6542), ablation rho fell
  0.742 → 0.468 with the top score now dropping -0.0438 under domain removal, top-10 ties 8 → 5,
  and the ranking spread across ten tiers instead of a nine-way tier-1 blob.
- The new preference vocabulary earns its keep. The functional_focus membership marks UHG's
  People-Analytics role missed (the old machine-#1, finally flagged), while SE-family and
  data-family roles read satisfied. Gates and query-relative values survived the model change
  untouched — marks are model-independent by construction, and it shows.
- The unelicited-profile discipline held. Charan's rows carry "no stated preferences to check"
  everywhere except gates his resume can answer (bachelors_degree:satisfied) — absence read as
  never-asked, exactly as specified. Under MiniLM his ranking is sane: Premise Health VP Business
  Applications #1 (his exact shape, Nashville metro), GuideWell / UHG AI-ML / SCA / the Omnicare
  CIDO in tier 1. Under bge his top had been register junk (Tebra, People Analytics).
- Bench direction with two real people, marks explaining the order: Premise Health → Charan 0.558
  over Matt 0.546, with Matt's row showing functional_focus:missed + remote:missed. The machine's
  reasons are inspectable.
- Rerank behaved per spec (7 tier-1 pairs, both scores shown, lower tiers byte-identical) — and
  its top pick was the ff:missed People-Analytics role, so the cross-encoder is register-fooled
  too. The three layers (shrink / order / gate) visibly disagreeing in one output is the design
  working, not failing.
- gaps/train refuse by name with exact shortfalls ("need 30 more total (0/30); 5 more positive
  (0/5); 5 more negative (0/5)").
- The sourcing-sweep skill was followed by the sweep agents as written — board-API verification
  (4 of 5 records verified on ATS APIs), per-record verifier bindings in evidence, honest kills
  (4 SE seats found already closed; one excluded on the comp floor at $210k; two LinkedIn-only
  finds dropped as unverifiable on the employer's system). Market fact: ~40 healthcare-data
  boards held exactly 2 live VP-SE seats tonight.

## What didn't — new findings

- **Finding 10 (bug): the rendered verify.py reads the wrong date key.**
  RECORDED_DATE_KEY = 'recorded' — the generator's domain-neutral vocabulary — while every record
  in this repo carries retrieved, the instance contract's load-bearing name since round 2.
  Consequence: record.recorded is always None, so churn is permanently unmeasurable (cadence says
  "no archive yet" over a 4-closure archive) and the staleness report is silently empty. The
  splice machinery prevented copy-drift between implementations and then drifted against the
  contract instead.
- **Finding 11:** gaps.py/train.py raise a raw FileNotFoundError traceback on a missing ledger
  (an empty ledger is handled beautifully). Refusals-by-name should reach the file level.
- **Finding 12: the verifier slot exists but verify.py doesn't use it.** The URL-fetch floor is
  honest (403 → UNVERIFIABLE, never guessed CLOSED) but blind exactly where the board APIs are
  strong: 10-11 of 35 came back UNVERIFIABLE on bot-blocked page fetches while the
  Ashby/Lever/Greenhouse APIs — reachable from this same machine, wired as tagged MCP tools,
  named in the skill's own table — settle them in one call each (6 were settled by hand that way
  tonight, all OPEN, plus Medidata VP PS 404ing on the employer's own page, likely genuinely
  gone).
- **Finding 13: runtime budget for heavy verbs is real.** The full-grid bakeoff cannot finish
  inside the device shell's 180s ceiling on this VM (~100 embeds at 2-3s each), and detached
  processes get reaped between calls. Tonight's decision record is measured over a stratified
  15-of-35 subset, noted inside the record. The rendered calibrate.py's null probe is also the
  domain-neutral placeholder, so its absolute floor numbers aren't comparable with the in-match
  calibrate's register-matched probe — same stat name, different floor, the Finding-8 class
  again.
- **Model whiplash is a documentation gap, not a bug:** HealthVerity fell tier 2 → tier 8 across
  the model change; Kipu (remote, on-preference SE build seat) sits tier 9. Cross-model score
  comparisons are meaningless and the judgment ledger's model-id snapshot already guards the
  data — but the skill's reading rules should say it out loud. Fit still belongs to marks +
  judgment; the ranking shrinks the pool, under every model.

Operator to-do carried through this round, no code: start recording real judgments — the ledger
is still empty, gaps and train are waiting on it, and 30 two-sided judgments unlocks train.
(Ticket 6's board exists to make this happen as a side effect of reading.)

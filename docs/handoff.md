# Handoff — sift-recruiting

**This file is overwritten every session.** One path, so there is never a question of which handoff
is current; `git log docs/handoff.md` has the previous ones. Standing order, 2026-09-16.

---

## 2026-09-16, evening

**Next session's job:** finish **Phase 1** of the live-run plan (generator work in `~/Dev/dmg-sift`),
then continue Phase 2. Everything is committed and pushed; nothing is half-applied.

## Read these first, in this order

| What | Where |
|---|---|
| **The approved plan** — phases, findings, acceptance criteria | `~/.claude/plans/sift-recruiting-live-run-fixes-2026-09-async-elephant.md` |
| **The operator's directive** the plan acts on | `~/Dev/sift-recruiting/sift-recruiting-live-run-fixes-2026-09-16.md` |
| Per-field migration reasoning (4 files) | `~/Dev/sift-recruiting/docs/decisions/2026-09-16-*.md` |
| What the round already shipped | `git log origin/main..contract-dimensions-that-discriminate` |

The directive is tracked at `field-reports/2026-09-16-live-run-directive.md` (operator's call,
2026-09-16), beside the round-3 directive it follows.

## State

- `sift-recruiting` `main` = PR #168 merged. No open branch — start fresh off `main`.
- `dmg-sift` `main` = `3368ba9`. PR #743 merged at `748f6f2`. **`main` has moved since** — re-verify
  render parity before assuming anything.
- Fly: deployed from `main` `d77cc35`, verified as far as possible without the bearer token.
- Corpus: **16 pool / 17 staged / 8 archive**. Judgment ledger: **3 rows** (needs 30).

## Phase 1 — half done, and the unfinished half is actively wrong

1.1 (merge, re-render, redeploy) ✅. **1.2 and 1.3 are not done and are reporting falsehoods now.**

### 1.2 — Workday liveness. `~/Dev/dmg-sift/sift/render/tiny_corpus_artifact/verify.py`

**The measurement that makes the case** (re-run it; it is the whole argument):

```
real Clario posting          -> HTTP 200, 6260 bytes
a posting id invented at random -> HTTP 200, 6258 bytes
a fabricated tenant path     -> HTTP 200, 6234 bytes
```

A URL that has never existed is indistinguishable from a live one. `url_fetch_liveness_check`
(`:377`, `if status == 200` at `:394`) returns OPEN for all three. **5 of 16 pool records verify
through Workday.**

Three fixes, cheapest first (plan §1.2 has the full spec):

- **(a)** `verifier_liveness_check` (`:404`) returns `None` on *any* non-200 (`if status != 200` at
  `:419`), so a **404** — the authoritative endpoint saying the posting is gone — is discarded
  exactly like a 403 or a timeout. Split 404 → CLOSED; everything else → fall through.
- **(b)** Add `method`/`body` to the `verifier` shape so Workday's CXS **list** endpoint (POST + JSON
  body) can be used. Our 5 Workday records carry per-job *detail* routes, against
  `connectors/boards.declaration.json`'s own `liveness_check` rule — **my error from the migration**,
  and a data fix on the practice side.
- **(c)** The canary: before believing a host's 200, fetch one known-bad sibling URL per host per
  run. If that also answers 200, the host is not a liveness oracle → UNVERIFIABLE. Prefer this to a
  hand-maintained list of trusted hosts — same argument as dmg-sift #745.

**AC:** Clario never settles OPEN via `source_url`. Its CXS endpoint currently returns **403**, so the
honest outcome today is UNVERIFIABLE, not CLOSED.

### 1.3 — Churn counts observed closures only

`measured_churn` (`:759`) builds its sample with no filter on `closure_date == retrieved`, so
imported closures count. `MIN_CHURN_SAMPLE` `:132`, `CADENCE_FRACTION_OF_MEDIAN` `:136`,
`suggested_cadence_days` `:797`.

Archive today: **8 closures, 4 imported** (2026-08-28, close date == capture date) **and 4 observed**.
Note the observed count has grown during this round — pointclickcare, unlearn, clover, 9amhealth —
so re-count rather than reusing the plan's "3 observed".

**AC:** the note splits observed from imported, `MIN_CHURN_SAMPLE` applies to observed only, and the
"1 day, large enough to trust as a rate" claim is gone.

### 1.4 — Dated addenda (not rewrites) to `archive/README.md` and
`field-reports/2026-09-15-embedding-bakeoff-full-pool.md`.

## Phase 2 — what landed, what's left

**Landed** (see the four decision records; don't re-derive):
`functional_focus` 31→14 · `seniority` 3→6 values (directive named 3 mislabels, **13 found**) ·
`sector` split into `industry` + `vertical`. `functional_focus` and `vertical` are **declared
dimensions**; `seniority` and `industry` are migrated but deliberately **not declared**.

**The result worth knowing.** With the operator's real preferences recorded, marks and embedding
order now openly disagree — top 3 by cosine all miss `functional_focus`; the roles satisfying every
stated dimension sit at 4, 6, 11, 13. Then the #1 row (9amHealth) closed. Two independent ways of
being wrong about one row, neither visible from the score.

**Left, and `company_stage` is now the front of the queue.** `rank` reports
`stated_weights_ignored: ['company_stage']` — the operator has stated the preference and the records
still carry the OLD vocabulary (`growth` 15, `established` 18, `hypergrowth` 3, `turnaround` 1,
null 4 across 41), so nothing checks it. That is the machine correctly naming an unfinished
migration, not a regression.

Migrating it needs a funding stage per record, sourced or null: `hypergrowth`/`growth` become a real
stage **only where a round is cited**, `established`/`turnaround` carry over. **Apollo is now a
proven source** — one enrich returned `latest_funding_stage`, the full `funding_events` history and
`estimated_num_employees` for 1 credit (see below), which also fills `company_size`.

Then: `company_type`, `first_of_function`; declaring `seniority`/`industry`; §2.3 `pool_shape`
(generator); retiring `sector`, which still marks satisfied on every row.

## Rules this round learned the hard way

1. **Contract vocabulary + records + profile must land in ONE commit.** Once a vocabulary is
   declared, `match.py validate` **refuses** (not warns) any record holding a retired value. Verified
   on a scratch copy.
2. **New top-level record keys must be added to `mcp/state_contract.json`'s pool block in the same
   change**, and to `jd-input-contract.md` — that document requires it of itself, and
   `check_targets.py` enforces it.
3. **Never narrow a query-side value set by inference.** The profile's 26-value `functional_focus`
   was built by enumerating the corpus; migrating it faithfully still matched 16/17. The repair is
   asking the person. (dmg-sift #749 makes this an AC.)
4. **Breadth is free on the sourcing side, expensive on the marking side.** `titles` drive sweeps —
   more is better. `preferences` drive marks — more destroys discrimination.
5. **`relock.py` hashes committed content**, so it cannot see an edit until you commit. Re-stamp only
   what you actually read.
6. Use `tools/field_spread.py` **before** declaring a dimension — it answers "can this field separate
   rows" with no query needed.

## Environment gotchas

- **Python 3.14 breaks everything here** (`onnxruntime` has no 3.14 wheel). Always
  `uv run --python 3.13 --script …`.
- **`dmg-sift` has no buildable venv on this Intel Mac** (`sift[all]` pulls torch + llvmlite, no
  x86_64 macOS wheels). Do **not** run bare `uv run` there — it destroys the venv. Use:
  ```
  uvx --python 3.13 --with-editable . --with pytest --with jsonschema \
      --with psycopg --with pgvector --with qdrant-client pytest tests/render/ -q
  ```
  (dmg-sift #738 will fix this; the ruling is recorded, the work isn't done.)
- Re-render: `SIFT_GENERATOR=/Users/fili/Dev/dmg-sift uv run --python 3.13 --no-project
  --with-editable /Users/fili/Dev/dmg-sift python tools/render_scripts.py [--write]`
- **`sift doctor`'s generator-version row cannot fail** (#739 — `__version__` frozen at `0.1.0` since
  2026-08-06). Check the cycle by hand against both git logs. A green row is not agreement.
- `flyctl` **is** authenticated. Deploy passes `GIT_SHA`/`GIT_BRANCH` explicitly — see `deploy.md` §3.
  The bearer token is not readable; `/health` verification is the operator's.

## Coordination

Another session, **`dmg-sift-6a`**, owns the generator repo (reach it with `SendMessage`; check
`ListAgents` first). It filed **#736–#749** from this round, all carrying our measurements. It does
**not** merge — its operator does. Tell it before opening generator PRs; it has been reviewing ours
closely and has caught two real errors (see below).

## Owed by the operator

**Nothing.** All four answers are in as of 2026-09-16: `functional_focus` "Sales Engineering,
Applied AI" (with `data_science_ml` clipped — he did not say it), `vertical` "Analytics, SaaS",
titles widened, and `company_stage` "Early stage through growth".

**One boundary call to sanity-check, not a blocker.** "Early stage through growth" is recorded as
`pre_seed_seed, series_a, series_b_c`. `late_stage_private` (Series D+, pre-IPO) is deliberately out
— its own name puts it past growth — but it is one value to add if that reads wrong.

## Things I got wrong — don't repeat them

- Recommended spliced constants for `pool_shape` thresholds on the premise that `contract.json`
  carries none. **False** — `max_distance` is a declared contract field. The split is *algorithm
  property → spliced, domain judgment → contract*. Plan is corrected to `contract.json`.
- Told the generator session `_bakeoff_winner` could pick on fused noise. It never reads a fused
  report. Retracted.
- Wrote `22 vp / 6 evp_svp` in a decision record; the migration tool's coverage report said 23/5 and
  was right.

## Suggested skills

- **`mattpocock-skills:diagnose`** — for the Workday liveness work. It is a reproduce → minimise →
  instrument → fix → regression-test loop, and the reproduction already exists (the three-URL byte
  comparison above).
- **`dmg-theseus:theseus-review`** — before filing or acting on any generator ticket. This repo pair
  is canon-governed (`docs/adr/`, `docs/canon/`, convention numbers C1–C15) and the discipline is
  expected. Also `dmg-theseus:theseus-ticket-pass` when creating a ticket.
- **`dmg-code-quality:cq-review`** — before opening the generator PR; the repo ships a code-quality
  standard (50-line functions, docstrings everywhere, `cq-allow:` for reasoned exceptions).
- **`mattpocock-skills:tdd`** — plan §1.2's ACs are already written as assertions; the canary and the
  404 split both want the test first.

Do **not** reach for `/loop`, workflows, or subagent fan-out. This work is sequential and the
expensive mistakes have all come from acting before measuring.

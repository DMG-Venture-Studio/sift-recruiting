# `coverage` — two readings, one defect, and why the run reports both ledgers

§11's condition 5 asks for `coverage_report` to emit **a different reading** for the IC
(`HEALTHY` or `SOURCE_EXHAUSTED`) and for the over-market executive (`THIN_MARKET` or
`NOTHING_POSTED`), and for the `coverage` skill to state the move. Both ledgers below were read
through the **served** `coverage_report` tool with `RECRUITING_BENCH_DIR=profiles/fixtures`, so each
candidate's `window_days` and `expected_thickness` came off their own `search_plan.coverage` and
were never supplied by hand.

## Reading A — this run's own ledger (`sourcing.jsonl`, 16 rows, one sweep)

`05a-coverage-real-ledger.json`.

| candidate | expected | found | verdict | reading | the `coverage` skill's move |
|---|---|---|---|---|---|
| `priya-backend-ic` | 8 in 30d | 1 | THINNER | **THIN_MARKET** | confirm the plan's `expected_thickness`, raise the weight of `hiring-triggers` and `candidate-marketing` for this candidate |
| `dana-enterprise-cio` | 1 in 30d | 1 | AS_EXPECTED_OR_THICKER | **HEALTHY** | keep sweeping — this is finding what was expected |
| `morgan-over-market-exec` | 1 in 30d | 1 | AS_EXPECTED_OR_THICKER | **HEALTHY** | keep sweeping — this is finding what was expected |

**The readings do differ, and they differ the wrong way round — which is the finding.** §11 expects
the IC to read healthy-or-exhausted and the over-market executive to read thin-or-nothing. On this
week's real rows it is inverted, and both halves of the inversion are honest about different things:

- **priya's `THIN_MARKET` is true.** Her plan expects 8 new records in 30 days; one week of the
  three boards this practice can reach produced 1. The move is the right one.
- **dana's and morgan's `HEALTHY` is an artefact, not a market fact.** The single new-to-pool record
  in the window is `betterhelp--full-stack-software-engineer` — a Laravel backend seat. It sits on
  the `greenhouse`/`betterhelpcom` row, whose `scope` names **all three** candidates, because one
  board read genuinely served all three plans. Coverage then credits that new record to every
  candidate in the row's scope, so an executive whose expected thickness is 1 reads `HEALTHY` off an
  engineering req they could never take. **A shared board read cannot say which candidate its
  new record was new *for*, and the nine-key row has nowhere to say it.** Filed as a finding for the
  orchestrator; not fixed from a lane.

`NOTHING_POSTED` was unreachable here for a second, independent reason worth recording: the
factory's own threshold line, carried in every payload, is *"a trend needs 2+ sweeps"* and
*"zero = no new records across 2+ sweeps"*. One sweep can never produce `SOURCE_EXHAUSTED` or
`NOTHING_POSTED`, whatever it finds.

## Reading B — the `coverage` skill's own shipped example ledger

`skills/coverage/assets/example-sourcing.jsonl` is shipped **for exactly this pair**, is scoped to
`priya-backend-ic` and `morgan-over-market-exec` by name, and carries two sweeps so a trend exists.
Read with `RECRUITING_SOURCING_LEDGER` pointed at it. `05b-coverage-example-ledger.json`.

| candidate | expected | found | verdict | slice | yield | trend | reading | the `coverage` skill's move |
|---|---|---|---|---|---|---|---|---|
| `priya-backend-ic` | 8 in 30d | 9 | AS_EXPECTED_OR_THICKER | `greenhouse`, 2 sweeps, 40 returned, 9 new | 0.225 | COLLAPSING | **SOURCE_EXHAUSTED** | **widen to `company-discovery` for this stack, add boards** |
| `morgan-over-market-exec` | 1 in 30d | 0 | THINNER | `apollo-people-search`, 2 sweeps, 11 returned, 0 new | 0.0 | ZERO | **NOTHING_POSTED** | **say so to the recruiter plainly, propose the marketing motion** |

**This is the pair condition 5 names**, exactly — and it is a shipped example rather than measured
market data. It is reported as such and was never merged into `sourcing.jsonl`.

## The drop-heavy signal, and a divergence worth knowing about

`05c-coverage-whole-practice-drop-heavy.txt` — the whole-practice read through the `coverage`
skill's own `scripts/read_coverage.py`. Three slices carry `[drop-heavy]`:

- `globenewswire/financing` — dropped **7/18** (0.39)
- `prn/vc` — dropped **12/20** (0.60)
- `planted-fixture` — dropped 1/1, which is the planted diversion and not a market fact

**The move for a drop-heavy feed is not a coverage move.** It names a capture-quality problem — the
feed's declared kind is wrong often enough that reading against it drops a real share of what it
returns — and the move is to narrow that feed's kind claim in
`skills/hiring-triggers/references/source-rules.md`. It is explicitly **not** `SOURCE_EXHAUSTED`,
which would send the practice to widen sourcing for a problem widening cannot fix.

**The served `coverage_report` does not carry that signal.** `read_coverage.py` reports `excluded`,
`dropped_share` and `drop_heavy` per slice — the `coverage` SKILL documents all three, and
`search-init` re-plans from the JSON form — and the served payload in `05a` carries none of them. A
consuming agent holding only the served tool cannot see that two of this week's feeds are dropping
between a third and two thirds of what they return. Filed as a finding for the orchestrator.

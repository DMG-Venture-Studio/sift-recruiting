# Artifacts — the §11 acceptance run, 2026-09-08

The report is the file beside this directory: `../2026-09-08-v2-acceptance.md`. Everything here is
what one of its seven conditions names. Documentation, not a merge gate.

**The run's working files were reset on 2026-09-08 (#117), and this report is their record.** The
three fixture profiles, the six targets, sixteen sourcing rows and five judgment rows are gone
from the practice's own tree so that a fresh run starts on nothing rather than on the evidence of
the last one; what they held is in the artifacts below and in the report itself, which is why the
reset duplicates nothing. Two paths named in these artifacts therefore no longer exist —
`profiles/fixtures/` and this directory's own `planted-agency-diversion/` — and every command
transcript that names them is a record of what was run on the day, not an instruction to re-run.

| file | what it is | condition |
|---|---|---|
| `01-search-init-derive.txt` | `plan.py derive --profiles profiles/fixtures --dry-run --force` — three plans, their thicknesses, how each was arrived at, and the two gaps named | 1 |
| `02-search-init-sweep.txt` | `plan.py sweep --profiles profiles/fixtures --dry-run` — the five motions per candidate in the lifecycle's order, with the block each is handed | 1 |
| `03-hiring-triggers.md` | the capture / understand / QA / write record: nine feeds, every drop named, both confirmation attempts on both companies | 2 |
| `capture/newswire_fetch-2026-09-08.json` | the `newswire_fetch` response verbatim. **Unrecoverable**: the feeds carry a rolling ~20-item window, so this run is gone from the capture surface within days | 2 |
| `capture/edgar_search-2026-09-08.json` | the `edgar_search` calls — the `form_d` window and daily calls by count, and the 50 `officer_change` events in full | 2 |
| `capture/edgar-form-d-events.json` | full event bodies for every `form_d` call — the window call and the five daily ones. Committed on the theseus re-pass so the correction it produced is checkable in one file rather than cited beyond what the other captures carry | 2 |
| `capture/edgar-form-d-sample-filers.json` | the 400 Form D filer names sampled day by day. **BrightPlan Group, Inc. is in it** — this file is what falsified the run's original claim that `edgar_search` could not confirm the company, in the theseus re-pass on PR #100 | 2 |
| `capture/brightplan-form-d-…fields.json` | the confirming Form D's own fields. The raw `primary_doc.xml` is deliberately **not** committed — it carries the issuer's telephone number in its address block, and `08` scans everything this run wrote against §11's contact-shape floor | 2 |
| `capture/board-reads-2026-09-08.json` | the two `list_board_openings` responses in full, JD content included — the board state on the day, which the boards themselves will not preserve | 2, 4 |
| `04-posted-demand.md` | the sweep record: slot resolution and the missing rung, thirty postings read, the one that graduated, and the planted diversion | 4 |
| `pool-record--betterhelp--full-stack-software-engineer.json` | the one new pool record, committed here because `pool/` was gitignored on the day (it is tracked since #118, 2026-09-08; this copy stays as the run's artifact and was not moved into an empty pool a fresh run is meant to start from) | 4 |
| ~~`planted-agency-diversion/`~~ | **removed 2026-09-08 (#117)** — the planted agency posting, the target the diversion wrote, and the checker run against it. A fabricated company with a target file is not something a fresh run should find in this tree, however loudly its README said so. `04-posted-demand.md` is the surviving record of the diversion, including the checker's `clean` output verbatim | 4 |
| `05-coverage.md` | both readings, the scope-credit defect, and the drop-heavy signal the served tool does not carry | 5 |
| `05a-coverage-real-ledger.json` | served `coverage_report`, all three fixtures, this run's own ledger | 5 |
| `05b-coverage-example-ledger.json` | served `coverage_report` against the `coverage` skill's shipped example ledger — the pair §11 names | 5 |
| `05c-coverage-whole-practice-drop-heavy.txt` | `read_coverage.py`, whole practice, where the drop-heavy flags appear | 5 |
| `06a-so-what-fence.txt` | `pairs.py` for all three fixtures — which targets may be shown, which are refused by name, which branch serves which category | 6 |
| `06b-so-what-cards.md` | the three cards | 6 |
| `06c-match_roles-trace-3c63fc3d0e423418.json` | the ranking behind card 1, with its trace id, spread and warnings | 6, 7 |
| `07-ledger-and-verify.md` | the three judgment rows, the sixteen sourcing rows, and why `verify.py` does not report a decay date | 7 |
| `07a-make_judgment-row.json` | the served `make_judgment` response verbatim — the row this repository appended and committed | 7 |
| `07b-verify-decay.txt` | `verify.py verify --pool targets --json`, the run that shows no decay section exists | 7 |
| `07c-render-drift.txt` | `tools/render_scripts.py` in the generator's own environment: four rendered scripts drifted, `verify.py` among them. This is why condition 7 fails on a stale render rather than a missing feature | 7 |
| `08-contact-shape-scan.py` | the scan itself, committed so the one does-NOT-count row backed by a number can be re-run rather than trusted. It takes its patterns from `tools/check_targets.py` rather than copying them — through its own crossing since 2026-09-08, because the adapter it shared with `check_planted.py` went with that file and one artifact cannot share one | the does-NOT-count list |
| `08-contact-shape-scan.txt` | §11's contact-shape floor run over everything this run wrote: 39 files, 0 hits | the does-NOT-count list |
| `mcpcall.py` | the direct stdio JSON-RPC client every served call above went through — one process, N `tools/call`, JSON out | all |

## How the served calls above were made — a record, not an instruction

Every served response in this directory came from one line of this shape, on 2026-09-08:

```
REPO="$PWD" RECRUITING_BENCH_DIR=profiles/fixtures \
  python3 field-reports/2026-09-08-v2-acceptance/mcpcall.py coverage_report '{"candidate_id":"priya-backend-ic"}'
```

`$SIFT_RECRUITING_CONTACT` had to be set for `edgar_search` and `newswire_fetch`; without it all
three capture tools refuse by name.

**Read that as what was run, not as the way to call this server.** `mcpcall.py` lives in a tree
`tools/relock.py` does not hash and no staleness window covers, and its own commands above still
record the day this run happened. Since #107 it no longer pins a `protocolVersion` claim either —
it records whatever `mcp/server.py` answers with, live, each time it runs. The second run that
needs a client is the one that moves it to `tools/`.

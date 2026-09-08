# The ledgers, and the one clause of condition 7 that does not hold

## `judgments.jsonl` — three rows written this run

Every act this run took is a row, and every row was written the day it happened. The ledger had two
rows before (the #23 `so-what` run); it has five now.

| candidate | role side | judgment | note opens | how it was written |
|---|---|---|---|---|
| `priya-backend-ic` | `betterhelp--full-stack-software-engineer` — the **`pool_id`**, because the posting graduated into `pool/` this run | `floated` | `draft:` | **`make_judgment` (served)**, then appended by hand to `judgments.jsonl` |
| `morgan-over-market-exec` | `brightplan` — the target id, because the pair judged is (candidate, target) and there is no seat at that company | `floated` | `draft:` | `record.py record --unlisted` |
| `dana-enterprise-cio` | `brightplan` — same reason | `passed` | `draft: NOT WRITTEN` | `record.py record --unlisted` |

**The first row is two-sided, and that is new.** `make_judgment` validated the pair against trace
`3c63fc3d0e423418` — the ranking `match_roles` actually produced — and read the machine side out of
it rather than ranking again: model `all-MiniLM-L6-v2`, rank 1, `ranked_from` 1, score 0.3237, tier
1, and both preference marks (`remote_posture` **satisfied** as a `must`, `sector`
**cannot_check**). `unlisted` is not a thing a caller states there: a pair in a trace always has a
machine side. The tool **wrote nothing** — it returned the row with `append_to: judgments.jsonl`,
`scope: candidate:priya-backend-ic`, `binding: local` and `ranked_at: 2026-09-08T17:14:01+00:00`,
and this run appended it and is committing it. `07a-make_judgment-row.json` is the response verbatim.

**The other two are `--unlisted`, and honestly so.** There is no pool record for either pair — both
are (candidate, target) — so the machine has **no** opinion, and the row records that rather than
implying one. `record.py` said so itself on both writes: *"this row carries no machine side, so gaps
and train refuse the whole ledger until it is re-recorded or removed."*

**No `reveal:` row and no `float:` row exist, and that absence is the proof.** `record.py`'s
judgment vocabulary is closed at four words and none of them is "revealed" or "drafted", so the note
is what tells the acts apart — and no note in this ledger opens with `reveal:`. Nothing was
revealed, because no Apollo call was made at all.

**The third row is a `passed`, and it is the ledger doing its real job.** The (dana, BrightPlan)
pair fails her one `must` and no draft was written; recording the pass is what stops it being
re-surfaced as a new idea next sweep.

## `sourcing.jsonl` — nine rows, through the rendered writer

Every query this run ran is one row, exactly nine keys, appended through
`skills/recruiting-support/scripts/coverage.py record`, which validates before it writes. **That
verb is rendered into this repository now**, so nothing was appended by hand — both
`posted-demand/references/agency-domains.md` and `coverage/SKILL.md` still say it is not rendered
yet, and both are stale (filed as a finding).

**Sixteen rows**: eleven `hiring-triggers` (one per feed `newswire_fetch` read, plus one per
`edgar_search` query), four `posted-demand`, one `company-discovery`. Seven of the nine feed rows
carry `excluded: 0` meaning *nothing was dropped because nothing was read* rather than *nothing was
droppable* — `03-hiring-triggers.md` says which two were read item by item and why the distinction
is stated rather than left in the number.

## Condition 7's last clause — **`verify.py` does not report a decay date**

`07b-verify-decay.txt` is the run, over `targets/`:

```
"checked": 6, "open": 0, "closed_and_archived": 0, "unverifiable": 6,
"stale_after_days": 60, "stale_records": [],
"closing_soon_within_days": 14, "closing_soon": [],
"churn": null, "suggested_cadence_days": 30
```

Every target comes back `UNVERIFIABLE` with *"record has no source_url to fetch"*, and **there is no
decay section at all**. `grep -c decays skills/recruiting-support/scripts/verify.py` is **0**: the
rendered script in this repository is the #412 render — liveness, archiving, staleness on
`retrieved`, closing-soon on `closes`, cadence — and it reads pool records.

**But the reader exists, and this repository carries a stale render of it.** `decays` appears
sixteen times in the generator's own `sift/render/tiny_corpus_artifact/verify.py` — a
`DECAYS_DATE_KEY` constant, a parsed `decays` field on its record type, and a decaying-soon report —
every one cited to **#509**, the same ticket `target-contract.md` cites when it says *"The merged
`verify.py` reads this key by name"*. The contract is right about the tool and wrong about this copy
of it.

**`tools/render_scripts.py` says so, and it is the gate this run could not read at first.** Run bare
it refuses for want of `$SIFT_GENERATOR`; run in the generator's own environment it exits 2:

```
$ SIFT_GENERATOR=~/Documents/fili/sift uv run --project ~/Documents/fili/sift --no-sync \
      python tools/render_scripts.py
4 script(s) differ from what the generator emits: board.py, float.py, match.py, verify.py.
Re-render with --write; never hand-edit them.
```

Four drifted (`board.py`, `float.py`, `match.py`, `verify.py`) against six clean; the full output is
`07c-render-drift.txt`.

**This branch changed no file under `skills/`** — `git diff origin/main...HEAD -- skills/` is empty
— so all four predate it.

So condition 7's third clause fails on a **stale render, not a missing feature**, which is a
different repair and a different ticket. Whether `render_scripts.py --write` closes it is one
command and one re-run of `07b`; it writes `skills/*/scripts/`, outside this ticket's declared
footprint, so it is not run here.

**Two things in this repository do report a target's decay date, and neither is `verify.py`:**

- `tools/check_targets.py` recomputes `decays` from each event's date plus its row's window and reds
  on a mismatch — it checked all six targets clean this run, including
  `brightplan` at **2027-03-02** and `brainchild-bio` at **2027-03-07**.
- `skills/so-what/scripts/pairs.py` reads and prints it per target, and acts on it —
  `06a-so-what-fence.txt` carries `decays 2027-03-02 (175d away)` for BrightPlan,
  `decays 2027-03-01 (174d away)` for HiddenLayer, `decays 2027-02-23 (168d away)` for Netcapital,
  and `decays null — nothing expires this target and a human has to look` for BetterHelp.

So the *fact* condition 7 wants is on file and is acted upon; the *reader it names* does not exist
here. Reported as not met rather than substituted.

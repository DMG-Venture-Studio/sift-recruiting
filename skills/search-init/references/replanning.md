# Re-planning from a reading

```
uv run --script skills/coverage/scripts/read_coverage.py report \
    --ledger sourcing.jsonl --profile profiles/<id>.json --json > /tmp/<id>-coverage.json
uv run --script skills/search-init/scripts/plan.py replan \
    --profile profiles/<id>.json --coverage-json /tmp/<id>-coverage.json
```

Which reading widens which blocks is `replan-moves.md` — this skill's own judgment, and
the one place it lives. The reading→*sentence* stays `../../coverage/SKILL.md`'s table and is printed
from that skill's own JSON rather than restated here (convention C12: `skills/coverage` runs a
30-day window and this skill 90, so a copy here would outlive the original by two months).

In short: `SOURCE_EXHAUSTED` widens where companies come from; `THIN_MARKET` widens the trigger
kinds and the buyer classes; `NOTHING_POSTED` **rewrites nothing** and says so plainly, naming
`candidate-marketing`; `HEALTHY` changes nothing. A reading that file does not name **refuses** —
an empty cell there is a decision, and a reading nobody wrote a move for is two skills disagreeing,
which must not read as the same thing. A `drop-heavy` feed is not a reading and never
re-plans — its move belongs to `../../hiring-triggers/references/source-rules.md`. Every rewrite stamps
a fresh `written`; a run that changes nothing does not, so a plan never looks freshly derived when
nothing was decided.

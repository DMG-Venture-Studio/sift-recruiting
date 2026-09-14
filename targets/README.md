# `targets/` — the companies this practice believes are hiring

One company, one JSON file named `<company-slug>.json`. **The contract is
`../skills/hiring-triggers/references/target-contract.md`**, and
`../tools/check_targets.py` is the mechanical half of it — run it (or `tools/relock.py`, which
runs it) before committing.

**Three motions write this directory and no served tool does** — `hiring-triggers`,
`company-discovery` and `candidate-marketing`, through the filesystem. `state://contract` declares
`targets/` as yours; no served tool reads it at all (`surfaces.targets` is deliberately
undeclared), and none writes here either (owner's ruling, 2026-09-07).

It is empty as of 2026-09-08: the acceptance run's six targets were removed with the rest of that
run's working files (#117), and `../field-reports/2026-09-08-v2-acceptance/` is their record.

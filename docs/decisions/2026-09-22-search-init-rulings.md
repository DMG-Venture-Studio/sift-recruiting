# `search-init`: the rulings its body used to narrate

**Date:** 2026-09-22 (moved out of `skills/search-init/SKILL.md` for the §10.1 budget; each
ruling keeps its own date)

- **The skill starts after elicitation and runs no motion** — spec §4.1; built 2026-09-08 (#24,
  wave 4) as the last of the wave because it orchestrates the other six (§12). The open question
  whether the categories-to-parameters derivation is prose or a script was ruled `scripts/plan.py`
  on the owner's bundled-script rule: a five-block table lookup done by hand produces a plausible
  wrong plan rather than an error.
- **The worked example.** A fixture candidate elicited 2026-08-30 as `ic` with a Laravel stack and
  no plan: every downstream motion refused her by name until `derive` wrote visibility `posted`,
  thickness `thick`, buyers `ta_team`/`hiring_manager`, her titles and `boards: all`, five trigger
  kinds, her stack and three headcount bands, and a 30-day window against an expected thickness of
  8. Three sweeps later `coverage` read `SOURCE_EXHAUSTED` on greenhouse and `replan` widened where
  companies come from. The acceptance run's synthetic fixtures were reset 2026-09-08.
- **Why the category refusal is a feature.** A CIO with three PE portfolio roles may be exactly the
  person done with PE; a VP title may be running a function the size of someone else's division.
  Inferring a category from either is the elicitation playbook's named mistake.
- **`plan_invalid` on missing `titles`** — `candidate-profile-contract.md` did not always declare
  the field; #93/#94 fixed that, which is why the remedy is elicitation and not a contract change.
- **Lanes (ruled 2026-09-11, #153).** A generalist's plan carries more than one function: the live
  candidate's titles span data/analytics leadership and sales-engineering leadership, and a plan
  that read them as one window let the first sweep's luck narrow him to whichever market it
  happened to fill. `derive_lanes` in `scripts/derive.py` proposes one lane per title cluster; the
  agent judges each; downstream reads only `kept`. A one-lane plan with its lane kept behaves
  exactly as a one-lane practice always had.

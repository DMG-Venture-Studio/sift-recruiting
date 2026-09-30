# What to sweep — read from each profile's `search_plan`

**A board slug is never guessed.** It comes from the employer's own careers page: the apply link
on it names the ATS host (Greenhouse, Ashby, Lever, Workday — `SKILL.md`'s board table and
`connectors/boards.declaration.json` have the four endpoint shapes) and the slug is the path
segment after it, e.g. `job-boards.greenhouse.io/strivehealth` names board `greenhouse`, slug
`strivehealth`. A 404 from any of them is far more often a guessed slug than the board being
down — re-hunt the careers page and name this file, rather than retrying the same slug.

Titles and boards are no longer a hand-kept section in this file — they come from each profile's
own `search_plan.posted_demand` (`../../recruiting-support/references/candidate-profile-contract.md`),
derived by `search-init` from the candidate's category and elicited preferences:

```json
"search_plan": {"posted_demand": {"titles": ["CIO", "Chief Information Officer", "SVP Technology"], "boards": "all"}}
```

- **Read every profile the sweep is being run for** (`profiles/*.json` when the operator means the
  whole bench; the named candidate's file when the sweep is for one person) and pull its
  `search_plan.posted_demand` block. `titles` is the query vocabulary; `boards` is either `"all"`
  (no board restriction — hunt broadly) or a stated list to restrict to.
- **A profile carrying `search_plan.lanes` (#153) is swept per `kept` lane, not once from the
  top-level `posted_demand` block.** Read each kept lane's own `titles`/`boards`, run the sweep for
  it, and write `sourcing.jsonl`'s `scope` as `["<candidate>/<lane id>"]` — even for a profile with
  exactly one kept lane, whose `titles`/`boards` are the same as the plan's top-level block: the
  `/<lane id>` suffix is what lets `coverage_report` read that lane's own reading at all
  (`sourcing-jsonl.md`). A `proposed` lane refuses this sweep by name, pointing at search-init's
  judge step.
- **A profile with no `search_plan` refuses this sweep by name.** Say exactly what is missing and
  point the operator at `search-init` (#24) to derive one — do not invent titles or boards from the
  profile's `market` or from this skill's own judgment. `search-init` is what turns a category and
  elicited preferences into a plan; this skill only reads one.
- **A `search_plan.written` date that predates the profile's `elicited` date is stale**, per the
  same contract — the plan was derived from answers that have since changed. Say so and refuse the
  same way, pointing at `search-init` to re-derive it, rather than sweeping on a plan that no longer
  reflects what the candidate said.
- **Sweeping for more than one profile at once unions their titles into one board fetch**, but the
  ledger still gets **one `sourcing.jsonl` row per candidate it served**, each scoped to that one
  candidate id and stating only what matched *their own* titles or key terms (`sourcing-jsonl.md`,
  #105) — never one row whose `scope` lists several ids and whose counts get credited to every one
  of them, even the ones a returned record does not fit.
- **A board read also matches on the plan's term-shaped discovery keys**, not titles alone: a
  posting whose title matches none of `posted_demand.titles` still counts if its body names one of
  the terms behind a `stack` or `enterprise_system` key (case-insensitive substring; an absent term
  matches nothing extra; match it in your own script, not one fetch per posting —
  `board-endpoints.md`). BetterHelp's *Full Stack Software Engineer* named "Laravel (PHP)" in its
  body and nothing in its title — a title-only sweep misses it. **A `segment` or `ownership` key
  does not feed this match**, ruled 2026-09-18 with the key's generalization: those name a market or
  an owner, not words a posting body says, and matching on them would pass every posting at a
  healthcare company. They widen the *company* list, which is `company-discovery`'s job, not this
  one's. Record which vocabulary matched, not a blended string: `sourcing.jsonl`'s `query` value is
  `title:<the title>` for a title match or `<kind>:<the term>` for a key match (`sourcing-jsonl.md`).

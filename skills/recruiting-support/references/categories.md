# The four categories

A **category** is which kind of talent a candidate is, in this domain. It is **elicited, never read
off a resume** (the playbook's category step), and it is **multi-valued** — a CIO who elicits as
open to a founder-adjacent growth-stage seat carries `["executive", "over_market_executive"]` and
gets both configurations.

A category does **not** choose which motions run. Every motion runs for every candidate. The
category configures *what each motion asks* and *what counts as confirmation* — a PE press release
can need an engineer, a functional leader and an executive off the same bench. What a category
carries is three properties and one set of default per-motion parameters, and that is this file.

This is the enum the matching contract validates `category` against (`contract.json`,
`query_fields.category`). Change a value here and you change it there; nothing else in the
repository may spell a fifth one.

## The table

Read a cell as the default `search_plan` block for that (category, motion). `search-init` starts
from this row and overrides from the candidate's own elicited answers — the row is where a plan
begins, never where it has to end.

| category | demand visibility | market thickness | buyer | posted-demand | hiring-triggers | company-discovery | candidate-marketing | coverage |
|---|---|---|---|---|---|---|---|---|
| **`ic`** — a working individual contributor whose value is a named stack; the seat is posted because the team is already sure it wants one | `posted` | `thick` | `ta_team`, `hiring_manager` | `titles`: the stack plus its level, from the profile · `boards`: `all` | `kinds`: `growth_round`, `expansion`, `erp_or_transformation_program`, `partnership`, `agency_posting` · `sectors`: from the profile, else unset | `keys`: `stack` · `stack`: **required**, from the profile · `stage`: `growth`, `hypergrowth`, `established` · `headcount`: `50,200`, `200,1000`, `1000,5000` | `buyers`: `hiring_managers` · `comp_structure`: null | `window_days`: 30 · `expected_thickness`: 8 |
| **`functional_leader`** — first-time-to-seasoned VP/Head running one function; posted about half the time, implied the rest | `posted`, `trigger_inferred` | `moderate` | `hiring_manager`, `ta_team` | `titles`: the function at VP/Head/Director · `boards`: `all` | `kinds`: `growth_round`, `pe_platform`, `pe_add_on`, `new_ceo`, `carve_out`, `erp_or_transformation_program`, `expansion`, `agency_posting` · `sectors`: from the profile | `keys`: `segment`, `enterprise_system` · `stack`: null · `stage`: `growth`, `hypergrowth` · `headcount`: `200,1000`, `1000,5000` | `buyers`: `hiring_managers`, `ta_teams` · `comp_structure`: null | `window_days`: 30 · `expected_thickness`: 3 |
| **`executive`** — C-suite and EVP/SVP; the seat is usually filled from a network before anything is posted | `trigger_inferred`, `posted` | `thin` | `ceo_board` | `titles`: the C-title and its SVP/EVP variants · `boards`: `all` | `kinds`: `new_ceo`, `exec_departure`, `interim_in_seat`, `pe_platform`, `carve_out`, `ipo_prep`, `post_incident`, `growth_round` · `sectors`: from the profile | `keys`: `segment`, `enterprise_system` · `stack`: null · `stage`: `growth`, `hypergrowth`, `established`, `turnaround` · `headcount`: `200,1000`, `1000,5000`, `5000,10000` | `buyers`: `post_round_ceos`, `carve_out_boards`, `retained_search_firms` · `comp_structure`: `cash_floor_stated` | `window_days`: 30 · `expected_thickness`: 1 |
| **`over_market_executive`** — the candidate's current package exceeds what any posted role in the market will state; demand for them has to be created | `candidate_created` | `thin` | `investor`, `ceo_board` | `titles`: the C-title only · `boards`: `all` — and see the note below on why this motion is still run | `kinds`: `pe_platform`, `carve_out`, `growth_round`, `ipo_prep`, `new_ceo` · `sectors`: from the profile | `keys`: `ownership`, `segment` · `stack`: null · `stage`: `growth`, `hypergrowth`, `turnaround` · `headcount`: `1000,5000`, `5000,10000`, `10000,50000` | `buyers`: `pe_operating_partners`, `portfolio_talent_teams`, `vc_talent_partners`, `post_round_ceos`, `carve_out_boards`, `retained_search_firms` · `comp_structure`: `cash_floor_stated`, `equity_appetite_stated` | `window_days`: 30 · `expected_thickness`: 1 |

**Why `posted-demand` still runs for an `over_market_executive`.** Because the near-zero it returns
is the finding, not a wasted sweep. A motion skipped produces no rows, and no rows is
indistinguishable from a market nobody looked at; a motion run produces `NOTHING_POSTED` against a
stated expectation, which is a sentence you can show the candidate. Same reason
`candidate-marketing` runs for an `ic`: its buyer list is short and local (the hiring manager at a
key-matched discovery target), and running it is what makes "nobody is posting, and here is who
to approach anyway" a result rather than an assumption.

## The three properties, and their closed vocabularies

These are the values `search_plan` may carry for the three properties; `contract.json` declares
them under `query_fields.search_plan.shape`.

| property | values | what it decides |
|---|---|---|
| `demand_visibility` (list) | `posted` · `trigger_inferred` · `candidate_created` | How the seat becomes knowable at all — a JD on a board, an event that implies a seat, or nothing until a buyer is shown the person. |
| `market_thickness` (one value) | `thick` · `moderate` · `thin` | How many concurrent seats plausibly exist this quarter. Read together with yield, never alone — see below. |
| `buyer` (list) | `ta_team` · `hiring_manager` · `ceo_board` · `investor` | Who actually decides. It is what makes `so-what`'s "the likely right person" a lookup rather than a guess. |

`buyer` above is the *property* — who decides for this kind of talent. `candidate_marketing.buyers`
is a different and longer list: who you actually approach in the supply-led motion. Its vocabulary
is `pe_operating_partners`, `portfolio_talent_teams`, `vc_talent_partners`, `post_round_ceos`,
`carve_out_boards`, `retained_search_firms`, `hiring_managers`, `ta_teams`. The two agree by
construction — a candidate whose `buyer` is `investor` has sponsor-side entries in `buyers` — but
they are not the same field and a plan states both.

`hiring_triggers.kinds` draws on the event kinds ruled in
`skills/hiring-triggers/references/source-rules.md`; a kind in a plan with no row in that file is
captured `unruled` and surfaced, never interpreted.

`company_discovery.headcount` bands are written `"<min>,<max>"` and the edges above are **this
practice's**, chosen for the size of company each category actually gets hired into. the connector's
`organization_num_employees_ranges` takes its own band edges, so the discovery motion snaps these to
whichever bands that filter accepts and says which it used. The 2026-09-03 verify-first run
confirmed people-search is free and returns the employer set; it did not enumerate the ranges —
confirm them on the first live call rather than assuming these strings pass through.

## Market thickness is a word here and a number to `coverage.py`

The rendered `coverage.py report --expected-thickness` takes **a count, not a word** — how many
distinct records this bench expects the window to turn up. The generator refuses to map the one to
the other, on purpose: how many seats "thin" is in thirty days is this practice's judgment and it
has no basis for one. So the map is here — and, on purpose, **not** the only place the count
appears: each row's own `coverage` cell above restates the same number, and `search-init`'s reader
(`categories.py`) cross-checks the two rather than silently preferring one, refusing by name the
moment an edit moves one count and not the other.

| `market_thickness` | `expected_thickness` (distinct new-to-pool records per 30-day window) |
|---|---|
| `thick` | 8 |
| `moderate` | 3 |
| `thin` | 1 |

These three numbers are a **stated expectation, not a measurement** — that is exactly what
`expected_thickness` is, the bench's own declaration of what it should find. They start as this
practice's judgment and should be re-set from `sourcing.jsonl` once three windows of history exist:
a `thin` market that reliably turns up four seats was never thin, and the reading has been lying in
the candidate's favour ever since.

One is the floor and not a shrug: `coverage_report` refuses an `expected_thickness` below 1, and a
bench that expects to find nothing has no coverage to read.

## How a category is written onto a profile

- Written **only** by the playbook's category step, with `answer_literal` in `elicitation_notes`
  like every other elicited value. A category inferred from a title is the exact mistake the
  elicited-not-inferred rule exists to stop — the person with three PE portfolio roles may be
  precisely the person done with PE, and the person with a VP title may be running a function the
  size of someone else's division.
- Multi-valued, and both values get their full configuration. Two categories mean a plan whose
  `demand_visibility` and `buyer` lists are the union and whose per-motion parameters are the
  broader of the two rows; `market_thickness` takes the **thinner** of them, because the sweep that
  will disappoint is the one to set expectations against.
- Outside this enum is a refusal by name: `search-init` names the four values and this file, and
  writes no plan.

## What a category is not

It is not a seniority band (`seniority` is a JD structured field and stays one), not a market
(`market` is the candidate's own framing and drives the sweep's segments), and not a filter. Nothing
is excluded from a ranking for being the wrong category; the category configures what the motions
ask, and the ranking still ranks everything it is handed.

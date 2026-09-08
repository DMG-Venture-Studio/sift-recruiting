# A coverage reading, turned into a re-planned `search_plan`

`skills/coverage` reads `sourcing.jsonl` and names one of four readings per (motion, source) slice,
and states the move in words. It writes nothing, and says so in its own non-goal: *"`search-init` is
what turns a reading into a re-planned `search_plan`; this skill only reports."* This file is that
turn — the one place that says which **blocks of the plan** each reading widens.

**What this file does not carry.** The reading → move *sentence* is `../../coverage/SKILL.md`'s
table and stays there; `read_coverage.py report --json` already emits it per slice as `move`, and
`plan.py replan` prints that string rather than restating it (convention C12: a citation across
skill directories states the edge and never copies across it — `skills/coverage` is a 30-day window
and this skill is 90, so a copy here would be guaranteed to outlive the original by two months).
What is this skill's own judgment, and therefore lives here, is the *mapping to plan blocks*.

## The table

| reading | blocks widened | why these |
|---|---|---|
| `HEALTHY` | — | As expected or thicker with yield holding. Nothing to re-plan; a rewrite here would churn `written` and make every plan look freshly derived when nothing was decided. |
| `SOURCE_EXHAUSTED` | `company_discovery.stage` · `company_discovery.headcount` · `posted_demand.boards` | The seats exist and the boards have stopped turning them up, so the move is to widen where companies come from rather than what is asked of them — the stack keeps its own value, because whose stack it is was elicited and is not this file's to widen. |
| `THIN_MARKET` | `hiring_triggers.kinds` · `candidate_marketing.buyers` | Thinner than expected but not zero: the posted surface is not where this seat lives. Widening the event kinds and the buyer classes is what "raise the weight of hiring-triggers and candidate-marketing" is, stated as plan values rather than as a feeling. |
| `NOTHING_POSTED` | — | **Deliberately no rewrite.** The move is a sentence to the recruiter and the marketing motion, not a wider query: nothing was posted, so widening the posted surface asks a larger version of a question that already returned zero. `plan.py replan` prints the reading, prints `coverage`'s own move, names `candidate-marketing`, and leaves the plan alone. |

`AC-3` names `SOURCE_EXHAUSTED` and `THIN_MARKET` as the two readings that rewrite a plan, and the
two blank cells above are why the other two do not.

## What widening means, mechanically

**The union across every row of `categories.md`'s table.** The table is the whole declared
vocabulary for these blocks; widening past your own row means taking in what the other rows allow,
and there is nothing beyond it.

Not "one step down the table", which was the first shape and is wrong: the rows are ordered by
seniority, not by breadth. An `ic`'s `company_discovery.stage` is already wider than a
`functional_leader`'s, so a next-row ladder would widen *nothing* for exactly the candidate whose
sources have run dry — a re-plan that reports a move and changes no parameter.

- A block already holding the union is **reported as unchanged, never as a rewrite**. The standing
  case is `posted_demand.boards`, which every row states as `all`: there is no board restriction
  left to lift, and saying "widened" would be a rewrite that changed nothing.
- When every block a reading names is already at the union, the plan cannot be widened further.
  That is the honest end of this ladder: the next move is a conversation, not a parameter.
- A block whose value is the candidate's own elicited answer — `company_discovery.stack`,
  `posted_demand.titles`, `hiring_triggers.sectors` — is never widened, and naming one in the table
  above is refused by `plan.py` rather than applied. Widening one would replace what the person said
  with what the table permits, which is the elicited-not-inferred rule broken from the other end.

## `drop-heavy` is not a reading and does not re-plan

`coverage`'s `--json` carries `drop_heavy` per slice: a feed whose declared kind is wrong often
enough that reading against it drops a fifth or more of what it returns. Its move belongs to
`../../hiring-triggers/references/source-rules.md` — narrow that feed's kind claim — and **not to
this file**. `plan.py replan` surfaces every drop-heavy slice by name and states that it re-planned
nothing from it, because treating it as `SOURCE_EXHAUSTED` would send the practice to widen sourcing
for a problem widening cannot fix.

## Readers

`scripts/plan.py` (`replan`), and nothing else (convention C2).

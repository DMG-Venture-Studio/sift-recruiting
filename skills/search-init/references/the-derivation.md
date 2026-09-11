# The derivation

`scripts/plan.py derive --profiles <dir>`, and **the derivation is not in this file**. It is
`../../recruiting-support/references/categories.md`'s table, read at run time: three properties and
five motion blocks per category row, plus the word-to-count map that turns `market_thickness` into
`coverage.expected_thickness`. No cell is retyped into the script (convention C1) — edit the table
and you have edited the plan.

Three scripts, one job each, so the judgment can be read without the plumbing:
`scripts/categories.py` reads **every** declaration — `categories.md`'s table, `contract.json`'s
shape, and `replan-moves.md` — and refuses by name when one of them is unreadable, has
moved, or disagrees with another; `scripts/derive.py` is the plan algebra (profile in, plan out,
every refusal, the widening) and opens no file at all; `scripts/plan.py` is the three verbs that
open, stamp, print and write.

Three rules the table states and the script applies:

- **Multi-category takes the broader of the rows, and the *thinner* thickness.** A CIO carrying
  `["executive", "over_market_executive"]` gets the union of both visibility lists, both buyer
  lists and both `comp_structure` flags — and the thinner market word, because the sweep that will
  disappoint is the one to set expectations against.
- **`expected_thickness` comes from the word, not from a row.** Two rows state 8 and 1, and for a
  candidate carrying both, neither is the answer; the word-to-count table is.
- **A flag block is a claim about what the candidate *said*, so it comes from the elicitation
  record.** The row names which comp facts this category's brief must state; whether the person
  actually stated one is the profile's to say, at `elicitation_notes.comp_structure.<flag>`, in
  their words. A flag the profile does not record is written **false** and named as a gap — which
  is what makes `candidate-marketing`'s "or explicitly reports as *not asked*" branch reachable.
  A `true` taken from the row's default would assert an elicitation that never happened.
- **A cell that says "from the profile" reads the profile and never composes.** `titles`, `sectors`
  and `stack` come off the candidate's own file. Where the profile carries none, the plan states
  `null` and the run **names the gap in the table's own words** rather than inventing a title from a
  stack — the elicited-not-inferred rule, applied to the derivation as well as to the category. Where
  a row states a level vocabulary (`VP/Head/Director`, `SVP/EVP`) and the candidate's titles carry
  none of it, that is reported too: check the elicitation, do not compose one here.
- **A generalist's titles split into lanes, one per function, never one hand-kept list.**
  (`derive_lanes`, ruled 2026-09-11 — #153). `posted_demand.titles` is clustered by shared content
  words (`_title_clusters` — a union-find, no table of function names anywhere), each cluster
  proposed as a lane carrying its own share of `expected_thickness` and `derived_from` quotes from
  the profile's own `answer_literal` — never composed. Every lane starts `proposed`; the agent judges
  it before a sweep, a ranking or a coverage reading may read it (`SKILL.md`'s own Lanes section). A
  lane already judged is carried forward unchanged across a later re-derive whose cluster for it did
  not change, so re-deriving to pick up some other motion's new answer never silently un-judges one.

# `first_of_function`: true where the record's own text says so, null everywhere else

**Date:** 2026-09-17
**Why:** the field did not exist (0 of 41 stated). The directive
(`field-reports/2026-09-16-live-run-directive.md` §2b) names it as the record-side field for a
build-then-run seat — the one thing title and stage cannot express — and §5 records the candidate's
own answer to the seat-shape question: **"Build, then run"** (founding/first exec: build it
hands-on, then own it). That answer is the query side; this file is the record side.

## The rule

Boolean or null. **A value asserts; null does not** (CLAUDE.md rule 8), so:

- **`true`** only where the record's own text states the seat is the first or founding leader of
  its function, or that the function is built from nothing: "first dedicated AI/ML leader", "build
  the function from scratch", "explicitly greenfield executive seat", "newly created seat" paired
  with a build-the-function mandate. The sentence is quoted in `evidence`.
- **`false`** only where the text states a successor or backfill seat. **No record says this
  today**, so no record carries `false`.
- **null** everywhere else — and two cases that look like evidence are deliberately not:
  1. **An existing team is not an existing leader.** "Takes over Gravie's existing data
     engineering, architecture and analytics organization" says the org exists; it does not say
     whether anyone led it. The seat may be the first dedicated data executive over a team that
     reported to the CTO. Writing `false` would mark it **missed** against a stated want — telling
     the operator *this is not a build seat* on the strength of text that never said so. The same
     class as `company_stage`'s "a round with no letter is not a rung".
  2. **The capture's own inference is not a source.** "Effectively the company's first unified data
     executive" (9amHealth), "reads as a newly defined or newly consolidated org" (UnitedHealth
     people analytics), "in practice this is a builder's mandate — assemble … rather than inherit"
     (Trella), "indicates a thin or nascent product function" (Unlearn) are the record author
     reading between lines. Hedged with *effectively*, *reads as*, *in practice*, *indicates*, they
     are exactly what a quoted sentence is meant to replace.

The asymmetry decides the close calls: a wrong `true` is a false finding about a company; a null is
"the record doesn't say", visible, countable, and the next enrichment target — read the posting
itself and quote it.

## What the quote is

Each `true` record's `evidence` gains an entry citing `source_url` and quoting the record's
**mandate/context** — this capture's account of the posting, not the posting verbatim. The
directive asks for "the posting sentence"; the posting's own words were not captured as a field, so
the note says which it is. Where a posting can still be read, replacing the paraphrase with the
verbatim sentence is the honest upgrade.

## The read (all 41, 2026-09-17, no spend)

| record | value | the sentence |
|---|---|---|
| `adonis--director-data-science-ml` | **true** | "Adonis is hiring its first dedicated AI/ML leader … not to run a project"; "a newly created seat, not a backfill" |
| `tebra--head-of-ai-engineering` | **true** | "Build Tebra's internal AI function from scratch"; "A new internal-operations seat" |
| `planned-parenthood-federation-of-america--svp-development-data-operations-and-technology` | **true** | "A newly created seat …"; "build one cohesive development-operations function" |
| `kipu-health--vp-sales-engineering-solution-architecture` (staged) | **true** | "Build Kipu's unified Solution Architect function by consolidating …"; "The posting frames it as a build role" |
| `sca-health--vp-data-ai` (staged) | **true** | "An explicitly greenfield executive seat …"; "building the technical team from scratch" |
| `abridge--head-of-data-science` (archive) | **true** | "hired to stand up Abridge's data science function as a company-wide central resource" |
| the other 35 | null | see the two cases above; none states a successor seat |

Pool: 3 true · 12 null. Staged: 2 true · 15 null. Archive: 1 true · 8 null.

## Declared, and what the marks say

Declared in `contract.json` as an `equality` dimension, weight `want`, against the profile's
`first_of_function: true` (preference stated twice, in `preferences[]` and flat, per the profile
contract). `fields.first_of_function` carries no vocabulary — a boolean is not a word list — so the
validator admits `true`, `false` and null.

Measured on the pool, 2026-09-17, seven dimensions:

```
first_of_function   satisfied 3 · cannot_check 12 · missed 0
stated_weights_ignored: []
```

`tools/field_spread.py`: 1 distinct value, 20% stated. It separates three rows from twelve and
nothing more — **a fact to state, not a reason to withhold it**: those three rows (Adonis, Tebra,
Planned Parenthood, ranked 10, 11 and 14) are the ones whose posting says "build it", and the twelve
say nothing either way. The `pool_shape` verdict, once it exists (dmg-sift #749), will fire on this
dimension at the 20% floor; expect it, and read it as "twelve postings don't say", not as a
regression.

## Also recorded in the same change (directive §5)

The other 2026-09-16 answers, written literally into `profiles/matt-fili.json`'s
`elicitation_notes`: `comp_structure.equity_appetite_stated: true` ("Trade cash for equity"),
`operate_vs_govern: operator` and `founder_ambitions: stated` ("Operator, founder itch"),
`push_pull` ("3 / 4" — comp lag pushes; not running, pulled), and the stale `category` note
("Derived 2026-09-11 … not asked") replaced by the seat-shape answer. `category` itself stays
`["functional_leader", "executive"]`: the directive says whether `functional_leader` stays is the
operator's one-line call, not to be guessed. `elicited` moves to 2026-09-16, the day those probes
were re-run, which is what made `search-init` re-derive `search_plan` on its own staleness rule
(rule 7 — never hand-edited): 19 titles where the plan had 11, and lane narratives on the 2026-09-16
wording.

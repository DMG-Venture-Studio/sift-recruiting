# Research moves: filling the structured fields honestly

The structured fields exist so preferences can be checked. A JD alone rarely states ownership,
stage, or why the role is open — that is research, and it belongs in the file's `evidence` array
so the next reader can see why `company_type` says what it says.

## Establishing `company_type` and `company_stage`

**Before any call that sources or enriches, resolve the bindings.** Call the served
`resolve_bindings(tools=<the tool list your own host handed you>)` — or read
`bindings.capabilities.json` by eye if you cannot — and put its `table` in front of the operator:
slot → capability → the tool YOUR host actually has → confidence → spends → cost. It matches by
the tool's own parameters first, then a name hint, then its description, and it never guesses
between two fits: an `unresolved` row means this motion has no reachable tool for that step, and
you say so rather than calling a name from a document. Confirm before any row whose `spends` is
true, stating the estimated cost before and the actual cost after (§9, 2026-09-17: nine of nine
names in `bindings.json` were Tower's, not the attached connector's, and a whole run routed
nothing).


- **PE/VC portfolio**: the sponsor's own site lists portfolio companies, and PE firms issue press
  releases on every platform acquisition and growth investment — search `"<company>" press release
  acquisition OR investment`. The release usually states the thesis ("accelerate growth",
  "buy-and-build"), which is your `company_stage` evidence. Record the release URL in `evidence`.
- **Hypergrowth** is a claim about trajectory, not size: recent growth round, rapid hiring across
  functions (their careers page tells you), sponsor language about scaling. Two independent
  signals before writing `hypergrowth`; one signal is `growth`.
- **Corporate post-acquisition fresh blood**: the tell is a recent acquisition plus a first-time
  or re-scoped technology leadership role ("newly created", "reporting to the CEO", integration
  language in the mandate). The acquisition announcement is the evidence.
- **Consulting platforms**: check whether the role is billable-adjacent (practice leadership) or
  internal (their own systems) — the mandate reads completely differently and the candidate
  usually wants exactly one of the two.

## Enriching a "cannot be checked" from a match run

When the match annotation says a preference could not be checked, that names the exact missing
field on the exact file. Do the smallest research that settles it, add the evidence, update the
field, re-read the file against the input contract, and rewrite its `narrative` if you touched
the title, mandate or context. Do not re-run research on the whole pool because one file was
thin.

## Staleness

`retrieved` is required for a reason: executive searches close. `verify.py verify` reads that key
by name and reports anything past 60 days as stale, alongside a liveness call on every record and
a suggested re-check cadence — run it rather than eyeballing dates. Archive a dead search through
it (a closed record moves to the archive with its closure evidence attached, and the archive is
what makes churn measurable) rather than deleting the file. A pool of dead roles ranks beautifully
and wastes everyone's week.

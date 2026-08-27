# Research moves: filling the structured fields honestly

The structured fields exist so preferences can be checked. A JD alone rarely states ownership,
stage, or why the role is open — that is research, and it belongs in the file's `evidence` array
so the next reader can see why `company_type` says what it says.

## Establishing `company_type` and `company_stage`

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
field, re-validate. Do not re-run research on the whole pool because one file was thin.

## Staleness

`retrieved` is required for a reason: executive searches close. On `stats` output, treat anything
past ~60 days as suspect — verify the posting still exists before floating it, and delete the
file (it is one file) when the search is dead. A pool of dead roles ranks beautifully and wastes
everyone's week.

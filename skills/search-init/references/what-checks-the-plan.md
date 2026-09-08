# What checks the plan

`contract.json`'s `query_fields.search_plan.shape`, read from the file and walked to the leaf, with
violations reported by dotted path in
`../../recruiting-support/references/candidate-profile-contract.md`'s own worked form:

```
search_plan.market_thickness is 'thinnish', not one of ['moderate', 'thick', 'thin']
missing required field 'search_plan.coverage.expected_thickness'
```

**Nothing in this repository ran that check before this skill.** The rendered `verify.py` reads the
contract's `fields` block only, is flat, and validates pool records; `query_fields` stays
authoritative in the generator until the wave-5 rebuild renders its reader. `plan.py` is therefore a
second reader of one declaration, not a copy of it — when that rebuild lands, the served check and
this one are checking the same file, which is the point.

A plan is also written with `written` set to the run's own date, so a plan this skill writes can
never be born `plan_stale`. It is still checked before the write, because "cannot happen" is how it
happens.

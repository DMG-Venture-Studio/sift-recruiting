# What this derivation does *not* do

`categories.md` says a plan "starts from this row and overrides from the candidate's own elicited
answers". What is built is the row, plus the cells the table itself marks profile-sourced
(`titles`, `sectors`, `stack`) and the flag block in `the-derivation.md`. **There is no general
override mechanism** — a candidate who elicited a narrower stage appetite than their row's default
does not get a narrower `company_discovery.stage`, and nothing says so on the plan. Stated here
rather than left for a reader to infer from a plan that looks fully derived.

`derive` also does not re-derive a plan that is already fresh: `written` is the date the answers
were planned from, and re-stamping it on an unchanged plan makes every plan look freshly derived
and quietly resets the staleness the served tool refuses on. `--force` re-derives anyway, for the
case that needs it — `categories.md` itself changed.

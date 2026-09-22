# Step 4 — Write the target

One JSON file per company in `targets/`, named `<company-slug>.json`, shaped by
**`target-contract.md`** — read the record against it by eye before you save it.
Nothing machine-checks a target today: `validate_record` refuses one for having no `narrative`,
because it checks pool records and profiles. Say out loud that you read it.

Always `"origin": "trigger"`. That is how a reader knows this record's whole claim is its events.

**No name from the filing or the release goes into `buyers`** (ruled 2026-09-09, #131). A Form D's
officers or a release's departing CFO are the event's own context — they belong in that event's
`summary`, in prose. `buyers` is always connector-sourced (the counterparty lookup the connector note states, 0
credits, scoped to the seat) and `tools/check_targets.py` reds a row with no `counterparty_id`.

## The two mechanical steps, because both fail silently

**`decays` is the event's date plus its row's window — computed, never typed from memory.** Read
the window out of the row's decay column each time; that table is the only place the numbers live,
and a copy of one here would be the edit that does not take effect. **Where a target carries
several events, the latest decay wins**, recomputed
every time an event is added. Netcapital's two departures dated 2026-08-19 and 2026-08-27 decay
from the later: 2027-02-23. An `unruled` event states no window, so `decays` is `null` and nothing
may infer one.

**A company that already has a target is updated, never duplicated.** Before writing, look for the
slug. If the file exists: append the event, recompute `decays`, refresh `retrieved`, merge
`postings_seen` by `posting_id` — and **do not touch a `first_seen` already recorded**, which is
the one field on the record that cannot be recovered if you overwrite it. Two files for one
company splits its evidence in half and neither half looks wrong.

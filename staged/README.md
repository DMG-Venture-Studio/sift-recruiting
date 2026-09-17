# `staged/` — records held back from the pool, and why

These are **not** pool records. They are pre-v2 captures from the 2026-08-28 sweep that
`tools/migrate_v1_records.py` declined to migrate on 2026-09-15, kept here in their original shape
so the capture is not lost while it waits for the one thing that would let it conform.

**What they are missing, and why it cannot simply be filled in.** `mcp/state_contract.json`'s
`pool` block makes `first_seen` an *owned* field — the day the posting first appeared on the
employer's own board, a fact `../skills/recruiting-support/references/jd-input-contract.md` calls
unrecoverable, because a board read weeks later cannot tell you when a posting first appeared.
`tools/check_targets.py`'s `check_pool_record` refuses an owned field that is absent **or null**.
So a record with no employer ATS behind it has nowhere true to read that date from, and there is no
honest way to write it.

Sixteen of these are here because `source_url` points at a surface none of the four declared ATS
endpoints cover — iCIMS, SmartRecruiters, Workable, ADP, Oracle Cloud, `builtin.com`, or the
employer's own careers page. One (`surescripts--vp-product-innovation-pa`) *is* on a declared ATS
and answered HTTP 403: UNVERIFIABLE is never read as CLOSED, so it is neither pooled nor archived.

**Nothing here is ranked.** `match.py` reads `--pool`, and this is not it. These records are stale
by design — captured 2026-08-28 and never re-read — so nothing here may be presented as a live
opening without verifying it first.

## What would move one into `pool/`

Find the employer's own board slug from its careers page (the apply link names the ATS host and the
slug is the path segment after it — `connectors/boards.declaration.json`'s `slug_rule`), re-verify
the posting through that board's API, and re-run the migration with the recovered `first_seen`.
Whatever cannot be sourced that way stays here, or is dropped with a reason. Filling a field from
memory is the one move the contract rules out everywhere, and a migration is not an exception.

One record carried a rename it never got until 2026-09-17: `healthverity--svp-product` held
`remote_states`, while the contract's query-relative section names the sibling list field
`remote_from_states` — an undeclared top-level key that `check_pool_record` refuses by name, and
one the query-relative override would silently never have fired for. Renamed in place (the key
and the `membership_field` that points at it), so the migration tool's own rename is now a no-op
for it; its `remote_posture` is still the pre-v2 object shape the migration flattens.

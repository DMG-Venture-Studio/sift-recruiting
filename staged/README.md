# `staged/` — records held back from a candidate's pool, and why

`staged/<candidate>/` holds records a search captured that cannot enter `pool/<candidate>/` yet —
most often because nothing sources the owned `first_seen` date: a posting on a surface none of the
declared ATS endpoints cover has nowhere true to read it from
(`../skills/recruiting-support/references/jd-input-contract.md`; `tools/check_targets.py`'s
`check_pool_record` refuses it absent or null).

**Nothing here is ranked**, and nothing here may be presented as a live opening without verifying
it first. It belongs to the same dated search as the candidate's pool folder, so the same rule
holds: an old search is re-run, not re-read (`../pool/README.md`).

**What moves one into the pool:** the employer's own board slug from its careers page
(`connectors/boards.declaration.json`'s `slug_rule`), a re-verify through that board's API, and the
recovered `first_seen`. Filling a field from memory is the one move the contract rules out.

Empty since 2026-09-30: `matt-fili`'s seventeen 2026-08-28 captures were cleared with his pool
(`../pool/matt-fili.search.json` names them and the commit to recover them from).

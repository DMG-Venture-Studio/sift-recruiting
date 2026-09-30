# `pool/` — one folder per candidate, each a dated search

**A pool is one candidate's search, not the market.** Roles live in `pool/<candidate>/`, one JSON
file per role, named `<company-slug>--<role-slug>.json`. Beside each folder,
`pool/<candidate>.search.json` says when that candidate was last searched and by which motions.

- **Read the manifest before the roles.** A `searched` date older than 14 days is an old search:
  run a new one (`posted-demand`, `hiring-triggers`, `company-discovery`) into that candidate's
  folder before ranking or presenting anything. `searched: null` means never searched. Hand the
  manifests to `pool_stats(searches=...)` and its `next` says the same thing first.
- **Rank a candidate only against their own folder.** Roles found for someone else's titles are
  not matches for this candidate, however well they score (2026-09-30, operator's ruling). A role
  that fits two people is written into both folders, each by its own search.
- **A search that finishes updates its manifest**: `searched`, the motion's date under `motions`,
  and `records`. `sourcing.jsonl` keeps the per-sweep rows.
- **The manifest sits beside the folder, not in it**, because the rendered scripts read every
  `*.json` in a pool folder as a role.

**The contract for a role is `../skills/recruiting-support/references/jd-input-contract.md`** —
read a record against it before it enters a folder, and check it with the served `validate_record`
tool, which says what it did not check. When you rank, call `load_corpus(records)` with that one
candidate's folder, BY VALUE (#157). Worked examples: `../skills/recruiting-support/assets/example-jds/`.

Tracked in git — a job description is a public posting. Not tracked: the `*.embeddings.json`
cache (`.gitignore`); not published: the whole directory (`.dockerignore`).

**A record whose `poster` is `agency` never enters a pool folder.** It becomes an `agency_posting`
event on the employer's target, or a named drop in the sweep report.

`matt-fili`'s pool (17) and staged records (17) were cleared on 2026-09-30 by the operator, as an
old search; `pool/matt-fili.search.json` names every id and the commit to recover one from.

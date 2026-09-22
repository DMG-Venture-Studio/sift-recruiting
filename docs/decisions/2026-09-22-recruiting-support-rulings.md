# `recruiting-support`: the rulings its body used to narrate

**Date:** 2026-09-22 (moved out of `skills/recruiting-support/SKILL.md` for the §10.1 budget;
each ruling keeps its own date)

- **No service, no vector store** — the scoping interview's conclusion (`no-infra.md` at the plugin
  root): a pool of hundreds needs embeddings in a script, not behind a network call.
- **The scripts are rendered from the generator** — nine verbs in three groups
  (`references/verb-index.md`), never edited by hand; drift is a bug (`CLAUDE.md`).
- **A role's query-relative remote override cannot fire in the role-as-query direction** —
  dmg-sift #466; marks are computed record-against-query.
- **The judgment ledger and its six verbs (`record`, `float`, `track`, `board`, `gaps`, `train`)
  were retired 2026-09-17**: a pass/fail loop over-indexes on score decimals and compounds into
  fewer results. Categorical exclusion is stated once, at elicitation; the pool-shape verdict is the
  widening signal.
- **No environment variable chooses the pool (#157)** — `RECRUITING_POOL_DIR` went with every
  directory `mcp/server.py` used to resolve on its own; `--pool <dir>` is explicit.
- **The first run downloads the local embedding model (about 100 MB, once).**
- **The warmth record** — `basis` is required so a `warm` reading can never be a bare assertion;
  a CRM's data about a company is not the same fact as someone at this firm knowing someone there.
- **`bindings.json` outgrows this shape** past roughly 10,000 roles or ten queries a second
  (`references/bound-tools-and-scope.md`).
- **Who calls what** — built from the call sites, never from memory:
  `grep -rn "recruiting-support/scripts\|recruiting-support/references" skills/*/SKILL.md skills/*/references/*.md`.

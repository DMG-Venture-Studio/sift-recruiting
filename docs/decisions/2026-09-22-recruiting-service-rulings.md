# `recruiting-service`: the rulings its body used to narrate

**Date:** 2026-09-22 (moved out of `skills/recruiting-service/SKILL.md` for the §10.1 budget;
each ruling keeps its own date)

- **The failure this skill exists to stop (2026-09-04).** An agent recorded three judgments through
  the service; every call returned a valid row; no profile for that candidate existed, no ranking
  backed any row, and all three were invisible to every downstream reader by design. Not a bug in
  the service — each call did what it was told. The judgment surface was retired 2026-09-17; the
  lesson outlives it.
- **The corpus arrives by value (#157)** — the clone and `reload_inputs` are gone; `load_corpus`
  returns a `corpus_digest`.
- **No outward-facing tool (#156)** — `connectors/boards.declaration.json` reads one employer's
  board by a name the caller supplies; it discovers nothing.
- **Verified live 2026-09-04**: an empty corpus ranked refuses with
  `<dir> holds no readable record to rank`; a missing bearer is `401` and the server refuses to
  start without one.

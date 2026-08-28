# Field report 3: the ancillary-help round — eight tickets and a directive

To: the sift dev session
From: Matt Fili, via the 2026-08-28 Cowork session that produced field reports 1 and 2.

Filed 2026-08-28 as DMG-Venture-Studio/dmg-sift issues, bodies verbatim with the round's shared
evidence base and the domain-specificity boundary as preamble:

| Ticket | Issue |
|---|---|
| 1 — Practice packs (skill per workflow verb, capability slots, operator-MCP late binding) | #405 |
| 2 — Connector layer (interview asks provenance; FastMCP-composed generated server) | #406 |
| 3 — Skill-gap report (judgment-vs-marks disagreements routed as proposed edits) | #407 |
| 4 — Embedding bakeoff through calibrate; decision recorded in config | #408 |
| 5 — Cross-encoder rerank of tier 1 only | #409 |
| 6 — Hybrid BM25 + dense with reciprocal-rank fusion, sniff-routed | #410 |
| 7 — Learning-to-rank unlocks at a named ledger threshold | #411 |
| 8 — Living corpora: verify, delta-sync, staleness alerting | #412 |

Execution per the directive: #405/#406 design-reviewed first (their seams must not fork — practice
packs' slot-resolution step (c) points at the connector layer's transformed tools); the
domain-specificity boundary is a review floor; every ticket closes only with its worked-example
reflection demonstrated here; operator data (pool/, profiles/, judgments.jsonl, field-reports/)
untouched except Ticket 8's preserving archive move. One sequencing deviation from the suggested
lanes, stated: tickets 3, 4, 5, 6, 7 all modify the same two files (the generator's
tiny_corpus_artifact module and this repo's match.py), so they run as a sequential pipeline
(4 → 6 → 5 → 3+7) rather than parallel lanes — parallel worktrees on one file trade merge
conflicts for no wall-clock win.

The full directive text, evidence base, and per-ticket bodies live in the issues; this file is the
round's index and provenance record.

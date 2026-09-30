# 2026-09-30 — capture declarations: Workday, Form D by industry, the hunt on the target

A throughput review (`2026-09-30-lane-throughput.md`) found three places where a run spent turns
fetching by hand what one declared call returns. Each was verified with a live, free, read-only
fetch before being declared.

- **Workday is declared** (`connectors/boards.declaration.json` 1.1.0, `boards.workday`). The CXS
  listing answered on five tenants (Premier, Ensemble Health Partners, SCAN, Veradigm, NextGen):
  15 `searchText` queries in 1.1s; a listing row's `bulletFields[0]` is the requisition id and the
  content endpoint carries `startDate` and `jobDescription` (SCAN, JR3479). Three of the six
  Databricks targets the 2026-09-22 run filed with no board are on it, so the hunt the handoff
  lists as next act 2 is half done by reading their apply links. `egress-audit.py` now reads a
  `{placeholder}` host as one DNS label, so every tenant is declared and nothing past a dot is.
- **Form D is asked by industry group** (`connectors/edgar.openapi.json` 1.1.0,
  `form_d.text_test`). Unfiltered, 2026-09-15..18 held 1,153 filings against a 100-hit cap that
  does not paginate; per group it was 20 (Other Health Care), 9 (Biotechnology), 3, 1, 0 and 72
  (Other Technology) — each under the cap, so each is complete. The groups narrow no candidate:
  every filing is still read against `source-rules.md`, and the groups not asked are named.
- **`board_hunt` on a target** (`mcp/state_contract.json`, cached): the date, the pages tried and
  what they named, so a failed hunt is read next session rather than re-run.
- **Body match by script**: `board-endpoints.md` keeps `?content=true` out of the model's context
  and lets a caller's own script take it (2,611 postings matched in 1.9s).
- **`resolve_bindings` once per session, property names only** — it reads nothing else
  (`mcp/server.py`'s `_tool_properties`); the rule is in the served instructions and the tool's
  own description, not four skill bodies already at their word budgets.

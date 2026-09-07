# Architecture review log

Dated, appended, never rewritten. Each entry records the modules a diff added / moved / grew, what
they couple to, the findings raised, and the watch-items carried forward. The log is how drift
gets caught: the **third** time a pattern appears here it graduates into
`docs/architecture/conventions.md`, and the entry that promotes it says so.

Scope is module shape only — depth, seams, coupling, dependency direction.

---

## 2026-09-07 — `cluster/connectors` @ 87bcfb5 vs `origin/main`

"Capture EDGAR, the press wires and Apollo through one composition (#14 #15 #16 #17)"

### Modules touched

| Module | Change | Couples to |
|---|---|---|
| `connectors/edgar.openapi.json` | new (131) | `mcp/server.py:717-718` (servers/paths), `:770` (`x-sift-queries`); `skills/hiring-triggers/references/source-rules.md` (kind column, by prose) |
| `connectors/newswire.feeds.json` | new (69) | `mcp/server.py:916` only; same source-rules prose coupling |
| `connectors/apollo.connector.json` | new (82) | `mcp/server.py:1006` (gated on `$SIFT_RECRUITING_APOLLO`); `bindings.json` and `skills/recruiting-service/references/tool-contract.md` by prose |
| `mcp/server.py` | 731 → 1181 (+454) | `mcp`, `ROOT`, `READ_ONLY_EXTERNAL` are the *only* three names the new 444-line block shares with the pre-existing 731 |
| `bindings.json` | rewritten (3 slots → 4) | tool names derived from the Apollo declaration by an unchecked `{id}_{name}` join |
| `skills-lock.json` | `recruiting-service` re-stamped | `tools/relock.py` `SKILLS` map |

### Findings

1. **Block — C6.** `mount_declared_connectors` (`mcp/server.py:984-1069`) abandons a daemon
   thread that still holds `mcp` and can call `mcp.mount(...)` (`:1040`) *after* the timeout line
   at `:1057-1067` has been printed. Bounded, not fenced. Fix: a `threading.Event` set on the
   timeout path and checked immediately before `mcp.mount`.
2. **Block — C3.** `_declaration` (`:693-699`) catches `OSError` only. A malformed
   `connectors/*.json` raises `json.JSONDecodeError` (a `ValueError`) straight through
   `edgar_search`'s and `newswire_fetch`'s `except RuntimeError`, and through `:1006`, which is
   outside `_attempt`'s try — killing startup at `:1169` for both transports. Same class:
   `_merge_kind:894` `next(...)` raises `StopIteration` on a declared feed with `kind: null` and
   no `reason`.
3. **Concern — C1, first instance recorded.** `_EDGAR_MIN_INTERVAL = 0.1` (`:704`) duplicates
   `connectors/edgar.openapi.json:17-18`'s `x-sift-rate-limit.requests_per_second: 10`, which is
   read by nothing. The declaration even names `enforced_by: mcp/server.py's _edgar_get`.
4. **Concern — C2.** The OpenAPI half of `edgar.openapi.json` is inert: only `servers[0].url` and
   the first `paths` key are read. Already drifted on arrival — `edgar_search:780` sends
   `dateRange=custom`, undeclared in the document's `parameters`. Two concerns share one filename:
   an OpenAPI document nothing composes, plus `x-sift-queries`, which is the real load-bearing
   declaration.
5. **Concern — C5.** `mount_declared_connectors` is plural over one hardcoded filename and one
   connector-specific gate variable (`APOLLO_VAR`, `:650`). Inverse leak at `:811`:
   `_officer_change_events` is already general over any `text_test` rule but wears one query's
   name.
6. **Concern — C8.** `bindings.json`'s `apollo_*` names are the correct shape for rung (a), but
   the `{connector.id}_{transforms[*].name}` join is recomputed by hand in four places and checked
   nowhere.
7. **Watch — C4.** `$`-strip is open-coded at `:773` and `:788`; three declarations now use the
   convention. Promoted to C4 in this same pass on the strength of three declaration files.
8. **Watch — C7.** `skills/hiring-triggers` is absent from `tools/relock.py`'s `SKILLS` map while
   this diff makes it the authority `connectors/*.json` reads its kinds from. Pre-existing gap,
   newly load-bearing.
9. **Watch — C9.** The capture block (`:626-1069`) is a real seam: 444 lines sharing three names
   with the rest of the file. Not cut, by the single-script decision. Trigger recorded below.

### Verdict

Net **deepening**. The declaration seam is the right one and the tools sit on the correct side of
it; every finding is a fence or a name, none is a rewrite.

### Watch-items carried forward

- **W1** — `mcp/server.py` length vs. the single-script decision. Recorded cut line:
  `mcp/capture.py`, taking `:626-1069` plus `_contact` / `_wire_get` / `_declaration`, importing
  `mcp` and `READ_ONLY_EXTERNAL` from the server. `COPY . /app` and `sys.path[0]` both already
  carry it; the cost is losing "one file you can curl and run". **Trigger: a fourth capture source,
  or the next diff that grows this file past ~1400.** Until then, do not cut.
- **W2** — `_edgar_get`'s module-global pacing state (`:705`, `global` at `:713`) is shared,
  unlocked, and mutated from whichever thread calls a tool. Second occurrence of process-global
  mutable state in this file promotes a convention.
- **W3** — `limit` means "per feed, pre-merge" in `newswire_fetch:930` and "post-merge, total" in
  `edgar_search:794`. Two sibling tools, one parameter name, two meanings. Third divergent
  parameter across the tool surface promotes a convention.
- **W4** — positional declaration selection: `next(iter(spec["paths"]))` (`:718`) picks the first
  path by file order while the document carries a perfectly good `operationId`
  (`edgar.openapi.json:61`).
- **W5** — `bindings.json` notes mix pre-transform Apollo names (`apollo_people_match`,
  `apollo_emailer_messages_send_now`) with post-transform bound names in the same prose field.

**Addendum, 2026-09-07:** Blocks 1–2 and Concerns 3–6 above were fixed in `662b42e` ("Review
fixes: canon-conformance + architecture-reviewer"); Watches 7–9 and W1–W5 stand as recorded.

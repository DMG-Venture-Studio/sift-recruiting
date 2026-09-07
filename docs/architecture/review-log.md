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

---

## 2026-09-07 — `ticket/19` @ 35d50af vs `main`

"hiring-triggers: the skill that turns a press item into a company to approach (#19)"

### Modules touched

| Module | Change | Couples to |
|---|---|---|
| `skills/hiring-triggers/SKILL.md` | new (254) | reads `references/source-rules.md` (row lookup, and the decay column by literal), `references/target-contract.md`, `connectors/apollo.connector.json`; cites *across* skills into `../sourcing-sweep/SKILL.md` (board table), `../recruiting-support/references/categories.md`, `../recruiting-support/references/company-research-moves.md`; names `vendor_enrich` / `vendor_org_lookup` |
| `skills/hiring-triggers/references/target-contract.md` | +52 | now the authority for a directory three motions write; already read by `company-discovery/references/ecosystem-surfaces.md:96` and `recruiting-support/references/jd-input-contract.md:67` through `../../`; `:196-197` asserts `mcp/server.py`'s write surface |
| `targets/` | new state directory (3 records) | written by skills through the filesystem, by no served tool; absent from `.dockerignore`, so `COPY . /app` bakes it |
| `skills-lock.json` | `hiring-triggers` re-stamped | `tools/relock.py` (per-directory hash; no edge for the cross-skill citations above) |

### Findings

No Block. The two structural decisions this diff makes — the capture/understand seam, and
`targets/` owned by skills rather than by the server — are both drawn in the right place.

1. **Concern — C10 / C8.** `_bindings_name_check` (`mcp/server.py:1136-1140`) scans a hand-kept
   tuple of three files for names under the pre-rename prefix. Ten files in the tree name
   `vendor_*`; this diff adds three of them — `skills/hiring-triggers/SKILL.md:230,236`,
   `references/target-contract.md:186`, `targets/hiddenlayer.json`. This is #33's own relock defect
   reproduced in the other checker: the prose surface a reader resolves a tool name from grew, the
   checker's scope did not, and the run stays green. Fix: walk `skills/**`, `targets/**`, `docs/**`
   and the top-level JSON rather than naming three files — the shape #33 already established.
2. **Concern — C1.** `SKILL.md:181-183` writes "180 days for `growth_round`, 365 for
   `pe_platform`, 90 for `partnership`; the table is the only place those numbers live" — three
   values copied out of `source-rules.md`'s decay column in the sentence claiming they are not
   copied. The claim is false on arrival and the file that gets edited is the one that does not take
   effect. Fix: delete the three numbers and keep the pointer. Same class, lower stakes:
   `:37` "the nine declared feeds" (a count off `newswire.feeds.json`) and `:149` the
   `greenhouse|ashby|lever|workday` enum, restated four lines after `:146` says "do not restate them
   here".
3. **Concern — C2, second half.** `source-rules.md` names its declaration readers and does not name
   `mcp/server.py::_source_map_check`, the one reader that parses it **positionally**
   (`:1060` `line.split("|")[1]`, `[2]`) and therefore depends on the table's column *order*. The
   file says "the shape of the table is fixed" without saying who depends on that. Fix: one line in
   `source-rules.md` naming the reader and the two columns it takes.
   **Ruling on the C2 question this lane raised:** a second, human reader of `source-rules.md` is
   **not** a C2 violation. C2's first half guards against a filename serving two unrelated slices;
   both readers here take the same slice (source x kind) for the same purpose, one to check the
   connectors' derived claim and one as the primary consumer. A prose authority's readers are
   unbounded by design. Its obligation is the second half — list them.
4. **Concern — direction.** `target-contract.md:196-197` states "`mcp/server.py`'s only write
   remains `record_judgment`". That is a claim about a core module's interface asserted from an edge
   document, where nothing checks it: a write tool added to the server makes this silently false.
   The served write surface is already documented in
   `skills/recruiting-service/references/tool-contract.md`. Fix: state it there, cite it here.
5. **Concern — C10.** `targets/` is a corpus directory ("a third directory the skills own") added
   with no line in `.dockerignore`, whose stated rule is "the volume carries the corpus; the image
   never does". `COPY . /app` (`Dockerfile:33`) therefore bakes every target into a published layer.
   Shipping them may well be correct — no email or phone reaches a target file by contract — but it
   is currently an accident, not a decision. Fix: one line in `.dockerignore`, either the exclusion
   or the reason it is not excluded.
6. **Concern — C10 corollary, convention-level, not merely a bug.** `tools/relock.py:59`'s
   `directory_hash` walks `rglob("*")`, so `skills/recruiting-support/scripts/__pycache__/` — which
   `mcp/server.py::validate_record:539-540` creates on every call by importing a rendered sibling —
   flips that skill to DRIFTED with no content change. Reproduced here: touching one `.pyc` takes
   the gate from exit 0 to exit 2. Two properties make this architectural rather than incidental.
   (a) The lock's interface is "this skill's *reviewed content* is unchanged since `verified`" and
   its implementation is "these bytes on disk" — the interface has widened toward the
   implementation, which is a depth regression in the repository's only drift detector.
   (b) Its own suggested remedy is `--refresh`, which re-stamps **every** drifted entry in one run
   (`:96`), so a false positive on a skill nobody opened converts into a false `verified` date on
   it. A detector whose failure mode is silent re-attestation is worse than no detector.
   Fix, both halves: hash tracked content only (`git ls-files`, or skip `__pycache__`/`.venv`), and
   make `--refresh` take the skill name it is re-stamping.

### Verdict

Net **deepening**. Two seams drawn correctly and worth saying out loud: capture emits the table's
own `source` string so an event lands on a row with nobody re-deriving the map, and `targets/` is
written by skills through the filesystem while the server's write surface stays at
`record_judgment` — the one-way dependency is preserved and the server does not become a state
owner. Every finding is a name, a line, or a scope; none is a rewrite.

### Watch-items carried forward

W1-W5 stand as recorded. New:

- **W6** — a declaration housed inside one skill's `references/` while being authoritative for
  other skills. Occurrence 1: `source-rules.md` (read by `mcp/server.py`, `connectors/*.json`,
  `jd-input-contract.md`). Occurrence 2: `target-contract.md`, this diff. **The right answer today
  is to leave it housed** — one-adapter-hypothetical: `hiring-triggers` is the only `targets/`
  writer that exists as a SKILL.md, `company-discovery` is a references directory with no motion
  and `candidate-marketing` does not exist. **Recorded move: when the second `targets/` writer ships
  as a SKILL.md, `target-contract.md` moves out of `hiring-triggers/` to a directory neither writer
  owns.** Until then, do not move it. Third occurrence of the housing pattern promotes a convention.
  The "owns vs caches" section is the right content in the wrong postcode, and its placement is
  correct until that trigger fires — with the single exception of finding 4 above, which is a claim
  about core and should move now.
- **W7** — a cross-skill citation is a real dependency and the per-directory lock cannot see it.
  `SKILL.md:146` cites `../sourcing-sweep/SKILL.md`'s board table; `:97,:158` cite
  `../recruiting-support/references/`. A change to the cited file reds only its own lock entry.
  Blast radius, stated: `jd-input-contract.md` routes postings into `targets/` per this contract and
  sits in a 180-day window, so a change to a 14-day contract can stand unread by its reader for six
  months. Answers this lane's C7 question: `relock.py` is a per-directory **change** detector, not a
  cross-file **divergence** detector, and the decay-window coupling in finding 2 has no detector at
  all — `_source_map_check` covers the source x kind columns only. Gap, recorded.
- **W8** — the `capability_slots[].name` -> `bindings.json` key join is unchecked, C8's shape one
  rung up. This diff's two slots (`record-source`, `record-enrichment`) both resolve;
  `sourcing-sweep`'s `record-verifier` does not appear in `bindings.json` at all and nothing says
  so. Pre-existing; this diff adds a second producer of slot names.

**Promoted this pass:** C10 ("a checker's scope is a walk, not a hand-kept list") on three
instances — relock's `WINDOWS` (ruled and fixed in #33), `_bindings_name_check`'s three-file tuple
(finding 1), `.dockerignore`'s corpus list (finding 5) — with the inverse-walk corollary from
finding 6.

**Addendum, 2026-09-07 (same day, HEAD moved 35d50af -> 606476d while this review was open).** The
lane amended the commit: the "owns vs caches" prose became a three-row table and forward-references
`docs/architecture/conventions.md` for the underlying rule. Reconciled against HEAD — findings 1-6
all stand unchanged; `SKILL.md` moved by one cosmetic word in `description`. Two consequences:

- **C11 promoted this pass**, on my own reading rather than on the forward reference: the deletion
  test applied to state is module shape (which store owns which fact is a seam), the repository
  already has three conforming instances, and an edge document citing a convention this file does
  not carry is a dangling reference. C11's last clause — "a store written by several modules needs a
  contract that sits in none of them" — is the same seam as W6, now stated as a standing guardrail,
  so W6's recorded move is the convention's own consequence rather than a preference.
- **Finding 4 survives the rewrite.** The amended `target-contract.md:175-177` still asserts
  "`mcp/server.py`'s only write remains `record_judgment`" from an edge document. Unchanged fix.

---

## 2026-09-07 — `ticket/45` (pending, uncommitted) vs `ticket/19`'s HEAD

"targets has a 200-line contract, three writers, and no mechanical reader (#45)"

### Modules touched

| Module | Change | Couples to |
|---|---|---|
| `tools/check_targets.py` | new (244) | reads `targets/*.json` (walk, C10); parses `source-rules.md` and `categories.md` by column position (own `_table_rows`/`_source_kind_map`/`_decay_windows`/`_category_trigger_kinds`); imported by `tools/relock.py` |
| `tools/relock.py` | +10 | `sys.path.insert` + `import check_targets` (sibling); folds `check_targets.main()`'s exit code into its own `failed` |
| `target-contract.md`, `netcapital.json`, `betterhelp.json`, `skills-lock.json` | content fixes the new checker's first run surfaced | — |

### Findings

No Block.

1. **Concern — C2's second half, established explicitly in the prior entry ("its obligation is
   the second half — list them").** `source-rules.md:5-9` names exactly one positional reader —
   `mcp/server.py`'s `_source_map_check()`, column 1 as source, column 2 as kind — and spells out
   the failure mode of an unnamed second reader: "Reorder or insert a column and that check reads
   the wrong cells while still exiting 0." This diff adds exactly that second reader,
   `check_targets.py:72-82` (`_source_kind_map`, same columns 1/2) and `:85-94` (`_decay_windows`,
   column 6), and does not add its name to the file. `categories.md` fares worse: it names zero
   readers, and `check_targets.py:97-107` (`_category_trigger_kinds`, columns 1 and 6) is now its
   first positional one. Fix: one line in each reference doc naming the new reader and the columns
   it takes — the same fix the prior entry already prescribed for the first reader.
2. **Concern — coupling leak, first occurrence.** `check_targets.py`'s docstring (`:13-15`) claims
   the checker is "composing `_source_map_check()`'s positional table parse ... rather than
   re-deriving the source/kind and category/kind maps by hand." It does not import
   `mcp/server.py` or call that function (verified: no `mcp`/`server` import anywhere in the file).
   It re-implements the identical technique independently — same column indices (`row[1]`,
   `row[2]`), same `line.count("|") >= 6` shape guard, same backtick-token regex — as a second,
   unconnected parser. The claim is inaccurate on arrival (same class as the prior entry's finding
   2: a file claiming a property it does not have), and the underlying fact is real: two modules
   now must change together for one reason (`source-rules.md`'s column order) with no shared code
   and no shared reader-list enforcing it. Fix, now: reword the docstring to "mirrors" rather than
   "composes" — it does not call that function. Fix, watched (see W9): this is two-adapters-real
   for a shared column-position parser; extracting one constitutes cutting content out of
   `mcp/server.py`, which is C9's territory, not this diff's to do unilaterally.
3. **Not a finding, checked and cleared.** The `relock.py` -> `check_targets.py` sibling import
   (`relock.py:33-34`) is a reasonable seam, not an awkward one: `.parallel/cycle-brief.md:42`
   already names `tools/relock.py` clean as "the gate," predating this diff, so folding the new
   check into that one exit code (rather than inventing a second gate command) is the shape the
   repository already committed to. The import is one-directional (established script -> new
   sibling, both in `tools/`, both stdlib-only), `check_targets.py` remains independently runnable
   (`if __name__ == "__main__"`, its own PEP-723 block), and the deletion test cuts the right way:
   inlining `check_targets.py`'s body into `relock.py` would lose the standalone invocation the
   docstring itself claims as a property worth having.
4. **Not a finding, checked and cleared.** `check_target()` (`check_targets.py:135-218`, ~84
   lines) is long but not shallow: its interface (`path`, three reference-table dicts -> a flat
   `list[str]`) is far simpler than its body, which is depth, not a regression. Splitting it into
   one function per rule (id / origin / events / decay / implied_seats / postings / retrieved /
   contact-shape) would fail the deletion test in the other direction — each sub-check has exactly
   one call site and shares the same locals (`target`, `events`, `decay_candidates`); the split
   buys no locality, only indirection. Left as one function correctly.

### Verdict

Net **deepening, with one live seam left unnamed**: a real mechanical gate now exists where none
did, and it sits on the correct side of C10 (a walk, not a list) and correctly declines to
disturb C9. The finding that matters is process, not shape: the new checker adds a second silent
dependency on `source-rules.md`'s column order and a first one on `categories.md`'s, and neither
file was told, which is the exact failure mode `source-rules.md` itself warns about in the
sentence this diff added a violator next to.

### Watch-items carried forward

W1-W8 stand as recorded. New:

- **W9** — two independent positional parsers of `source-rules.md`'s column contract
  (`mcp/server.py::_source_map_check`, `check_targets.py::_source_kind_map`/`_decay_windows`), a
  third parser (`check_targets.py::_category_trigger_kinds`) of `categories.md`'s, none sharing
  code. Two-adapters-real for a shared parser exists as of this diff, but extracting one means
  moving code out of `mcp/server.py`, which C9 reserves for a recorded trigger. **Trigger for the
  cut: the first time the two parsers actually diverge in behavior on the same input, or a third
  independent positional parser of either table appears.** Until then, the mitigation is finding 1
  above — both readers named in both files, so a future column edit is at least discoverable by
  grep even though nothing yet fails it mechanically for `check_targets.py`'s copy.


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


---

## 2026-09-07 — `ticket/21` @ f49a8e2 vs `origin/main`

"candidate-marketing: the supply-led motion and the buyer list (#21)" — wave 4, judgment tier.

### Modules touched

| Module | Change | Couples to |
|---|---|---|
| `skills/candidate-marketing/SKILL.md` | new (220) | `../recruiting-support/references/categories.md` (:23, :37), `.../candidate-profile-contract.md` (:60), `../recruiting-support/SKILL.md` (:45), `../hiring-triggers/references/target-contract.md` (:88, :142), `.../source-rules.md` (:94, **cells quoted**), `../hiring-triggers/SKILL.md` (:108), `../role-brief/SKILL.md` (:13); names `connectors/apollo.connector.json`, `tools/check_targets.py`, `tools/relock.py`, and `docs/architecture/conventions.md` C11 **by number** (:149) |
| `skills/candidate-marketing/references/buyer-classes.md` | new (137) | the eight-class vocabulary (`contract.json:118-127`, restated in `categories.md:49-54`); `categories.md`'s `candidate-marketing` column (:17-26, **copied**); `source-rules.md` (:36, :43); `elicitation-playbook.md` (:53); `target-contract.md` (:87); names itself as the file `relock.py`'s window is set against (:131-137) |
| `skills/candidate-marketing/references/brief-shape.md` | new (207) | `../../role-brief/SKILL.md` as **parent text with a stated precedence rule** (:3-9) and `role-brief/assets/` (:197); `candidate-profile-contract.md` (:74); `hiring-triggers/SKILL.md` (:188) |
| `targets/hiddenlayer.json`, `targets/medici-brands.json` | `buyers[]` filled: 1 seed filled + 2 rows added; 1 seed filled + 1 seed left null with the finding written into `why` | `target-contract.md:163` (the `{name,title,apollo_id,why}` row) and `:171-183` (the Owned/Cached table); **not** `check_targets.py`, which validates no `buyers` key |
| `tools/relock.py` | +1 (`skills/candidate-marketing: 30`) | the C10 walk it already is; the reason is argued on the line and copies no number |
| `skills-lock.json` | new entry | per-directory hash; blind to all fifteen `../` citations above |

Gate re-run at HEAD: `relock.py` (which folds `check_targets.py`) exits 0, nine skills and four
targets clean.

### Findings

No Block. The three-file split is the right seam and the store decisions are read correctly; every
finding below is a deletion, a row in an existing table, or a recorded move.

1. **Concern — C1 / the split not paid for.** `SKILL.md:94-98` carries a Kind x
   `over_market_executive` table, and `:100-105` a paragraph, that duplicate
   `buyer-classes.md:40-49`'s `seeded by` column and `:70-81`'s gap section — the second
   near-verbatim for ~40 words ("a target of such a kind that already carries a seeded `buyers`
   array is usable, because the array is the fact and the cell is only the reasoning"). The
   table also quotes two `source-rules.md` cells verbatim and adds a derived **Buyer-bearing**
   yes/no column that exists nowhere else, so a `carve_out` row that later gains an
   `over_market_executive` cell leaves this table saying "no" with nothing red. Extracting
   `buyer-classes.md` buys locality only if the motion stops restating it; a three-way copy of the
   kind-to-buyer mapping inside one skill is the indirection taken without the locality. Fix:
   delete `SKILL.md:94-105`, keep `:92`'s sentence and point at `buyer-classes.md`'s `seeded by`
   column and its gap section, both of which already carry more than the deleted text. The
   deletion test cuts clean.

2. **Concern — C11, the placement clause, plus a hole in its mechanical half.**
   `SKILL.md:152-153` draws the owned/cached line for `buyers[]` from inside a writer, on the day
   it wrote. The store's contract already forbids exactly that:
   `target-contract.md:173-177` says the rule "lives as C11 in `docs/architecture/conventions.md`,
   so the three motions that write `targets/` inherit it rather than each re-deciding." The
   contract's own table places `buyers[].why` under **Owned** and leaves `name`, `title` and
   `apollo_id` in neither column — so the inheritance broke in the direction the sentence
   predicted. Two consequences, both live:
   - `check_targets.py:52`'s `CACHED_FIELDS` mirrors the contract's Cached row, not this SKILL.md,
     so `any_cached` (`:214`) never sees a filled buyer. A target carrying `name` and `apollo_id`
     with no `retrieved` exits 0. C11's mechanical half has a hole precisely where this diff
     writes.
   - `company-discovery/SKILL.md:67-69` reads the contract, not this file, when it meets a slug a
     `marketing` target already holds.
   **The lane's reading is right and is recorded as ruled**: delete `name`/`title`/`apollo_id` and
   they come back from `counterparty-source` at the same domain with the same title set at 0
   credits — re-fetchable, therefore cache; delete `why` and a dated reading of `source-rules.md`
   plus a judgment about who decides is gone — owned. The defect is postcode, not content. Fix:
   the three field paths belong in `target-contract.md`'s **Cached** row, written the way
   `postings_seen[].title` / `postings_seen[].first_seen` already split that same array-of-objects
   shape; `check_targets.py` gains the nested path. Both are outside this lane's footprint, so the
   in-footprint move is the one `buyer-classes.md:81` already models — name the contract's silence
   as a gap and file it, rather than resolving it from the writer.
   **The contract's silence is a gap, and it is this finding's fix, not a watch-item**: the table
   already demonstrates the nested-path notation, so `buyers[]` was half-placed, not unplaceable.
   - Sub-point, dependency direction: `SKILL.md:149` cites `C11, docs/architecture/conventions.md`
     by convention **number**. That is a runtime skill reaching past its store's own contract into
     this review's memory, and C-numbers are this file's index, not a stable interface. Second
     citer (`target-contract.md:175` is the first, and is the correct altitude). **Ruling: a skill
     cites the contract; the contract cites the convention.** One-way, and it already exists.

3. **Concern — C1 / C12, a copy across a directory boundary.** `buyer-classes.md:17-26`'s
   category x class matrix restates `categories.md`'s `candidate-marketing` column exactly, two
   lines under `:14`'s "Read off `categories.md`'s `candidate-marketing` column" — the #19
   finding-2 shape verbatim: the sentence disclaiming the copy sits on top of it. It is the copy
   most likely to rot unseen, because `candidate-marketing` holds a 30-day window and
   `categories.md` a 180-day one in a directory this lock cannot join (C12.3). It is also unused:
   Step 1 reads `buyers` off the candidate's own plan, so the runtime path never needs the default
   mapping at all. Fix: delete `:17-26`; `:14`'s pointer plus the big table's `class` column carry
   everything that remains true. Related, same copy: `:9` sends a reader adding a ninth class to
   `categories.md`, when the enum that validates is `contract.json:118-127` — and "a **fifth**
   value", in a file titled "The eight buyer classes", is the tell that the sentence came from
   `categories.md:15`, where four categories make "fifth" correct.

4. **Concern — W6's recorded trigger has fired; the move is not this lane's to make.** W6 recorded:
   "when the second `targets/` writer ships as a SKILL.md, `target-contract.md` moves out of
   `hiring-triggers/` to a directory neither writer owns." There are now **three** — `hiring-triggers`,
   `company-discovery` (shipped #20, after W6 was written) and `candidate-marketing` — and C11's
   last clause makes the move a consequence rather than a preference. This is not a hypothetical
   cost: finding 2's fix is out of this lane's footprint *because* the shared contract sits inside
   a sibling skill's `references/`. Recorded as fired and ticketed, **not** to be done in #21.
   Suggested destination when it is done: a directory neither writer owns, with `source-rules.md`
   left where it is for now (it is `hiring-triggers`' own judgment, not a store contract).

5. **Watch — the `buyers[]` row shape is unchecked.** `check_targets.py` validates that every
   `postings_seen` row carries all four keys and validates no key of a `buyers` row, while this
   diff makes `buyers[]` a written surface for the first time. Not this lane's file. **Trigger: the
   first `origin: marketing` target** — `buyer-classes.md:83-98` declares that record shape
   (`events: []`, partners in `buyers`) and nothing yet writes or checks one.

### Checked and cleared — not findings

- **The three-file split is the right seam, and it is depth rather than indirection.** SKILL.md is
  the motion; `buyer-classes.md` is the domain judgment (eight classes x who/seeded-by/whose
  domain/titles/what they decide); `brief-shape.md` is the deliverable's rules. The deletion test
  on each reference passes on locality, not on line count: the title sets rot on their own clock
  and are the file the directory's staleness window is set against (`buyer-classes.md:131-137`),
  while `brief-shape.md` is read while drafting a document and never while running the motion.
  Inlining either would put a 137-line judgment table and a 207-line rule set inside a step of a
  motion that reads neither at that moment. Matches the `hiring-triggers/` precedent exactly
  (SKILL.md + a judgment reference + a contract reference). Finding 1 is the split's price going
  unpaid, not evidence against the split.
- **The best-shaped coupling in the diff, worth naming as the counter-example C12 cites.**
  `brief-shape.md:3-9` states its dependency on `role-brief/SKILL.md` as a parent-text relation
  *and* states which governs on disagreement ("the inversion in this file is the one that governs a
  candidate brief"). That is an adapter absorbing a parent downward. Findings 1 and 3 are the same
  dependency with the absorption skipped.
- **W9 has not fired.** No new positional parser of `source-rules.md` or `categories.md` lands
  here: the only code change in the diff is one `WINDOWS` line, nothing reads
  `buyer-classes.md`, and both tables are read by eye, in prose. The new coupling to those two
  files is a **content copy** (findings 1 and 3), which is C1/C12's class and not W9's. W9's
  trigger — divergent behaviour between the two existing parsers, or a third — stands unfired.
- **The `WINDOWS` entry is correct at 30.** It matches `sourcing-sweep` and `coverage`, sits
  correctly between the 14-day live lists and the 180-day framing files, and is set by the
  directory's fastest-rotting file, which is what a per-directory window must be set by. The
  reasoning is argued on the line and copies no number, and `buyer-classes.md:136-137` names the
  coupling from the declaration's side without restating the value — C1's corollary done right.
  The cost accepted: re-verifying at 30 days re-reads a 207-line `brief-shape.md` that rots at
  `role-brief`'s 180-day rate. Correct trade; the alternative is a lock below directory
  granularity.
- **Dependency direction holds.** No core module imports the new skill; `relock.py`'s one line is a
  declared window in a map that is already a walk (C10). `targets/` stays written by skills through
  the filesystem, and the served write surface is untouched.
- **`retrieved` is right on both targets** (`2026-09-07`, the day of the fill), so `SKILL.md:152-153`'s
  refresh rule is satisfied — though same-day writes leave it unexercised, which is why finding 2's
  mechanical half matters.
- **`SKILL.md:158-159`'s claim about `check_targets.py` is accurate** — verified against
  `_contact_shaped_strings`, which does walk every string leaf for an email or phone shape.
- **`SKILL.md:166-178`'s "four things it will not let you skip"** is a précis of four of
  `brief-shape.md`'s six rules with the authority named first ("`references/brief-shape.md` is the
  authority ... Read it before drafting a word"). A précis under a named authority is the right
  shape and not a C1 copy; it becomes one if it grows the remaining two rules or acquires their
  content.

### Verdict

Net **deepening**. The seam is drawn in the right place — a motion, a domain-judgment declaration
whose rot rate sets the directory's window, and a deliverable's rules stated as an inversion of a
named parent — and the store reading behind `buyers[]` is correct on the deletion test in both
directions. What the diff does not do is pay for the seam: the motion restates its own declaration
in two places and the declaration restates a sibling's table in a third, all three across boundaries
no lock can see, which is C12's exact shape and the reason C12 was promoted this pass.

### Watch-items carried forward

W1-W5, W8 stand as recorded. W9 stands, unfired (see above).

- **W6 — fired, and re-recorded as an action.** No longer a watch: three `targets/` writers now
  ship as SKILL.md. Finding 4 above. It stops being a watch-item when the move lands or a ticket
  declines it with a reason.
- **W7 — promoted to C12 this pass**, on three occurrences: #19's cross-skill citations, #45's
  `check_targets.py`-against-two-tables, and this diff's fifteen `../` citations across four
  siblings. C12 adds the clause the three occurrences share and W7 only implied: a citing skill
  whose window is longer than the cited file's may not copy its content, because the copy outlives
  the original by the difference.
- **W10** — `buyers[]` has a declared row shape and no mechanical check, with a `marketing`-origin
  record shape declared and never written. Finding 5's trigger.


---

## 2026-09-07 — `ticket/23` @ 08b7350 vs `origin/main`

"so-what: one pair in; the card shown, then the tier the bindings allow (#23)" — wave 4, judgment
tier. The delivery layer, and the first skill to ship a **reader over `targets/`**.

### Modules touched

| Module | Change | Couples to |
|---|---|---|
| `skills/so-what/SKILL.md` | new (215) | `references/card-shape.md`, `scripts/pairs.py`; `../hiring-triggers/references/target-contract.md` (the fence, **wording restated**), `../recruiting-support/SKILL.md` (the five outreach floors), `.../categories.md`, `.../jd-input-contract.md` (**slug rule re-derived**, :168-171), `../candidate-marketing/SKILL.md` + `references/brief-shape.md`, `../role-brief/SKILL.md`, `../recruiting-support/scripts/record.py` (invoked); `bindings.json` and `connectors/apollo.connector.json` read as the tier table's authority; `docs/architecture/conventions.md` **C11 by number** (:92) |
| `skills/so-what/references/card-shape.md` | new (171) | `../../role-brief/SKILL.md` and `../../candidate-marketing/references/brief-shape.md` as parent texts, neither rewritten (:5-8 — the C12 counter-example shape, done right); `../../../connectors/apollo.connector.json` (:113); `scripts/pairs.py` (:38); C11 by number (:31) |
| `skills/so-what/scripts/pairs.py` | new (373) | reads `targets/*.json` (walk, C10), `profiles/<id>.json`, `relationships.jsonl` — **first code reader of the warmth record**; stdlib-only, imports nothing in-repo, writes nothing; hardcodes the four categories (:47-49); `ROOT = parents[3]` (:45); C11 by number (:26) |
| `judgments.jsonl` | new file, 2 rows | written through `record.py record --unlisted`; row 1's `role` is a **hand-derived pool id** for a posting whose `postings_seen[].pool_id` is `null` |
| `tools/relock.py` | +1 (`skills/so-what: 30`) | the C10 walk it already is; the reason is argued on the line and copies no number |
| `skills-lock.json` | new entry, `verified: 2026-09-08` | per-directory hash; blind to every `../` citation above. (Note: the stamp is a day ahead of the review date, so the 30-day window runs from tomorrow.) |
| `field-reports/audits/2026-09-08-so-what-run.md` | new (215) | evidence, in the directory `2026-09-07-hiring-triggers-run.md` already established; outside the lock and outside every gate, correctly |

Gate re-run at HEAD: `check_targets.py` clean on four targets; `pairs.py` runs as documented
(3 of 4 targets shown, the `medici-brands` exclusion named, every branch exercised).

### Findings

No Block. The seam the lane was asked about is drawn in the right place — the ruling is stated
under "checked and cleared" — and every finding below is a line, a name, or a filed gap.

1. **Concern — C1 / C10, and the one silent-miss failure mode in the new reader.**
   `pairs.py:47-49` carries `CATEGORIES = ("ic", "functional_leader", "executive",
   "over_market_executive")` as a module constant, under a comment that says "this list is read,
   never extended here" — C1's corollary exactly: the comment is evidence the value should be read,
   not evidence it need not be. The vocabulary is declared machine-readably in
   `contract.json:24-31` (`query_fields.category.vocabulary`), in prose in `categories.md`, and
   `check_targets.py:217` already **derives** it from `categories.md` and reds when a target's
   `implied_seats` keys are not exactly that set. So a fifth category lands like this: the gate
   reds every target until each writer adds the key, the writers add it, and `pairs.py:241`
   iterates four — reporting no branch for the fifth, for every candidate, with exit 0. A checker
   carrying a list, in the module whose whole reason for existing is that the wrong answer is
   plausible rather than an error. Fix, cheapest and seam-preserving: iterate
   `sorted(record["implied_seats"])` per target — the record already carries the keys and the gate
   already guarantees them — or read `contract.json`'s vocabulary. Do not import `check_targets`.

2. **Concern — dependency direction: the ruling recorded in the previous entry, reproduced three
   times. Promoted to C13 this pass.** The #21 entry ruled, in these words: "**a skill cites the
   contract; the contract cites the convention.** One-way, and it already exists." This diff adds
   `SKILL.md:92`, `references/card-shape.md:31` and `scripts/pairs.py:26`, each citing **C11 by
   number**. C-numbers are this file's index, assigned in promotion order; a runtime module citing
   one has reached past its own store contract into the review layer. `check_targets.py` is not the
   same case and stays as it is — the gate tier and the convention tier are one altitude. Fix, one
   line each: cite `target-contract.md`'s **Cached** / **Read, never stored** rows, which say the
   same thing at the altitude the skill already depends on. Promoted rather than re-ruled because a
   ruling that lives only in the log is one a lane has to have read.

3. **Concern — C3: the module states a refusal contract and honours it for one of the two stores it
   reads.** `pairs.py:123-129` declares `TargetUnreadable` with a stated reason ("a target that
   vanishes from this reader is a company that silently stops being offered to the whole bench"),
   and `cmd_pairs:334-336` turns it into `refused: …` + exit 2. `read_warmth:141-146` reads the
   second store with a bare `json.loads(line)`. Both halves verified by running it:
   - a `relationships.jsonl` holding one unparseable line raises `json.decoder.JSONDecodeError`
     straight out of `main` as a traceback — the same class of input, two interfaces;
   - `{"entity": "BetterHelp", "warmth": "warm"}` with no `basis` prints `shown. warmth warm`,
     a bare `warm` assertion. `recruiting-support/SKILL.md:206-207` says `basis` "is required
     precisely so a `warm` reading can never be a bare assertion", and `pairs.py:67-68` restates
     that invariant in the docstring of the dataclass that then carries `basis: str | None = None`.
     The interface has widened toward the implementation at the one field where warmth is a floor.
   Fix: wrap the line parse in this module's own refusal, and make a `warm` row with no `basis`
   refuse by name (or read `cannot_check` with the malformed row named) rather than passing through.

4. **Concern — C8's shape one rung down: a join key re-derived where the store already declares
   it.** `SKILL.md:168-171` tells the operator to write the ledger row's role side as "the pool id
   that posting will carry when `posted-demand` graduates it, derived by the stated slug rule
   (`jd-input-contract.md`)", and `judgments.jsonl:1` duly carries
   `betterhelp--manager-business-analytics-insights`. `targets/betterhelp.json`'s row for that
   posting is `{"posting_id": "5385506008", …, "pool_id": null}`, and `target-contract.md:188` says
   `pool_id` "is `null` until that posting is formatted to the JD input contract and enters
   `pool/`, and is filled then" — the store already owns this exact join and states when it becomes
   knowable. The row therefore predicts another module's future output by a second, unchecked
   implementation of its rule (`&`, the comma, the ampersand — none of it recomputed anywhere),
   into an **append-only, owned** store where a wrong row cannot be corrected, only followed. Fix:
   read `postings_seen[].pool_id`; when it is null, record the `posting_id` — the board's own
   durable locator, and the field `check_posting_still_open` takes — and say the pool id is not
   knowable yet. That is the honest state and it is one this repository already writes.

5. **Concern — seam misplacement: the second fence is decided in a reader, and the store's two
   readers now disagree.** `target-contract.md:96-99` states the `confirmed_by: null` fence and
   names `so-what` as the excluder — that rule was inherited correctly. Nothing in the contract
   says an expired target may not be shown. `pairs.py:189-190` decides it, on the day of the run,
   inside one consumer. The contract's `decays` section says the *opposite emphasis* for its other
   reader (`:133-136`: a passed date "shows as a **negative** number of days rather than being
   hidden, because an expired target still sitting in `targets/` is the more urgent case, not a
   lesser one"). Both readings are defensible; what is not is the store being silent while two
   readers of it diverge. This is C11's placement clause turned around onto the read side: the line
   is drawn once, at the store's own contract, not per-reader. `target-contract.md` is out of this
   lane's footprint, so the in-footprint move is #21's: name the contract's silence as a gap and
   file it. Recorded here as filed.

6. **Concern — C2's second half, ruled in the #19 entry and unpaid twice here.** Two declarations
   gain their first or second code reader and neither is told:
   - `target-contract.md` names `tools/check_targets.py` (:80) and has a whole section on what
     `verify.py` does with a target (:220-225). It does not name `scripts/pairs.py`, the reader
     that implements its own `confirmed_by` fence.
   - `recruiting-support/SKILL.md:199-210` (the warmth record) names no reader at all;
     `read_warmth` is its first, and it also fixes an **unstated join** — `entity` matched against
     the target's `company` string verbatim. Neither store's contract says those two fields join,
     so a relationships line reading "BetterHelp, Inc." against a target company "BetterHelp"
     reads `cannot_check` silently, and `cannot_check` is the reading the skill treats as honest.
   Both files are outside the footprint. Filed, with the fix stated: one line in each naming the
   reader and what it takes, plus one sentence in the warmth record naming the join key.

7. **Concern — C10 / C7: the new module lands outside the one hand-kept registry that could make it
   loadable, and it is the fifth to do so.** `.claude-plugin/plugin.json`'s `skills` array lists
   five directories — `recruiting-support`, `posted-demand`, `role-brief`, `recruiting-service`,
   `deployment-audit`. `skills/` holds ten. `hiring-triggers` (#19), `company-discovery` (#20),
   `coverage` (#22), `candidate-marketing` (#21) and now `so-what` are absent, and three
   architecture reviews have gone past it. `README.md:45` carries the matching stale claim ("Three
   directories under `skills/` carry references and no `SKILL.md` yet"). The list is the exact
   shape C10 was promoted for, and worse than the instances that promoted it: either the array is
   load-bearing, in which case half the tree is dark to a plugin consumer, or it is redundant
   under directory auto-discovery, in which case it is a list that can only ever be wrong. The
   half-state is the defect and nothing says which half is true. Fix: `relock.py` already walks
   `skills/*/` — red on a directory absent from the manifest, or delete the array with a dated
   reason in the manifest. Pre-existing and out of footprint; filed as W11.

8. **Watch — the extraction's locality is won once and paid for four times.**
   Canon W1 asked for "one reader that filters `targets/`, not a rule each caller restates". The
   reader landed; the restatements stayed, inside the new directory. The decay exclusion's
   reasoning is written four times — `SKILL.md:71-72`, `card-shape.md:148-149`, `pairs.py:181-182`
   (docstring) and `pairs.py:190` (the message itself, which is the one that reaches a reader) —
   and the `confirmed_by` fence three. Inside one lock entry, so there is no C12.3 staleness
   arithmetic; the copy that does cross a window boundary is the fence wording taken from
   `target-contract.md` (14d) into a 30d directory. Not raised as a Concern because a SKILL.md must
   tell the model *why* it runs the fence and an honesty rule is that skill's contract with the
   model — but `pairs.py:181-182` restating `:190`'s own message, one screen apart, is the copy that
   fails the deletion test outright. **Trigger: the next skill that ships prose restating a rule its
   own script already enforces.**

9. **Watch — `CategoryRead` carries a target-level branch.** `pairs.py:194-214`: `POSTING` fires on
   `board.slug` + `postings_seen`, neither of which varies by category, so the branch and its
   backing detail repeat once per category in both renderings — visible in the run above, where
   `betterhelp` prints "board betterhelpcom, 15 posting(s) seen" four times and `--json` carries it
   four times. The interface says "which role branches serve one (target, category)" and a third of
   the body answers a target-level question. Minimal fix if it grows: `posting` on `TargetRead`, the
   two category-varying branches on `CategoryRead`. Not worth the churn today.

10. **Watch — `pairs.py:45`, `ROOT = Path(__file__).resolve().parents[3]`.** The first skill-local
    script to encode the repository layout; `coverage/scripts/read_coverage.py` and
    `recruiting-support/scripts/record.py` both require their paths and compute no root. It is only
    a default, `SKILL.md:66` passes both paths explicitly, and nothing depends on it today.
    **Trigger: a second skill script computing a root, or the first load from a path where
    `parents[3]` is not the plugin root** — at which point the default belongs in the skill's
    invocation, not in the script.

### Checked and cleared — not findings

- **The lane's question, ruled: a third reader over `targets/` is the right seam, and the premise
  that there were two is off by one.** `verify.py` reads `--pool DIR` and contains no reference to
  `targets/` at all; it is generic over a record directory and `target-contract.md:220-225`
  describes what happens when it is *pointed at* one. So the real question is `check_targets.py` vs
  `pairs.py`, and they take disjoint slices of one store for different purposes at different times:
  the checker asks "is this record well-formed", answers `list[str]` at gate time over every target,
  and lives in `tools/`; the fence asks "may this target be shown to *this candidate*, and off which
  branch", answers a per-render read that also touches `profiles/` and `relationships.jsonl`, and
  lives in the skill that renders. Folding the fence into the checker would widen a gate's interface
  toward a renderer's needs and make CI depend on the profile corpus; folding it into `relock.py`'s
  exit code would make a card-eligibility judgment fail a build. The #19 ruling governs and is
  restated: two readers taking different slices of one prose authority is not a C2 violation — the
  obligation is the second half, list them, which is finding 6. **Do not extract a shared
  `targets/` accessor**: the shape knowledge overlap is field names, the two bodies share no logic,
  and one-adapter-hypothetical has not become two-adapters-real for anything but the record's key
  set — which finding 1's fix reads off the record itself.
- **The script earns its place on the owner's own rule, and the reader deliberately does not become
  a fourth positional parser.** A model that forgets the fence renders a *plausible* card for an
  unconfirmed company — a wrong answer, not an error. And `pairs.py` reads the **derived** `decays`
  field rather than re-deriving windows from `source-rules.md`'s column 6, so W9's trigger ("a third
  independent positional parser") stands unfired. That restraint is the diff's best structural
  decision after the seam itself: the derivation has one owner and the consumer reads the result.
- **Directory shape matches its siblings exactly.** Frontmatter keys (`name`, `description`,
  `capability_slots`, `generated_from`) match `candidate-marketing`, `hiring-triggers` and
  `company-discovery`; 215 lines sits mid-range against the ten SKILL.md files; SKILL.md + one
  reference + one script is `coverage`'s and `hiring-triggers`' shape. The SKILL.md/reference split
  passes the deletion test on locality: `card-shape.md` is read while *drafting a card* and never
  while running the motion, and `SKILL.md:87` names it as the authority before précising it — the
  shape the #21 entry already ruled acceptable ("a précis under a named authority ... becomes a C1
  copy if it grows their content").
- **Dependency direction holds, in both directions.** Nothing in `tools/`, `mcp/` or any sibling
  skill imports `pairs.py`; `pairs.py` imports only stdlib, touches no vendor tool, and writes no
  file. The server's write surface is untouched and `targets/` stays written by skills through the
  filesystem. The one new in-repo edge is prose: `SKILL.md` invoking `../recruiting-support/scripts/
  record.py`, which is the ledger's declared single funnel and the shape `candidate-marketing`
  already uses.
- **W8's join resolves for all three declared slots.** `counterparty-source`, `record-source` and
  `outreach-channel` are all keys in `bindings.json`; `vendor_people_search` and
  `vendor_sequence_create` are the correct `{connector.id}_{transforms[*].name}` joins against
  `apollo.connector.json` (`id: vendor`), and `apollo_emailer_messages_send_now` does carry
  `enabled: false`, as `SKILL.md:130` claims. The tier table's mixing of bound (`vendor_*`) and
  upstream (`apollo_*`) names is W5's shape, and it is disambiguated in place both times ("not
  exposed by the connector declaration at all"), which is the mitigation W5 asked for.
- **The `WINDOWS` entry at 30 is right and argued on the line**, matching `candidate-marketing` and
  `coverage`; `judgments.jsonl` was already in `.dockerignore`, so the new store does not reproduce
  C10.3; `field-reports/audits/` is the directory the hiring-triggers run record established.

### Verdict

Net **deepening**. The diff answers a watch-item with a real reader instead of a fourth prose
restatement, puts that reader on the correct side of the gate/render seam, and — the decision that
matters most — declines to re-derive `decays` from `source-rules.md`, so the store's one derivation
keeps one owner. What it does not do is finish the fence's own contract: the reader carries a
hand-kept category list where the record already carries the keys, honours its refusal contract for
one of the two stores it reads, and derives a join key the store declares a field for — three places
where the module's interface is narrower or wider than its stated one, all fixable in a line each.

### Watch-items carried forward

W1-W6, W8, W9 stand as recorded. W7 remains promoted (C12). New:

- **W11 — `.claude-plugin/plugin.json`'s `skills` array**, five of ten directories, five consecutive
  skill tickets landing outside it, and no statement of whether the array is load-bearing at all.
  Finding 7. It stops being a watch when `relock.py` reds on the divergence or the array is deleted
  with a dated reason.
- **W12 — a rule restated in prose beside the script that enforces it.** Occurrence 1: this diff's
  decay reasoning, four times in one directory (finding 8). Occurrence 2 would be the next skill
  shipping a script plus the prose it makes redundant. Third promotes a convention, and the
  candidate wording already exists in canon W1: one reader, not a rule each caller restates.

**Promoted this pass:** C13 ("a runtime module cites its store's contract; the contract cites the
convention") on five sightings across #21 and #23, after the ruling was recorded in this log and
reproduced in the next diff.

**Addendum, 2026-09-08 (`844db51`).** Findings 1, 3 and 4 are fixed in the shipped commit:

- **1 (C1/C10, the hand-kept category list)** — the constant is gone. `category_cells` reads the
  keys off the record's own `implied_seats` (`skills/so-what/scripts/pairs.py:275-282`), which the
  gate already guarantees, and the profile's `category` is checked against `contract.json`'s
  declared vocabulary (`:435-437`) rather than a copy. Proved on a fixture: a fifth key on a target
  is reported as its own row instead of being silently omitted, and an off-enum profile category
  refuses by name.
- **3 (C3, the half-covered refusal contract)** — both halves closed at `:189-209`. A malformed
  `relationships.jsonl` line refuses by its 1-based number instead of raising a bare
  `JSONDecodeError` out of `main`, and a `warm`/`cold` row with no `basis` refuses rather than
  rendering the bare assertion the record's contract exists to make impossible. The empty-directory
  case is closed alongside them: a mistyped `--targets` refuses instead of printing `0 of 0`.
- **4 (C8, the re-derived join key)** — `judgments.jsonl:1` carries role `5385506008`, the board's
  own `postings_seen[].posting_id`, with the note recording that `pool_id` is still `null` and the
  pool id is not knowable until `posted-demand` graduates the posting. The slug rule is no longer
  re-implemented here, and `SKILL.md` states the read-off-the-target rule for future rows.

**Finding 2 (dependency direction) was fixed in-lane before the PR opened** — see the C13 evidence
correction in `conventions.md`, which this addendum is paired with.

**Findings 8, 9 and 10 carry coordinates computed against `08b7350` that do not resolve in the
shipped tree**, because the fixes above moved the file. Re-read them before acting: 9's substance
(`CategoryRead` carrying the target-level `posting` branch) and 10's (`ROOT = parents[3]`) are both
gone — the `posting` branch is reported once at target level, and the module now takes both stores
and the contract as required arguments like its siblings, encoding no repo layout. **8's substance
stands** and remains W12's first occurrence: the decay reasoning is still stated in prose beside the
script that enforces it, in `SKILL.md`, `card-shape.md` and `pairs.py`.

Verified by the theseus re-pass before merge.

---

## 2026-09-07 — `ticket/24` @ ab72961 vs `origin/main`

"search-init: derive, orchestrate and re-plan a candidate's `search_plan` (#24)" — wave 4's
entrant, and the first skill in the tree whose scripts directory holds more than one module.
## 2026-09-07 — `ticket/61` @ 81aeb55 vs `origin/main`

"make_judgment replaces record_judgment; ranking takes an exclude list and returns a trace (#61)" —
the owner's 2026-09-07 state-ownership ruling applied to the served surface, judgment tier.

### Modules touched

| Module | Change | Couples to |
|---|---|---|
| `skills/search-init/scripts/categories.py` | new (282) | `recruiting-support/references/categories.md` (whole table, positionally); `contract.json` `query_fields.search_plan.shape` + `query_fields.category.vocabulary`; `ROOT = parents[3]` |
| `skills/search-init/scripts/derive.py` | new (337) | `categories.py` (`FromProfile`); `references/replan-moves.md` (read on a module-global default path); `coverage`'s JSON payload keys by literal; `mcp/server.py:1307-1309`'s three state words, restated |
| `skills/search-init/scripts/plan.py` | new (294) | both siblings, by alias and by five named imports; `profiles/` I/O; `read_coverage.py report --json`'s payload |
| `skills/search-init/references/replan-moves.md` | new (59) | `read_coverage.py:133-139`'s `CoverageReading` members, copied; `categories.md`'s motion-block cell names, joined unchecked |
| `skills/search-init/SKILL.md` | new (182) | four `../` citations into two skill directories, each stating what it takes |
| `profiles/fixtures/*.json` | new (3) | introduce two top-level profile fields (`titles`, `stack`) that no contract declares |
| `tools/relock.py` | +3 (`WINDOWS`) | walk already covers the directory; entry is 90d, argued on the line |

Dependency direction is one-way and clean: nothing in `mcp/`, `tools/` or a sibling skill imports
any of the three; `categories.py` imports stdlib only; the edge to `skills/coverage` is a JSON file
passed on the command line rather than a code import, which is the right adapter for a 30d module
read by a 90d one.

### Findings

1. **Block — C10/C1: `PROFILE_SOURCE` is a hand-kept list of the table cells the code knows how to
   fill, and a cell outside it goes null in silence.** `derive.py:40`, consumed at `:115-118`.
   Reproduced: adding a `from the profile` cell for `company_discovery.stage` to `categories.md`
   yields `"stage": null` in the written plan and the gap line *"priya-backend-ic.json carries no
   None"*, exit 0. That is exactly the failure this script's existence is argued on
   (`SKILL.md:4`: "a five-block table lookup done by hand produces a plausible wrong plan rather
   than an error") reproduced by the script itself, and it is C10's shape — a check carrying a list
   of the things it checks — inside the module whose sibling's docstring says no cell of the table
   is retyped. The key space is wrong as well: `:115` keys on the last dotted segment, so
   `posted_demand.titles` and any future `<motion>.titles` collide with nothing said. Minimal fix:
   `_resolve` raises `PlanError` naming the cell when `PROFILE_SOURCE` has no entry — one branch,
   and it must land whatever is decided about where the map lives.
2. **Block — C3: the refusal contract does not survive the declarations, at six sites.** Four
   reproduced against copied trees:
   - `plan.py:238` — a malformed `--coverage-json` raises `JSONDecodeError` out of `main`, one
     screen below `_read_profile:79-85`, which guards the identical read correctly.
   - `categories.py:107,118` — a malformed or absent `contract.json` raises `JSONDecodeError`;
     `:221` — an absent `categories.md` raises `FileNotFoundError`. Both are caught nowhere.
   - `derive.py:262` — an absent `replan-moves.md` raises `FileNotFoundError`.
   - `derive.py:295` — `replan-moves.md` naming a cell `categories.md` has no column for raises
     `KeyError: 'nonesuch'`. Also C8: an unchecked name join between two declarations.
   - `derive.py:319` and `plan.py:222` — a coverage payload missing `grouped_by`, `name`,
     `excluded` or `returned` raises `KeyError`.
   Same class as the first review's finding 2 and #23's finding 3. The tool's stated interface is a
   named refusal and exit 2 (`plan.py:259, 288-290`); it honours that for every profile input and
   for none of the four declaration inputs.
3. **Concern — C12.3/C8: the reading names cross a 30d→90d window boundary as a copy, and the join
   is unchecked, so a rename reads as a deliberate no-op.** `replan-moves.md:19-22` copies all four
   members of `read_coverage.py:133-139`'s `CoverageReading` into its own first column.
   `derive.py:322-323` reports an unrecognised reading in the identical words used for `HEALTHY`'s
   declared no-op — reproduced, byte-identical: `no block is widened for HEALTHY` beside `no block
   is widened for SOURCE_DRIED_UP`, plan unchanged, exit 0. `replan-moves.md:8-13` argues C12
   carefully and correctly for the reading→*sentence*, then copies the reading→*name*, which is the
   join key and therefore the one copy that had to be checked. Fix: refuse on a reading the moves
   table does not name — one branch at `derive.py:322` — so a declared no-op stays a note and an
   unknown reading becomes a refusal.
4. **Concern — seam misplacement: `derive.py` is a second declaration reader and its own docstring
   says it is not.** `derive.py:5` states "Reads no file and writes none"; `:29` holds a
   module-global path, `:259-273` reads and positionally parses `replan-moves.md`, and `:314` calls
   it with no argument, so `plan.py` cannot inject it. `plan.py:55` defines the same constant and
   never uses it. `read_replan_moves`'s row split (`:261-265`) is a verbatim copy of
   `categories.py:98-102` — the fifth instance of this repository's table-row idiom, and the first
   one that is a copy of a function in the same directory. Fix: move `read_replan_moves` into
   `categories.py`, where it is the same class of job and gets `_table_rows` for free, and pass the
   moves table into `replan` the way `table` and `counts` are already passed. That makes the
   docstring true and makes `replan` refutable without a bench, which is the split's whole claim.
5. **Concern — coupling leak: the multi-category thickness rule is implemented in the algebra and
   restated in the printer.** `plan.py:128-139` (`_thickness_from`) reaches into
   `table[name].properties["market_thickness"]` — `categories.py`'s internal dict layout, reached
   from the verbs module without importing the type — and re-derives in prose what
   `derive.py:154-156` decided in code. Two modules must now change together for one reason: change
   the merge and the sentence lies with nothing failing. Fix: `derive_plan` returns the provenance
   beside `gaps`; `plan.py` prints it.
6. **Concern — C2/C12.1: both declarations this skill reads gain a reader and neither names it, for
   the third consecutive diff.** `categories.md` has no Readers section at all and is now read by
   three modules (`check_targets.py:113`, `mcp/server.py`'s prose list, `categories.py`);
   `check_targets.py:16` already says so ("which neither doc names yet") and nothing has acted on it.
   `candidate-profile-contract.md` names `search-init` the skill (`:59,62,88,91`) but no script, and
   does not declare `titles` or `stack` as top-level fields at all — they exist only on the three
   new fixtures, and `derive.py:40` joins to them. #45 filed this, #23's finding 6 filed it again
   out of footprint, and this diff is the third. The edit is one line per file and it is inside
   *this* footprint by any reading, because this diff is what makes the citation load-bearing.
   **C2 sharpened this pass** — see below.
7. **Watch — PEP-723 headers on two modules that are not entry points.** `categories.py:1-4`,
   `derive.py:1-4`. In this tree `# /// script` is the marker for `uv run --script`, and
   `SKILL.md:116` names only `plan.py`. A dependency ever declared in an imported module's block is
   silently ignored by the run that imports it; all three are `dependencies = []` today, so this is
   latent. First occurrence of a multi-file skill scripts directory. **Trigger: the second one, or
   the first non-empty `dependencies` list in a module that is imported rather than run.**
8. **Watch — W10 reappears, twice, once dead.** `categories.py:39` and `plan.py:54` both compute
   `ROOT = Path(__file__).resolve().parents[3]`; `plan.py:54` and `:55` are both unused. #23's
   addendum recorded W10's substance as gone, on the fix "the module now takes both stores and the
   contract as required arguments like its siblings, encoding no repo layout". This is occurrence 2
   of a skill script encoding the repository layout, and the first where the encoding is dead code.
9. **Watch — W11's count is six of eleven.** `.claude-plugin/plugin.json`'s `skills` array still
   lists five directories; `search-init` is the sixth consecutive skill to land outside it. Out of
   footprint, unchanged in substance from #23's finding 7.
10. **Watch — `skills-lock.json`'s new entry is stamped `verified: 2026-09-08` on a commit dated
    `2026-09-07`.** A stamp dated ahead of its own content commit starts the 90-day window a day
    early and makes `relock.py`'s "Nd old" arithmetic report a negative age as clean. One entry, one
    day; it matters only because `relock.py` is C7's named mechanism in this repository.
    **Trigger: a second forward-dated stamp, or any window where the drift is more than a day.**

### Checked and cleared — not findings

- **The three-way split is a real seam, not depth-free layering, and the lane's own question
  resolves in its favour.** `categories.py`'s interface is three functions over a 282-line body that
  absorbs the entire positional-parse-plus-contract-join problem, and the absorption is proved:
  renaming `categories.md`'s `demand visibility` header refuses by name against `contract.json`'s
  declared key, and editing the thickness word-to-count table without the row's own
  `expected_thickness` refuses naming both — verified on copied trees. Nothing above that module
  knows a column index exists. `derive_plan`'s interface (`profile, table, counts, today, label ->
  (plan, gaps)`) is the narrowest in the diff over its widest body. Both pass the deletion test in
  the strong direction: inline the reader and the verbs module grows regex column-matching; inline
  the algebra and the widening becomes unrefutable without a bench on disk, which in a repository
  with no test suite is the only refutation there is. The proportion is right — two deep modules and
  a thin verbs shell, not one deep module cut into three shallow ones. Findings 4 and 5 are two
  concerns that crossed the wrong seam, not evidence against the seams.
- **`derive.py` importing `FromProfile` from `categories.py` is the correct direction.** The type is
  produced by the reader and consumed by the algebra, so the import follows the data; the inverse —
  the algebra owning the sentinel — would make the declaration reader depend on its consumer, which
  is the direction that would be a leak. It earns the dependency by being a value type rather than a
  marker: `.text`, `.levels` and `.required` (`categories.py:66-78`) are what stop `derive.py`
  re-parsing cell prose. The one thing running backwards is `derive.py:96`, where the algebra
  *constructs* a `FromProfile` by joining two cells' words with `categories.md`'s own `·` separator —
  the same character `categories.py:161` splits on. That is the declaration's formatting convention
  flowing up through the adapter. Fix if it grows: a `merge` classmethod on the type, in
  `categories.py`.
- **The `algebra.` / `table_reader.` alias style is the good half of the coupling surface and should
  be the convention.** Thirteen names cross `plan.py`'s import block: two module aliases (8 call
  sites, each of which reads as "which module answers this"), two error types, and four key
  constants. The aliases and the error types are right. The four constants are the leak: `PLAN_KEY`,
  `CATEGORY_KEY`, `COVERAGE_KEY` and `ELICITED_KEY` are *declaration* names living in the algebra
  rather than the declaration reader, and `derive.py:36`'s own comment admits it ("contract.json's
  own key for the reading column"). Under the diff's stated split they belong in `categories.py`, or
  better are read off the shape the reader already returns. Too small for a Concern on its own;
  recorded because it is C1 at one remove. `plan.py:191`'s `runs: motion != COVERAGE_KEY` is *not*
  part of it — a fifth motion column would default to `runs: True`, which is the honest default.
- **The C12 prose is the best-shaped instance in the tree, and finding 3 is the one gap in it.**
  `SKILL.md:168-182` states what it takes from each of the six things it cites, one clause each
  ("takes the whole authority", "takes the shape", "takes the entry condition and nothing else",
  "takes the reading and prints that skill's own move string"); `replan-moves.md:8-13` names the
  window arithmetic (30d vs 90d) as the reason it declines a copy, and `:57-59` names its one reader.
  That is C12.1-3 executed deliberately rather than discovered in review, which no prior diff has
  done. It is worth naming precisely because the one thing that slipped through — the reading
  *names*, finding 3 — is the copy the argument's own logic condemns.
- **The fixture subdirectory is the correct seam and the reasoning is verified.** `mcp/server.py:285`
  and `:458` both glob `*.json` non-recursively, so `profiles/fixtures/` cannot be listed by a served
  tool, exactly as `profiles/fixtures/README.md:12-16` claims; `profiles/` is already in
  `.dockerignore`, so the new directory reproduces neither C10.3 nor C11's exposure. A `--fixtures`
  flag on the real bench would indeed have put the two one typo apart.
- **`relock.py` is untouched as a walk and the 90d window is argued correctly.** The `WINDOWS`
  addition is the declared-window half of C10's inverted check, not a return to the hand-kept list;
  `uv run --script tools/relock.py` reports all eleven directories clean. 90 sits correctly between
  `recruiting-support`'s 180 and `coverage`'s 30, and it is set by the citation with the shortest
  window, which is what a per-directory window must be set by.
- **C9 is untouched.** Nothing in the diff modifies `mcp/server.py`. The three state words
  `not_elicited` / `plan_missing` / `plan_stale` are now implemented twice — `mcp/server.py:1307-1309`
  and `derive.py:242-252`, the latter with two of the three as bare literals rather than named
  constants — but the duplication is forced by the single-file decision and is the shape C9 reserves.
  Not raised: `candidate-profile-contract.md:88` is the prose both read from, and finding 6's fix
  (name both readers on that line) is the whole available mitigation without reopening C9.
- **W9's cut stays reserved, and its count is now five.** `categories.py:91-102` is the second
  positional parser of `categories.md`'s table and `derive.py:261-265` the first of
  `replan-moves.md`'s, bringing the repository to five parsers of one idiom
  (`server::_source_map_check`, `check_targets::_source_kind_map`/`_decay_windows`,
  `check_targets::_category_trigger_kinds`, and these two). The cut W9 reserved — a shared parser
  extracted out of `mcp/server.py` — is still blocked by C9 and this diff gives no new reason to
  force it. The *within-directory* copy is free to fix and is finding 4.

### Verdict

Net **deepening**, with the split's own rule broken in two places. The diff cuts two seams this
repository has needed since `read_coverage.py` — a declaration reader that absorbs the positional
parse completely, and a plan algebra that can be refuted without a bench — and it proves the first
one works by refusing correctly on two different table edits. What it does not do is hold its own
line: the second declaration reader landed in the algebra (4), the derivation's provenance landed in
the printer (5), and the three joins that were left as code literals rather than read off a
declaration — the profile-field map (1), the moves-to-cells join (2), the reading-name join (3) —
are precisely and only where the module goes silent instead of red. Every fix is a branch or a move,
none is a rewrite.

### Watch-items carried forward

W1-W6, W8, W9, W11, W12 stand as recorded. W7 remains promoted (C12). W10, recorded as resolved in
#23's addendum, has **re-fired** — finding 8. New:

- **W13 — a PEP-723 `# /// script` header on a module that is imported, never run.** Occurrence 1:
  `categories.py:1-4`, `derive.py:1-4`, the first multi-file skill scripts directory in the tree.
  Finding 7 carries the trigger.
- **W14 — a stamp in `skills-lock.json` dated ahead of the commit it stamps.** Occurrence 1:
  `skills/search-init`, `verified: 2026-09-08` on `ab72961` (2026-09-07). Finding 10.

**Sharpened this pass:** C2 gains a corollary on *when* the reader-naming obligation lands, on three
consecutive filings that all deferred it as out of footprint (#45's W9 mitigation, #23's finding 6,
this diff's finding 6). The rule was already stated; what was missing was that a one-line edit to
the cited file is inside the footprint of the diff that adds the reader.

**Addendum, 2026-09-08 (`0bc82af`).** Both Blocks and Concerns 3, 4 and 5 are fixed in the shipped
commit; the C2 corollary this pass promoted is honoured in the one direction the lane's footprint
allows, and the other is filed.

- **Block 1 (`PROFILE_SOURCE` a hand-kept list, keyed on a non-unique name)** — closed both ways.
  The map is keyed on the whole dotted path (`posted_demand.titles`, `company_discovery.stack`), so
  the collision you named cannot happen; and a "from the profile" cell the map does not name now
  raises `PlanError` saying which cell, in the table's own words, and that the field has to be named
  in `categories.md`'s cell or added to the map. Reproduced with your own mutation — a `stage` cell
  rewritten to read from the profile — which now refuses instead of writing `null` and exiting 0.
- **Block 2 (C3, six sites)** — closed at all six. `categories.py` gains `_declaration` and `_prose`,
  through which every declaration read passes: a malformed `contract.json`, an absent `categories.md`
  and an absent `replan-moves.md` all refuse by name. `plan.py` guards the `--coverage-json` read the
  same way `_read_profile` guards its own, and `_needs` refuses a `moves[]` or `by_motion[]` row
  missing a key this reads. The `KeyError: 'nonesuch'` is now a named refusal at read time — see the
  next item.
- **Concern 3 (C12.3/C8, the reading-name join)** — closed. `read_replan_moves` name-joins the
  dotted paths against `categories.md`'s motion columns and refuses when the two declarations
  disagree; `replan` refuses a reading `replan-moves.md` does not name rather than reporting it in
  the words `HEALTHY`'s declared no-op uses. Your `SOURCE_DRIED_UP` repro now refuses naming the
  four readings the file does carry. `replan-moves.md` states both, and states why the copy that
  mattered was the join key rather than the prose.
- **Concern 4 (the seam)** — closed as recommended. `read_replan_moves` and the new
  `read_widen_constraints` live in `categories.py`, use its `_table_rows` rather than a copy of it,
  and are handed to `replan` as a `ReplanRules` value beside `table` and `counts`. `derive.py`
  opens no file: the only `Path` in it is the sibling-import line, and its docstring now says that
  is the test. `plan.py`'s duplicate constant is gone.
- **Concern 5 (provenance in the printer)** — closed. `derive_plan` returns a `Derivation`
  (`plan`, `gaps`, `thickness_from`) and decides the sentence where the merge happens; the printer
  states what it was handed and no longer reaches into `CategoryRow.properties`.
- **Q3's constants leak** — taken. `PLAN_KEY`, `CATEGORY_KEY`, `COVERAGE_KEY`, `ELICITED_KEY`,
  `STATUS_KEY` and `ELICITED_VALUE` moved to `categories.py`, where the declarations they name are
  read. `derive.py` and `plan.py` import them from there.
- **W13** — closed at its first occurrence. The PEP-723 headers are off `categories.py` and
  `derive.py`; neither has an entry point, and a header claiming otherwise is a claim nothing
  honours. `plan.py` keeps its own.
- **W10** — the dead `ROOT` and the duplicate `REPLAN_MOVES` are gone from `plan.py`.
  `categories.py` keeps its defaults and they stay overridable, which is what every guard above is
  reproduced through.

**Q4 and finding 6 (C2's new corollary) — honoured where the footprint allows, filed where it does
not.** The two declarations this diff adds — `references/replan-moves.md` and its constraint table —
both name their readers in the file, in the diff that adds them. The two it *reads* do not:
`categories.md` still names zero readers and now has three, and `candidate-profile-contract.md`
declares neither `titles` nor `stack`. Both live under `skills/recruiting-support/`, which #24's
`footprint:` declares a **read**, and the cycle brief's lane standing rules name doc reconciliation
from a lane as forbidden, verbatim. The corollary is right and the lane is not the place to break
the footprint contract to honour it — it is one edit, and the PR body carries it with the exact
rows, ranked as the change's headline finding alongside canon-conformance's Block 3, which needs the
same edit. **W14** stands as recorded.

Verified against the shipped commit by re-running all eleven guards; every one fires.
| `mcp/server.py` | 1574 → 1901 (+327; 555 lines touched) | new in-process import of the rendered `match.py` (`_match_module:360-370` → `embedding_cache_path`, `machine_snapshot`, `snapshot_dict`, `MatchContractError`) — a **second** contract with a file this repository may not edit, beside the documented CLI one `_run:246-259` drives; `record.py record` against a scratch ledger (`_shaped_row:667-699`); `$RECRUITING_RANKINGS_DIR` as a new written store (`_write_trace:488-517`); process-wide `sys.dont_write_bytecode` (`:73`) |
| ranking / judgment block | `:356-742` (~390 lines), six new helpers on two effect classes | shares `_run`, `Refused`, `SCRIPTS`, `_pool_dir`, `_bench_dir`, `_contract`, `_record_path`, `_held`, `_candidate_scope` with the rest of the file — **not** a seam (contrast W1's capture block, three shared names) |
| `$RECRUITING_RANKINGS_DIR` (`/data/rankings`) | new state directory, one JSON per ranking, unpruned | written by `_write_trace` only; read by `_load_trace:520-545`; its retention sentence lives in `Dockerfile:29-31` and `fly.toml:55-56`, **not** at `_rankings_dir():158-168`; read in prose by `skills/deployment-audit/SKILL.md` |
| `Dockerfile`, `fly.toml` | `RECRUITING_JUDGMENTS` out, `RECRUITING_RANKINGS_DIR` in | fly's `[env]` overrides the image's, and the diff says so on the line — the coupling is stated where it bites |
| `contract.json` | `1.1.0` → `2.0.0` | `tool-contract.md:3` states the bump and what made it major |
| `skills/recruiting-service/references/tool-contract.md` | +93 | the served surface, restated accurately and in full |
| `skills/deployment-audit/SKILL.md` | +38 | a grep over `mcp/server.py` plus a **hand-kept allowlist of permitted write sites** in that file |
| `skills-lock.json` | `recruiting-service` and `deployment-audit` re-stamped, `verified: 2026-09-08` | `tools/relock.py`'s per-directory hash — which went green over two files in `recruiting-service/` that this diff falsified and did not touch (finding 1) |

Not touched and now stale: `skills/recruiting-service/SKILL.md:3`,
`skills/recruiting-service/references/silent-success.md:13,35,67,99`,
`skills/hiring-triggers/references/target-contract.md:213-218`.

### Findings

1. **Block — C7 + `ticket/19` finding 6(b), realised. The surface's own front door names a tool that
   no longer exists, and the one mechanical detector was re-stamped green over it in the same
   commit.** `skills/recruiting-service/SKILL.md:3` — the `description` frontmatter, which is the
   routing surface a cold agent reads *before* it loads anything — still says "Use BEFORE calling
   any recruiting-match tool (match_roles, match_bench, **record_judgment**, ...)". A caller that
   routes on that line calls a tool the server does not serve. `references/silent-success.md` is
   worse than stale: `:13` is a section titled "`record_judgment(unlisted=True)` writes a row every
   reader excludes", `:35` and `:99` describe its write path, `:67` sends a candidate's material to
   "`record_judgment`'s `note`". `unlisted` is not reachable from the network any more and the
   commit message says so. `tool-contract.md` **is** correct and thorough — but it is read after the
   skill is loaded, not before, so the accurate file cannot rescue the routing one.
   The shape half, and the reason this is a Block rather than a canon note: `skills-lock.json`
   re-stamped `skills/recruiting-service` to a new hash with `verified: 2026-09-08` in this same
   commit. That is `ticket/19` finding 6(b) happening for real — "`--refresh` re-stamps **every**
   drifted entry in one run, so a false positive on a skill nobody opened converts into a false
   `verified` date on it" — except here it is not a false positive but a true one, and the
   re-attestation covers two files whose content the diff falsified. The detector's interface is
   "this directory's reviewed content is unchanged since `verified`"; its implementation is "these
   bytes"; the gap swallowed two files. Minimal fix: the `description` line, and
   `silent-success.md` §1's premise; the re-stamp is then honest. Neither half is a rewrite. (#63
   is filed against the stamp mechanism; this is the content it stamped, which #63 does not cover.)
   Sub-point, same class, inside the file: `_bindings_name_check`'s docstring (`mcp/server.py:1477`)
   still cites `_dangling_reference` — "This repository already refuses a ledger row whose ids
   resolve to nothing (`_dangling_reference`)" — a function **this diff deleted**. The claim it
   makes is still true (`_shaped_row` delegates the same check to `record.py`); the name is not.

2. **Concern — coupling leak, third occurrence, and the pattern earns a convention.** There are now
   three in-process imports of a rendered sibling in this file: `validate_record`'s inline
   `sys.path.insert` + `import verify` (`:910-911`), `_coverage_module` (`:1644-1648`), and
   `_match_module` (`:360-370`). Two-adapters-real became three, and the third does something the
   first two did not: it puts the pattern on the **hot path** (`_pool_without:403` on every
   `exclude`d ranking, `make_judgment:724` on every judgment) and lets a provider fault flow **up**.
   Three live consequences:
   - `sys.path.insert(0, str(SCRIPTS))` runs per call, unguarded, in all three (`:367`, `:911`,
     `:1646`). On a long-lived HTTP server `sys.path` now grows one entry per ranking, forever.
   - `make_judgment:724` calls `_match_module()` **outside** the `try` that produces
     `{"refused": ...}`, and the `except (Refused, rendered.MatchContractError)` at `:733` cannot
     even be evaluated if that import failed. A missing or broken `match.py` surfaces as a traceback
     from a tool whose contract says a refusal is a value, not an exception. Same hole one layer
     down: an `ImportError` out of `_pool_without:403` escapes `match_roles:571-574`'s `except
     Refused`. The subprocess seam already absorbs exactly this — `_run:255-257` turns any script
     failure into `Refused` — so the in-process seam is the only adapter in the file that lets the
     provider's quirks travel upward instead of absorbing them down.
   - Nothing names the fact that this file now holds **two** contracts with a generated artifact it
     may not edit: the CLI the skill documents, and an unversioned Python API
     (`embedding_cache_path`, `machine_snapshot`, `snapshot_dict`, `MatchContractError`). A
     regeneration that renames any of the four reds `skills-lock.json` (coarse but real) and nothing
     else.
   Minimal fix, one function, and it is a seam move rather than a rewrite: `_rendered(name)` that
   inserts `SCRIPTS` once, wraps `ImportError` in `Refused`, and carries the docstring naming the
   second contract. The three existing helpers become one-line calls. **Promotion earned — see the
   bottom of this entry.**

3. **Concern — C11 asserted in a comment, contradicted by the control flow: a derived cache is
   load-bearing for a result it only caches.** `_rankings_dir():158-168` and the honesty note at
   `:182-190` both argue that a trace is rebuildable and therefore not state the caller cares about
   — the reason the ranking tools keep `readOnlyHint: True`. But `match_roles:583` and
   `match_bench:611` call `_write_trace` **after** the `except Refused` block has closed, so an
   unwritable `$RECRUITING_RANKINGS_DIR` (a full volume, a wrong mount, a stdio session under a
   read-only `TMPDIR`) destroys a ranking that already succeeded, as an `OSError` rather than as a
   refusal or a warning. A cache whose failure takes the answer with it is not a cache. Minimal fix:
   `_write_trace` answers `""` and appends one warning on failure; the ranking still returns, and
   `_load_trace`'s refusal already tells a caller what to do with a trace that is not there.

4. **Concern — C1 between code and code: one rule, three implementations, and the newest cites an
   authority it diverges from.** "What id does this file carry" is now answered by
   `_record_path:341-352` (id→path), `_id_of:373-384` (path→id) and `_record_id:483-485` (object→id)
   — three statements of `record.py::corpus_ids:202-219`'s rule, in one file, 140 lines apart.
   `_id_of`'s docstring says it is "the rule `record.py`'s `corpus_ids` applies, in the path-to-id
   direction"; it is not. `corpus_ids` **skips** a file it cannot parse and names it in `skipped`
   (no silent drop); `_id_of` gives it its filename stem, which is a different rule with a different
   consequence — a stem-named unparseable file becomes excludable by `exclude`. `_record_path`
   agrees with `corpus_ids` and disagrees with `_id_of`, in the same file, on the same question.
   The extension is defensible and its reasoning is written on the line; the citation is not.
   Minimal fix and it is the same fix as finding 2: with `_rendered("record")` in hand, `_id_of` is
   `corpus_ids`'s own answer or explicitly one clause more than it; `_record_path` scans over
   `_id_of` instead of restating it; `_record_id` inlines at its one call site (`:507`).

5. **Concern — depth regression: the interface "`match.py rank --json`, verbatim" widened toward the
   implementation, and the trace persists the widened object.** `_rank_full:437-438` writes
   `excluded` and `exclude_unmatched` **into** the report dict the rendered script produced, and
   `_write_trace:511` stores that augmented object under `"report"`. From `:438` on, "the report"
   means two different things depending on which side of that line a reader is standing, and
   `make_judgment:728-731` reads `ranked_from`/`model` off it as though it were still the script's.
   The three-tuple that would have kept them apart already exists — `_pool_without:418` returns
   exactly `(dir, removed, unmatched)` — and is flattened one frame later.
   Same finding's second half: the exclusion fact is now stored twice at two altitudes.
   `trace["exclude"]` (`:510`, what the caller asked for) and `trace["report"]["excluded"]` /
   `["exclude_unmatched"]` (what actually happened); `_trace_row:657` reads the outer one to say
   "You excluded it from that ranking", where the inner one is the field that knows. Minimal fix:
   `_rank_full` returns `(report, excluded, unmatched)`; the trace and the payload carry the
   server's own facts beside the script's report, at the altitude `exclude` already sits at.

6. **Concern — C2 + C12.1: the store's writer states a reason for a field that is not the field's
   reader, and one field has no reader at all.** `_write_trace:489-497` justifies every stored key
   as "everything `make_judgment` needs to build the machine's side of a judgment without ranking
   again". Two of the seven are not that. `k` (`:509`) is read by nothing, anywhere, in code or in
   prose — a declaration read by nothing, which is this repository's signature defect in data form.
   `query` (`:508`) is not read by `make_judgment` either (it reads `query_id`), and it **does** have
   a reader — in another skill directory: `skills/deployment-audit/SKILL.md` ("A trace under
   `/data/rankings` carries the query record and every ranked row, so it is evidence a ranking
   happened and what it saw"). That is C12.1's obligation unpaid, and it costs more than usual here,
   because `query` on a `match_roles` trace is a **whole candidate profile** written unpruned to the
   machine `deploy.md` calls the one holding the résumés, justified in its writer by a sentence that
   is not why it is there. Minimal fix, two lines: `_write_trace`'s docstring names the audit as
   `query`'s reader; `k` is dropped, or given the reader it obviously wants — `_trace_row:659-663`
   refuses a row below the cut with "is not in trace X", when the trace knows it was ranked and knows
   the caller was not shown it, and "that row was below your k of 10" is the honest refusal.
   Related, same store, C11's last clause and C1 together: the retention decision — "nothing prunes
   it yet; a retention window is a decision, not a default" — is written in `Dockerfile:29-31` **and**
   `fly.toml:55-56`, and not at `_rankings_dir():158-168`, which is the store's contract and the one
   place a reader of the code will look. One writer exists, so the store's contract correctly stays
   in the module (one-adapter-hypothetical); the sentence moves into it and the two deployment files
   point at it rather than restating it.

7. **Watch — a served tool name persisted into a cached artifact.** `DIRECTIONS:480` is
   `("match_roles", "match_bench")` — tool names — where the thing actually being distinguished is
   which corpus was the query side. `_write_trace` persists the string, `_trace_row:626-636` maps it
   back, and `:645-647` replays it into refusal prose ("call `{direction}` for this pair"). Rename
   either ranking tool and every trace on the volume answers by naming a tool that does not exist,
   with nothing joining the two — C8's shape one layer down, on data instead of on a registry. Not
   worth an abstraction today; traces are ephemeral and a rename is a major bump. **Trigger: a third
   ranking direction, or the first rename of a ranking tool.**

8. **Watch — the audit's write-site allowlist is not local to the writes it permits.**
   `skills/deployment-audit/SKILL.md` now carries the grep that proves the no-write property and an
   enumeration of the sites permitted to hit it: "Every hit must be inside a
   `tempfile.TemporaryDirectory()` block ... or in `_write_trace`". Two of the three new hits —
   `_pool_without:406` (`mkdir`), `:414` (`symlink_to`), `:417` (`copyfile`) — are inside a function
   that takes `tmp` as a **parameter**, so their safety is only checkable one frame up, at
   `_rank_full:429-432`. The allowlist is also a list of code sites in a 90-day-window skill
   directory the lock cannot join to `mcp/server.py` (C12.3's arithmetic). Cheap mitigations exist
   (name the guarantee at the hit, or have the skill say "or takes a `tmp: Path` from one").
   **Trigger: the first write site added to `mcp/server.py` that the skill's enumeration does not
   name** — at which point the grep still passes and the reading is wrong, which is the failure mode
   the skill exists to prevent.

9. **Watch, fired, out of this lane's footprint — a self-declared staleness trigger written in only
   one direction.** `skills/hiring-triggers/references/target-contract.md:213-218` says: "The ruling
   this contract depends on is that the surface stays read-only apart from the ledger append (chair,
   2026-09-07) ... Nothing mechanical enforces it yet; **if `tool-contract.md` ever lists a second
   write, this paragraph is the one that went stale.**" This diff removed the append. The paragraph
   is stale and the trigger it wrote for itself did not fire, because it anticipated the surface
   growing a write and not losing its only one. This is `ticket/19` finding 4 for the third time
   (an edge document asserting a property of `mcp/server.py`); the fix is one clause, and the ticket
   forbids this lane from touching it, so it is filed rather than done. The general lesson, worth a
   line when a fourth occurrence lands: **a staleness trigger stated as an inequality in one
   direction is half a trigger.**

### Checked and cleared — not findings

- **The pure/effectful decomposition is right, and it is depth rather than surface. This is the
  answer to the lane's own first question.** The split is by *effect class*, not by line count, and
  it is what makes the trace possible at all. Write side: `_rank_full` (subprocess) → `_cut` (pure)
  → `_write_trace` (filesystem), two call sites each; separating `_cut` is precisely what lets
  `_write_trace` receive the **uncut** report while the caller gets `k` rows, which the old
  single `_rank` could not have done without returning two things. Read side is the same trio
  mirrored: `_load_trace` (filesystem) → `_trace_row` (pure) → `_shaped_row` (subprocess), one call
  site each. The deletion test on the read-side three passes on locality, not on reuse: inlining
  them gives `make_judgment` a ~90-line body mixing three effect classes and five distinct refusal
  vocabularies. Six helpers is not too many for one idea when the idea crosses six effect
  boundaries. The one genuine over-cut is `_record_id` (finding 4), and it is over-cut for being a
  third statement of a rule, not for being small. `_exclusion_warnings:442-451` is a one-call-site
  pure helper inside another pure helper and would ordinarily fail the deletion test — it is cleared
  on family consistency instead: `_profile_warnings` and `_fixture_warnings` already establish "one
  named generator per warning kind" in this file, and a third that broke the pattern would cost more
  than the indirection does.
- **The best structural move in the diff, and it should be said out loud: a check was deleted by
  delegating it downward.** `_dangling_reference` — 25 lines of the server restating "both ids must
  resolve, naming the side, the id, the directory and the count" — is gone, and `_shaped_row:679-681`
  passes `--candidates`/`--roles` on **every** call so `record.py` makes the same refusal from the
  one place that owns it (verified against `record.py:276-291`, which names side, id, source and
  count exactly as the server's docstring claims). That is an adapter absorbing a rule downward
  instead of mirroring it, and it is C1 done right between two code modules. `_shaped_row`'s own
  shape is the same virtue: a pure interface (five arguments → one row) over a body that runs the
  real CLI against a scratch ledger in a `TemporaryDirectory`. Deletion test passes decisively —
  inlining it loses the only honest answer to "what would land", which is to let the script land it.
- **The exclusion mechanism is at the right layer, given the constraint.** The rendered scripts take
  a directory and this repository may not edit them, so "do not rank these ids" can only mean "hand
  them a directory without them" — symlinks, so no résumé is copied. The alternative seam (rank
  everything, drop rows after) was rejected for the right reason: it would make `k` and `ranked_from`
  lie, and `_cut:465-473` spends four lines making the denominator say which it is. Reaching into
  `match.py` for `embedding_cache_path` rather than restating "beside the directory, never inside
  it" is the correct direction of coupling (finding 2 is about the *importer*, not about this).
  One cost, priced but not stated anywhere: the cache copy is **one-way** (`:415-417`), so vectors
  computed during an excluded ranking die with the temp directory, and `exclude` is the tool
  contract's *recommended steady-state call shape*. A pool that has grown re-embeds on every excluded
  call and never warms the real cache. One line in `_rank_full` copies it back, and the write is
  already inside the honesty note's permitted set.
- **`sys.dont_write_bytecode = True` (`:73`) is the right lever at the right level, with one caveat
  worth writing down.** The guarantee it defends ("no served call writes under `/app`") is
  process-wide, so a process-wide flag is the matching altitude, and Python offers no per-directory
  one. Verified safe: nothing in the repository imports `mcp/server.py` as a module, so no importer
  is surprised by a flag flipped at import time; and the rendered scripts are fully self-contained
  (each carries its own `parse_mark` — seven copies, the generator's doing, not this repository's),
  so a `uv run --script` subprocess writes no `__pycache__` either and the hole really is closed.
  The caveat: this is the **second** mitigation applied at the writer for a defect the log already
  located at the detector. `ticket/19` finding 6 ruled that `tools/relock.py:63-69`'s
  `directory_hash` walking `rglob("*")` over bytes-on-disk is the depth regression — "the lock's
  interface is 'this skill's reviewed content is unchanged' and its implementation is 'these bytes'"
  — and prescribed hashing tracked content. It still walks `rglob("*")`. Suppressing writers one at a
  time works until the writer is something this repository does not control. Not this lane's file;
  recorded as still open.
- **`READ_ONLY` on `make_judgment` is honest.** It is pure: the only file it opens for writing is a
  scratch ledger inside a `TemporaryDirectory` that `record.py` writes and `:696` reads back.
  `idempotentHint: True` now holds where `record_judgment`'s `APPEND_ONLY` correctly said it did not.
  Deleting `APPEND_ONLY` rather than leaving it unused is the right call and the comment that
  replaced it (`:191-198`) explains the absence, which is the harder and better half.
- **Dependency direction holds, and the store did not acquire an owner.** No core module imports the
  server; the server imports rendered siblings and never the reverse; `$RECRUITING_RANKINGS_DIR` has
  exactly one writer and one reader, both in this file, so C11's "a store written by several modules
  needs a contract that sits in none of them" does not bite — the contract correctly stays at
  `_rankings_dir()` (finding 6's last paragraph is about what is *missing* from it, not about where
  it lives). The net effect on state ownership is the ruling's: the served surface stopped owning
  the ledger and acquired only a rebuildable cache.
- **`exclude: list[str] = []` with `# noqa: B006` (`:555`, `:588`).** Verified never mutated —
  `_pool_without:404` builds a `set`, `_write_trace:510` copies with `list()`. The reason is argued
  on the line in terms of what a cold client reads off the served schema, which is the right
  justification for a lint suppression: an interface argument, not a style one. Lint tier regardless
  — dmg-code-quality's sensor, not this review's.
- **`_load_trace:531-535` validates the id shape before joining it to a path.** Sixteen hex,
  `fullmatch`, 64 bits from `secrets.token_hex(8)`. A caller-chosen string never becomes a filename.
  Correct, and worth naming because the same file's `_record_path` takes caller ids and resolves them
  by scanning contents rather than by joining — both are the safe shape, arrived at two ways.

### Verdict

Net **deepening, with the surface's front door left pointing at the old shape**. The two structural
moves that matter both cut the right way: a 25-line restatement of the dangling-id rule was deleted
by delegating it to the module that owns it, and the ranking/judgment path was split by effect class
so that the pure middle could hand the same ranking to two consumers — the caller's `k` rows and the
trace a later judgment is validated against. That split is depth, not indirection, and it is what
made a pure `make_judgment` possible at all. What the diff does not pay for is the coupling the new
shape bought: a second, unversioned contract with a rendered artifact this repository may not edit,
reached by a third copy of an import helper that inserts `sys.path` per call and absorbs none of its
own faults; a derived cache that can take a successful ranking down with it; and a published tool
list — the `description` a cold agent routes on — that still names the tool this commit removed,
under a lock stamp refreshed in the same breath.

### Watch-items carried forward

W2-W5, W8, W9, W10 stand as recorded. W6 remains fired and ticketed. W7 is C12.

- **W1 — fired twice over, and the recorded cut is still the right one; do not change it.**
  `mcp/server.py` is 1901 lines (1574 on `main`; W1's trigger was "past ~1400", which had already
  gone by). The 390 lines this diff adds at `:356-742` are **not** a second candidate seam: they
  share nine names with the rest of the file (`_run`, `Refused`, `SCRIPTS`, `_pool_dir`,
  `_bench_dir`, `_contract`, `_record_path`, `_held`, `_candidate_scope`), where W1's capture block
  shares three. The growth is in the **core**, which strengthens rather than weakens the case for
  taking W1's recorded `mcp/capture.py` cut when it is taken. C9 governs: recorded, not cut, and
  not by this lane.
- **W11** — a trace persists a served tool name (`DIRECTIONS:480`) and replays it into refusal prose.
  Finding 7's trigger.
- **W12** — the deployment-audit skill holds a hand-kept allowlist of `mcp/server.py`'s permitted
  write sites, across a directory boundary the lock cannot join, and two of the three new sites are
  only checkable one frame up. Finding 8's trigger.
- **W13** — `tools/relock.py:63-69` still hashes `rglob("*")`. Second mitigation-at-the-writer landed
  this pass (`sys.dont_write_bytecode`); the detector is unchanged since `ticket/19` finding 6.
  **Trigger for treating it as a Block rather than a carried watch: a third writer suppressed instead
  of the walk being scoped, or the first `--refresh` that re-stamps a directory whose content a
  reviewer did not read** — which finding 1 is, one commit early.

**Promotion earned this pass, and withheld: C13 — "a rendered sibling has two contracts; the
in-process one gets exactly one adapter."** Three occurrences, all in `mcp/server.py`:
`validate_record`'s inline `import verify` (`:910-911`), `_coverage_module` (`:1644-1648`), and
`_match_module` (`:360-370`). The rule the three share, stated so a diff can be checked against it:
*a generated artifact consumed both as a CLI and as an imported module is being reached through two
interfaces, and the second one — unversioned, undocumented, and not this repository's to edit — gets
one named adapter that inserts the path once, absorbs `ImportError` into the same refusal the
subprocess seam produces, and is the single place a reader learns the second contract exists.*
Withheld from `conventions.md` only because this lane's instruction restricted the write to this log;
it is stated here in full so the next pass can promote it verbatim without re-deriving the three
occurrences.


### Addendum — 2026-09-07, at the final commit `57fd048` (`ticket/61`, rebased onto `origin/main`)

The verdict above was taken at `81aeb55`. The Block is closed and the standing verdict at the commit
that merges is **net deepening, and the front door now points at the shape the server actually
serves**.

- **Block — the published tool list.** `skills/recruiting-service/SKILL.md:3` and
  `references/silent-success.md` §1-§3 name `make_judgment`; the `skills/recruiting-service` stamp is
  re-taken over the corrected content. The sub-point is taken too: `_bindings_name_check` no longer
  cites `_dangling_reference`, and now names the delegation that replaced it.
- **Finding 2 — the coupling leak, taken as the seam move it asked for.** One `_rendered(name)`
  adapter now serves all three in-process imports of a rendered sibling: it inserts `SCRIPTS` once
  rather than per call, absorbs `ImportError` into `Refused` — the same shape `_run` gives a
  subprocess failure — and carries the docstring naming the second, unversioned contract this file
  has with the rendered scripts. `validate_record` and `coverage_report` were converted with it and
  both absorb that refusal at their own boundary. **The promotion this entry withheld now describes
  the tree**: three occurrences became one adapter, so the convention can be promoted verbatim
  against a passing example. (Its number collides with the C13 that landed on `main` from #23; the
  next free number is the one to use.) **Promoted as `conventions.md`'s C14** (2026-09-08,
  `ticket/62`), verbatim from this entry (#83).
- **Finding 3 — the cache that could take the answer down.** `_write_trace` returns `""` and a named
  warning when the trace cannot be written; the ranking still returns. Proven against an unwritable
  `$RECRUITING_RANKINGS_DIR`, output in the PR body.
- **Finding 5 — the widened report.** `_rank_full` returns `(report, excluded, unmatched)`;
  `match.py`'s report is stored in the trace exactly as the script produced it, with this server's
  own facts beside it at the trace's top level, and `_trace_row` reads `excluded` — what happened —
  rather than the caller's request.
- **Findings 4 and 6 — the citations and the unread field.** `_id_of` states where it diverges from
  `corpus_ids` instead of claiming to be it; `_record_id` is inlined; `_write_trace` names each
  field's reader (`make_judgment` for four, the deployment audit for `query`, `k` and `created`) and
  `skills/deployment-audit/SKILL.md` names them from its side, so C12.1's obligation is paid in both
  directions; the retention sentence now lives at `_rankings_dir()`, the store's contract, and the
  two deployment files point at it rather than restating it.
- **Watches 7, 8, 9 and W1 stand as recorded**, and W13 with them — `tools/relock.py` has since
  landed #63's fix on `main` (it hashes committed content now), which closes the lock half of that
  watch; the write-under-`/app` half is closed at the writer by `sys.dont_write_bytecode`.
  Watch 9's stale paragraph (`target-contract.md:213-218`) is out of this lane's footprint and is in
  the PR body for the orchestrator.


---

## 2026-09-08 — `ticket/62` @ 9e5bda4 vs `origin/main`

"The practice publishes `state://contract` and `reload_inputs`; the target contract's Owned/Cached
rows move into the manifest (#62)"

Reviewed at three commits: `556d6e3` (content), `54c4238` (lock re-stamp), `9e5bda4` (the manifest
is shape-checked where it is read), which landed mid-review and closes what would otherwise have
been this entry's second Block — see *Checked and cleared*.

### Modules touched

| Module | Change | Couples to |
|---|---|---|
| `mcp/state_contract.json` | **new** (226) | read by `mcp/server.py:_load_manifest` (`:1957`) and `_declared_inputs` (`:1987`), served by `state_contract()` (`:2101`); cited in prose by `skills/hiring-triggers/references/target-contract.md:205-212`, `skills/recruiting-service/references/tool-contract.md:78-113`, `skills/deployment-audit/SKILL.md:76-107`; mirrors `~/Documents/fili/sift/sift/mcp/state_contract.py` (read-only, not this repository's) |
| `mcp/server.py` | 1974 → 2330 (+356), one new section `:1877-2210` | `ROOT`, `Refused`, `READ_ONLY`, `LOCAL_BINDING`, `mcp`, and the four path resolvers `_pool_dir`/`_bench_dir`/`_sourcing_ledger`/`_ledger` — plus a **new** in-process import of `tools/check_targets.py` (`_checker`, `:1912`) beside the existing `_rendered` (`:397`) |
| `skills/hiring-triggers/references/target-contract.md` | Owned/Cached/Read-never-stored table **removed** (‑8/+22), stale write paragraph corrected | the three rows now live only in `mcp/state_contract.json`; six inbound citations across the tree still name "`target-contract.md`'s **Cached** row" |
| `skills/recruiting-service/references/tool-contract.md` | +38 (version, tool row, resource section) | `contract.json` 2.1.0; `reload_inputs`'s published refusal list |
| `skills/deployment-audit/SKILL.md` | +26 (check 5 split, wave-5 paragraph) | `state://contract`, `reload_inputs`; carries the "nothing on this server holds state across calls" clause |
| `contract.json`, `skills-lock.json` | 2.0.0 → 2.1.0; three stamps re-taken | — |

### Findings

1. **Block — a store with no contract, whose lifetime is shorter than the change it exists to
   detect, on a machine whose deploy file rules that memory does not survive.** `_SNAPSHOTS` /
   `_SNAPSHOT_AT` (`mcp/server.py:1908-1909`) are the **first cross-call mutable state in this
   file**, and everything `reload_inputs` offers beyond `after` rests on them. Four consequences,
   each checkable:

   - **The deployment already ruled on exactly this shape.** `fly.toml` sets
     `auto_stop_machines = "stop"` with `min_machines_running = 0`, and `deploy.md:143-144` says
     why in the same words this finding needs: *"A stateful MCP session lives in the machine's
     memory, so the stop below would destroy it... measured on 2026-09-01, not assumed. Stateless
     costs nothing here because every tool is pure request/response."* An idle stop destroys
     `_SNAPSHOTS`; `_startup_snapshot()` (`:2210`) re-takes the baseline at wake, **against the
     disk as it is at that moment**. So on the deployed machine `changed` can only ever be true
     for a write that happens while the process is already up, and `compared_against` is often
     milliseconds old. The `note` at `:2196-2199` — "nothing on disk has moved since
     `{baseline_at}`. That is a measured fact, not a default" — then reads as reassurance over a
     window the caller did not choose and cannot see the size of.
   - **A redeploy is a restart, so the tool's own headline case is the one it cannot answer.**
     `reload_inputs`'s docstring says the answer to "I committed a judgment an hour ago; is this
     server seeing it?" — that is answered by `after` alone. The `before` half answers only
     "did the disk move *while this process was up*", which on this topology means: an operator
     sftp-seeding `/data/pool` (`deploy.md:240-250`) **without** the machine having slept in
     between. Whether it slept is invisible to the caller, so the same operator action yields
     `changed: true` or `changed: false` depending on something nobody can observe.
   - **The baseline is shared across callers who cannot see each other.** `tool-contract.md:199-201`
     already publishes "**Learn who called before you.** Stateless, no author fields, and one
     shared bearer token with no per-client identity — the server cannot distinguish two callers at
     all." `before` is now precisely a fact about the previous caller, unattributed, and the
     previous caller's call **destroyed** the baseline this one would have wanted (`:2171-2172`).
     Two agents on the shared token: A consumes the change, B is told `changed: false`. That is
     green-and-silent, which is the defect this repository names as its own signature.
   - **Four statements in the tree are now false or strained, one of them edited by this very
     diff.** `mcp/server.py:237-240` ("LIFESPANS: none... this server holds nothing across calls by
     design"); `mcp/server.py:640` ("this server holds nothing between calls"); **`skills/deployment-audit/SKILL.md:110-111`** ("no composed lifespans (nothing on this server holds
     state across calls)") — the diff edits that paragraph to add "#62" and leaves the clause
     standing; and `READ_ONLY`'s `idempotentHint: True` (`:219`), which `reload_inputs` takes at
     `:2134`, where two identical calls now return different payloads *because the first mutated
     the server*. The file already owns the right shape for pricing exactly this: the HONESTY NOTE
     at `:205-218` does it for `readOnlyHint` and the ranking tools' trace ids.

   **Minimal fix, and it is a deletion, not a rewrite.** Apply the deletion test to the store:
   remove `_SNAPSHOTS`, `_SNAPSHOT_LOCK`, `_SNAPSHOT_AT`, `_startup_snapshot` and its import-time
   call, and return `after` only. ~35 lines, the file's only cross-call state, its only import-time
   filesystem work, and all four false statements go with them, and nothing is lost that the caller
   cannot reconstruct — because **this file already established the seam for cross-call
   continuity and documents it under its own heading**: `tool-contract.md`'s "`exclude` and
   `trace_id` — the two halves of a session you carry yourself". The caller holds the previous
   response and diffs it; that baseline is attributable, survives a machine stop, and is the
   caller's own. If the before-half is kept by decision instead, it is four lines: give `_SNAPSHOTS`
   the contract paragraph `_rankings_dir()` has (C11 — the line is drawn once, at the store's own
   contract, and for this store the line is its **lifetime**), drop `idempotentHint` for this one
   tool inline the way `:205-218` prices `readOnlyHint`, correct `:237-240` and
   `deployment-audit/SKILL.md:110-111`, and say in the payload when `compared_against` is a
   wake-time baseline rather than a session-time one.

2. **Concern — C2 and its corollary, in the diff that adds the reader, on a brand-new declaration.**
   `mcp/state_contract.json`'s `_readme` (`:2-21`) names its origin, the generator it mirrors and
   its own policy — and names **not one of its five readers**: `_load_manifest` (`server.py:1957`),
   `_declared_inputs` (`:1987`), and the three prose citers (`target-contract.md:205-212`,
   `tool-contract.md:78-113`, `deployment-audit/SKILL.md:76-107`). C2's second half is unpaid too:
   `_declared_inputs` joins to exactly four keys — `block`, `label`, `path`, `is_dir` — and nothing
   in the file says those four are load-bearing while `schema` and `fields` are prose. Rename
   `block` to `name` for tidiness and `reload_inputs` refuses on every input. C2's corollary
   (added 2026-09-07 on `ticket/24`) rules this precisely: *the naming lands in the diff that adds
   the reader*, because three consecutive reviews deferred it and the result is `categories.md`.
   This is the cheapest such moment the repository will ever get — the declaration is one commit
   old, the prose block already exists, and no `Readers` section exists anywhere in the tree today
   to copy, so this diff would set the shape. **Fix: six lines in `_readme` — two code readers with
   the four keys each joins to, three prose citers with what each takes.**

3. **Concern — the rows moved out of the lock's window, and six inbound citations now resolve
   through a pointer, including the one `conventions.md` prints as the model fix.** The
   Owned / Cached / Read-never-stored table left
   `skills/hiring-triggers/references/target-contract.md` (14-day window, hashed and re-verified by
   `tools/relock.py`) for `mcp/state_contract.json`, which is in **no** lock entry, carries **no**
   `verified` date and is walked by nothing. The review cadence on this practice's application of
   C11 to `targets/` went from 14 days to never in one commit. Six citers still name the rows where
   they used to be: `tools/check_targets.py:63`, `skills/so-what/SKILL.md:98`, `:99`,
   `skills/so-what/references/card-shape.md:31`, `:34`, `skills/so-what/scripts/pairs.py:27` — and
   the last four are the three files C13's promotion table (`conventions.md:209`) records as
   **fixed in-lane the day before**, on this review's own prescribed fix shape ("cite the store's
   own contract row"). They do not dangle — `target-contract.md:205-212` is a well-written pointer —
   but the chain is now `so-what` (30d) → `hiring-triggers` (14d) → a file under no window, which is
   C12's arithmetic with the terminus outside the lock entirely. **The move itself is a decision
   (#59, dmg-sift#609, and the handoff plan) and this review does not re-litigate it.** Fix, two
   lines: `tools/check_targets.py:62-65`'s comment names the manifest as where its two tuples'
   authority now lives (it is the mechanical half and its citation is the load-bearing one), and
   the manifest acquires a window — either an entry `tools/relock.py` can stamp, or the
   `hiring-triggers` window explicitly extended to cover it and said so in both files.

4. **Concern — the rows are now machine-readable for the first time and the detector C7 has wanted
   since #19 was not taken.** `tools/check_targets.py:62-65` hard-codes
   `CACHED_FIELDS = ("domain", "sector", "company_type", "company_stage", "stack", "board")` and
   `BUYER_CACHED_FIELDS = ("name", "title", "apollo_id")` as a prose mirror of a Markdown table.
   That table is now **JSON**, at `state_contract.json` → `targets` → `fields.cached`, with the same
   ten paths. C7's three options are: generated, a check in `tools/` that fails on divergence, or
   recorded here as accepted with the blast radius named. Before this diff only the third was
   available; after it the second is four lines in a PEP-723 script that already declares no
   dependencies. This is the diff's biggest unclaimed piece of leverage and the reason finding 3's
   window gap matters less if it is taken: **the checker reads the manifest, and a row edited in
   one place reds in the other.** Blast radius if it is not taken: the manifest is served to cold
   agents as this practice's statement of what a target owns, the checker enforces a different
   list, and nothing joins them.

5. **Concern — the published refusal list and the implementation disagree in three places.**
   `tool-contract.md:37` says `reload_inputs` refuses when "the manifest cannot be read or is
   missing a section; **it declares a block this server does not resolve**, or omits one it does".
   The bolded clause **cannot happen**: a manifest block with no entry in `_ENV_RESOLVERS` is not
   refused, it is resolved to `ROOT / path` by `_input_path` (`:2017-2020`), which is the correct
   behaviour and the whole reason `_declared_inputs` derives its list from the manifest. And since
   `9e5bda4` two real refusals are unlisted: a non-empty `owned` (`:1976-1981`) and a section typed
   as anything but a list of objects (`:1982-1984`). `_declared_inputs`'s own docstring
   (`:1990-1993`) carries the same overclaim — "Both directions are refused by name below" — when
   one direction is *eliminated by derivation* (the better answer) and only the other is refused.
   Fix: one sentence in each, saying derivation removes the first direction rather than refusing it.

6. **Concern — the manifest discloses its smaller divergence from the generator and is silent on
   its larger one.** `_readme:11-17` carefully prices the two keys `fields` carries past the
   generator's `FieldRules` (`read_never_stored`, `why`) and claims a generator-written reader
   "reads this one correctly and simply sees less" — which is **true for `fields`**: the three
   generator keys keep their meaning, `owned` and `cached` stay disjoint, and the additions are
   additive. But `schema` diverges by **type**, not by extra keys: `sift/mcp/state_contract.py`'s
   `_schema_for` returns a **list** for `sourcing` and `judgments` (the nine sweep keys, the ledger
   fields) and a dict with `scope_key`/`plan_key` for `targets`/`bench`; this manifest returns a
   dict everywhere. A generator-written reader doing `list(entry["schema"])` on `sourcing` gets
   `["document", "writer", "row_keys", "note"]` — four plausible strings instead of the nine keys,
   silently. Fix: one line in `_readme` naming the `schema` divergence as the larger one and saying
   a generator-written reader must not iterate `schema`.

   On the ticket's question — **the `fields` widening is defensible; the fork risk is in the
   convergence direction, not the compatibility one.** `why` and `read_never_stored` are now the
   only copy of content this diff deleted from `target-contract.md`, held in a file whose own header
   says it mirrors a shape with nowhere to put them. The day this practice stops being the ADR-0004
   hand-wired exception and a `Config` builds this manifest, those reasons have no source and are
   gone from the tree. That is not this lane's to fix and it is not a reason to keep the copy in two
   places; it is a reason to **file the upstream issue now** (dmg-sift: `FieldRules` grows a reason
   and a third list) while the two shapes are one commit apart.

7. **Watch — `_take_snapshots` re-derives its own input list, so the manifest is read twice per call
   with an unguarded join between the two reads.** `reload_inputs:2164-2165` calls
   `_declared_inputs()` and then `_take_snapshots()` (`:2072-2075`), which calls `_declared_inputs()`
   again — two `read_text` + two `json.loads` of the same file, and `after[block]` at `:2178` joins
   the *first* read's entries to the *second* read's snapshots. A manifest edited between them is a
   `KeyError` out of a tool whose contract says a refusal is a value (C3). Blast radius is small on
   the deployed machine (the manifest is baked into the image) and real locally, where the file is
   hand-edited. Fix: `_take_snapshots(entries)` takes the list it was given — one parameter, both
   call sites already hold it, and the double parse goes with it. **Trigger for promoting past a
   watch: a second helper in this section that re-derives `_declared_inputs()` rather than
   receiving it.**

8. **Watch — `path` names two different facts on the two surfaces this section serves, and neither
   says so.** `state://contract` publishes `"path": "profiles/"` — the path in **your**
   repository — while `reload_inputs` reports `"path": "/data/profiles"` — the path on **this**
   machine, from `_ENV_RESOLVERS`. Both are correct and the resolver choice is argued well at
   `:1896-1899`. But a cold agent comparing the two surfaces has no line telling it they are two
   facts, and this section already had to spend two long paragraphs (`server.py:1261-1270`,
   `tool-contract.md:224-233`) disambiguating a second overloaded word, "declare". Two overloaded
   words in one 356-line section is the sign that the section is serving two audiences — the
   agent's repository and this machine — through one vocabulary. **Trigger: a third overloaded term,
   or the first caller-visible bug traced to the two senses of `path`.**

9. **Watch — `_contact_shaped_paths` re-enters its import adapter on every node of the walk.**
   `:1934-1955` calls `_checker()` at the top of each recursive invocation, so a manifest of N JSON
   nodes does N `sys.path` membership scans and N `importlib.import_module` lookups. Harmless today
   (small file, `sys.modules` hit) and structurally backwards: the seam is inside the loop. One
   parameter (`checker` passed down, or resolved once by `state_contract()` and handed in) puts it
   at the boundary. Folded into the cleared ruling on the walk below.

### Checked and cleared — not findings

- **`_checker` beside `_rendered` is the right seam, and it is the first live test of the convention
  `ticket/61`'s addendum queued for promotion.** The ticket asks whether this is duplication. It is
  not, and the reason is that the adapter's leverage is **the contract it names, not the four lines
  of mechanism it runs**. `_rendered` (`:397-417`) exists because the generator's rendered scripts
  have a second, unversioned, undocumented contract that this repository may not edit; its docstring
  is the single place a reader learns that contract exists. `_checker` (`:1912-1932`) exists because
  `EMAIL_RE` and `PHONE_RE` must have exactly one home in a repository that owns both sides. Merging
  them into `_imported(dir, name)` would save four lines and leave the two docstrings — the actual
  product — with nowhere to live, and would produce one refusal string for two unrelated failures.
  **One adapter per contract, not per mechanism.** `_checker()`'s parameterless signature is also C5
  read correctly: one concrete case, named for it, no plural announced. This is the third occurrence
  of the pattern and it is promoted to `conventions.md` as **C14** in this pass, extended by exactly
  this reading — see *Promotions*.
- **`_contact_shaped_paths` is the right split, and the reason given for it is the wrong one.** The
  docstring argues the values must not go over the wire. That is true and it is not what the split
  buys: the server controls its own refusal string either way, so it could call
  `check_targets._contact_shaped_strings` and drop the values. What actually rules out the call is
  the **shape of what it returns** — `f"{path} looks contact-shaped: {value!r}"`, one formatted
  sentence — so consuming it path-only means re-deriving structure from prose, which is strictly
  worse than a second walk. So: cleared as written, **and the deeper move is available and cheap**,
  and it is the one `ticket/61` praised as the best structural move in that diff (delegate downward
  rather than mirror): have `check_targets._contact_shaped_strings` return `(path, value)` pairs and
  let its single call site (`check_targets.py:271`) do the formatting; the server's helper then
  collapses to one comprehension over the checker's own walk and the two regexes stop being the only
  thing shared. Two modules that must change together for one reason — a third contact pattern, a
  non-string leaf — become one. Not raised as a finding because `check_targets.py` is out of this
  lane's stated footprint and the duplication is 13 lines that are argued on the line; recorded as
  the shape to take when either module next changes.
- **The section belongs in `mcp/server.py`, and it is core growth, not a candidate seam — same
  ruling as `ticket/61`, same test.** C9 governs (one file by decision; seams recorded, not cut).
  Applying W1's own measure: the new section shares **eight** names with the rest of the file
  (`ROOT`, `Refused`, `READ_ONLY`, `LOCAL_BINDING`, `mcp`, and the four path resolvers
  `_pool_dir`/`_bench_dir`/`_sourcing_ledger`/`_ledger`), where W1's capture block shares three.
  The four resolvers are the point: `reload_inputs` exists to report **what the readers in this file
  read**, so a cut would have to export the resolver vocabulary or restate it, and restating it is
  the drift the `_ENV_RESOLVERS` docstring correctly refuses. 2330 lines is well past W1's "~1400"
  trigger and W1's recorded cut (`mcp/capture.py`) is still the right one and still not this lane's;
  this diff strengthens the case for taking it by adding to the core rather than to the capture
  block. **Answer to the ticket's fifth question: yes, it belongs here.**
- **Deriving `reload_inputs`'s input list from the served manifest is the right seam, and it is the
  best structural decision in the diff.** `_declared_inputs` (`:1987-2014`) makes "what the manifest
  declares" and "what the server watches" the same list by construction, so one of the two drift
  directions cannot occur at all, and the other — a resolver in this file naming no block in the
  manifest — refuses by name (`:2004-2010`). That is C1's shape between a declaration and its
  reader, and it is why the alternative (a second hand-kept list beside the manifest) would have been
  C10's defect: a list that stays green when something lands outside it. The only correction is
  finding 5's prose, which describes this as two refusals when it is one refusal and one
  impossibility — the impossibility being the better half.
- **`9e5bda4` closes what would have been this entry's second Block, and closes it at the right
  altitude.** At `556d6e3`, `_load_manifest` validated key *presence* only, so an
  `expected_from_agent` typed as a string or an object reached `entry.get(...)` as an
  `AttributeError` — raised at **module import**, from `_startup_snapshot()` at `:2210`, i.e. the
  server would not start, while `_startup_snapshot`'s own docstring promised "it never stops the
  server, because every other tool here works perfectly well without a manifest." That is C3
  verbatim ("shape violations in declaration data are inputs like any other") with the blast radius
  at its worst. The fix put the check in `_load_manifest` — the declaration reader, C4's altitude —
  rather than catching `Exception` at the import-time caller, and it separates a malformed file from
  a **forbidden claim** (a non-empty `owned` refuses by naming the ruling it contradicts, `:1976-1981`),
  which is a distinction worth having. Residual, sub-watch: a non-hashable `block` value still
  escapes as `TypeError` from the set comprehension at `:2004`; `str()` there closes it.
- **Dependency direction holds, and `tools/` is in the image.** The new section imports downward
  only — it reads the four existing resolvers and defines nothing the earlier 1876 lines depend on;
  nothing in the repository imports `mcp/server.py`, so the import-time snapshot surprises no
  importer. `_checker()` resolving on the deployed machine was checked rather than assumed:
  `.dockerignore` excludes `pool/`, `profiles/`, `judgments.jsonl`, `*.embeddings.json`, `rankings/`
  and build artifacts, **not** `tools/`, and the Dockerfile does `COPY . /app` — so
  `tools/check_targets.py` is present and `state://contract` does not refuse itself into
  unavailability in production. Had it been excluded, "nothing is served unscanned" would have meant
  "nothing is served."
- **The manifest cites rather than restates, everywhere except where it had nowhere to cite.**
  `_readme:19-20` states the policy ("`schema` never restates a shape a file already states") and the
  entries keep it: the bench block cites `contract.json`'s `query_fields` rather than copying the
  vocabulary; `sourcing` cites `agency-domains.md` and the merged `coverage.py`; `judgments` cites
  `record.py`'s `build_row`; `scoping_session` refuses to invent a shape and says
  `rules_declared: false`, which is C11's honest-absence posture rather than a guess. The `row_keys`
  and `required_fields` lists are the exception and they are the checker-enforced key lists the
  policy explicitly permits — which is finding 4's opening, not a contradiction of this one.
- **`_dir_snapshot`'s walk is bounded by what is under review, which is C10's corollary read
  correctly.** `*.json` only, dotfiles skipped, filename hashed beside content because `_id_of`
  derives an id from a filename, and the embedding cache excluded by *placement* (a sibling of the
  corpus, per `match.py`'s `EMBEDDING_CACHE_SUFFIX`) rather than by a name filter that could drift.
  The `_digest` docstring's claim of sameness with `tools/relock.py` is loose since #63 — relock
  hashes committed content, this hashes bytes on disk — but the choice here is right: "what is this
  machine reading" is a bytes-on-disk question, not a tracked-content one.
- **`present: false` is not an error, and that is the honest call.** A deployed machine legitimately
  carries no bench and no ledger by `.dockerignore` and `deploy.md`; answering the ordinary state
  with an exception would make it look broken, and a path that exists and cannot be read is
  correctly a third answer (`error`, null counts) rather than folded into absence.

### Verdict

**Net shallowing at the served surface, and net deepening in the declarations — and the two are
separable, which is why the fix is small.** The manifest and its reader are well shaped: the input
list is derived rather than mirrored, the declaration reader refuses shape violations at its own
altitude, the entries cite documents instead of copying them, and one honest `rules_declared: false`
does more for a cold agent than six confident guesses would. Against that, `reload_inputs` bought a
`before` column by giving a stateless, sleep-when-idle surface its first cross-call memory — a store
whose contract nobody wrote, whose lifetime is one wake cycle, whose baseline is destroyed by
whichever anonymous caller went last, and which falsifies four statements in the tree including one
this diff edits and one the deployment audit exists to check. Delete that column and the diff is
unambiguously deepening; keep it and the surface's own no-durable-state ruling is true only of
files. The second thing to fix is not in the code at all: a brand-new declaration with five readers
and a `Readers` line for none of them is how `categories.md` happened, and this is the one commit
where it costs six lines.

### Watch-items carried forward

W2-W5, W8, W9, W10, W11, W12 stand as recorded. W6 remains fired and ticketed. W7 is C12. W13's lock
half closed on `main` (#63); its write-under-`/app` half stays closed at the writer.

- **W1 — fired a third time; the recorded cut is unchanged and this diff argues for it again.**
  `mcp/server.py` is 2330 lines. The new section is core (eight shared names, four of them the path
  resolvers), so it is not a second candidate seam; `mcp/capture.py` remains the recorded cut.
- **W14 — `_SNAPSHOTS` as an undeclared store.** Finding 1. **Trigger if the before-half is kept:
  the first support question of the form "it said nothing changed but I know I changed it", or a
  second module-level mutable in this file.**
- **W15 — `mcp/state_contract.json` is the first declaration in this repository to live inside
  `mcp/` rather than at the root beside `contract.json`, `bindings.json` and `embedding.json`, and
  the first to have no `$RECRUITING_*` override.** It is now the authoritative statement of C11 for
  six stores across the whole practice, cited by three skill directories, and a candidate reader in
  `tools/` (finding 4). Placement is defensible while `mcp/server.py` is its only code reader and
  it mirrors `sift/mcp/state_contract.py`'s own location. **Trigger: the second code reader outside
  `mcp/` — at which point the one-line move to `ROOT / "state_contract.json"` is what keeps the
  direction unambiguous, and it gets more expensive with every inbound citation.**
- **W16 — the manifest holds content with no staleness window.** Finding 3. **Trigger: the first
  edit to `mcp/state_contract.json` that is not accompanied by an edit to the document the affected
  block's `schema` names** — at which point the manifest and the contract it was moved out of have
  independently drifted with nothing stamping either against the other.

### Promotions

- **C14 promoted this pass**, verbatim from the shape `ticket/61`'s addendum recorded and reserved
  the number for, and extended by this diff's second contract: *an artifact reached through two
  interfaces gets exactly one adapter per contract — not one per mechanism.* Three occurrences of
  the first contract (`validate_record`'s inline `import verify`, `_coverage_module`, `_match_module`)
  became `_rendered`; `_checker` is the first instance of the rule applied to a **different**
  contract, and it is what establishes that the unit is the contract rather than the four lines of
  `sys.path`-and-import.
- **C11 gains a dated corollary** — *a store's contract includes its lifetime, and a store whose
  lifetime is shorter than the change it exists to detect is not a store.* Established deliberately
  rather than on three sightings, though three exist on this deployment: the MCP session
  (`deploy.md:143-144`, measured 2026-09-01 and designed away with `stateless_http=True`),
  `_rankings_dir()`'s two stated properties (the good shape — a store that says how long it lives),
  and `_SNAPSHOTS` (the missing one). **Finding 1 does not stand on this corollary** — it stands on
  four statements already in the tree that the diff makes false, on `idempotentHint`, and on
  `deploy.md`'s own ruling — the corollary is written down so the next lane has the rule before it
  reaches for a module global.
- **C13's fix-shape line needs a factual correction, made in the same pass**: the rows it tells
  citers to name (`target-contract.md`'s **Cached** / **Read, never stored**) moved to the manifest
  in this diff, so the prescribed citation now resolves through a pointer. The prescription is
  unchanged in spirit — cite the store's own contract row, never the convention number — and the
  correction says where the row now is.

### Addendum — 2026-09-08, at the final commit `0d5af7e` (`ticket/62`, rebased onto `origin/main`)

The verdict above was taken at `9e5bda4`. **The Block is closed by the deletion this review named,
and the canon review reached the same Block independently from the annotation side.**

- **Block 1 — `_SNAPSHOTS` is gone**, with `_SNAPSHOT_LOCK`, `_SNAPSHOT_AT`, `_startup_snapshot`
  and its import-time call. This file again has no cross-call mutable state and no import-time
  filesystem work, and the four statements listed in the finding are true rather than qualified.
  The one departure from the minimal fix as written: the `before` column is **kept**, because the
  ticket's AC-2 is stated in terms of `changed: true` and a lane does not drop an acceptance
  criterion. It is kept the way this review's own alternative seam implies — `reload_inputs(since)`
  takes the caller's previous `snapshot` — so `before` costs no server state, cannot be consumed by
  another holder of the bearer token, and cannot be silently re-based by an idle stop. The
  `deploy.md:143-144` measurement this finding cited is quoted in the section banner as the reason.
- **Watch 7 (the manifest parsed twice, joining one read's entries to another read's snapshots)** —
  `_take_snapshots(entries)` takes its list. The `KeyError` path out of a tool whose contract says a
  refusal is a value is closed.
- **Watch 9 (`_checker()` re-entered at every node)** — the walk is split so the adapter is crossed
  once at the boundary.
- **Watch 8 (`path` naming two facts)** — `reload_inputs` rows now say `machine_path`; the
  manifest's `path` stays the repository-relative declaration, and both surfaces say which is which.
- **Concern 2 (a new declaration with no Readers section)** — taken, and it sets the shape you noted
  did not exist yet: `_readme` lists all five readers and states that `_declared_inputs` joins on
  exactly `block`, `label`, `path`, `is_dir` while `schema` and `fields` are read by nothing.
- **Concern 5 (published refusal list vs implementation)** — corrected in both directions.
- **Concern 6 (the undisclosed `schema` type fork)** — disclosed in `_readme` as the divergence that
  can bite silently, with the `list(entry["schema"])` example and the remedy (`row_keys`).
- **Concern 3 (the rows left the lock's window) and Concern 4 (the `check_targets` detector this
  move makes possible)** stand, unfired. Both need `tools/relock.py` or `tools/check_targets.py`,
  which are outside this ticket's declared footprint; both are in the PR body for the orchestrator
  with the fix shape you gave. So is the upstream `FieldRules` issue from your answer to question 4,
  which a lane does not file.
- **Your answers to questions 1, 3 and 5 are taken as written** — one adapter per contract (C14),
  the derivation asymmetry is the better half and only the prose needed fixing, and the section
  stays in `mcp/server.py` with `mcp/capture.py` still the recorded cut. **Question 2's deeper move**
  (have `_contact_shaped_strings` return `(path, value)` pairs and let its call site format) is
  recorded as the shape to take when either module next changes; it is out of footprint here.

---

**Addendum 2, 2026-09-08 (`871aa1a`).** One fix from the theseus re-pass on PR #96, and it is this review's own seam question answered from the other side: the manifest had **two** publishers and the contact scan guarded one. `_declared_inputs` lifts `block`/`label`/`path`/`is_dir` onto every `reload_inputs` row, unscanned. The scan moved into `_load_manifest` — the one function both readers cross — so a third reader inherits it by construction rather than by whoever adds it remembering, and the call-site block was deleted rather than duplicated. `str()` added around the block key in the stranded-resolver comprehension. Standing verdict at `871aa1a`: the Block stays closed and the section stays where C9 puts it.

**Addendum 3, 2026-09-08.** PR #92 merged ahead of this branch and added 19 lines to `deploy.md` above the stateless-session paragraph, so the C11 corollary's evidence citation moved: `docs/architecture/conventions.md:161` now cites **`deploy.md:162-163`**, verified byte-identical to the old `:143-144` rather than derived from the +19 offset. The three citations of `deploy.md:143-144` in this log — one in the Block 1 finding above, two in Addendum 1 — are **left as dated history**; they were true at the commit each entry names, and a lane does not rewrite a reviewer's recorded words. Read them as `162-163` on any tree at or after `2f82022`.

**And a note on this log's own commit citations, because this branch has now hit it twice.** Rebasing rewrites every SHA, so an addendum naming a "final commit" goes dangling the moment its branch is rebased — and `git cat-file -e` still passes locally afterwards, because the old object survives in the reflog. That check cannot fail on the machine that did the rebase, which is the worst kind. The honest check is ancestry: `git merge-base --is-ancestor <sha> HEAD`. Run against this log it also reports **seven SHAs from earlier lanes' entries that are already unreachable on `origin/main`** (`08b7350`, `35d50af`, `55f52c3`, `57fd048`, `81aeb55`, `ab72961`, `f49a8e2`) — the #340 drifted-coordinate class, pre-existing and outside this lane's footprint. In the PR body for the orchestrator, unfiled.

---

## 2026-09-08 — `ticket/27` @ 45e9ee8 vs `origin/main`

"the §11 acceptance run — three fixture profiles, one live event, seven conditions"

**No source file was modified.** Every module in the tree has the shape it had at `7d0d7db`, so
depth-of-code is not what this diff moves. What it moves is **stores and placement**: two new target
records, one pool record committed outside `pool/`, twelve rows across two ledgers, 476K of raw
capture, a second directory named `targets/`, and the first two runnable files ever to land under
`field-reports/`. The review is therefore read almost entirely against C10 (a declared exclusion is a
walk, not a hand-kept list), C11 (a store owns what cannot be re-fetched) and C14 (one adapter per
contract).

### Modules touched

| Module | Change | Couples to |
|---|---|---|
| `field-reports/2026-09-08-v2-acceptance/` | new (27 files, 844K under `field-reports/` vs 370K before) | nothing at runtime — `field-reports/` is cited by prose in eight files and read by no code. Reached by `Dockerfile:51`'s `COPY . /app` |
| `…/capture/` | new (476K, five files) | `mcp/server.py`'s `newswire_fetch` / `edgar_search` / `list_board_openings` responses, verbatim |
| `…/mcpcall.py` | new (62) | `mcp/server.py` over stdio; `uv`; `os.environ["REPO"]`; pins `protocolVersion: 2025-06-18` at `:38` |
| `…/planted-agency-diversion/check_planted.py` | new (24) | `tools/check_targets.py` by `importlib.util.spec_from_file_location` — `check_target` **and** `_load_reference_tables` |
| `…/planted-agency-diversion/targets/` | new (1 record) | `target-contract.md`, by claim; `tools/check_targets.py`, by one hand-run |
| `…/pool-record--betterhelp--full-stack-software-engineer.json` | new (42) | the JD input contract; a copy of a `pool/` record at a path neither `.gitignore` nor `.dockerignore` covers |
| `targets/brightplan.json` | new (100) | `pairs.py:314` (`posting_branch`), `check_targets.py:263`, `so-what/SKILL.md:183-184`, `check_posting_still_open` (named by the contract, unreachable in fact) |
| `targets/brainchild-bio.json` | new (56) | same readers; the well-shaped half of the pair |
| `targets/betterhelp.json` | +105/-19 (reflow + one `pool_id`) | `pool/`'s new record, by the `pool_id` write-back |
| `judgments.jsonl`, `sourcing.jsonl` | +3, +9 rows | written through the served `make_judgment` and the rendered `coverage.py record`, not by hand |

### Findings

1. **Block — C10, and it is C10's own third instance (`.dockerignore`) firing a second time.**
   `.dockerignore:1-6` states the rule in its own words: *"What must never reach an image registry…
   Résumés and job descriptions do not belong in a registry, and neither do vectors computed from
   them."* The list that enforces it is seven hand-kept paths (`:7-11`), `field-reports/` is not one
   of them, and `Dockerfile:51` is `COPY . /app`. This diff lands, inside that gap:
   - `…/capture/board-reads-2026-09-08.json` — 289K of `list_board_openings` responses taken with
     `content=true`, i.e. **the full body of thirty job descriptions**, the exact content class the
     first line of `.dockerignore` exists to keep out;
   - `…/pool-record--betterhelp--full-stack-software-engineer.json` — a `pool/` record, copied to a
     path that is neither gitignored nor dockerignored, with the reason stated on the line
     (`README.md:17`, "committed here because `pool/` is gitignored").

   Both exclusions are drawn at a **path**, and both are routed around by putting the content at a
   different path. That is C10 exactly — a list that stays green when something lands outside it —
   and the second half is the sharper one, because the record was moved *because* the exclusion
   existed. **Fix: one line, `field-reports/` in `.dockerignore`.** It is free: no code reads that
   tree, the eight inbound citations are prose in files that ship anyway, and the build's three `RUN`
   steps touch `embedding.json` and `skills/recruiting-support/scripts/` only.

2. **Concern — `brightplan.json` puts three live postings on the far side of every reader that could
   see them, and the one gate that would catch it checks the other direction.**
   `brightplan.json:46` is `"board": null` (correct — a self-hosted WordPress careers page is not one
   of the four ATS) and `:47-66` is a non-empty `postings_seen`. Three things follow, none of them
   visible:
   - `pairs.py:314` computes `posting_branch=bool(board.get("slug") and postings)` → `False`, so the
     `posting` branch is suppressed for a target that has postings;
   - `pairs.py:407` prints ``branch `posting`: none — no board slug, or no posting seen on it`` — an
     **or** that collapses two different facts into one sentence, so the surface that exists to show
     this shows nothing. `06a-so-what-fence.txt:24` and `:107` are that line, printed twice;
   - `check_targets.py:263-264` checks only `board non-null → postings_seen non-empty`. The inverse is
     unchecked, and `targets/brightplan.json: clean` is what the gate prints today (verified).

   And the record contradicts itself across the gap: `implied_seats.ic` (`:21`) argues its seat partly
   from *"the function the company's own board is posting into today"* — a claim whose evidence is the
   `postings_seen` that no branch will read. **Fix, smallest first:** `pairs.py:406-407` splits the
   `or` into the two reasons it already has the data for; `check_targets.py` gains the inverse red.
   Both are out of this lane's footprint, so what belongs *in* the lane is that the shape is recorded —
   which it now is, as W20.

3. **Concern — `postings_seen[].posting_id` carries careers-page URL slugs, and the disclaimer lives
   in a field no reader joins to.** `target-contract.md:188` defines it as *"the board API's own id —
   the locator `check_posting_still_open` takes."* `brightplan.json:49`, `:55`, `:61` are
   `senior-applied-ai-engineer-python-llm-applications` and two siblings. The record knows: `:92`
   says so in full, in an `evidence[]` note — prose, in an array whose readers are humans. The field
   itself is indistinguishable from BetterHelp's `5375553008`. This is a coupling leak in the
   direction that hurts, because `so-what/SKILL.md:183-184` **prescribes** presenting
   `postings_seen[].posting_id` on a card when `pool_id` is null, and `:185-186` — the very next
   sentence — warns *"do not derive a pool id from the slug rule… a second unchecked implementation
   produces a join key that silently never joins."* A slug is now sitting in the field that
   prescription reads. **The store-level fix is not this lane's** (the contract has no value for
   "seen on a surface no API can re-verify"); the record-level one is: a field whose contract names a
   consumer that cannot take the value should be `null`, with the slug in `title`/`evidence` where it
   already is. Recorded rather than fixed, per the lane's footprint.

4. **Concern — C14: two adapters, one contract, and only one of them names it.**
   `tools/check_targets.py` is reached through two interfaces (CLI `main()`, imported module), and it
   now has **two** importers with two different mechanisms: `mcp/server.py:1765`'s `_checker()`
   (`sys.path` + `import_module`, a docstring that names the contract, an `ImportError` that leaves as
   the same `Refused` the rest of the surface produces) and `check_planted.py:14-16`
   (`spec_from_file_location`, no docstring line about the contract, no `ImportError` handling — a
   moved or renamed `tools/check_targets.py` gives this artifact a bare traceback where the server
   gives a named refusal). C14's unit is the contract, and this is the same contract twice.

   **On the ticket's question — no, `check_targets.py` should not take a directory argument.** The
   seam it needs already exists and is the right one: `check_target(path, *tables)` takes a file, and
   `check_planted.py` calls it unchanged, which is why the planted record was judged by the practice's
   own rules rather than a copy of them. A `--dir` flag would make the gate's green a function of what
   the caller passed — C10's defect at the gate itself — and would be one-adapter-hypothetical, built
   for a single out-of-tree caller. What *is* wrong is that half the module's imported interface is
   spelled private: `check_planted.py:18` reaches `mod._load_reference_tables()`, and the underscore
   says "not for you" while two callers now depend on it. **Fix, one line each, when `tools/` next
   changes:** drop the underscore (or one docstring line naming `check_target` + the table loader as
   what an importer may take), and give `check_planted.py` the `except ImportError` refusal `_checker`
   already models. `check_planted.py:21-24` also re-implements `main()`'s output-and-exit-2 contract;
   that is the third piece of the same interface, and it is the piece a second caller cannot see.

5. **Concern — the second `targets/` makes trust a property of the path prefix, and the honesty
   markers are enforced in neither direction.** The README's reasoning is right and worth keeping
   (`planted-agency-diversion/README.md:18-22`): a synthetic company must not enter the store that
   `so-what`, `check_targets.py` and the next lane read. What the diff then does is give the quarantine
   **the same name as the thing it is quarantined from**, so the only thing separating a real target
   from a planted one is which parent directory you found it in. `check_targets.py:45` is
   `TARGETS = ROOT / "targets"` — path-bounded, so the second directory is green by absence — and the
   checker validates no top-level key set at all, so `planted: true` / `planted_note`
   (`northwind-health-systems.json:2-3`) red nothing if they are dropped here, and red nothing if they
   appear in the real store. The marker is documentation wearing a data shape.

   **Better shape, and it costs a `git mv`:** name the directory for what it is — `planted-target/` —
   and keep the record contract identical. Nothing depends on the name: `check_planted.py` takes a
   file path, and the only citers are three prose lines (`04-posted-demand.md:105-106`,
   `README.md:18`). The name is what re-imports the ambiguity the README's own paragraph removed.

6. **Concern — `mcpcall.py` is two files in one, and the half that is a tool is published from a
   directory under no window.** As *evidence* — the exact client this run's served calls went through,
   frozen beside its outputs — it belongs where it is, and that is the whole reason the run is
   reproducible at all. As an *interface* it is something else: `README.md:32-37` publishes a
   `## Reproducing a served call` recipe with a stable command line, which is an instruction, in a
   tree `tools/relock.py` does not hash, `render_scripts.py` does not render and no staleness window
   covers. `mcpcall.py:38` pins `"protocolVersion": "2025-06-18"`; the day the server's protocol moves,
   the recipe is wrong and nothing reds. C5's inverse leak is the other half — nothing in the file is
   specific to this run (its own docstring says "N `tools/call`"), so the next field report either
   copies it or cites across a dated boundary.

   **Answer to the ticket's question: keep it here for this run, and let the second caller move it.**
   One concrete case gets a singular home; two get `tools/mcpcall.py`. What is worth doing *now* is one
   sentence in `README.md:32` demoting the recipe from an instruction to a record — "this is the
   command this run used; it pins protocol 2025-06-18" — so the artifact does not quietly become the
   documented way in. Trigger recorded as W18.

7. **Watch — three postures for "where is the repository" in 86 lines of new runnable, one of them
   dead and misnamed.** `mcpcall.py:9` computes `ROOT = dirname(dirname(abspath(__file__)))` — which
   resolves to `field-reports/`, not the repository root — and never uses it; `:10` takes the real
   answer from `os.environ["REPO"]`, which raises a bare `KeyError` when unset (the README says to set
   it; the file does not say so itself); `check_planted.py:13` takes it from `sys.argv[1]`. Both files
   sit at a known depth under `ROOT` and could derive it. The dead `ROOT` is the evidence that a
   convention was started and abandoned inside one directory.

8. **Watch — `08-contact-shape-scan.txt` records a result with no command.** Two lines, "scanned 36
   file(s) under … contact-shaped strings found: 0", and the scan is cited as the evidence for a
   does-NOT-count row of the acceptance table (`2026-09-08-v2-acceptance.md:218`). The scope is a
   hand-listed set of paths described in prose in two places (`README.md:29`, the report row) and the
   invocation is nowhere, so the number cannot be re-derived — C10's shape applied to a run record's
   own evidence, and it is the one artifact in the directory that falls below its neighbours'
   standard: `04-posted-demand.md:104-106` records the `check_planted.py` command in full, output and
   all. Fix: paste the command above the two lines, as `04` does.

### Checked and cleared — not findings

- **Dependency direction holds, and it was checked explicitly.** Every new edge runs edge → core:
  `check_planted.py` imports `tools/check_targets.py`, `mcpcall.py` subprocesses `mcp/server.py`, and
  nothing under `mcp/`, `tools/` or `skills/` imports, globs or walks `field-reports/` — the eight
  inbound references are prose citations. `pairs.py`'s `read_targets(directory)` already takes its
  directory as a parameter, so the nested `targets/` cannot be swept into a fence run by accident;
  `check_targets.py` is path-bound to `ROOT/targets` and equally cannot. Finding 5 is about a *name*,
  not about a live join.
- **The capture boundary is drawn in the right place — C11, first case, correctly argued per file.**
  `README.md:11-15` gives each capture its own unrecoverability reason rather than one blanket one:
  the wire feeds carry a rolling ~20-item window, the board state is not preserved by the boards, and
  the 400-filer sample is kept because *"BrightPlan is not in this sample"* is the claim that sent the
  confirmation elsewhere. Every file is dated in its own name, and one capture is deliberately
  **not** committed (`primary_doc.xml`, for a telephone number in the issuer's address block) — a
  store that says what it left out is a store with a contract. **Answer to the ticket's question: the
  bytes will not accrete** — each run gets its own dated directory, so this is not a store written
  repeatedly in place. What will accrete is the **rule**: C11 says the line is drawn once, at the
  store's own contract, not per-writer, and this line is currently drawn in one report's README. See
  W18. The 476K itself is not the concern; where it ships is (finding 1).
- **Running the practice's own checker against the planted record is the right instinct, and it is
  what makes finding 4 a naming problem rather than a duplication one.** `check_planted.py` imports
  `check_target` *unchanged* and points it at one file. The alternative — restating the rules for a
  synthetic record — is the shape that produces two checkers that disagree. The seam is right; the
  underscore and the missing refusal are what need the one line each.
- **`brainchild-bio.json` is the well-shaped half of the pair, and it is what makes finding 2
  legible.** `board: null` and `postings_seen: []` at `:32-33`, and `evidence[3]` (`:52`) states *why*
  both are empty — the careers page names no ATS, the only route in is a mailto, *"so `board` is null
  and `postings_seen` is empty — no postings were seen, rather than none existing."* That is C11's
  honest-absence posture, stated at the record. The same two fields in `brightplan.json` mean
  something different and only one of the two records says which.
- **The store writes went through the writers, not around them.** Nine `sourcing.jsonl` rows through
  the rendered `coverage.py record` verb (which validates before writing), three `judgments.jsonl`
  rows through the served `make_judgment` and `record.py --unlisted`, and the pool record's `pool_id`
  written back onto `targets/betterhelp.json:...`. No new writer was introduced to any store, which is
  the property C11's "a writer inherits the line rather than re-deciding it" asks for.
- **`agency-domains.md` was not appended to** (`04-posted-demand.md:110-112`): a synthetic domain kept
  out of the practice's memory of real classifications, with the reason named. Correct, and the same
  judgment as finding 5's — applied to the file where the diff got it right.
- **The `betterhelp.json` churn is reflow, not shape.** +105/-19 is a one-object-per-line reformat of
  `postings_seen`, `board`, `stack` and `implied_seats` plus exactly one semantic edit (a `pool_id`
  filled). Noisy in a diff, neutral to structure, and it makes the file agree with the two new records'
  formatting. Noted so the line count is not read as growth.

### Verdict

**Neutral on module depth — nothing changed shape — and negative at the store boundaries, which is
where this diff's whole structural weight sits.** The judgment inside the artifacts directory is
consistently good and often better than it had to be: per-file unrecoverability reasons, one capture
deliberately withheld, the planted record kept out of the real store and judged by the real checker
anyway, and `brainchild-bio.json` stating why its two empty fields are empty. Against that, three
things land on the wrong side of a line drawn as a **path**: 289K of job descriptions and a `pool/`
record sit on the registry side of `.dockerignore`'s seven-entry list, and a synthetic target sits in
a second directory called `targets/` whose only distinguishing mark is its parent. And one record
carries three live postings in a field whose reader is switched off by a sibling field, with the gate
checking the other direction. Take finding 1's one line and record findings 2, 3 and 5 for the lanes
that own `tools/` and `skills/so-what/`, and the diff is a clean run record.

### Watch-items carried forward

W1-W16 stand as recorded. W1 unchanged (`mcp/server.py` untouched by this diff).

- **W17 — `field-reports/` is outside every declared exclusion and every staleness window, and it is
  now 844K containing job descriptions, a pool record and two runnables.** Finding 1. **Trigger:
  closed by the `.dockerignore` line; if that line is not taken, the first image published from a
  branch carrying a `capture/` directory.**
- **W18 — the artifacts-directory contract is written per report.** What may be committed to a
  `capture/`, what a runnable in there is allowed to promise, and how long the directory lives are all
  stated inside `2026-09-08-v2-acceptance/README.md`, which is one writer deciding a store's line for
  itself — C11 says the line is drawn once, at the store's own contract. **Trigger: the second field
  report that ships a `capture/` or a runnable** — at which point the rule moves to
  `field-reports/README.md` and both reports cite it, and `mcpcall.py` moves to `tools/` with it
  (finding 6's second concrete case).
- **W19 — `tools/check_targets.py` has two importers, two mechanisms, and the adapter that names the
  contract lives in a file C9 makes unimportable.** `mcp/server.py:1765`'s `_checker()` is the correct
  adapter and cannot be reused by anything, because the single-script decision means nothing may
  import that file — so C14's "one adapter per contract" is, for this contract, unenforceable by
  construction, and the second crosser open-coded it (finding 4). Two sightings (`_checker` in #62,
  `check_planted.py` here). **Trigger: the third importer of `tools/check_targets.py`, or the first
  rename inside it that breaks one caller and not the other** — at which point the shared half wants a
  home neither `mcp/server.py` nor a field report can be.
- **W20 — `postings_seen` non-empty with `board: null` is unchecked at the gate and invisible at the
  reader.** Finding 2. This is the first target written off a non-ATS careers page, so it is one
  sighting, not three. **Trigger: the second such target** — at which point `check_targets.py`'s
  inverse red and `pairs.py:406-407`'s two-branch message land in the same change, and the contract
  gains a stated value for a posting seen on a surface no API can re-verify (finding 3).

### Promotions

**None.** Finding 1 is C10 firing on an instance C10 already names by file (`.dockerignore`,
item 3) — a convention doing its job, not a new one. Finding 4 is C14's second contract-crossing
importer and is recorded as W19 rather than promoted, because the rule already covers it and what is
new is the *unenforceability* under C9, which needs a third sighting before it is a line. Findings 5,
6 and 8 are each a first sighting in a directory class this repository has had for exactly one commit;
they are W17-W20 and will graduate or die on the triggers above.

### Addendum — 2026-09-08, at `b48a420` (`ticket/27`, "fold in the two gate reviews")

The entry above was taken at `45e9ee8`. **The Block is closed, four of the five Concerns are taken,
and the two that are not are correctly out of footprint and correctly framed for the orchestrator.**
Re-verified against the tree rather than against the report: `check_targets.py` clean on six,
`check_planted.py` clean on the renamed record, `08-contact-shape-scan.py` 0 hits in 37 files, exit 0
on all three.

- **Block 1 — closed, and closed with its reason on the lines.** `.dockerignore:12-17` adds
  `field-reports/` under a comment that prices both halves ("a capture of `list_board_openings(content=true)`
  is thirty full JD bodies, and a `pool/` record committed here as an artifact is a `pool/` record —
  both are exactly what the four lines above exist to keep out of a registry, at a path they do not
  cover"). The "nothing in the image reads this tree" claim was re-checked here independently and
  holds: every `field-reports` string under `mcp/`, `tools/`, `Dockerfile` and `fly.toml` is prose in
  a comment. That the exclusion now carries the *class* of thing it excludes, not just the path, is
  what makes it more than a sixth line in a hand-kept list.
- **Concern 5 — taken, and the README now carries the structural reason rather than only the
  ethical one.** `git mv` to `planted-agency-diversion/planted-target/`, all three prose citations
  followed (`04-posted-demand.md:105-106`, `planted-agency-diversion/README.md:21,48`), and
  `README.md:21-24` states *why* the name matters: `check_targets.py` bounds itself by path, so a
  second directory of that name would make trust a property of the path prefix. That sentence is the
  finding, written where the next person to plant something will read it.
- **Concern 4 — taken in the half that is in footprint, and the out-of-footprint half is left in the
  right place.** `check_planted.py:5-20` now names the contract it crosses with both signatures,
  says the second symbol is private and why it is named rather than reimplemented ("a second parser
  of `source-rules.md` and `categories.md` is the drift this repository files as a class"), says why
  `importlib` rather than an import statement, and records the `--dir` reasoning where the next
  reader of *this* script hits it. `load_checker` (`:29-46`) refuses by name on a missing tool,
  catches `ImportError` from the tool's own dependencies, and checks both symbols still exist rather
  than raising `AttributeError` — which is the piece `_checker()` does not have and is a better
  adapter than the one C14 was promoted on. The underscore stays for the lane that owns `tools/`.
- **Concerns 6 and 7 — taken.** The dead, misnamed `ROOT` is gone; `mcpcall.py:11-13` refuses `$REPO`
  by name. Both docstring and README now say the file is committed as evidence, that it pins
  `protocolVersion: 2025-06-18` in a tree `relock.py` does not hash, and that the second run needing
  a client is the one that moves it to `tools/` — so W18's trigger is written into the artifact
  itself. `README.md:32` is retitled "How the served calls above were made — a record, not an
  instruction", which is the demotion the finding asked for.
- **Concern 8 — taken, and it produced the one new finding below.** `08-contact-shape-scan.py` is
  committed beside its output; the output opens with the command and closes with `exit=0`. The script
  is better than the finding asked for: `:35` prints `NOT SCANNED <root>: does not exist` rather than
  skipping silently, and `:48` counts an unreadable file as a hit ("unread is not clean"). Its
  five-root `ROOTS` list (`:22-28`) is hand-kept, which is C10's shape — accepted here because the
  scan's scope is *what this run wrote*, a per-run fact, and the file is a record rather than a
  standing gate. **It becomes C10's defect the day it is copied into one.**
- **Concerns 2 and 3 — not fixed, correctly.** All four sites are `skills/so-what/scripts/pairs.py`,
  `tools/check_targets.py` and `target-contract.md`, none of which is in this ticket's `writes:`.

**New finding — Concern, C14 and the one-home rule it was promoted on.**
`08-contact-shape-scan.py:19-20` re-declares `EMAIL` and `PHONE` as literal copies of
`tools/check_targets.py:67-68`, and `:9-10` states the reason: *"restated here rather than imported:
that tool walks `ROOT/targets` and this walks five roots, and the point of the scan is the roots."*
The reason is true and it argues the wrong half. **Which roots** and **which patterns** are two
separable concerns and the script collapsed them: keeping the five-root walk local is right, and it
does not require a second copy of the two regexes. Before this commit the patterns had exactly two
sites and one home — `check_targets.py` defines them, `mcp/server.py:1815` reaches them through
`_checker()`, and `mcp/server.py:1772` states the rule verbatim on the line ("`EMAIL_RE` and
`PHONE_RE` must have exactly one home. A pattern that is loosened for the target checker and not for
the served manifest is the shape of a leak"). This is the first copy since that rule was written, and
it lands in the artifact whose whole job is to be re-runnable — so a third contact pattern added to
`check_targets.py` leaves this evidence green against the old two and says nothing. The §11 floor
claim is then weaker than it reads: 0 hits *against a snapshot of the patterns*, not against the
practice's floor. **Fix, and the adapter is already written in the sibling file:** take the two
patterns from the tool the way `check_planted.py` takes `check_target` — `load_checker(root)` exists,
is docstring'd, and refuses by name — and keep `ROOTS` and the walk local. In footprint, six lines.
Not a Block: the patterns are byte-identical today and the run's number is true today.

**Two notes, sub-watch.** (a) `README.md:29`'s new row has two cells in a three-column table, so the
`08-contact-shape-scan.py` row renders without its condition column. (b) `warmth` was removed from
both new targets on the canon Block — structurally the right call and this review agrees for its own
reason: `pairs.py:311` reads warmth from `read_warmth(relationships, …)` at render time, so the key
was C11's third case (a live surface answers it, so it is not written at all) and no reader loses
anything. Worth recording is *how it survived to review*: `check_targets.py` pins the key set of a
`postings_seen` row and of a `buyers` row exactly, and pins **no top-level key set at all** — which is
the same gap that lets `planted: true` / `planted_note` through unvalidated in either direction
(finding 5's second half). Two sightings, one commit apart, on one missing check. Recorded as W21.

**On the coordinator's question — frame findings 2 and 3 to the orchestrator as one finding with four
sites, not four findings, and say which site must move first.** They share a root cause:
`postings_seen` is defined against an ATS board (`target-contract.md:188`, "the board API's own id"),
and the contract has **no declared shape for a posting seen on a surface no API can re-verify**.
Everything else is that absence surfacing — the slug in `posting_id`, the branch keyed on
`board.slug` at `pairs.py:314`, the two-reason `or` at `:407`, the one-directional red at
`check_targets.py:263-264`. Splitting them invites a lane to take the cheapest one, and the cheapest
one is actively harmful on its own: **add the inverse red to `check_targets.py` while the contract
still has no legal value for the case, and `brightplan.json` — an honest record — goes red with no
way to become green.** The order is contract, then checker, then reader.

### Standing verdict at `b48a420`

**The Block is closed and the diff is now a clean run record.** The verdict above changes in one
direction: `.dockerignore` no longer has a hole the diff drove 300K through, the quarantine is named
for what it is, and both new runnables refuse by name instead of raising. What is left is one
six-line copy of two regexes in the newest artifact and two ledger findings sitting in the PR body
for the lanes that own them. Net effect on depth: neutral on module shape (still no source file
changed) and **positive at the store boundaries**, which is where the original verdict was negative —
the fixes moved the exclusions and the names, not the code.

### Watch-items added at this addendum

- **W21 — `tools/check_targets.py` validates the key set of a `postings_seen` row and of a `buyers`
  row exactly, and validates no top-level key set at all.** Two sightings one commit apart:
  `planted`/`planted_note` on a target that passes clean (by design, and nothing would red if it
  moved into the real store), and `warmth`, a `read_never_stored` field that reached architecture
  review written into two records. **Trigger: the third undeclared or forbidden top-level key found
  by eye rather than by the gate** — at which point the check is four lines against
  `state_contract.json` → `targets` → `fields`, which is finding 4 of the `ticket/62` entry already
  waiting to be taken and would close both at once.
- **W17 closed** by `.dockerignore:12-17`. **W18, W19, W20 stand**, unchanged; W18's trigger is now
  written into `mcpcall.py`'s own docstring, which is the cheapest place it could live.

**Addendum 2, 2026-09-08 (`45363a7`).** The C14 concern raised in the addendum above is taken, in the
shape it was argued for, and the shape is now better than the prescription. `08-contact-shape-scan.py`
declares no patterns: `:51-57` takes `EMAIL_RE` / `PHONE_RE` off `tools/check_targets.py` through
`check_planted.py`'s `load_checker`, so the two artifacts in this run that cross into that tool cross
through **one** function — C14's unit is the contract and the contract now has one adapter. `ROOTS`
and the walk stay local, which was the half the original reason had right. `load_checker(root, *names)`
is C5 read correctly rather than a plural announced: the second concrete case exists and needs
*different* names than the first, so the parameter iterates for real. Verified here: no pattern
literal remains outside `tools/check_targets.py:67-68`, `check_targets` exit 0,
`check_planted` exit 0, scan 0 hits in 38 files exit 0, no `__pycache__` left behind.

**The `__pycache__` that fell out of the fix is the better half of this commit.** Importing the
adapter wrote bytecode into the tree the scan then walks; the scan reported `NOT SCANNED …pyc` and
counted it as a hit, exit 2 — the "unread is not clean" line at `:69-71` catching the scan's own
contamination instead of going quietly green. `08-contact-shape-scan.py:20-25` fixes it with
`sys.dont_write_bytecode = True` and the rule on the line ("a read must not write into what it is
reading"), citing `mcp/server.py:75` doing the same thing process-wide for the same reason — an
existing ruling named rather than re-derived, which is the right altitude for a one-line fix. It is
also the first evidence in this repository that a run record's own check can fail *itself*; a check
that cannot is the signature defect wearing a passing exit code.

**`.dockerignore:18-21` now states the consequence of the line this review asked for**, which is the
better version of finding 1's fix: `bindings.json` and six served skill references cite
`field-reports/…` paths as the evidence behind a claim, and those resolved on the deployed machine
until the exclusion landed. Checked here — all eleven citations are prose inside `notes` / `basis`
strings and no served reader resolves one as a path, so they are repository paths and the file now
says so. An exclusion that names what it breaks is the shape; the alternative is a lane discovering
it from a dangling citation months later.

**Two residuals, both sub-watch, neither worth a finding.** (a) The adapter is general and named for
the artifact that first used it — `check_planted.load_checker` is now where a contact-pattern scan
goes for its regexes, which reads oddly and is C5's inverse leak in miniature; a third crosser is
when it wants its own filename, and inside a frozen run record two is not that day. (b) The scan
resolves the repository from `cwd` while `check_planted.py` takes it from `argv[1]` — internally
consistent, because `ROOTS` is already cwd-relative and the docstring says "from the repository
root", so this is not W-worthy alongside the postures finding 7 named.

**Standing verdict at `45363a7`: unchanged from `b48a420` and slightly stronger.** No source file has
changed in this branch at any commit, so module depth is still untouched; the whole arc has been at
the store and artifact boundaries, and all of them now sit where they belong — the exclusion names its
class and its consequence, the quarantine is named for what it is, both runnables refuse by name, and
the contact shapes have exactly one home again. W17 closed; W18, W19, W20, W21 stand as recorded, and
the two ledger findings (the four-site `postings_seen` finding in the order contract → checker →
reader, and W21's missing top-level key check) are in the PR body for the lanes that own them. **Net
effect on depth: neutral on module shape, positive at the store boundaries.**

**Addendum 3, 2026-09-08 (`c36f2fc`).** A correction, not a fix, and it lands on one record this
review read: `targets/brightplan.json:85-87`'s "how the Form D was found" note said `edgar_search`
could not have found the filing and that the 400-filing sample held none of it. Both were false, the
committed capture is what falsifies them, and the note now says so by name. Verified here:
`targets/brightplan.json: clean`, scan 0 hits in 38 files, no `__pycache__`. No source file has
changed at any commit on this branch, so nothing in the findings above moves.

**Yes, it strengthens the `capture/` argument, and for a reason worth writing down rather than only
agreeing with.** The entry above cleared that boundary on C11's test — *can the fact be re-fetched* —
and the store paid out on a different property: the prose and the evidence are two independently
written statements of the same fact in the same commit, so they can be checked **against each other**.
That is falsifiability, not unrecoverability, and the two imply different lifetimes. A capture kept
because the wire window rolls may be pruned once the fact is confirmed somewhere durable; a capture
kept because it is what can contradict the report standing beside it must live exactly as long as
that report does. C11's 2026-09-08 corollary is the rule that says so — a store's contract includes
its lifetime — so **when W18's contract moves to `field-reports/README.md`, it states both reasons,
and the lifetime follows from the second.** One honest note on this review's own behalf: the old
`:88` note was internally coherent prose, this review read it and did not question it, and coherent
prose is precisely what a committed capture defeats and what a second reader cannot. Same shape as
the `__pycache__` in Addendum 2 — the artifact that catches its own record is worth more than the
one that only holds it.

**The footprint edit is the second-order effect of a Block, and it is C7's shape at the lane
boundary.** `#27`'s declared `writes:` did not include `.dockerignore` when this review asked for a
line in it, and `#55` declares the same file; the footprint now names it with a comment saying it was
added after the fact and why (reported by the coordinator, not verified here — it lives in the
ticket, not the tree). The general rule the episode states: **a review finding that reaches outside
the lane's declared footprint creates a footprint edit, and that edit belongs in the same commit as
the fix** — otherwise the cross-lane edge is a real coupling that the independence check finds at
merge instead of at review, which is C7's "prose is not the guard" one altitude up. One sighting;
recorded here rather than as a watch-item, because the mechanism that would catch it is not this
repository's.

**Standing verdict at `c36f2fc`: unchanged.** Neutral on module depth — no source file has changed on
this branch at any commit — and **positive at the store boundaries**, now with the `capture/` boundary
argued on falsifiability as well as unrecoverability. W17 closed; W18 (with the lifetime clause
above), W19, W20 and W21 stand as recorded.

---

## 2026-09-08 — `cluster/fresh-run` @ fd8ad31 vs `origin/main`

"A fresh run starts on nothing, meets the right tool first, and can get a file to the machine
(#112 #116 #118 #117)"

Reviewed at `fd8ad31`, the branch head (`6352ec9` #112, `fe1ca49` #116, `aefe5cc` #118, `9d4eb71`
#117, `fd8ad31` lock re-stamp). Verified by running, not by reading: `_register`'s three guards each
fire (missing / unmarked / duplicated), the served tool list comes back in `REGISTRATION_ORDER`'s
order, `_pull()` with no `$RECRUITING_REPO_DIR` refuses by name, `_next_acts` returns both branches,
`tools/check_targets.py` exits 0 on the new empty-targets path, and the contact scan exits 0 leaving
no `__pycache__` — the property Addendum 2 of the `ticket/27` entry established survives #117 moving
the crossing.

### Modules touched

| Module | Change | Couples to |
|---|---|---|
| `mcp/server.py` | 2226 → 2564 (+338 net, ~470 changed) | see the three regions measured below |
| — `served` / `REGISTRATION_ORDER` / `_register` (`:305`, `:2398`, `:2416`) | new; 14 in-place `@mcp.tool` calls become markers | every served tool by name; `mcp`; **not** `@mcp.resource` at `:2263` |
| — `_repo_root` / `_root_for` (`:170`, `:193`) | new; single resolver behind `_pool_dir` `_bench_dir` `_ledger` `_sourcing_ledger` `_input_path` | `ROOT`; `$RECRUITING_REPO_DIR`; `Dockerfile:37-41`, `fly.toml:85-88` |
| — `_git` / `_head` / `_pull` (`:2142`, `:2150`, `:2159`) | new; the file's first subprocess that is not a rendered script | git's CLI; `reload_inputs:2339` (one caller); `fly.toml`'s egress paragraph; `PULL_TIMEOUT:2139` |
| — `_next_acts` + 5 constants (`:963-1027`) | new | `pool_stats:1094` (one caller); two `skill://` paths; `INSTRUCTIONS:80-90`; `skills/recruiting-service/SKILL.md:19-41` |
| — `POOL_INPUT` retired (`:1919-1926` is now a comment) | `_declared_inputs:2058` opens `entries = []` | the manifest, and nothing else |
| `mcp/state_contract.json` | seventh `expected_from_agent` block (`pool`), fourth recorded divergence | `jd-input-contract.md` (copied, unstamped — see finding 3); `_ENV_RESOLVERS["pool"]`; `.gitignore`; `pool/README.md` |
| `field-reports/…/08-contact-shape-scan.py` | crossing into `tools/check_targets.py` moved in-file | `tools/check_targets.py:67-68` directly; no longer `check_planted.py` |
| `tools/check_targets.py:285-293` | early return naming an empty targets directory | `tools/relock.py:186` |
| `pool/README.md`, `targets/README.md` | new | first non-`*.json` files in either store |
| `.gitignore` / `.dockerignore` | `pool/` left the first; the second still says it did not | finding 5 |

**Region measurement, by AST, both directions** — the same method W1 was recorded on:

| Region | Defines | Shares |
|---|---|---|
| capture, `:1317-1757` (W1's recorded cut) | 20 | **5** — `CONNECTORS`, `CONTACT_VAR`, `READ_ONLY_EXTERNAL`, `ROOT`, `served` |
| manifest + reload, `:1916-2443` | 23 | **25** — including all fourteen tools, because `REGISTRATION_ORDER` lives there |
| the resolvers, `:167-260` | 8 | **1** — `ROOT` |

### Findings

1. **Concern — depth regression. `$RECRUITING_REPO_DIR` has two readers, and the one that matters
   most reaches around the resolver.** `_repo_root` (`mcp/server.py:190`) and `_pull`
   (`:2185`) both call `os.environ.get(REPO_DIR_VAR)`. `_repo_root:181-183` and `_root_for:196-197`
   each claim one answer for the whole file, and the ticket brief asks for exactly that — but
   `_repo_root` collapses "no clone configured" into `ROOT`, and `_pull` is the one caller that
   needs that bit, so it re-read the source instead. The interface is one bit too narrow and the
   caller compensated by going past it. Blast radius is small today and grows on the first change:
   if `_repo_root` ever gains a fallback (a `/data/repo` default, say), `_pull` reports "no clone to
   pull" about a root every other reader in the file is reading. **Minimal fix, one function, C5
   governing the name:** `_clone_root() -> Path | None` becomes the single reader of the variable,
   `_repo_root` returns `_clone_root() or ROOT`, and `_pull` opens on `_clone_root()`.

2. **Concern — coupling leak. Two of `_pull`'s five branches hand git's words up without absorbing
   them down.** The docstring's argument at `:2172-2177` is right and should stand: git already
   names all four failures and a mapping table would be a second vocabulary to keep in step. But
   "keep git's sentence" and "absorb the quirk" are not in tension. Three branches
   (`:2191-2194`, `:2203-2207`, `:2216-2219`) each end with the clause that makes the refusal
   actionable — *what you are reading instead, and that nothing is broken*. `:2230` hands through
   `(run.stderr or run.stdout).strip()[:1000]` and nothing else, and `:2223`'s `git could not be
   run: {exc}` the same. C14's line is that an adapter's product is a refusal naming what is missing
   *and why it matters*; on those two branches the second half is missing. **Minimal fix:** append
   the same constant sentence the other three carry. Sub-point, one clause: `_head:2152-2155`
   catches `TimeoutExpired` alongside `OSError`, so a `rev-parse` that hangs on a lock lands in
   `:2204`'s message, which offers only "no clone there, or git is not installed" — name the third
   mode.

3. **Concern — W16 has fired, verbatim on its recorded trigger.** The new `pool` block's
   `schema.required_fields` (eight names), `schema.id_rule` and `schema.note` (the derived-`narrative`
   rule and the agency rule) are copies of
   `skills/recruiting-support/references/jd-input-contract.md:27-34, 32, 48, 62`, and that document
   is not touched anywhere in this diff. W16's trigger was "the first edit to
   `mcp/state_contract.json` that is not accompanied by an edit to the document the affected block's
   `schema` names." C12.3's arithmetic is at its worst here: `skills/recruiting-support` carries
   `stale_after_days: 180` and `mcp/state_contract.json` carries **no window at all**, so the copy
   outlives the original by an unbounded margin. C2's corollary is unpaid in the same place —
   `jd-input-contract.md` has no Readers section and does not name the manifest, and the corollary
   says the naming lands in the diff that adds the reader. **Minimal fix, one line, and do not
   delete the copy** (a mechanical key list is what `schema` is *for*, by the manifest's own stated
   rule): a Readers line in `jd-input-contract.md` naming `mcp/state_contract.json` →
   `expected_from_agent` → `pool` and the two fields it copies.

4. **Concern — one-way dependency inverted at W1's recorded cut line. `REGISTRATION_ORDER` makes
   the cut cost more than it did yesterday.** Before this diff the capture block was a leaf: it took
   `mcp`, `ROOT` and `READ_ONLY_EXTERNAL` from the top of the file and registered itself, so
   `mcp/capture.py` was a one-way import with `server.py` needing nothing back. After it,
   `server.py:2406-2409` needs `edgar_search` and `newswire_fetch` **by name** from the foot of the
   file, while `capture.py` would need `served` (`:305`), `READ_ONLY_EXTERNAL` (`:279`), `ROOT`,
   `CONNECTORS` and `CONTACT_VAR` from `server.py`. That is a cycle. The measurement above shows it:
   the capture region's shared-name count went 3 → 5 and `served` is the one that closes the loop.
   **This is not a request to cut anything — C9 governs and the file stays one file.** It is a line
   in W1: the recorded cut now has a prerequisite, and it is cheap while it is written down and
   expensive when a lane discovers it mid-extraction.

5. **Concern — C7. `.gitignore` and `.dockerignore` now contradict each other, and this diff's own
   cross-reference walks the reader into it.** `.gitignore:1-7` records that `pool/` left that file
   and closes with "see the note at the top of that file". The note at the top of that file,
   `.dockerignore:4`, says `pool/` and the embedding caches are "already gitignored" — false for
   `pool/` as of this commit. Cross-file coupling stated in prose, no detector, and the prose drifted
   in the same commit that created the pointer. The argument on that side gets *stronger*, not
   weaker: a tracked `pool/` is present in every working copy by construction, so the build-context
   exclusion is doing more work than it was. **Minimal fix: four words at `.dockerignore:4`.**

6. **Concern — `_next_acts` is built from two counts when the state has three facts, and the third
   is the one it is wrong about.** `pool_stats:1094` passes `len(pool["records"])` and
   `len(bench["records"])` — readable records only. `pool["unreadable"]` (`:1051-1056`) is not
   passed. A practice with three pool files that do not parse gets `next` opening "0 role(s) in the
   pool" and then `LOAD_ACT` — told to write a first record when it already has three and they are
   broken, which is the wrong first act and the expensive kind of wrong on a cold start.
   `pool_stats`' own docstring at `:1046` says "Files that do not parse are named, never skipped";
   `next` skips them. **Minimal fix: pass the two unreadable counts and prepend one line to the
   not-yet-rankable branch when either is non-zero.** No new module, no new constant.
   **On the shape itself, which is the question asked: built-from-counts is right, and the
   empty/filled branch is a legible seam rather than a hidden mode.** Each branch's first line
   states the counts it branched on, the same counts sit in the payload beside it, so a reader can
   always tell which answer it got and why; the five constants are the only home of those sentences;
   `_next_acts` has exactly one caller and `next` is derived at call time from the same expressions
   that produce `readable`, so the checklist and the numbers cannot disagree. The defect is the
   **arity of the input**, not the branch.

7. **Concern — C10, read precisely: `_register`'s walk is bounded by its call site, not by the
   module.** `_register:2431` walks `globals()` for `__served__`, which is the right shape and the
   docstring correctly names `tools/relock.py` as the precedent. But it is invoked at `:2443` and
   ~120 lines of module follow it. A `@served` function added below that line is in neither
   `marked` (not yet in `globals()`) nor `listed` (not in the tuple), so it registers nothing and
   **both halves of the guard stay silent** — a tool no client can call, with nothing saying so,
   which is the exact failure the docstring says it exists to prevent. The foot of a file is where
   people add things. **Minimal fix: move the `_register(REGISTRATION_ORDER)` call to just above
   `if __name__ == "__main__":`**, after every top-level definition. Nothing between the two lines
   inspects `mcp`, so the move is free.

### Verdict

**Net deepening, and the deepest thing in it is not in the ticket titles.** `_root_for` is a real
resolver — one function, one answer, eight definitions behind one inbound name — and the brief's
"one root-resolution function every reader calls, not seven env lookups" is delivered as asked, with
exactly one caller reaching around it (finding 1). `_next_acts` has one caller and one home for its
sentences. `_pull` has one caller, one refusal shape, and it survives the refusal path — `:2343`
returns `{"refused": ..., "pull": pull}`, so a manifest that will not parse still tells the caller
whether the clone moved, which is the harder half and the diff got it.

**Answering the four questions in order.**

**(1) The deferred-registration seam is the right shape, and the alternative was the worse one.**
"What a tool is" (annotations, tags — facts about the tool) and "where it sits in the door" (a fact
about how this practice is met) genuinely are two decisions, and `@served` splits them on exactly
that line while leaving the annotations on the function. Physically moving ~400 lines would encode a
front-door decision *in file layout*, where nothing states it and inserting a function silently
rewrites it — a seam in the wrong place by construction, and the failure mode #112 exists to fix.
Definition order differing from registration order is only a hazard when nothing reconciles them;
here `_register` does, at import, with three guards that all fire, by walking the module rather than
keeping a second list. The legibility cost is paid. Two residuals, neither a finding: the file now
has two registration mechanisms and `_register` checks only the tool half (correct today — one
resource, ordering moot — but say so on the line), and `:329`'s "every tool below is a plain
@mcp.tool function" is now false and is the cheapest correction in the diff.

**(2) No, this change does not make the case for splitting `mcp/server.py`; it makes W1's recorded
cut more expensive (finding 4), and the numbers say the cut is still capture.** 2564 lines, past
every stated ceiling and past it before this change. The manifest/reload half is not a seam at all —
23 defines against 25 shared names, the most-connected region in the file, and `REGISTRATION_ORDER`
is why. The ranking core is the file's reason to exist. The resolvers at `:167-260` are technically
now the thinnest seam in the tree — 8 defines, one inbound name — and this diff created that, but
thinness is not the trigger and leverage is: 95 lines behind one import buys nothing, 440 behind five
buys a file a person can read. **`mcp/capture.py` remains the recorded cut, unchanged, with finding
4's prerequisite attached.**

**(3) `_pull` is in the right module, on three grounds, and the strongest is the one nobody asked
about.** It has one caller and that caller is in this file, so extracting it produces a pass-through
wrapper that fails the deletion test. It does not violate the design at `:334-336` — it forks and
holds nothing, `_head` re-asks git rather than caching, and no module-level mutable was added, so
W14 does not fire. And `_git` standing beside `_run:379` as a *second* subprocess adapter is C14
doing its job rather than a duplication: two adapters, two contracts (the generator's rendered CLI
and git's CLI), each with its own timeout constant and its own failure vocabulary — C14's own line is
that the unit is the contract, not the mechanism. The refusal shape's coupling to `reload_inputs` is
correct; the leaks are findings 1 and 2. **The thing worth naming that no ticket claims:
`SkillsDirectoryProvider(roots=ROOT / "skills")` at `:159` still resolves under `ROOT` and not
`_repo_root()`.** That is the diff's cleanest boundary call — the clone carries working files and
never served code — and it is precisely why `_root_for` can claim to be the one resolver every
reader goes through without the sentence going false the first time a skill is served off a pulled
tree.

**(5) Moving `pool` out of code and into the manifest is a net removal of coupling, and it closes a
hole the last review opened by half.** `_declared_inputs:2058` opens `entries = []`; the special case
is gone and `POOL_INPUT` passes the deletion test with nothing lost. The unclaimed win: on `main`,
`POOL_INPUT`'s `label` and `path` were lifted onto a `reload_inputs` row **unscanned** — the
contact-shape scan lives inside `_load_manifest` and a code literal never went through it. That is
the same defect Addendum 2 of the `ticket/62` entry closed for the other lifted fields ("the manifest
had two publishers and the contact scan guarded one"), and this diff closes the last unscanned
publisher by construction rather than by adding a second scan. What is added is prose coupling:
four files now state where `pool/` lives and who owns it, and two of them have already drifted
(finding 5).

Findings 1, 2, 6 and 7 are each one function or one clause. Findings 3, 4 and 5 are a line in a file
that already exists. **Nothing here is a rewrite and nothing here is a seam move.**

### Watch-items carried forward

W2–W5, W8, W9, W10, W11, W12, W15, W18, W19, W20, W21 stand as recorded. W6 remains fired and
ticketed. W7 is C12. W13, W17 closed. W14 does not fire — this diff adds no module-level mutable.

- **W1 — fired a fourth time, and it now carries a prerequisite.** 2564 lines. `mcp/capture.py` is
  still the recorded cut and the AST measurement above re-derives it rather than assuming it. **New,
  from finding 4: the cut is no longer one move.** `served`, `READ_ONLY`, `READ_ONLY_EXTERNAL` and
  `Refused` go to a leaf module both files import *first*; only then does `mcp/capture.py` come out,
  or the extraction is circular. Written down here so the cost is known before a lane meets it.
- **W16 — fired (finding 3), and stays as a watch at count two** (`targets` in #62, `pool` here).
  What fires next is not the trigger again but the consequence: **the first divergence between a
  `schema.required_fields` list and the document its `schema.document` names**, found by eye rather
  than by anything mechanical — at which point the four-line check against `state_contract.json`
  that findings 4 of the `ticket/62` entry and W21 both already ask for stops being optional.
- **W22 — the served first-acts list has three homes, and one of them is across a 90-day window.**
  `INSTRUCTIONS` (`mcp/server.py:80-90`), `_next_acts`' five constants (`:963-992`), and
  `skills/recruiting-service/SKILL.md:19-41`. The first two are argued for at `_next_acts:1005-1007`
  — the instructions are read once at connect, `next` is returned at the moment it matters — and
  that argument holds; delivering one fact at two moments is not duplication. The third crosses a
  directory boundary the per-directory lock cannot join: `skills/recruiting-service` is
  `stale_after_days: 90`, `mcp/server.py` has no window, and C12.3's arithmetic applies. `SKILL.md`
  does point at `pool_stats()`'s `next` as the state-aware version, which is half of C12's absorption
  — it does not say which governs on disagreement. **Trigger: the first edit to `_next_acts`'
  constants that does not re-stamp `skills/recruiting-service`**, at which point the SKILL's copy
  publishes an order the server no longer serves.
- **W23 — a `skill://` URI in served prose is a path join that nothing recomputes.** Four in the
  file (`:100`, `:132`, `:969`, `:977`); two are new and both new ones sit inside `next`, which is
  the first thing a cold agent on an empty practice reads and acts on. All four resolve today
  (verified here). `_source_map_check():1698` is this file's existing shape for a startup check that
  reds on a broken join and prints before a transport starts. **Trigger: the first rename or move
  under `skills/*/references/` that this file names, or a third `skill://` added to a tool
  payload** — a dangling one sends a cold agent hunting for a file that is not there, which is #116's
  own failure mode one layer down.
- **W24 — a store directory now holds a non-record file, and one reader in the tree takes every
  plain file.** `pool/README.md` and `targets/README.md` are the first non-`*.json` files in either
  store. Every reader that matters globs `*.json` and is unaffected (`mcp/server.py:476,490,560,1052,
  1118,2099`; `tools/check_targets.py:285`). The exception is
  `skills/recruiting-support/scripts/calibrate.py:931-933`, whose `_read_pool` takes every plain file
  in the directory it is handed. **Not a break today**: the served `calibrate` (`mcp/server.py:1117-
  1124`) builds a temp directory of `.txt` from `*.json`, so the README never reaches it, and
  `skills/recruiting-support/SKILL.md:38,40` documents the argument as `--pool <dir of text files>`,
  never `pool/`. **Trigger: the second non-record file in a store directory, or the first documented
  invocation pointing a plain-file reader at `pool/`.**
- **W25 — `mcp/state_contract.json` now records four divergences from the shape it mirrors, and the
  divergence list is the only thing joining them.** Recorded in the declaration rather than worked
  around in code is the right direction and `_readme` items 1–4 each argue their case. Four is where
  "mirrors the generator's `Surfaces`" stops describing the file. **Trigger: the fifth divergence, or
  the first that changes a block's shape rather than adding one** — at which point the manifest is
  its own contract and should say so instead of describing itself as a mirror.

### Promotions

- **C15 established deliberately this pass**, on one sighting rather than three, under the
  conventions file's second clause. The reason to write it now rather than wait: `@served` +
  `REGISTRATION_ORDER` + `_register` is a *new seam class* in this repository, it is load-bearing on
  the front door that the last three tickets have all been about, and a lane copying the pattern
  without the guard reproduces this repository's signature defect — a tool that exists and nothing
  can call, staying green. The rule is stated in `conventions.md` so a diff can be checked against
  it without asking the author what was meant.
- **Nothing else promoted, and the near-misses are named so the next pass does not re-derive them.**
  Findings 3 and 5 are C12.3 and C7 firing on instances those conventions already describe by name —
  a convention doing its job, not a new one. Finding 7 is C10 read at its edge (a walk bounded by
  time rather than by a list has C10's failure mode), which is a corollary worth a line **only if it
  is seen again**; one sighting, deliberately not written. A candidate sentence — "what a cold caller
  is shown is a declaration, checked against what exists" — would cover `bindings.json`'s slots (C8),
  `plugin.json`'s `skills` array (W11) and `REGISTRATION_ORDER`, and is **withheld**: those are three
  different defects (a name join, a hand-kept list, an order) wearing one sentence, and a convention
  that loose cannot be checked against.

### Addendum — 2026-09-08, at the final commit `93e851c` (`cluster/fresh-run`)

The entry above was taken at `fd8ad31`, which is no longer this branch's head. Four commits landed
after it: `337b467` (the lane's fixes), `ba9bac8` (a canon-conformance pass over the same module),
`60b343e` (the lock re-stamp) and `93e851c`, which landed *while this addendum was being written* and
is read below. **Judged as a combined shape, not as my fixes plus their fixes.**

**Standing verdict at `93e851c`: net deepening, and stronger than at `fd8ad31`.** Five of the seven
concerns are closed outright, one is correctly untouched by decision, and **two are reported closed
and are not** — both one line, both below. Re-verified by running: the fourteen tools still come back
in `REGISTRATION_ORDER`'s order, `_said` redacts `https://user:token@host` to `<redacted>`,
`check_targets` exits 0, the scan exits 0 leaving no `__pycache__`.

#### Closed, and two of them better than the fix asked for

- **Concern 2 — taken, and the canon pass added a layer without re-splitting the seam.** Both bare
  branches now carry the bearing clause (`:2291-2299` and `:2302-2310`) and `_head:2213-2221` names all
  three modes its `None` hides. `_said:2208` and `_URL_CREDENTIAL:2205` are new on that path and
  redact credentials out of a remote URL before git's message is published to a bearer-token holder
  — a property the seam needed and nobody had asked for.
- **Concern 3 — the strongest single artifact in the branch.** `jd-input-contract.md:15-34` names
  five readers, each claim checked against code rather than asserted (`match.py`'s `TEXT_FIELD`, and
  the fact that a record's id comes from the file name, which is what makes the file-name rule
  load-bearing), and states the 180-day-versus-no-window arithmetic in the cell that has to act on
  it. C2's corollary and C12.1 paid in one edit.
- **Concerns 5 and 6 — taken as asked.** `.dockerignore:1-10` states both halves so neither file
  reads as a contradiction. `_next_acts:1014` takes four counts and leads with the unparseable line.
- **Concern 4 — correctly untouched**, as a prerequisite recorded against a cut this PR does not
  make. That is the right disposition and not a deferral.

#### Re-pass findings

1. **Concern — Concern 1 is half-taken, and the half that landed asserts the property the tree does
   not have.** `_clone_root:175` exists and `_repo_root:208` goes through it, but `_pull:2254` still
   reads `os.environ.get(REPO_DIR_VAR)` directly — the line is unchanged since `aefe5cc`, verified by
   `git log -L`. So the variable still has two readers (`:184`, `:2254`), which *is* the finding, and
   `_clone_root` has exactly one caller. Its docstring at `:181-182` says "One reader, two callers,
   and the collapse happens in exactly one of them", which is false of this tree — and the caller it
   names by name is the one that does not call it. **A statement that reads as done and is not, with
   nothing that reds, is the class this repository calls its own signature defect; here it is inside
   the fix for it.** **Minimal fix, one line:** `root = _clone_root()` at `:2254`, which also lets
   `path = Path(root)` at `:2265` become `path = root`, because `_clone_root` already did that
   conversion.

2. **Concern — Concern 7 is reduced from 121 lines to two and reported as closed; the class is still
   open, and proven live.** `_register(REGISTRATION_ORDER)` is now `:2646`, the last statement in the
   module, with a comment giving the reason — a real and large improvement. But a `@served` function
   injected between `:2646` and `if __name__` at `:2649` **imports without a word**, verified here by
   doing it. The lane proved the weaker claim its message states ("below the *tuple*"), which does
   raise. `_register`'s docstring `:2513-2520` describes the hazard correctly and then reads as
   having closed it. **The residual is not closable at import by a `globals()` walk** — any
   call-site-bounded walk carries it, and the two obvious closures each cost more than they buy:
   parsing `__file__` reintroduces import-time filesystem work that `ticket/62`'s Block removed with
   `_startup_snapshot`, and registering from the entry point moves the hole rather than closing it.
   **The closing move is one tier up, where reading source costs nothing and is already the idiom:
   four lines in `tools/relock.py` beside its `check_targets.main()` call, AST-parsing
   `mcp/server.py` for `@served` and comparing that set to `REGISTRATION_ORDER`.** That is C10's own
   prescription for `_bindings_name_check` and W21's for the manifest key check — **the third time
   this tier has been the answer**, which is what makes it worth taking rather than carrying.
   **Meanwhile, one clause: `_register`'s docstring should say the walk is bounded and where the rest
   of the guard lives.**

3. **C15's obligation 2 is amended in the same pass, and this tree is the evidence.** As I wrote it,
   obligation 2 said "invoke the reconciler after every definition it is meant to see". The lane
   satisfied that **exactly** — last statement in the module, comment and all — and finding 2 above is
   still live. **A rule that can be fully met and still leave its own defect standing is
   under-specified, and that is my error, not the lane's.** The amended obligation names the
   last-statement placement as the *mitigation* it is rather than the closure it is not, states why a
   `globals()` walk cannot have the property, and says where the closure lives. Corrected in place
   and dated on C13's precedent: the spirit is unchanged, the mechanics were wrong. The heading moved
   with it, because the old one asserted the property the rule now says is unobtainable at that tier.

4. **Watch (W26) — the dated-read is per-tool, and the manifest already over-claims what one copy
   buys.** `pool_stats:1135`'s `commit` is right and canon prescribed the exact expression. But
   `mcp/state_contract.json`'s new `_readme` paragraph says *"pool_stats returns `commit` so a
   ranking can name the tree it read"* — and a ranking cannot: `match_roles` returns a `trace_id` and
   no commit, so naming its tree takes a second call, across which another caller's `reload_inputs`
   can move it. Six tools answer from the clone (canon's own count). **The deep placement is the
   store that exists for this already**: `_write_trace` carries `created` and this server's own facts
   beside `match.py`'s report, and its docstring already argues that *"evidence with no date and no
   cut reads as live"*. One line there dates every ranking at its source instead of per tool.
   **Trigger: the second tool to grow its own `commit` field** — at which point the fact is being
   copied per-tool rather than stamped once where the answer is recorded.

#### The two questions asked

**Is `pool_stats` reaching into the git seam acceptable, or should the seam be named?** Acceptable,
and it is `_head` paying off rather than being reached into. Measured at HEAD: the git seam
`:2188-2314` defines six names and shares two (`ROOT`, `REPO_DIR_VAR`); exactly two of the six cross
its boundary inbound — `pool_stats → _head` and `reload_inputs → _pull` — and four (`_git`, `_said`,
`PULL_TIMEOUT`, `_URL_CREDENTIAL`) are reached by nobody outside it. `subprocess.run` for git happens
in one place and git's output is read in two, each for a different question. That is an interface,
not a leak. `_head` is named for the fact and not for its first caller, so C5's inverse leak does not
apply and a second caller costs nothing. **Do not name a composed `_working_tree_commit()` yet** —
one-adapter-hypothetical: `_pull` wants before/after around a motion, not "the working tree's
commit", so the composition has one caller. W26 is the trigger that would change that, and it points
at the trace rather than at a new name.

**Is `_said` + `_git` + `_head` + `_pull` one adapter or four things pretending to be one?** One
adapter, layered. Deletion test on each: `_git` has two callers and is the only home of the timeout,
the `check=False` and the `noqa` (keep); `_head` has three callers (keep); `_pull` is the motion with
one caller and is not a wrapper (keep); `_said` is the borderline one — one caller, one expression —
and it survives on C14's own criterion, that an adapter's product is the reason rather than the
substitution. `_URL_CREDENTIAL`'s comment and `_said`'s docstring are what make the redaction a
checkable property, and inlining a regex `sub` into a dict literal inside a `return` puts both
nowhere. **It does not re-split the seam I asked to be closed:** that split was two readers of one
*source*; `_said` adds a layer and zero second readers. Layers inside one adapter are what depth
looks like — the thing to watch is a caller that skips one, and no caller does.

#### A note this review owes on its own behalf

`08-contact-shape-scan.py` resolved `CHECKER` from `__file__` while `ROOTS` stayed relative to the
caller's cwd, for the length of one commit. **Canon caught it; I did not, and I had the reason to
look.** The `ticket/27` entry, Addendum 2, residual (b) had *ruled that asymmetry acceptable* on a
stated premise — "`ROOTS` is already cwd-relative" — and #117 removed the premise by fixing one half.
I read the file at `fd8ad31` with that ruling in hand and re-applied the conclusion without
re-checking what it rested on. **The general shape, and it is the reusable half: a prior review's
acceptance rests on a premise, and the diff that reopens it is the one that changes the premise, not
the one that changes the accepted thing.** The fix at `:96-101` is better than a path correction —
it refuses when every root is absent, because "scanned nothing, found nothing, exit 0" is C10's
signature defect wearing a passing exit code, and now cannot happen.

#### `93e851c`, which landed mid-addendum, and C15 handed back

That commit's message asks this review to rule on one thing and closes two others; all three are read
here rather than left to the next pass.

- **`pool_stats`' `commit` docstring — taken by canon, and it is the better half of W26.** It said
  null meant "reading its own tree rather than a checkout"; `_head`'s own docstring, added in the
  same pair, says null covers three facts. It now names all three and points at `reload_inputs`' `pull`
  block as the tool that tells them apart. **That is the right resolution of the half of W26 I had
  downgraded to a Watch, and it lands where I would have put it: the tool that cannot distinguish the
  cases says so and names the one that can, instead of guessing the reassuring one.** W26's remaining
  half — that a *ranking* still cannot name its tree, and that the manifest's `_readme` says it can —
  stands unchanged, and the fix is still one line in `_write_trace`.
- **`state_contract.json`'s consumed blank line** — restored. Not a module-shape matter; noted because
  the first thing a cold agent reads off the wire is the one place a run-together paragraph costs
  something.
- **C15's stale closing sentence and coordinates — mine, and ruled on above.** The sentence is
  corrected by the amendment; the three coordinates are not re-pointed but **removed**, and the
  convention now cites `served` / `REGISTRATION_ORDER` / `_register` by name. The reason is the
  episode itself: a coordinate inside `conventions.md` was stale within one commit of being written,
  and this is a file read against every future diff. Line numbers belong in this log, where an entry
  is dated and its coordinates are true of the commit it names. **The same rule applied to itself —
  C13's correction is the precedent and it was about exactly this.**

**Both open findings re-verified at `93e851c`, not carried forward on the older reading.**
`os.environ.get(REPO_DIR_VAR)` still appears twice (`mcp/server.py:184`, `:2254`), and a `@served`
function injected between the `_register` call (`:2646`) and `if __name__` (`:2649`) still imports
without a word, while one injected *above* the call raises by name — the guard's edge is exactly where
finding 2 says it is.

#### Watch-items at this addendum

W1 (with finding 4's prerequisite), W16, W22, W23, W24, W25 stand as recorded. **W23 is unfired and
slightly stronger**: `_next_acts`' two `skill://` URIs still resolve. **W26 added** (finding 4).
Findings 1 and 2 above are the two open lines and both are inside `mcp/server.py`, this cluster's own
footprint. **Net effect on depth: deepening, and the two open lines do not change that** — one is a
resolver with one reader too many and one is a guard with a two-line blind spot, and neither is a
seam in the wrong place.

### Addendum 2 — 2026-09-08, at the final commit `0d2ec1f` (`cluster/fresh-run`)

**Both open findings confirmed closed. Standing verdict at `0d2ec1f`: net deepening, and every
finding this review raised on the cluster is now closed, taken as a recorded prerequisite, or filed
outward.** Confirmed by running, in both directions, not by reading the diff.

- **Concern 1 — closed.** `_pull:2254` opens `path = _clone_root()`, the `Path(root)` conversion is
  gone because `_clone_root` already did it, and `grep -c 'os.environ.get(REPO_DIR_VAR)'` over
  `mcp/server.py` is **1** (`:184`). `_clone_root`'s "one reader, two callers" docstring is now true
  of the tree, which is the half that mattered: the fix and its own account of itself agree.
- **Concern 7 — closed, from the tier this review said it lived at, and proven both ways here.**
  `tools/relock.py:132`'s `check_registration_order()` parses `mcp/server.py`, takes the **last**
  `_register(...)` call (correct — a later call covers more of the file), and reds on any top-level
  function below it carrying `@served`. Measured: clean tree `relock` exits **0** with *"no @served
  tool below `_register(...)` — the door is complete"*; a `@served` function injected into the
  two-line window exits **2** naming it. `ast` over a regex is right and needs no defence — a
  decorator is a syntax fact. Both unreadable-file and no-`_register`-call paths return 2, so an
  unparseable server reds rather than passing, which is C10's "unread is not clean" honoured inside
  the new check.

#### One thing found, one word, and it does not block

**Concern — the new gate's walk excludes one node type, and it is C10 firing inside the fix for a
C10-shaped defect.** `tools/relock.py:165` matches `isinstance(node, ast.FunctionDef)` only.
`@served async def` below the call is invisible to **both** guards — `_register`'s `globals()` walk
cannot see it for the same reason it cannot see the sync case, and this check skips it by node type.
Measured: sync ghost → `relock` exit 2, named; **async ghost → exit 0, silent, "the door is
complete"**. Top-level `async def` is already a live shape in that file (`_health`), and FastMCP
serves async tools, so this is not hypothetical. The gate's entire product is that one sentence, and
a sentence that can be false is worth the one word. **Fix:
`isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))`.** Raised as a Concern on the gate, not
on the diff — nothing is broken today, no async served tool exists, and **the verdict above stands
whether this is taken now or recorded**. Take it or log it; do not hold the PR for it.

#### `relock.py` or its own file — leave it where it is, and here is the trigger

**Leave `check_registration_order` in `relock.py`.** Three reasons, in order of weight. C5,
one-adapter-hypothetical: one concrete case, so do not build the second file until the second check
exists. The deletion test on a hypothetical `tools/check_registration.py` comes back nearly empty —
this check's whole output is one line and one exit code with no external citation, where
`check_targets.py` is a file because the target contract names it as "the mechanical half" and
because it produces a per-target report a person reads. And `relock.py`'s own docstring already
claims to be *the one gate*; adding a check to the one gate is that file doing its stated job, not
accreting an unrelated concern.

**The concern-mixing argument is real and it is a trigger, not a verdict.** The asymmetry that will
eventually force the move already exists and should be named rather than discovered: one check is
**imported** (`check_targets.main()`) and one is **defined inline**, so "the one gate" is now two
shapes wearing one word. **Trigger: the second check defined inside `relock.py`** — at which point
both move out to `tools/` together, with `check_targets.py` as the template and `relock.py` back to
calling them. W23's `skill://` join check is the most likely second and would land in exactly this
tier, which makes the trigger concrete rather than decorative.

#### The two things not acted on — both correct, neither blocks

- **W26 to the PR body and a ticket.** Right disposition. The fix is one line in `_write_trace` plus
  a sentence in `mcp/state_contract.json`'s `_readme`, the manifest half is canon's, and a lane does
  not file its own ticket — the same rule this log has applied four times. It stands as W26 with its
  trigger unchanged.
- **The `ticket/27` premise note, recorded and not acted on.** Correct, and it could not have been
  acted on: it is a finding about *this review's own method*, not about the tree, and it has no fix
  in the tree. Its value is the next reviewer reading it before re-applying an inherited acceptance.

#### Watch-items at this addendum

W1 (with the cut prerequisite), W16, W22, W23, W24, W25, W26 stand as recorded. **Nothing promoted**
— C15 was established and amended earlier in this same entry, and the async gap above is C10 firing
on an instance C10 already describes, which is a convention working rather than a new one.
**C15's closure half now has its first instance**: `check_registration_order` is the gate the amended
obligation 2 says the reconciliation needs, built at the tier the amendment names, and the convention
described the tree one commit after it was written to.

**Addendum 3, 2026-09-08 (`e8e0a0b`).** The async word is taken (`tools/relock.py:180`) and
`relock.py`'s docstring now says it runs two checks that are not the lock — both were named findings,
neither is a new shape, and `relock` exits 0 on the tree. **Standing verdict unchanged and final at
`e8e0a0b`: net deepening**, with W1's cut prerequisite and W16, W22–W26 carried as recorded.

**Addendum 4, 2026-09-08 (`6674567`).** Canon's residual on the C15 closure instance — the gate
matches `tree.body`, so a marked function nested one block below the reconciler still reads as
complete — is taken as a **named scope limit, which is the right call**: `ast.walk` would red on a
marked function nested inside another function, which never executes at import and is no ghost tool.
Docstring only, `relock` exits 0, and C15's closure-instance sentence now records the window.
**Standing verdict unchanged and final at `6674567`: net deepening.**

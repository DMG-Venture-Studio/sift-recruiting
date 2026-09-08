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

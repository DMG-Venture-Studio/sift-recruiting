# Canon-conformance review log

Dated, appended, never rewritten. Each entry records one diff against the decisions it cites — the
source rules, the target contract, the categories, the recruiting v2 spec, the rulings on the issue
— and the standing invariants those decisions declare load-bearing. Scope is **domain intent**: does
the change implement the decisions it names. Module shape is `docs/architecture/review-log.md`;
maintainability and CI are their own reviewers, and nothing here re-reports what a gate catches.

Seeded 2026-09-07 with the first entry. The earlier canon pass on `cluster/connectors` (fixes in
`662b42e`) has no entry — it predates this file.

---

## 2026-09-07 — `ticket/19` @ 35d50af vs `main`

"hiring-triggers: the skill that turns a press item into a company to approach (#19)"

### Decisions read in full

`skills/hiring-triggers/references/source-rules.md` (the `growth_round` and `exec_departure` rows,
the `unclassified`/`unruled` split, the Apollo funding-detection correction) ·
`references/target-contract.md` (the record, modified here) ·
`skills/recruiting-support/references/categories.md` · the recruiting v2 spec §0.1-3, §4.3, §4.7,
§5.2, §5.3, §11 · the #31 ruling and the lane handoff on issue #19 · `~/Documents/fili/sift/CLAUDE.md`.

Gates run, not re-reported: `python3 tools/relock.py` exits 0 on the committed tree (all eight
skills clean); `_source_map_check` is untouched — `source-rules.md` has no diff.

### Findings

1. **Block — spec §11's does-NOT-count list ("an `implied_seats` written without a source rule").**
   `targets/netcapital.json:33` writes `executive: ["board director and audit-committee member"]`
   for the second event (`:19-23`, Avi Liss, a **director**, not an officer). The `exec_departure`
   row's entity rule is "the filer, and specifically the named **officer's** seat", and
   `categories.md:27` defines `executive` as "C-suite and EVP/SVP" — a board seat is neither.
   `connectors/edgar.openapi.json:40` says the filing's own words decide which of the three
   candidate kinds applies "— or none of them". Per this skill's own four-outcomes table
   (`SKILL.md:83-88`), the honest outcomes were `unclassified` (stays) or a named drop, not a placed
   row. **Fix:** drop the entry and name the item in the report, or give `source-rules.md` an
   explicit line on whether a director-only Item 5.02 departure is an `exec_departure` and what it
   implies. Not a silent read.

2. **Block — `SKILL.md:104-107` states a consequence two canon files contradict.** The write itself
   is right: the `growth_round` row's fourth cell names a buyer, so `over_market_executive: []`
   (`targets/hiddenlayer.json:23`) with the sponsor seeded into `buyers` (`:44-51`) is the row
   honoured, and `target-contract.md:98-99` blesses the empty list. The sentence that follows —
   "it is why an over-market executive is not shown a Series A" — is not. `categories.md:28` lists
   `growth_round` among that category's own trigger `kinds`, with `portfolio_talent_teams` and
   `vc_talent_partners` as its buyers, and spec §0 step 4 runs the over-market bullet against the
   worked growth round ("Buyer list on the target; a candidate brief is the deliverable"). Since
   spec §4.7 builds the card's hypothesized seat from `implied_seats[category]`, an empty list with
   no stated hand-off silently removes the motion for every `growth_round` target — the disguised
   form of a fenced path. **Fix:** state the row's actual consequence (the over-market pair is
   served from `buyers`, per `categories.md:28` and §0.4) and name the empty-list case for #23, so
   `so-what` reads it as buyer-led rather than as no pair.

3. **Concern — AC-3's update path is evidenced by shape, not exercised.** `targets/netcapital.json`
   carries two events in one file, but both were written in a single pass; the mechanics
   `SKILL.md:188-192` calls out as silently-failing — look for the slug, merge `postings_seen` by
   `posting_id`, never touch a recorded `first_seen` — never ran. The design nod named the path that
   would have run them (HiddenLayer's Form D as a second event on an existing target). **Fix:** run
   the second pass, or say on the PR that AC-3 is proven as a record shape and not as a merge.

4. **Concern — an under-determined cell resolved two ways in one diff.**
   `targets/medici-brands.json:17` puts a sentence about not knowing into `implied_seats.ic`, while
   the sibling case (a cell that states no seat) became `[]`. The contract's binary is "entries are
   seats; absence is an empty list" (`target-contract.md:98-99`); "the cell states a seat and the
   item under-determines it" is a **new case the record never foresaw**. Decide it once in
   `target-contract.md`, not per record.

5. **Concern — a global rule stored as per-record data.** `targets/medici-brands.json:38` ends an
   `evidence[].note` with "so-what must not surface this target". `evidence` is "the research trail
   behind every structured claim" (`target-contract.md:142`); the fence is
   `target-contract.md:77-80` and `SKILL.md:128-130`. A directive carried in one record is either
   decorative or makes the fence per-record. **Fix:** keep the failure reason, drop the directive.

6. **Concern — the board enum restates four values the named tools serve three of.**
   `SKILL.md:149-152` says `board` takes `greenhouse`, `ashby`, `lever` or `workday` and contrasts
   Workable as "never verifiable through an API this repository trusts"; `mcp/server.py:572-576`
   serves three, and both `list_board_openings` and `check_posting_still_open` refuse the fourth by
   name. This diff newly makes `check_posting_still_open` the declared consumer of `posting_id`
   (`target-contract.md:151`, and the claim is true at `mcp/server.py:611,632`). **Fix:** name the
   three the tools serve and send Workday to `sourcing-sweep/SKILL.md:71`'s manual CXS row — the
   same "cite, do not copy" the skill already applies to the board table.

7. **Concern — the ticket's "validated writer" has no referent and the decision lives off-repo.**
   `SKILL.md:174-175` says so out loud (`validate_record` refuses a target for having no
   `narrative`, `mcp/server.py:543-545`) — that is the no-silent-skip floor met. But the decision
   to ship `targets/` unvalidated until the wave-5 rebuild exists only in an issue comment, and
   `company-discovery` (#20) inherits it in parallel. Record it as a dated line in
   `target-contract.md` or as its own issue.

8. **Note — the widening landed in one of the two files that instruct a writer.**
   `postings_seen` is now `{posting_id, title, first_seen, pool_id}`, recorded for all postings;
   `skills/company-discovery/references/ecosystem-surfaces.md:87` still tells that motion to write
   only conforming postings' ids. It cites the contract elsewhere (`:96`), so this is drift, not
   conflict — one clause.

9. **Note — the run that is the acceptance evidence is not durable.** Nine feeds, 173 events, 79
   `unclassified`, four named drops: all of it in the issue's design-nod comment. `#33` set the
   precedent one merge earlier (`field-reports/audits/2026-09-07-vendor-credit-cost.md`, cited from
   `bindings.json`). `source-rules.md` is unchanged, so a reader cannot tell whether the run found
   no `unruled` source × kind or whether none was carried back — which is the one thing
   `SKILL.md:245-247` says the report exists to do.

10. **Note — the owner's answers are not in the record.** The design nod asked three questions;
    call 2 changes how AC-1's fourth category is read. The #31 ruling shows the shape — a comment on
    the issue. Record the ruling the same way.

### Held and honoured

The Apollo correction, in full: detection stays on press and EDGAR, the three funding filters stay
hidden with the reason, nothing mounts Apollo (#31), and no email or phone appears anywhere in
`targets/`. `confirmed_by: null` written and kept with the failure documented on the record
(`medici-brands.json:38`), never filled with the wire item the event already cites. `warmth` absent
from all three records. `decays` computed, not typed — 2027-03-01 and 2027-02-23 both check out,
and the later event wins on the two-event target. `stack: null` rather than a stack without
evidence. The entity rule applied against three live near-misses (an investor SPV, a lender, a loan
repayment) that would each have produced a plausible target for a company that is not hiring.

### Verdict

**Not yet conformant**, narrowly. The record shape, the Apollo correction, the confirmation
discipline and the decay arithmetic all hold; two things do not — one shipped `implied_seats` entry
has no cell behind it (§11's list, by name), and the skill states an over-market consequence that
`categories.md` and spec §0 contradict. Both fixes are local.

### Watch-items carried forward

- **W1** — the `confirmed_by: null` fence is prose in two files until `so-what` (#23) exists. When
  it lands, the fence should be one reader that filters `targets/`, not a rule each caller restates.
- **W2** — `targets/` is written by three motions and validated by none. Second occurrence of
  "a record class with a contract and no checker" in this repository.
- **W3** — `target-contract.md:196-198` newly asserts the deployed machine is not a state owner
  while `targets/` is committed and outside `.dockerignore`. The mechanical half is already recorded
  by the architecture review (C10.3); the claim is the canon half.

**Addendum, 2026-09-07 (ff135c9).** Both blocks above are fixed in `ff135c9`: `targets/netcapital.json` takes nothing from the director-only Item 5.02 (the `executive` entry for the board seat is gone; `functional_leader` narrowed to the one officer seat), and the skill's over-market sentence is the categories hand-off — the sponsor's talent team is the buyer, seeded into `buyers`, never a seat. Verified by the theseus re-pass before merge. Standing verdict on this merge: conformant.


---

## 2026-09-07 — `ticket/45` @ pending (uncommitted) vs `main` (26abda1)

"targets/ has a 200-line contract, three writers and no reader — a checker that walks every target
and reds on what is mechanical (#45)"

### Decisions read in full

`skills/hiring-triggers/references/target-contract.md` (modified here) ·
`skills/hiring-triggers/references/source-rules.md` (the main source/kind table,
`_source_map_check()`'s positional parse) · `skills/recruiting-support/references/categories.md`
(the four categories' trigger kinds) · `docs/architecture/conventions.md` C10 (walk, not a
hand-kept list) and C11 (owned vs. cached) · `mcp/server.py:1046-1094` (`_source_map_check()`) ·
issue #45 and its lane-handoff comment.

Gates run, not re-reported: `python3 tools/check_targets.py` exits 0 on the working tree (all four
targets clean); `python3 tools/relock.py` exits 0 and runs `check_targets.main()` as its last step
(AC-3); re-running the checker against `main`'s pre-fix `targets/netcapital.json` and
`targets/betterhelp.json` reproduces exactly the `functional_leader`/`exec_departure` mismatch and
the `board`-non-null/`postings_seen`-empty red named in the issue, confirming AC-1's "before" half.
BetterHelp's 15 `postings_seen` rows were checked live against `boards-api.greenhouse.io/v1/boards/
betterhelpcom/jobs` — ids and titles match exactly.

### Findings

1. **Concern — the composed source map silently drops a valid source, due to a regex the original
   parse it mirrors does not have.** `tools/check_targets.py:56` (`_SOURCE_RE =
   re.compile(r"`([a-z0-9_/-]+)`")`) excludes `&`, so `_source_kind_map` (line 72) never recovers
   `prn/m&a` as a valid source for `pe_platform`, `pe_add_on` or `carve_out`
   (`source-rules.md:21-22,26`) — confirmed live: `_SOURCE_RE.findall` on the `carve_out` row returns
   `['globenewswire/27', 'edgar']`, silently missing `prn/m&a`. No current target exercises these
   kinds, so today's gate stays green, but the first canon-compliant `pe_platform`/`pe_add_on`/
   `carve_out` target sourced from `prn/m&a` will red as a contract violation the table does not
   agree is one — the opposite failure mode from C10's "stays green and says nothing," but the same
   family: the checker disagreeing with the table it claims to compose. **Fix:** widen the character
   class (e.g. `[^`]+` between backticks) or split on `, ` within the cell rather than re-deriving a
   charset that has to enumerate every symbol source strings might use.

2. **Note — the `events` fix extends past what the row it cites states.** `target-contract.md:60`
   now reads "a `discovery` or `marketing` target may have none, per the `origin` row above," but
   the `origin` row (`:59`) only describes `discovery`'s empty-events case by name; `marketing` is
   inferred by the trigger/non-trigger contrast, not stated. The ticket's own AC-1 language names
   only "trigger: at least one; discovery: may be empty." A defensible reading, but the citation
   claims more than the cited row says — worth a one-clause fix so the citation is exact once
   `candidate-marketing` actually ships.

### Held and honoured

The netcapital/betterhelp/events-contradiction reds the issue named are each fixed or explained in
this diff, matching the issue's "fixed or explained" standard: `netcapital.json`'s
`functional_leader` seat is emptied and the cross-table `categories.md`/`source-rules.md`
disagreement over `exec_departure` is filed as evidence rather than papered over or silently
resolved past this ticket's footprint. `betterhelp.json`'s `postings_seen` now carries all 15 roles
the board read actually returned (verified live against the same endpoint), each with the required
four keys. `target-contract.md`'s Required row and `origin` row no longer disagree about whether an
`events` array may be empty. `check_targets.py` walks `targets/*.json` (C10) rather than a hand-kept
list, composes the same column-position posture `_source_map_check()` uses (identical `min_pipes=6`
and column-2-is-kind indexing) rather than re-deriving the map by prose, and cannot literally import
`mcp/server.py` without pulling in its `fastmcp`/`fastembed`/`starlette` dependencies, which would
break the stdlib-only posture C10 shares with `relock.py` — composing the parse technique, not the
function, is the only footprint-compliant option here. `relock.py` runs `check_targets.main()` as
its last step and folds a non-zero result into its own `failed` flag (AC-3); no exception path
swallows a `check_targets` failure, and its `NOT CHECKED` (line 226) path itself returns 2 rather
than passing silently when a reference table goes missing.

### Verdict

**Conformant**, with one Concern to carry forward (finding 1) that does not fail today's gate but
will red a compliant record the first time one is written; not a reason to hold the PR, a reason to
fix promptly.

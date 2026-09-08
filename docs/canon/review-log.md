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

---

## 2026-09-07 — `ticket/21` @ 55f52c3 vs `origin/main` (9c273fd)

"candidate-marketing: the supply-led motion and the buyer list (#21)"

### Decisions read in full

Spec §4.5 (`~/Documents/fili/sift/docs/field-reports/2026-09-03-recruiting-v2-spec.md:317-327`) ·
the #31 ruling and the lane-handoff and design-nod comments on issue #21 ·
`skills/recruiting-support/references/categories.md` (the four categories, the
`candidate_marketing.buyers` closed vocabulary, the `over_market_executive` row and its
`hiring_triggers.kinds`) · `skills/hiring-triggers/references/target-contract.md` (the `buyers`
row, "contact details are never here", the owned/cached/read-at-render-time table, the `events`
floor for `origin: marketing`) · `skills/hiring-triggers/references/source-rules.md` (the whole
table, the entity rule, `unruled`) · `skills/hiring-triggers/SKILL.md:137-142,238` (the
`confirmed_by: null` fence) · `skills/role-brief/SKILL.md` (the six framing rules being inverted) ·
`docs/architecture/conventions.md` C10 and C11 · `connectors/apollo.connector.json` (`$surfaces`,
`$not_exposed`, the `apollo_mixed_people_api_search` transform) · `bindings.json`
(`counterparty-source`, `record-enrichment`) · `~/Documents/fili/sift/CLAUDE.md`.

Gates run, not re-reported: `python3 tools/check_targets.py` exits 0 (all four targets clean);
`python3 tools/relock.py` exits 0 and re-runs the checker, `skills/candidate-marketing` clean at 0d
against its new 30-day window. The lock's `verified: 2026-09-08` is `datetime.now(timezone.utc)`
(`tools/relock.py:78`) on a 2026-09-07 CDT evening, not a future-dated claim. `mcp/`, `connectors/`
and `bindings.json` are untouched, so nothing here mounts Apollo — the #31 ruling holds
structurally, not only in prose. The Apollo run itself was not re-executed by this review.

### Findings

1. **Block — a buyer class claimed from a row that states none, and the citation says the row
   states it.** `skills/candidate-marketing/references/buyer-classes.md:42` seeds
   `pe_operating_partners` from "`pe_platform`, `pe_add_on` — the row states this bench by name".
   The `pe_platform` row does (`source-rules.md:21`). The **`pe_add_on` row does not**
   (`source-rules.md:22`): its implied-seats cell states `ic`, `functional_leader` and `executive`
   only, with no `over_market_executive` cell — the same absence the file's own gap section
   (`buyer-classes.md:51-62`) refuses to paper over for `carve_out`, `ipo_prep` and `new_ceo`, and
   `pe_add_on` is not in that list. `categories.md`'s `over_market_executive` row does not carry
   `pe_add_on` among its `hiring_triggers.kinds` either, so no over-market plan would legitimately
   hold such a target. This breaks two of the skill's own stated rules in the same diff —
   `SKILL.md:87` ("read off `source-rules.md`'s cell for the category, never assumed from the
   kind") and `SKILL.md:189` ("Never invent a buyer for a target whose row states none. Report the
   gap.") — and `SKILL.md:89-93`'s buyer-bearing table omits `pe_add_on` entirely, so the two files
   shipped together disagree. **Fix:** drop `pe_add_on` from that cell, or move it into the gap
   section with the same posture the other three get. One clause, inside this lane's own footprint.

2. **Concern — a second cross-table disagreement crossed silently, while a third is loudly
   refused.** `buyer-classes.md:45` seeds `post_round_ceos` off `growth_round` and searches **the
   funded company's own domain**; the `growth_round` row's `over_market_executive` cell reads "the
   sponsor's talent team is the buyer, **not the company**" (`source-rules.md:20`). Spec §4.5 and
   `categories.md`'s `over_market_executive` row both name `post_round_ceos`, so the behaviour is
   authorized — but it is exactly the "assumed from the kind" move `SKILL.md:87` forbids, and it is
   resolved in prose with no cell to point at, in a file whose credibility rests on refusing that
   move for `carve_out`/`ipo_prep`/`new_ceo`. **Fix:** one sentence in the gap section naming this
   as the third disagreement and citing §4.5 + `categories.md` as the authority the cell's narrow
   wording does not overturn. Same posture, applied consistently.

3. **Concern — the one live-proven buyer row records a title set that does not contain the title it
   returned.** `targets/hiddenlayer.json:49` says Sean Im came off "the title pass at
   deltavcapital.com over the `portfolio_talent_teams` / `vc_talent_partners` title set". Neither
   set contains `operating partner` (`buyer-classes.md:43-44`); it belongs to
   `pe_operating_partners` (`:42`). The sibling record from the same run gives the game away —
   `targets/medici-brands.json:39` records the greenoaks.com pass as "(talent partner, head of
   talent, **operating partner**, director of talent, head of platform)", the union of three
   classes. The title-pass/seniority-pass split is what `SKILL.md:122-124` and `buyer-classes.md:96`
   make load-bearing for "stated buyer" vs "candidate for being one", so the provenance on the
   motion's flagship row is not reproducible from the declared sets. It also exposes a real
   ambiguity the file never settles: does a target's pass search **the plan's** classes or the
   classes **that target's kind seeds** (the "seeded by" column)? The run took the wider reading.
   **Fix:** correct `hiddenlayer.json:49` to the set actually run, and add one line to
   `buyer-classes.md` stating which reading governs.

4. **Concern — a global fence stored again as per-record prose.** `targets/medici-brands.json:45`
   writes "this buyer **may not be named in a brief** while `confirmed_by` is null" into
   `buyers[].why`. The fence is `hiring-triggers/SKILL.md:238` and now
   `candidate-marketing/SKILL.md:188`; `why` is owned reasoning about *this buyer*
   (`target-contract.md`'s C11 table). This is the shape finding 5 of the `ticket/19` entry ruled
   on against this same file (a directive in `evidence[].note`, since removed) and the shape W1
   carries forward. **Fix:** keep the research state and the measurement, drop the normative clause
   — the reason the row was not used, not an instruction to a future reader.

5. **Note — the closed-vocabulary sentence miscounts the vocabulary it closes.**
   `buyer-classes.md:8-10`: "that file is where a **fifth** value would have to be added first".
   `candidate_marketing.buyers` has eight values (`categories.md`); "fifth" is carried over from
   `categories.md`'s four-category sentence. The whole point of the sentence is that the vocabulary
   is closed, so the count should be right. **Fix:** "a ninth value".

6. **Note — verification debt: the first filled `buyers[]` ships with no mechanical half.**
   `tools/check_targets.py:207` pins `postings_seen` to its exact four keys; nothing checks
   `buyers[]`, and `CACHED_FIELDS` (`:52`) does not include `buyers[].name`/`title`/`apollo_id`, so
   the C11 classification `SKILL.md:147` declares for them is prose only. The contact-shape walk
   (`:122-133`) does cover the floor that matters most, which is why this is a Note and not a
   Concern. **Fix:** a `BUYER_KEYS` check beside `POSTING_KEYS` — refinement of W2, and `tools/` is
   already this lane's footprint.

7. **Note — the shape-only straggler is disclosed only at the end of a reference.**
   `references/brief-shape.md:194-207` states it well and for the right reason. `SKILL.md`'s
   `generated_from` and Step 5 (`:159-179`) send a reader to that file as "the authority" without
   saying no brief has been written from it. **Fix:** one clause at the entry point, so the skill
   cannot be read as proven end-to-end.

8. **Note — `origin: marketing` is still a declared value with no writer, now stated twice.**
   `buyer-classes.md:64-83` states the rule for when a buyer becomes its own target and honestly
   says no instance exists; `SKILL.md`'s steps have no write path for one. That leaves
   `target-contract.md:60`'s "though `candidate-marketing` has not shipped a writer yet to confirm
   it against" true *after* the skill shipped. Correct for this PR — the retained-search case has no
   record to write from — but it is the defect shape `buyer-classes.md:81-83` names, now one cycle
   older.

9. **Note (pre-existing, not this diff).** `README.md:45-49` still says `hiring-triggers`,
   `posted-demand` and `company-discovery` "carry references and no `SKILL.md` yet". All three have
   one on `main`. Not caused here; recorded so it is not discovered by a reader trusting it.

### The three judgments the lane asked to be weighed

**AC-1's brief half, proven by shape only — an honest straggler, not a conformance gap.** Three
things make it so: the ticket's own handoff scoped it ("the owner elicits it for the acceptance
run"); writing a fixture would fabricate an elicitation, which `categories.md`'s
elicited-not-inferred rule exists to stop and which would then teach every future reader the wrong
thing; and the half that *acts on the world* — the buyer list, the zero-credit floor, the write to
`targets/` — is proven live and mechanically gated. The disclosure is a titled section, not a
footnote. Finding 7 is the only adjustment: say it where the skill is entered, not only where the
reference ends.

**Naming the cross-table disagreement without resolving it — the right posture, and the precedent is
this log's own.** The `ticket/45` entry blessed exactly this ("filed as evidence rather than papered
over or silently resolved past this ticket's footprint"), `source-rules.md` and `target-contract.md`
are #46's live footprint, and `SKILL.md:204-206` routes the gap into the run report so the cell gets
written or explicitly declined. The posture is only worth what its consistency is worth, which is
why findings 1 and 2 are the report's centre of gravity: the same lane crossed two other cells in
silence while refusing three loudly.

**`buyers[].name` written verbatim as the vendor's masked form — conformant, and the better of the
two available choices.** The contract's floor is "contact details are never here — email and phone
appear only after a recorded reveal"; a masked surname is neither, and the reveal
(`apollo_people_match`) is absent from the connector declaration entirely, so it is not reachable to
break the floor with. `"Dan Wi***s"` cannot be mistaken for a resolved name, `apollo_id` carries the
durable identity, and the C11 split is stated correctly (`name`/`title`/`apollo_id` cached against
`retrieved`, `why` owned). `retrieved` on both targets already read 2026-09-07 and the writes were
made that day, so the cache date is accurate — the refresh rule (`SKILL.md:147-148`) is stated but
was not exercised.

### Held and honoured

The #31 ruling holds structurally: `mcp/`, `connectors/` and `bindings.json` are untouched, the
skill reads cost off the served declaration (`SKILL.md:41-45`), and `SKILL.md:47-50` states the
reveal as unreachable rather than as forbidden — the difference the connector's `$not_exposed`
block was written to make. The zero-credit floor is reported as a measurement with a before and an
after, not as a claim. `vendor_enrich` is refused by name for domain resolution (`SKILL.md:117-119`)
even though its slot is bound, so binding an optional slot whose second tool spends does not leak a
spend. The six inverted rules in `references/brief-shape.md` track `role-brief/SKILL.md` element by
element, including the parts that do **not** invert. The `implied_seats.over_market_executive: []`
hand-off is read the way the `ticket/19` addendum settled it — the empty list is the entry point,
the pair is served from `buyers`. `medici-brands.json` is filled and kept out of any brief, both
halves stated, which is the `confirmed_by: null` fence read correctly (research is not surfacing).
The Greenoaks zero-hit is written as a finding with the titles tried and the domain, which is the
"say what you did not check" floor reaching a durable record. `buyer-classes.md`'s class×category
matrix (`:17-26`) matches `categories.md`'s four `candidate_marketing.buyers` cells exactly. The
`origin: marketing` empty-`events` reading matches `target-contract.md:60` as #45 intended it,
retiring the `ticket/45` entry's Note 2.

### Verdict

**Not yet conformant — one Block, and it is one clause wide.** Everything load-bearing is honoured:
nothing mounts Apollo, nothing spends, no contact detail reaches a target, no fabricated
elicitation, the unconfirmed target is filled and fenced, and the shape-only straggler is recorded
rather than dressed up. The Block is `buyer-classes.md:42` claiming the `pe_add_on` row states a
buyer bench it does not state — the exact move the file's own gap section exists to refuse, which
makes it a violation of this skill's rules by this skill's own reference. Fix that and settle
finding 2's sentence, and this is conformant.

### Watch-items carried forward

- **W4** — the search-set ambiguity from finding 3: whether a pass runs the plan's buyer classes or
  the classes the target's kind seeds. Settle it in `buyer-classes.md` before a second motion reads
  the "seeded by" column as a filter.
- **W5** — three cells now disagree across `categories.md` and `source-rules.md` for
  `over_market_executive` (`carve_out`, `ipo_prep`, `new_ceo`), plus the two this lane crossed
  (`pe_add_on`, `growth_round`/`post_round_ceos`). That is a table needing one editing pass, not
  five per-lane notes. #46 owns the files.

---

## 2026-09-07 — `ticket/23` @ 08b7350 vs `origin/main` (69b7339)

"so-what: one pair in; the card shown, then the tier the bindings allow (#23)"

### Decisions read in full

Recruiting v2 spec §0 step 5, §4.7, §9 (rulings 2 and 3), §10 and §11 including the does-NOT-count
list (`~/Documents/fili/sift/docs/field-reports/2026-09-03-recruiting-v2-spec.md:18-59, 337-359,
502-554, 555-570, 571-601`) · the #31 ruling, the lane-handoff comment and the design nod on issue
#23 · `docs/architecture/conventions.md` C11 (owned / cached / read-at-render-time) and C12 (the
cross-directory citation edge) · `skills/hiring-triggers/references/target-contract.md` in full (the
`confirmed_by: null` fence, the `decays` rules, the `implied_seats` empty-cell/`buyers` hand-off, the
owned/cached table) · `skills/recruiting-support/SKILL.md` (the five outreach floors, the warmth
record, the judgment ledger) and `references/categories.md` (elicited, never inferred; multi-valued;
the closed enum) · `references/jd-input-contract.md`'s slug rule · `skills/role-brief/SKILL.md`'s six
framing rules and `skills/candidate-marketing/references/brief-shape.md`'s inversion of them ·
`connectors/apollo.connector.json` (`$surfaces`, `$not_exposed`, each transform's `cost:` tag and
`enabled` flag) and `bindings.json` · `skills/recruiting-support/scripts/record.py` and `float.py` ·
this file's watch-item **W1**.

Gates run, not re-reported: `python3 tools/check_targets.py` exits 0 (four targets clean);
`python3 tools/relock.py` exits 0, `skills/so-what` clean at 0d against its new 30-day window, and it
re-runs the checker. `mcp/`, `connectors/` and `bindings.json` are untouched by the diff, so the #31
ruling holds structurally and not only in prose. `pairs.py` was run on the committed tree and returns
**3 of 4 shown**, with `medici-brands` excluded by name for `confirmed_by: null`. The Apollo run
itself was not re-executed by this review.

### Findings

1. **Block — the warmth reader returns the *superseded* line, and outreach floor 5 is what it
   breaks.** `skills/so-what/scripts/pairs.py:141-147` returns on the **first** matching `entity` in
   `relationships.jsonl`. The practice's existing reader for the same file states the opposite and
   says why: "Later lines win for a repeated entity, so a re-stated relationship is the current one"
   (`skills/recruiting-support/scripts/float.py:699-706`, generated). Demonstrated on a two-line
   file: a `cold` line recorded 2026-09-01 followed by a `warm` line recorded 2026-09-06 renders
   `warmth cold` on the card while `float.py` would render `warm`. That is a false claim about a live
   relationship on the one cell C11 singles out as read-at-render-time
   (`docs/architecture/conventions.md:131-133`, `target-contract.md:191-195`), and floor 5 —
   "**Warmth stated, never inferred.** Read the audience's warmth from the relationship record"
   (`skills/recruiting-support/SKILL.md:193-194`) — is one of five the same file calls non-optional.
   Two readers of one file may not disagree about which line is current. **Fix:** iterate the whole
   file and keep the last match. Second clause, same function: a malformed line raises a bare
   `json.JSONDecodeError` out of `read_target` (only `TargetUnreadable` is caught,
   `pairs.py:332-336`), so the operator gets a traceback naming `json/decoder.py`; `float.py:701-704`
   refuses that same line by its 1-based number, and this file's own `TargetUnreadable` docstring
   (`pairs.py:123-129`) argues for exactly that posture.

2. **Concern — on the `buyer_led` branch the card reads the wrong entity's warmth.** Floor 5 says
   "the **audience's** warmth". `pairs.py:240` reads warmth for `record["company"]` only, and
   `references/card-shape.md:34` puts the cell under *The company*. On the buyer-led branch the
   audience is the buyer's firm, not the target: the shipped card 2 writes to Sean Im at Delta-v
   Capital and states "Warmth `cannot_check`" about **HiddenLayer**
   (`field-reports/audits/2026-09-08-so-what-run.md:134-135, 157-162`). Both read `cannot_check`
   today only because `relationships.jsonl` is empty; the rule as written answers a different
   question than the floor asks, every time this branch fires. **Fix:** one row in `card-shape.md`
   and a warmth read per `buyers[]` firm in `pairs.py`.

3. **Concern — `decays` is promoted to a second hard fence the contract never states, and applied at
   a granularity that suppresses the `posting` branch.** `pairs.py:189-190` excludes the whole target
   ("no card"), and `SKILL.md:71-73` and `card-shape.md:148-149` state it as though it were canon.
   The contract states exactly one hard fence, in as many words — "written, kept, and **never shown
   by `so-what`**" for `confirmed_by: null` (`target-contract.md:96-99`). Its `decays` section
   (`:131-164`) states how the value is set and that `verify.py` *reports* a passed date as a
   negative number; it never says a decayed target may not be rendered. That is a **new decision**,
   and it is not neutral: `decays` "tracks the company being in motion" (`:156`), while a live req on
   the company's own board is current demand whose freshness has its own authoritative surface
   (`check_posting_still_open`). A target whose funding event decayed but whose board carries twelve
   live postings is removed from every card. **Fix:** record the fence as a clause in
   `target-contract.md` so it has one home rather than two readings, and scope it to the
   event-derived branches (`implied_seat`, `buyer_led`) rather than to the target. Not reachable on
   today's four fixtures — latent in the machinery that is meant to be *the* reader.

4. **Concern — `buyer_led` fires for any empty category cell whenever `buyers[]` is non-empty.**
   `pairs.py:209-213` is `if seats: … elif buyers: BUYER_LED`. The contract scopes the hand-off to
   the cell where **the row states a buyer** ("Where the row states a buyer instead of a seat (the
   `growth_round` row's `over_market_executive` cell) … the pair is served from `buyers` instead",
   `target-contract.md:117-122`), and the reader does not read `source-rules.md`, so it cannot tell
   that cell from a cell the row simply left empty. `categories.md:25-26` gives `ic` and
   `functional_leader` the buyer classes `hiring_managers` / `ta_teams`; a `growth_round` seeds
   sponsor-side entries. So an `ic` pair at a target whose `ic` cell is empty would be handed a PE
   operating partner as "the reader" — a buyer class that category's row does not carry. Latent
   today (only HiddenLayer's `over_market_executive` cell is empty with buyers on file, which is the
   correct case). **Fix:** honour `buyer_led` only where `buyers[].why` carries the hand-off for that
   category, and say so in `read_category` and `card-shape.md:46`. Same family as **W4**.

5. **Concern — the tier table's evidence column reports reachability under a heading that asks about
   opt-in.** `SKILL.md:115-119`: the column is "How you know it is open"; the `sequence_inactive` row
   answers "`vendor_sequence_create` is `enabled: true`, free, and creates inactive" while its own
   Default column reads "off, opt-in". A tool being enabled is necessary, not sufficient, and an
   agent reading that column can conclude the tier is open. This is the real cost of call 1: §4.7 put
   the tiers in `config.yaml`'s `so_what.tiers` — the *practice's choice* — and dropping the config
   in favour of a `bindings.json` read replaced a policy record with a reachability record. Nothing
   on disk now records that `sequence_inactive` is off. The two coincide for `send_as_operator` and
   diverge here. **Fix:** rename the column to reachability, and one sentence saying the opt-in is an
   operator statement in-session, recorded in the ledger note.

6. **Concern — "`role-brief`'s six rules" are five of the six plus one from elsewhere.**
   `card-shape.md:88-104` banners them as the six and numbers six items. Role-brief's rule 5, "Name
   what was left out, and why" (`skills/role-brief/SKILL.md:144`), has no slot; slot 5 is rule 6's
   inversion and slot 6 is the blind/consent rule, which is spec §4.5's, not one of the six. Spec §10
   is explicit — "`role-brief`'s six framing rules are consumed by `so-what` and inverted by
   `candidate-marketing`; **neither rewrites them**" — and `SKILL.md`'s own `generated_from` repeats
   the claim. The sibling met the standard element by element (`brief-shape.md`'s Rule 1…Rule 6), and
   this log blessed it for that. The substance of rule 5 does survive in `SKILL.md:191-192` and the
   self-review pass, so this is a citation claiming fidelity it does not have rather than a lost
   rule. **Fix:** restore rule 5's slot, or say "five of the six, plus the consent rule from §4.5".

7. **Concern — AC-3's evidence was taken through a vendor surface the declaration does not expose,
   and the audit's strongest sentence overclaims because of it.** The run records "Four vendor calls
   … two `counterparty-source` people-searches, **one sequence list**, and the balance reads"
   (`field-reports/audits/2026-09-08-so-what-run.md:19-20`, evidence at `:196`). The connector
   declares seven transforms and none of them lists or reads sequences, and none reads a credit
   balance (`connectors/apollo.connector.json`); `$not_exposed` states the whole point — "Anything a
   transform does not name stays hidden". So AC-3 is provable only through a call outside the
   declared surface, which is worth stating rather than leaving for a reader to notice. It also makes
   `:9`'s "none was obtainable" false as written: what is true is that none was obtained and the
   declared surface offers none. `SKILL.md:47-50` and `card-shape.md:113-114` are correctly phrased
   ("not exposed … so a card cannot acquire"); the audit is the file that goes one step further.
   **Fix:** narrow `:9` to the declared surface, name the sequence read, and decide separately
   whether a read-only sequence list belongs in the declaration, since the ticket's own AC-3 cannot
   be proven without one.

8. **Concern — the fence's silent zero.** `pairs.py:245-251` globs `*.json`; a wrong or missing
   `--targets` path prints "0 of 0 target(s) may be shown" and exits 0 (reproduced). Every target
   vanishing at once is the maximal case of the failure the script's own `TargetUnreadable` docstring
   refuses by name — "a target that vanishes from this reader is a company that silently stops being
   offered to the whole bench" (`:123-129`) — and "nothing survived" is a sentence `coverage` reads.
   **Fix:** refuse a directory that does not exist or holds no `*.json`, by name.

9. **Concern — an off-enum `category` is silently dropped rather than refused.**
   `pairs.py:254-263` accepts any string, and `:321-322` simply never matches it, so a profile
   carrying `category: "cxo"` prints "category: cxo" and marks no branch as the candidate's, with no
   red anywhere. `categories.md:100-101`: "Outside this enum is a refusal by name." The file's own
   `CATEGORIES` constant (`pairs.py:47-49`) already carries the four and its comment calls a fifth
   spelling a defect. **Fix:** refuse by name against `CATEGORIES`.

10. **Note — the *why this company* clause's source list has no entry for the branch that produced
    card 1.** `card-shape.md:55-56` allows `events[].url` + `confirmed_by`, or `stack.evidence[].url`.
    BetterHelp is `origin: discovery` with no events and a `stack` of php/laravel, irrelevant to a BI
    req, so the shipped card cites neither (`audits/2026-09-08-so-what-run.md:63-73`) — it cites the
    live req, which is the honest answer and is not on the list. `card-shape.md:63-64` says a clause
    that can cite neither side "is not written". **Fix:** name the re-read posting as a third citable
    company-side source on the `posting` branch.

11. **Note — half the declared input has no path, and the existing packager is never named.** §4.7's
    input is one (candidate, **target-or-pool-record**) pair; `SKILL.md` implements only the target
    half and the fence only walks `targets/`. `--unlisted` is correctly scoped to "a target-side
    pair" (`SKILL.md:165`), so nothing is claimed wrongly — but nothing says what a pool-side pair
    does either, and `float.py float` (the existing one-command "package one pair for action and
    record the judgment", contact and warmth included) is not mentioned. **Fix:** one clause naming
    `float.py` and why it does not compose here (`--roles` and `--ranking` are required,
    `float.py:980-982`, and neither exists for a target-side pair). No `pool/` on `main`, so this is
    a gap in the writing, not in the run.

12. **Note — a citation claiming slightly more than the cited line.** `SKILL.md:165-166`: "spec §4.7
    says so in as many words". §4.7 says "`--unlisted`-**style** honesty"; the audit hedges it
    correctly (`:202`), the skill does not. The ticket/45 entry's Note 2 is the same shape.

13. **Note — the run record's fence table is one branch short.** `audits/…:32` reads "`posting` +
    `implied_seat` for ic/functional_leader/executive; **`buyer_led`** for `over_market_executive`";
    the reader returns `posting, buyer_led` for that fourth cell, because HiddenLayer's board and
    twelve postings serve every category. Small, and in the file that is the evidence.

14. **Note — W1 is half-retired.** The reader exists and is genuinely one place. But
    `target-contract.md:96-99` and `hiring-triggers/SKILL.md`'s fence prose still name no reader, so
    the next caller still has the rule to restate and nothing points it at `pairs.py`. Both files are
    outside this ticket's footprint; #46 owns them. Carried as **W1'** below.

15. **Note — two clocks in one lane.** `pairs.py:333` computes decay against local `date.today()`
    while every dated claim in the diff is 2026-09-08 UTC on a 2026-09-07 local evening (the lock's
    `verified`, `--recorded` on both ledger rows, the audit's title and its live-read dates). The
    ticket/21 entry already blessed the UTC reading for the lock; worth one clause so the fence and
    the ledger cannot disagree about what day it is.

### Held and honoured

The §11 does-NOT-count list holds on all four lines. No target with `confirmed_by: null` is shown —
`medici-brands` comes back excluded **by name with its reason**, which is the fence landing as W1
asked, in one reader rather than in every caller's head. No `implied_seats` is written at all; the
diff writes nothing to `targets/`. **No email and no phone appears anywhere in the diff**, and the
reveal is stated as the recorded judgment it would be rather than as a forbidden act — the
distinction `$not_exposed` exists to make. Nothing mounts Apollo: `mcp/`, `connectors/` and
`bindings.json` are untouched, and the skill reads each surface's cost off the served declaration.
Credits are reported as a **measurement with a before and an after** (135 → 135), not as a claim.
`send_as_operator` is refused with §9's reason and the "declared and off" difference is stated, not
shrugged. Nothing was created, enrolled or sent, and AC-3's five untouched sequences are dated
evidence rather than an assertion. Both ledger rows went through `record.py` — the key set and the
sorted-key byte shape match `record.py:373-386, 399` exactly — with `machine: null` under
`--unlisted`, the note opening with the act, and the deliberate **absence** of a `reveal:` row named
as the proof. `pairs.py` drafts nothing, ranks nothing, calls no vendor tool and writes no file, and
returns **every** branch that applies rather than the first that matches, which is the exact
silently-dropped-buyer-led-pair failure the ticket/19 addendum settled. The category is reported as
`not asked` with `search-init` named, and no card fabricates one — the elicited-never-inferred rule
held under real pressure, since guessing would have made both cards shorter. The no-worked-example
disclosure (`card-shape.md:163-171`) refuses to fabricate an elicitation and states why, following
the precedent this log blessed on #21. The new `WINDOWS` entry and the `field-reports/audits/` run
record are both footprint additions **named in the nod before they were made**, with the window
argued on the line.

### On the four stated calls

Calls 1, 3 and 4 are sound as reasoned; finding 5 is the one cost of call 1 that the nod did not
name, and it is one sentence wide. Call 2's wart is stated honestly and is genuinely forced —
`record.py`'s vocabulary is closed at four words and the script is generated, so `floated` plus an
act-naming note is the only shape available without editing a generated artifact. **Note for the
record:** the chair's reply is not on issue #23 — the GitHub API returns three comments (the #31
ruling, the lane handoff, the design nod) and no fourth. The four calls are reviewed here on their
merits; if the approval and its two riders exist, they live off the issue, and the #31 ruling's own
precedent is that a ruling is recorded as a comment on the ticket it governs.

### Verdict

**Not yet conformant — one Block, two lines wide.** Everything the spec fences holds: nothing
mounts Apollo, nothing spends, nothing is enrolled or sent, no contact detail reaches a card, the
unconfirmed target is excluded by name, and no category is guessed. The Block is that the skill's
warmth reader returns the superseded line where the practice's own generated reader returns the
current one — a false statement to the operator on one of the five non-optional floors, demonstrable
on a two-line fixture. Fix that, settle findings 2 through 5, and this is conformant.

**Addendum, 2026-09-08 (`844db51`).** The Block is fixed: `read_warmth` reads the whole file and
keeps the last matching line, so a re-stated relationship renders as the current one and this skill
and `float.py` now agree about recency (`skills/so-what/scripts/pairs.py:166-186`); the split-out
`_warmth_line` refuses a malformed line by its 1-based number and refuses a `warm`/`cold` row with
no `basis`, rather than degrading either to `cannot_check` (`:189-209`). Both halves were
demonstrated on the two-line fixture this review named — it returned `cold` before and returns
`warm` after. Findings 2 through 5 are settled in the same commit: the buyer-led audience-warmth
note lands at `pairs.py:423-428` and `references/card-shape.md:35`, and states that the target
contract carries no structured firm field on a `buyers` row, so the reader will not guess one; the
decay no longer excludes a whole target (it suppresses `implied_seat`/`buyer_led` and leaves
`posting`, with the contract's silence reported rather than resolved); `buyer_led` now tells the
caller to confirm the cell against `buyers[].why`, because this reader does not read
`source-rules.md`; and the tier table asks what is *reachable* while the SKILL states plainly that
reachability is not the practice's choice and that the choice has no home on disk.

**The note under "On the four stated calls" is superseded.** The approval does exist and is now on
the ticket: comment 4 on #23, carrying the four calls and two riders — third-party names in the
committed tree stay in the free surface's obfuscated form with no email or phone anywhere, and the
findings go in the PR body one line each rather than being fixed in-lane. Both are honoured in the
shipped diff. The review's own precedent — a ruling is recorded as a comment on the ticket it
governs — is what the lane applied on being told.

Verified by the theseus re-pass before merge. Standing verdict on this merge: **conformant**.

### Watch-items carried forward

- **W1′** (refines W1) — the fence now has one reader, but `target-contract.md:96-99` and
  `hiring-triggers/SKILL.md` still carry it as prose and name no reader. One clause in each, in #46's
  footprint, retires it.
- **W6** — `relationships.jsonl` has two readers with divergent recency and refusal semantics
  (`float.py:699-726`, `pairs.py:132-147`) and no contract file of its own; the shape is stated in
  `recruiting-support/SKILL.md:199-206` and nothing checks it. Third occurrence of "a record class
  with a contract and no checker" (W2's family), and the first where two implementations already
  disagree.
- **W7** — the tier ladder is a practice policy with no home on disk since §4.7's `config.yaml` was
  declined. Today it lives in one prose table whose evidence column reports a different fact. When
  `sequence_inactive` is first opted into, decide where the opt-in is recorded.

---

## 2026-09-07 — `ticket/24` @ ab72961 vs `origin/main` (ef8fc0e)

"search-init: derive, orchestrate and re-plan a candidate's `search_plan` (#24)" — wave 4's entrant,
and the first skill that writes onto a profile.

### Decisions read in full

Recruiting v2 spec §4.1, §8, §11, §12.4
(`~/Documents/fili/sift/docs/field-reports/2026-09-03-recruiting-v2-spec.md:271-284, 479-500,
571-600, 602-620`) · `skills/recruiting-support/references/categories.md` (the whole table, the
three properties, the word-to-count map, the multi-category rule, the elicited-never-inferred rule) ·
`skills/recruiting-support/references/candidate-profile-contract.md` (Required, preferences and
their flat statements, `category`, the `search_plan` shape, the stale-by-name rule, the
`query_fields`-is-inert paragraph) · `skills/recruiting-support/references/elicitation-playbook.md`
(step 0 and "Recording it") · `skills/coverage/SKILL.md:80-98` and `scripts/read_coverage.py` ·
`skills/candidate-marketing/references/buyer-classes.md` and `SKILL.md:196-201` ·
`skills/company-discovery/SKILL.md:20-25` · `skills/recruiting-support/scripts/verify.py` ·
`contract.json` · `docs/architecture/conventions.md` C1, C2, C3, C7, C10, C12, C13 · the owner's
state-ownership ruling on #13 · the lane handoff and design nod on #24 ·
`~/Documents/fili/sift/CLAUDE.md`.

Gates run, not re-reported: `python3 tools/relock.py` exits 0 on the committed tree — all eleven
skill directories clean, `skills/search-init` at 0d against its new 90-day window, and
`check_targets.main()` clean on all four targets as its last step. `mcp/`, `connectors/` and
`bindings.json` are untouched, so the #13 ruling holds structurally: every write in this diff goes
to the filesystem from the agent's own session and nothing served gains a write.

**Not re-reported because `docs/architecture/review-log.md`'s entry for this same commit already
carries them**: `PROFILE_SOURCE` as a hand-kept list whose miss goes null in silence (its finding 1);
the six C3 sites where a malformed declaration raises instead of refusing (its finding 2); the copied
`CoverageReading` names and the unknown-reading-reads-as-a-declared-no-op join (its finding 3); and
`categories.md`/`candidate-profile-contract.md` naming no reader (its finding 6, and the C2 corollary
it promoted). Findings 3 and 6 below are the **domain** halves of that ground and are stated only
where the mechanical fix does not cover them.

### Findings

1. **Block — a re-plan hands an `ic` seven buyer classes the `ic` row deliberately does not name,
   and one the record refuses to hand anybody.** `references/replan-moves.md:21` maps `THIN_MARKET`
   to `candidate_marketing.buyers`, and `scripts/derive.py:302` widens it to the union across every
   row. Reproduced on the shipped IC fixture: `["hiring_managers"]` becomes all eight classes,
   including `carve_out_boards` and `retained_search_firms`. Three decisions say no.
   `buyer-classes.md:22-25` — "the `ic` row names a single class, and **that is the point rather than
   an oversight**", with the reason spelled out. `candidate-marketing/SKILL.md:198` — "Never invent a
   buyer for a target whose row states none. Report the gap" — and `buyer-classes.md:64-70` is that
   file refusing to paper over exactly the `carve_out_boards` case this widening writes.
   `categories.md:52-54` — the `buyer` property and `candidate_marketing.buyers` "agree by
   construction"; after the widening priya's `buyer` is still `["ta_team", "hiring_manager"]` while
   her `buyers` carries `pe_operating_partners`, `vc_talent_partners` and `post_round_ceos`, and
   `replan-moves.md` does not widen `buyer`, so the plan is internally inconsistent against a rule
   `categories.md` states and nothing reds. This is the disguised form: a fence honoured in the
   derivation and reached through the re-plan side path. **Fix:** either bound the widening of
   `candidate_marketing.buyers` to the classes the candidate's own `buyer` property authorises, or
   drop that path from the `THIN_MARKET` row and report the gap for the operator. Crossing the
   category's buyer row is a **new decision** — if it is wanted, it belongs as a ruling on
   `categories.md`/`buyer-classes.md` that also says what happens to `buyer`, not as a union in code.

2. **Block — `comp_structure` is asserted from a table default onto a candidate who was never
   asked, and the one honest state downstream reserves becomes unreachable.**
   `scripts/derive.py:158-166` takes `comp_structure` off the category row like any other cell (it
   is not a "from the profile" cell, so the profile is never consulted), which writes
   `"cash_floor_stated": true` onto `profiles/fixtures/dana-enterprise-cio.json:104-106` — a fixture
   whose `elicitation_notes` (`:38-45`) records no comp answer at all. Downstream that flag does not
   mean "this category usually has one": `candidate-marketing/references/brief-shape.md:78-83` —
   "The cash number below which this person does not move, **in their own words** … Each is elicited
   or it is **not asked**, and 'not asked' is what the brief writes" — and
   `candidate-marketing/SKILL.md:199-200` repeats it as a never-rule. `elicitation-playbook.md:100-104`
   names both flags as elicited answers by name. Because `derive` takes the row for every `executive`
   and every `over_market_executive`, the plan can never say "not asked", so the brief's honest
   branch is dead code and its dishonest one is the default. **Fix:** read `comp_structure` from the
   profile with the row as the *ceiling* of which flags are relevant, and omit a flag with no
   elicited answer; drop `cash_floor_stated` from `dana-enterprise-cio.json` (morgan's is honest —
   `:42-44` carries the answer). The root is a cross-file disagreement between `categories.md`'s row
   cell and the playbook, and this diff is what makes it load-bearing, so name it the way the
   `ticket/45` and `ticket/21` entries name theirs rather than resolving it in code.

3. **Block — the entrant cannot plan a profile the playbook writes; only this lane's own fixtures
   work.** `scripts/derive.py:40` joins `posted_demand.titles` to a top-level `titles` field and
   `company_discovery.stack` to a top-level `stack`. Neither field exists in
   `candidate-profile-contract.md` (the self-declared "authority on the shape", `:4`), in
   `assets/candidate-profile.template.json`, or in `elicitation-playbook.md`'s "Recording it" list
   (`:116-130`). Reproduced: take `profiles/matt-fili.json`, give it the one thing it lacks
   (`category`), and `plan.py derive` refuses —
   `plan_invalid: missing required field 'search_plan.posted_demand.titles'`. So
   `elicitation-playbook.md:132-135` ("a profile marked `elicitation_status: elicited` with a
   `category` and no `search_plan` is exactly what makes `search-init` run") is false as shipped,
   and §8's arrow from the playbook to `search-init` closes only for the three files this lane
   authored. The refusal also names the *plan* path rather than the missing *profile* field, so the
   operator is told the derivation produced a bad plan when the truth is the profile is missing a
   field nothing ever asked for. **Fix:** declare `titles` and `stack` on
   `candidate-profile-contract.md` and in the playbook's recording list and the template (one row
   each), and make the refusal name the profile field. The architecture entry's finding 1 fixes the
   mechanism; this is the canon half, and it is what makes AC-1's evidence hold for anything beyond
   the fixtures.

4. **Concern — `categories.md`'s `**required**` is read and then spent on a verb.**
   `scripts/categories.py:75-78` parses the `ic` row's `stack`: **required** marker into
   `FromProfile.required`, and `scripts/derive.py:118-125` uses it only to choose between the words
   "requires" and "reads" in a gap line. An `ic` profile with no `stack` gets a written plan with
   `"stack": null` and exit 0 — verified. The #24 design nod says the opposite in its own worked
   example ("`company_discovery.stack` <- the profile's own stack (**REQUIRED for ic; refuses if
   absent**)"), and the handoff says it too. `contract.json` declares `company_discovery.stack` with
   `{}`, so the shape walk does not catch it either. **Fix:** refuse when a cell the row marks
   required resolves to null, or amend the nod on the issue to say the marker produces a named gap
   rather than a refusal. One of the two is wrong today and a reader cannot tell which.

5. **Concern — §4.1's second orchestration clause is not implemented and `SKILL.md` says it is.**
   Spec §4.1: search-init "reports the coverage reading per candidate so a headless or Cowork
   consumer sees *Laravel keyword yield collapsed, company-first is next* **without remembering to
   look**." `SKILL.md:107-109` asserts that property verbatim. What `plan.py sweep --dry-run`
   actually prints for step 5 is the plan's `coverage` **block** (`window_days`,
   `expected_thickness`) — not a reading; the reading requires the operator to remember to run
   `read_coverage.py report --json` once per candidate and hand the file to `replan`
   (`SKILL.md:120-127`). The sweep verb takes no `--ledger`. Nothing here spends or runs a motion —
   `coverage` writes nothing and this skill's own step 5 already marks it "read", not "run" — so
   composing it is available. **Fix:** give `sweep` an optional `--ledger` and print the reading per
   candidate, or replace the assertion at `:107` with what the skill does and name the ticket that
   closes it. Asserting the §4.1 property while shipping the "remember to look" shape is the claim
   ahead of the delivering fact.

6. **Concern — this diff makes a canon sentence false, in a file whose own clause obliges the
   edit.** `candidate-profile-contract.md:116` reads "**Nothing in this repository runs that check
   today, and this file will say so until it does.**" `scripts/derive.py:174-223` now runs the
   `search_plan` half of exactly that check at derive time, in that paragraph's own worked wording,
   and `scripts/derive.py:75-80` runs the `category` half against the same declaration's vocabulary.
   `SKILL.md:143-147` says so out loud. The claim in the design nod is verified — this repo's
   rendered `verify.py` reads only `FIELDS_KEY = 'fields'` (`:63`, `read_field_rules:614-636`), is
   flat (`_checked_field_rule:639-654` knows `required` and `vocabulary` and no nested `shape`), and
   `validate_record:272` is the pool-record admission gate; `contract.json` carries no `fields`
   block at all, so routing through it would have checked nothing. The departure is right. What is
   missing is the one clause the cited file demands in return. **Fix:** name `plan.py`/`derive.py`
   as the reader that runs the `search_plan` half at derive time, and keep the sentence true for
   what is still unchecked — a plan already sitting on disk, hand-edited, is read by nothing.

7. **Concern — `derive` re-stamps `written` on a plan it did not change, against this skill's own
   absolute claim.** `plan.py:104-125` derives for every profile in the directory and never consults
   `algebra.plan_state`, so a bench-wide run rewrites `written` to the run's date even when the
   derived plan is byte-identical. Verified: a fixture at `written: 2026-09-08` re-derived with
   `--today 2026-11-30` comes back `2026-11-30` with nothing else changed. `SKILL.md:128-130` states
   the opposite as a property of the skill — "a run that changes nothing does not, so **a plan never
   looks freshly derived when nothing was decided**" — and `references/replan-moves.md:16` argues it
   as the reason `HEALTHY` rewrites nothing. `written` is the field the stale-by-name rule turns on
   (`candidate-profile-contract.md:87-89`) and the field the served `plan_stale` refusal reads
   (`mcp/server.py:1446`), so churning it is not cosmetic: it is the freshness signal of the record.
   **Fix:** in `cmd_derive`, compare against the existing plan and skip the write (and the stamp)
   when only `written` would differ — the same discipline `replan` already implements at
   `derive.py:335-336`.

8. **Concern — the "overrides from the candidate's own elicited answers" half of the derivation is
   absent, and nothing says so.** `categories.md:19-21` — "`search-init` starts from this row and
   **overrides from the candidate's own elicited answers** — the row is where a plan begins, never
   where it has to end" — and `candidate-profile-contract.md:78-81` — "It comes from `category`
   **plus the elicited preferences**, through the defaults in `categories.md`". What ships overrides
   from the profile for exactly the three cells the table marks "from the profile"
   (`derive.py:40`); every other cell is the row verbatim. An `executive` who elicits a stage
   appetite of `established` only (`dana-enterprise-cio.json:17-22`) still gets
   `stage: [growth, hypergrowth, established, turnaround]`, including the turnaround her own
   `answer_literal` refuses by name. `SKILL.md` describes the shipped behaviour accurately but never
   discloses the gap against the two files it cites as authorities. **Fix:** the `ticket/21`
   precedent — one clause at the skill's entry point saying the plan is the category row plus three
   profile-sourced cells today, and that reconciling the remaining cells with the elicited
   preferences is not done. Finding 2 is the sharpest live instance of this same gap.

9. **Note — a fixture that teaches the wrong preference shape.**
   `profiles/fixtures/priya-backend-ic.json:6-15` records `dimension: seniority`,
   `kind: ordinal_within`, `value: ["vp", "vp"]` against `answer_literal: "senior or staff — I do
   not want to manage people yet"`. The scale is `vp → evp_svp → c_suite`
   (`candidate-profile-contract.md:29-31`), which has no IC band, so the band recorded is not the
   answer stated — a senior/staff IC filed as a VP is the one thing `categories.md:91-95`'s
   elicited-not-inferred paragraph uses as its worked example of getting a person wrong. There is
   also no flat `seniority` beside it, which `candidate-profile-contract.md:35-38` requires ("each
   preference **twice, in agreement**"); the other two fixtures do state both halves. Fixtures get
   copied. **Fix:** drop the preference (the scale cannot hold the answer, and
   `candidate-profile-contract.md:32-34` blesses recording nothing over recording a fence post) or
   record it on a dimension that can, and add the flat field.

10. **Note — the widening reaches past a per-category judgment `categories.md` states, and the
    reading that authorises it lives only in the citing skill.** `references/replan-moves.md:27-29`
    rules that widening means "the union across every row of `categories.md`'s table", so a
    `SOURCE_EXHAUSTED` re-plan gives the Laravel IC `stage: turnaround` and
    `headcount: 10000,50000` — verified. `categories.md:60-62` says those band edges are "**this
    practice's**, chosen for the size of company each category actually gets hired into", which is
    a per-category judgment the union discards. `replan-moves.md` argues its reading well and states
    it as this skill's own; it is nonetheless a decision the cited file never foresaw, recorded on
    one side of the edge only. **Fix:** one line in `categories.md` saying the row is a starting
    band and a coverage-driven re-plan may take the union — then the two files agree and
    `replan-moves.md` is reading a decision rather than making one.

11. **Note — the fixture directory is right and its cost is undisclosed.** The subdirectory call is
    correct and verified (`mcp/server.py:285,458` glob `*.json` non-recursively; `profiles/` is
    already in `.dockerignore`). But spec §11 puts the three archetypes in
    `@sift-recruiting/profiles/`, and its steps 5 and 7 read them **through the served surface**
    (`coverage_report`, `search_plan`), which now cannot see them without
    `RECRUITING_BENCH_DIR=profiles/fixtures` (`mcp/server.py:117`). Nothing in
    `profiles/fixtures/README.md` or `SKILL.md:158-162` names that variable, and `SKILL.md:160`'s
    "can never be listed by a served tool" is a default rather than a fence, since the same variable
    lifts it. **Fix:** one line in the fixtures README naming `RECRUITING_BENCH_DIR` as how the §11
    acceptance run reaches them, and soften "never" to "not on the default bench".

12. **Note — `sweep` reports a refusal and exits 0.** `plan.py:198-212` returns 0 unconditionally,
    including when every profile comes back `plan_missing` or `plan_stale`; `derive` returns 2 on
    the same class of outcome (`:164`). For the headless consumer §4.1 exists to serve, the exit
    code is the reading. **Fix:** return 2 when any run carries `refused`, matching `derive`.

13. **Note (deferred, architecture's beat) — C13.** `SKILL.md:78,132`,
    `references/replan-moves.md:9,57` and `scripts/categories.py:11,20,28` cite `C1`, `C2`, `C7` and
    `C12` by number from inside a skill directory, which is the altitude C13 was promoted one ticket
    ago to close. Recorded here only so the count is visible; the fix shape belongs to
    `docs/architecture/review-log.md`.

### Held and honoured

**Nothing is inferred that the record says must be elicited, with one exception, and it is finding
2.** The three refusals land in spec §4.1's own order and in its own words, `category_missing`
points at the playbook's step 0 by file and step number, and `profiles/matt-fili.json` stays the
real refusal case with no plan written onto it — verified by running the bare bench. A cell that
names the profile is resolved from the profile or stated `null` with the gap named **in the table's
own words**, never composed from a neighbouring field; the level check (`SVP/EVP`, `VP/Head/Director`)
reports a mismatch rather than manufacturing a title. `widen` refuses by name to widen a cell any row
fills from the profile (`derive.py:295-300`), which is the same rule applied from the other end and
is the best-judged line in the diff.

**The derivation is the table and not a copy of it.** No cell is retyped: the columns are joined to
`contract.json`'s declared shape keys and the header is matched on its own words, so renaming
`demand visibility` refuses by name and reordering the header columns refuses rather than reading
the wrong column — both reproduced on copied trees. The word-to-count map is read from
`categories.md`'s own two-column table, which `categories.md:69-72` says is the only place it lives,
and every row's `expected_thickness` is cross-checked against it. The multi-category rule is the
file's own: union of the visibility and buyer lists, the broader per-motion lists, and the
**thinner** thickness — taken as the smaller count rather than through an ordering nobody stated —
with `expected_thickness` re-derived from the resulting word rather than merged from two rows that
say 8 and 1. `_thickness_from` reports which of the two paths produced the word, which is AC-1's
"and says so" landing as a fact rather than a claim.

**Nothing runs a motion and nothing spends.** `sweep` without `--dry-run` refuses with §4.1's
sentence and names the four skills that do the running; every motion appears for every candidate,
including `posted-demand` for the over-market executive, which is `categories.md:30-36`'s worked
case honoured rather than optimised away. `drop_heavy` is surfaced by name and explicitly re-plans
nothing, routing to `source-rules.md` — `skills/coverage/SKILL.md:96-102`'s "not a fifth reading"
rule read correctly across the directory boundary. `NOTHING_POSTED` deliberately rewrites nothing
and says why, which is the reading whose honest move is a sentence and not a wider query.

**The C12 posture on `skills/coverage` is the best-shaped in the tree.** No reading→move sentence is
copied; `derive.py:321` prints the string out of that skill's own `--json` payload, and both
`SKILL.md:131-134` and `replan-moves.md:8-13` state the window arithmetic (30d against 90d) as the
reason. `replan-moves.md:57-59` names its one reader. The gap is the reading *names*, which the
architecture entry's finding 3 owns.

**The #13 ruling holds structurally.** `mcp/`, `connectors/` and `bindings.json` are untouched;
every write is a filesystem write from the agent's session onto a working file the server reads as
a declared input. The `written`-cannot-predate-`elicited` check is implemented against the same
string comparison the served tool uses (`plan.py:64-69` against `mcp/server.py:1446`) and is kept
even though the code argues it is unreachable, which is the right posture for "cannot happen".
The fixtures each carry `"fixture": true` and an `elicitation_notes.fixture` line naming them
synthetic and dated, and they reuse the two candidate ids
`skills/coverage/assets/example-sourcing.jsonl` already scopes to, so AC-3 composes against the
ledger that skill ships rather than a new one.

### Verdict

**Not yet conformant — three Blocks.** The spine is right and much of it is better than the record
asked for: the table is read and never copied, the header join refuses rather than mis-reads, the
elicited-never-inferred rule is applied in both directions, the refusals are §4.1's own words, and
nothing runs, spends or writes through the server. The three Blocks are all the same family — a
value the record says must come from the person arriving from somewhere else. A re-plan hands an
`ic` seven buyer classes `buyer-classes.md` says by name are not hers; `comp_structure` asserts a
cash floor for a candidate who was never asked, which makes the brief's "not asked" branch
unreachable; and the two profile fields the whole derivation joins to are declared in no contract,
so the skill plans the fixtures this lane wrote and refuses the profile the playbook produces.
Findings 1 and 2 are a few lines each. Finding 3 is three rows in three canon files.

### Watch-items carried forward

- **W8** — `search_plan` is now a record class with a contract, one writer and a checker that runs
  only at write time. A plan hand-edited on disk afterwards is read by nothing until the wave-5
  rebuild renders `query_fields`' real reader. Fourth occurrence of W2's family ("a record class
  with a contract and no checker"), and the first where the writer ships its own checker and the
  gap is only the after-the-fact read.
- **W9** — the elicited-answer-versus-row-default line (findings 2 and 8) is not `search-init`'s to
  draw alone: `categories.md` calls its cells defaults, the playbook and `brief-shape.md` call two
  of the same cells elicited answers. Draw it once, in `categories.md`, before a second motion reads
  a row default as something the candidate said. #46 owns the file.

**Re-verified 2026-09-07, working tree.** The lane was folding the architecture entry's findings in
while this review ran (`categories.py` gained `_declaration`/`_prose` refusals for C3; `derive.py`'s
`PROFILE_SOURCE` moved to whole-dotted-path keys and now refuses an unnamed cell). All three Blocks
and findings 4 and 7 above were re-run against that working tree and reproduce unchanged: the
`THIN_MARKET` re-plan still returns all eight buyer classes for the IC fixture,
`dana-enterprise-cio.json` still carries `cash_floor_stated: true` with no comp answer behind it,
`matt-fili.json` plus a category still refuses `plan_invalid: missing required field
'search_plan.posted_demand.titles'`, an `ic` with no `stack` still writes a plan and exits 0, and a
no-op `derive` still re-stamps `written`. They are orthogonal to the mechanical fixes.

**Addendum, 2026-09-08 (`0bc82af`).** Blocks 1 and 2 and Concerns 4, 5 and 7 are fixed in the
shipped commit; Block 3 is not, deliberately, and its remainder is stated below.

- **Block 1 (the buyer fence)** — closed. `references/replan-moves.md` gains a second table
  declaring that `candidate_marketing.buyers` widens only across rows whose own `buyer` property
  this plan's `buyer` list already contains; `categories.py:read_widen_constraints` reads it and
  name-joins both halves against `categories.md` (a constraint naming a motion or a property that
  file does not declare refuses). Reproduced on the `ic` fixture: `["hiring_managers"]` now widens
  to `["hiring_managers", "ta_teams"]` and stops. No sponsor-side class reaches an `ic`, and the
  plan no longer contradicts its own `buyer` list. `company_discovery.stage` / `headcount` are
  deliberately left unconstrained, with the reason on the face of the file: the bands are
  per-category *defaults* and looking outside them is the move `SOURCE_EXHAUSTED` asks for.
- **Block 2 (comp flags)** — closed. A flag block is now resolved against
  `elicitation_notes.<block>.<flag>`, which is where the playbook says the answers are recorded, and
  is `false` with a named gap when the profile records nothing. `dana-enterprise-cio.json` carries
  `{"cash_floor_stated": false}` and the derivation prints "the brief must say it was not asked; it
  is never estimated"; `morgan-over-market-exec.json`, whose fixture now records both answers per
  flag in the candidate's words, carries both `true`. `brief-shape.md`'s "not asked" branch is
  reachable.
- **Concern 4 (`**required**` parsed and not enforced)** — closed. A cell the table marks
  `**required**` with nothing in the profile to fill it now raises `plan_invalid` naming the cell's
  own words, instead of writing `null` and exiting 0. An `ic` with no `stack` refuses, which is what
  the #24 design nod said it would do.
- **Concern 5 (the reading is not reported)** — closed, and it was the larger half of AC-2 rather
  than a concern. `sweep --ledger sourcing.jsonl` now runs `skills/coverage`'s own
  `read_coverage.py report --json` per candidate and prints that skill's reading and its own `move`
  string beneath each candidate's motion order; a candidate with no rows gets that skill's honesty
  note verbatim. Without `--ledger` the sweep says the reading was not read rather than implying
  `HEALTHY`. Spec §4.1's "without remembering to look" is implemented rather than asserted.
- **Concern 7 (`derive` re-stamps an unchanged plan)** — closed. `derive` consults `plan_state` and
  reports "already planned on <date>, not re-derived"; `--force` re-derives, for the case that needs
  it — `categories.md` itself changed. Verified: `--today 2027-01-15` over three fresh fixtures
  writes nothing.
- **Concern 8 (the unimplemented override half)** — disclosed rather than built. `SKILL.md` gains
  a "What this derivation does *not* do" section saying plainly that the row plus the table's own
  profile-sourced cells is all there is, and that a candidate who elicited a narrower stage appetite
  than their row's default does not get one.
- **Note 9** — the `ic` fixture's `["vp","vp"]` `seniority` band contradicted the `answer_literal`
  beside it and had no flat statement. Removed; replaced with a `functional_focus` membership
  preference the playbook's `ic` probes actually produce, stated flat as well.
- **Note 12** — `sweep` now exits 2 when any candidate refuses. A refusal is not a clean sweep.

**Block 3 stands, and is the pull request's headline finding.** `candidate-profile-contract.md`
declares no `titles` and no `stack`; `categories.md` fills both cells "from the profile"; so the
only profiles this skill can plan are the three fixtures this lane authored, and
`elicitation-playbook.md`'s hand-off sentence is false as shipped. The fix is three rows in three
files under `skills/recruiting-support/`, which #24's `footprint:` declares a **read** — and the
cycle brief's lane standing rules name doc reconciliation from a lane as forbidden, verbatim. So the
lane did the two things it can do inside its footprint: the `plan_invalid` refusal now names the
field, names the file that is the authority on the profile shape, and says that field has to be
declared there and in the template and the playbook's *Recording it* list before any elicited
profile can be planned; and the PR body carries the finding with the patch. **Concern 6** —
`candidate-profile-contract.md:116`'s "this file will say so until it does" — is now false and rides
with the same edit; it is in the same finding.

Standing verdict on this merge: **conformant on the three Blocks that were this lane's to fix;
Block 3 open and filed, and it is the orchestrator's one-move edit rather than this lane's.**
## 2026-09-07 — `ticket/61` @ 81aeb55 vs `origin/main` (8b149c2)

"make_judgment replaces record_judgment; ranking takes an exclude list and returns a trace (#61)"

### Decisions read in full

The owner's ruling on state ownership, 2026-09-07, verbatim as the first comment on issue #13 (the
principle sentence, the surface clause, the ADR-0007 addendum, the stated known cost of the
exclusion list) · issue #61's body (AC-1/AC-2/AC-3, the `footprint.writes` block) and its lane
handoff (the five steps, the success predicate, the does-NOT-count list) ·
`docs/architecture/conventions.md` C11 (a store owns what cannot be re-fetched; everything else is a
dated cache) and C12 (a citation across skill directories is a dependency the lock cannot see) ·
`mcp/server.py` in full, including the ADR-0004 promotion-time exception as `:204-231` states it ·
`skills/recruiting-service/SKILL.md`, its `references/tool-contract.md` and
`references/silent-success.md` · `skills/deployment-audit/SKILL.md` ·
`skills/recruiting-support/scripts/match.py` (`embedding_cache_path` `:1104`, the cache write
`:1209-1210`, `cmd_rank` `:1947`, `machine_snapshot`/`snapshot_dict`) and `record.py`
(`UnknownRecordId` `:275-291`, `_sides_from_args` `:462`, `cmd_record` `:481`) · `Dockerfile`,
`fly.toml`, `.dockerignore`, `deploy.md`.

Gates run, not re-reported: `python3 tools/relock.py` exits 0 on the committed tree (all nine skills
and all four targets clean). The audit grep this diff introduces was also run against
`origin/main`'s `mcp/server.py` — see finding 1, where its result is the evidence.

### Findings

1. **Block — the new deployment-audit check certifies an invariant it structurally cannot see, and
   would have certified the tree this ticket exists to fix.** `skills/deployment-audit/SKILL.md:38-49`
   turns "no served write at all" into "one grep rather than a reading"
   (`write_text|open\(.*['"]w|copyfile|symlink` over `mcp/server.py`) and declares that a hit naming
   "a path under `/app`, the pool, the bench, a ledger" is the finding. Run that grep against
   `origin/main`'s `mcp/server.py` — the tree where `record_judgment` appended to
   `/data/judgments.jsonl` on every call — and it returns three hits, all three inside
   `tempfile.TemporaryDirectory()` blocks. By this file's own rule an auditor would have reported no
   served write on the exact surface #61 was filed to remove. The reason is structural and general:
   every write this server has ever made to a durable path was made by a **subprocess**, through an
   argv path (`_run("record.py", "--ledger", str(_ledger()), ...)`), which no file-handle grep over
   `mcp/server.py` can see. The same blindness is live in this diff: `mcp/server.py:180-186` states
   out loud that the ranking tools write `<pool>.embeddings.json` beside the pool
   (`match.py:1104-1112`, `:1209-1210`, `:1947`), which is a write naming *the pool* — the case
   `:47` calls a regression — and it produces no grep hit. **Fix:** state the invariant as it is
   ("no served write outside the corpus's own derived caches and the ranking trace") and point the
   check at where writes actually live: every `_run(...)` call's path arguments, plus
   `$RECRUITING_JUDGMENTS`/`$RECRUITING_POOL_DIR` resolution. C10's shape, applied to a checker this
   diff is authoring rather than one it inherited.

2. **Block — the served skill bundle still routes a cold caller to `record_judgment`, in the
   directory this diff re-stamped.** AC-3 makes the server answer that no such tool exists; the
   skills served beside it answer otherwise, and `INSTRUCTIONS` (`mcp/server.py:109`) tells every
   caller to read `skill://recruiting-service/SKILL.md` **first**. That file's frontmatter
   `description` (`skills/recruiting-service/SKILL.md:3`) — the one line an agent reads before it
   decides to load anything — lists `record_judgment` among the tools this skill governs.
   `SKILL.md:77-78` then sends the reader to `references/silent-success.md` "before any write", whose
   §1 (`silent-success.md:13-40`) documents `record_judgment(unlisted=True)` as **live behaviour on
   `sift-recruiting.fly.dev`**, cites `mcp/server.py:170` for a code path that no longer exists, and
   describes as pending a fix (`sift-recruiting#8`) that #61 has just made unreachable; `:67` names
   `record_judgment`'s `note` as the only writable free-text field on the surface, and `:99` says
   "`record_judgment` drives `record.py`". `skills-lock.json:32-35` re-verifies
   `skills/recruiting-service` at the new hash, so the gate is green over the contradiction — C12's
   exact failure mode, one directory rather than across two. **Fix:** rename the three live
   references to `make_judgment`, and add one dated line to `silent-success.md` §1 saying #61 removed
   the tool and made `unlisted` unreachable from this surface (the *finding* is still true history
   and worth keeping — it is the "status: live" framing that is now false); while there,
   `SKILL.md:79` still says "all nine tools" where `tool-contract.md:18` says 13, pre-existing. Then
   `python3 tools/relock.py --refresh`.

3. **Concern — "a redeploy clears them" is false, and it is told to the caller in a refusal.**
   `mcp/server.py:527` and the refusal text at `:541` — which a caller reads verbatim — plus
   `tool-contract.md:50` all state that a trace does not survive a redeploy. `fly.toml:75-79` mounts
   the volume `sift_recruiting_data` at `/data` with `snapshot_retention = 7`, and
   `RECRUITING_RANKINGS_DIR = "/data/rankings"` (`:64`). A Fly redeploy replaces the machine's
   rootfs, not its volume: traces persist across every deploy, and are additionally captured into
   daily volume snapshots kept for seven days. Each trace carries the whole query record and every
   ranked row (`mcp/server.py:488-518`; `deployment-audit/SKILL.md:75-77` says so plainly) — for
   `match_roles` that is a candidate profile, `narrative` included. Nothing prunes the directory
   (`Dockerfile:30-32`, `fly.toml:55-56`, `deploy.md:273`), and all three places say a retention
   window "is a decision, not a default" without routing that decision anywhere. The C11 reading is
   right — a trace is a dated, rebuildable cache and the ruling names `rankings` as allowed — but
   how long copies of résumé prose accumulate on the machine the README's egress paragraph is about
   is **a new decision the record never foresaw**. **Fix:** correct the three sentences to "a trace
   lives as long as the volume does", and file the retention window as a ticket or a dated design
   seed rather than leaving it as a comment in three infrastructure files. Carried as W6.

4. **Concern — the ledger-as-declared-input story is told three incompatible ways, and the deployed
   readers now have no way to get one.** `deploy.md:258-262` says `pool_stats` and `gaps_report` read
   the repository's own file under `/app`, that `.dockerignore` excludes it from the image, and that
   `gaps_report` "refuses by name until an operator supplies one as a declared input. That is the
   honest state, not a gap: a redeploy is what refreshes an input." Given `.dockerignore:9`
   (`judgments.jsonl`), a redeploy can never refresh *this* input — the two halves of that sentence
   contradict each other. The only remaining knob is `$RECRUITING_JUDGMENTS`, which `mcp/server.py:152`
   describes as a legitimate "different declared input" while `fly.toml:53-54` frames its presence as
   the hazard ("a variable left here would keep the volume's ledger wired to the readers"). Net
   effect on the deployed machine: `gaps_report` permanently refused, `pool_stats`'s judgment tallies
   permanently `present: false`, and no documented procedure to change that. The refusal itself is
   honest (`_judgment_tallies` `:744-758` is a genuinely good "which kind of empty" answer, and
   `gaps.py:375-378` refuses by name, so `tool-contract.md:31`'s new refusal cell is true) — the
   defect is the runbook promising a remedy it does not give. **Fix:** pick one story and say it
   once — either "the deployed machine reads no ledger until #62's `reload_inputs`; do not re-add the
   variable", or the two steps that actually supply one (sftp the practice's committed file onto the
   volume, point `RECRUITING_JUDGMENTS` at it as a read-only input) with a line saying why that is
   not the ledger coming back.

5. **Concern — `mcp/server.py:166-167` claims no served tool opens a file under `/app` for writing,
   and the same file states the opposite twenty lines later.** `_rankings_dir`'s docstring justifies
   the temp-directory default with "so a local stdio session writes nothing into this repository and
   no served tool opens a file under `/app` for writing at all." With the plugin manifest's pool
   (`_pool_dir()` default `ROOT / "pool"`, `:139`), a served `match_roles` makes `match.py` write
   `<repo>/pool.embeddings.json` — beside the directory, `match.py:1104-1112` — and the repository
   already carries `profiles.embeddings.json` at its root as standing evidence of exactly that. The
   honesty note at `:180-186` says this correctly. The write is permitted by the ruling (embeddings
   are the named derived cache), so this is a false sentence, not a false design. **Fix:** narrow the
   clause to what the default actually buys ("no trace is written into this repository") and let the
   honesty note keep the embedding-cache statement it already makes.

6. **Note — the two ranking tools keep `idempotentHint: True` while every call now mints a new
   artifact.** `READ_ONLY` (`mcp/server.py:191`) is applied unchanged to `match_roles`/`match_bench`,
   which now write a fresh `secrets.token_hex(8)` trace file per call (`:496-518`). The honesty note
   at `:180-190` was carefully rewritten to defend `readOnlyHint` against the trace and says nothing
   about idempotence, which under the protocol's own wording ("repeated calls have no additional
   effect") is the hint the trace actually strains. **Fix:** one clause in that note, or drop
   `idempotentHint` for the two ranking tools.

7. **Note — `deploy.md:361-362` still justifies running as root with "keeps the ledger writable".**
   There is no ledger on the volume any more. The true reason is now `/data/rankings` and the
   embedding caches, which is a smaller claim and worth making accurately in the one file an operator
   reads for the machine's shape.

8. **Note — `record.py`'s refusal offers a served caller a flag it cannot use.** When a trace row's
   id has left the corpus between ranking and judging, `_shaped_row` (`mcp/server.py:667-698`)
   surfaces `record.py`'s `UnknownRecordId` verbatim, whose tail reads "check the id, or record this
   pair with `--unlisted` to write the human's side only" (`record.py:288-290`). `_trace_row`'s own
   docstring (`:621-625`) and `tool-contract.md:82-85` both state — correctly — that `unlisted` is
   not reachable from here. The rendered script is rightly untouched (a non-goal); the fix is one
   clause in `tool-contract.md`'s refusal cell saying the flag named in that message is a CLI-only
   remedy.

9. **Note — `fly.toml` is edited outside the declared footprint.** Issue #61's `footprint.writes`
   and the handoff's widening ("`Dockerfile` and `deploy.md` (step 4); nothing else writes them now")
   do not include it. The edit is *necessary* and the diff explains why in the file itself
   (`fly.toml:53-54`: `[env]` overrides the image's `ENV` at run time, so leaving the variable there
   would have kept the volume's ledger wired no matter what the `Dockerfile` said) — leaving it out
   would have made the change untrue on the deployed machine. Recorded so the widening is declared in
   the PR body rather than discovered in the diff.

### Held and honoured

The ruling's surface clause is implemented as written, and the four does-NOT-count lines all hold.
The machine's side of a judgment comes out of the trace via `rendered.machine_snapshot(row,
ranked_from, model)` (`mcp/server.py:728-730`) — there is no re-rank inside `make_judgment`, and no
`--snapshot` call survives. `unlisted` is not a parameter, is never passed to `record.py`, and
`_trace_row:621-625` gives the structural reason rather than a rule: a row in a trace always has a
machine side, so the escape has nothing to escape from. No flag keeps `record_judgment` reachable —
the tool is gone from the module, not gated. No rendered script under
`skills/recruiting-support/scripts/` is touched, and `relock.py` confirms it. The bench and the pool
stay on the volume, with `deploy.md:266-268` saying in one line that where they live is #62's and
the owner's — exactly what the handoff asked for.

`exclude` is removal, not filtering: `_pool_without` (`:387-419`) hands `match.py` a directory that
does not contain the excluded records, so `k` and `ranked_from` count what is left and
`provenance_note` says "still in play after your N exclusion(s)" (`:464-476`). It symlinks rather
than copies, so no résumé is duplicated, and it copies the pool's embedding cache in beside the
stand-in so the remaining records are not re-embedded. An exclusion that matched nothing is a
warning, not silence (`_exclusion_warnings`, `:442-452`) — the "no silent skips" floor applied to
the caller's own argument, which is the failure this feature would otherwise have shipped with.
`_id_of` (`:373-385`) answers with the filename stem for a file that will not parse, so an
unreadable record stays in the pool where `match.py` reports it nonconforming rather than being
dropped by a reader that could not read it.

`sys.dont_write_bytecode = True` (`:54-59`) is the sharpest thing in the diff: the in-process import
of a rendered sibling would otherwise drop a `__pycache__` into a skill directory and turn a served
call into a `skills-lock.json` red on a tree nobody edited. It is set process-wide, before any
import of `match`/`verify`/`coverage`, and the comment says why. `_match_module()` imports a vendored
rendered sibling, not `sift`, so ADR-0004's promotion-time exception (`:204-206`) is intact; `match.py`
carries only module-level constants (`:69-111`), instantiates no model at import, and `server.py`'s
own PEP-723 block already pins `fastembed` and `numpy` in the same ranges, so the wave-5 "LIFESPANS:
none" declaration (`:209-212`) survives the new import.

The honesty floors on the new surface are met where it counts. `INSTRUCTIONS` (`:100-107`) states the
cost the ruling told this repository to state explicitly — carry your judged ids into the next call,
and a row you do not append is a row nobody recorded — and `tool-contract.md:74` puts "whether you
actually appended the row" in the *will never tell you* column, which is the right column.
`make_judgment` returns `ranked_at` off the trace so a judgment made today against a week-old
ranking shows the week (`:736-741`), and the trace itself is dated at write time (`:506`) — C11's
"a cache with no date is worse than no cache", honoured. `_load_trace` (`:520-543`) checks the id
shape before joining it to a path, so a caller-chosen filename is refused as a bad id rather than
opened. The `record.py` scratch-file device is the honest answer to "what would land": it is the CLI
that shapes the row, `--candidates`/`--roles` are passed on every call, and `record.py:275-291`
really does name the side, the id, the directory and the record count, so `_shaped_row`'s and
`tool-contract.md:74`'s claims about that refusal are true. `contract.json`'s `2.0.0` is a correct
major under `tool-contract.md`'s own stated rule, and nothing in the tree reads that key, so the
bump breaks no ranking.

`gaps_report`'s and `pool_stats`'s new prose is honest about what a reader cannot see (rows made and
not yet appended), and `_judgment_tallies` distinguishes "no ledger here" from "nothing judged yet"
rather than reporting a quiet zero. `deployment-audit/SKILL.md:71-80` is right about what the
provenance question becomes — a commit in the practice's repository, where an author and a date
exist — and right that a trace is evidence of *what* was ranked and still not of *who* asked.

### Verdict

**Not yet conformant — two Blocks, and neither is in the mechanism.** The surface the owner ruled
for is built correctly: no re-rank, no `unlisted` from a caller, no flag holding the old tool open,
no rendered script edited, the trace dated and rebuildable, the exclusion cost stated rather than
hidden. Both Blocks are the tree still telling callers the old story. Finding 2 is the load-bearing
one — the first file every agent is told to read still lists `record_judgment`, and the reference it
is sent to next describes that tool's `unlisted` failure mode as live production behaviour, inside a
skill directory this diff re-stamped as verified. Finding 1 is the same defect one layer up: the
audit that is supposed to catch a returning write ships a check that returns "no served write" on
`main`, where the write was. Fix those two and settle findings 3-5's sentences, and this is
conformant.

### Watch-items carried forward

- **W6** — retention on `/data/rankings`. Traces are unpruned, survive redeploys, land in seven days
  of volume snapshots, and each one carries a whole candidate profile. The ruling names `rankings` as
  an allowed derived cache and stops there; how long a copy of résumé prose lives on the egress
  machine is a decision nothing in the record has made. Three files say "a retention window is a
  decision, not a default" and none of them files it.


### Addendum — 2026-09-07, at the final commit `57fd048` (`ticket/61`, rebased onto `origin/main`)

The verdict above was taken at `81aeb55`, before the fixes it asked for. Both Blocks are closed and
the standing verdict at the commit that merges is **conformant**.

- **Block 1 — the audit check that could not fail.** `skills/deployment-audit/SKILL.md` now states
  the invariant as it really is ("no served write to anything a caller owns"; the corpus's own
  derived caches and the ranking trace are the named exceptions) and checks it in **two** greps —
  in-process file handles, and the `_run(...)` / `--ledger` argv paths where every durable write
  this server ever made actually went. It carries the negative control this finding supplied: run
  the argv grep against `8b149c2:mcp/server.py` and it fires on `record --ledger str(_ledger())`
  (`:418`), while the file-handle grep on that same tree comes back clean — three hits, all inside
  `TemporaryDirectory` blocks. Both halves were run as documented before this addendum was written.
- **Block 2 — the served bundle naming the removed tool.** `skills/recruiting-service/SKILL.md:3`'s
  routing `description` and `references/silent-success.md` §1-§3 now name `make_judgment`; §1 keeps
  the 2026-09-04 audit finding as history with a dated line saying #61 closed it, because the row it
  describes is still reachable at the `record.py` CLI where a human chooses it deliberately. The
  `skills/recruiting-service` stamp is re-taken over the corrected content, so the re-attestation is
  honest.
- **Findings 3, 5 and 7 (false sentences) are corrected**, and finding 3's correction is the one
  this addendum's own docs commit finishes: a trace lives as long as the volume does — in
  `mcp/server.py`, in the refusal a caller reads, and in `tool-contract.md`. **Finding 4** is
  answered by saying it once: `deploy.md` and `tool-contract.md` now state that the deployed machine
  reads no ledger, that `.dockerignore:9` means a redeploy cannot supply one, and that the two ways
  to change that are decisions rather than steps. **Findings 6 and 8** are one clause each, taken.
  **Finding 9** (the `fly.toml` widening) is declared in the PR body, with the two skill files this
  addendum's Block 2 fix also put outside the declared footprint.
- **W6 stands, unfired and unfiled by this lane** — retention on `/data/rankings` is in the PR body
  for the orchestrator, per the standing rule that a lane files nothing.

---

## 2026-09-08 — `ticket/62` @ 9e5bda4 vs `origin/main`

"#62: reload_inputs and the state-contract manifest; the target contract's rows move" (three
commits: `556d6e3` content, `54c4238` the lock re-stamp, `9e5bda4` the manifest shape check).

### Decisions read in full

The owner's state-ownership ruling of 2026-09-07, verbatim on #13 (the served surface owns no
durable state; every served tool read-only or pure compute; add `reload_inputs`; add
`state://contract` with owned / expected-from-agent / derived, descriptive only, no sync protocol,
no push tool; the target contract lives in the manifest) · issue #62 and its handoff comment ·
`docs/architecture/conventions.md` C11 (and C7, C13 where they bear) ·
`~/Documents/fili/sift/docs/adr/0004-a-generated-repository-runs-the-generators-server.md` ·
`~/Documents/fili/sift/sift/mcp/state_contract.py` (read-only reference) ·
`~/Documents/fili/sift/CLAUDE.md` · `deploy.md:240-305`, `fly.toml`, `Dockerfile`, `no-infra.md` ·
`skills/hiring-triggers/references/target-contract.md` at `origin/main` and at HEAD.

Gates run, not re-reported: `python3 tools/relock.py` exits 0 (eleven skills clean, four targets
clean). `tools/render_scripts.py --check` refuses for want of `$SIFT_GENERATOR` and is not this
diff's to satisfy. The deployment audit's two greps were run against HEAD and against
`origin/main:mcp/server.py`: **hit text identical on both halves**, so the diff's claim at
`deployment-audit/SKILL.md:76-80` is true as written.

**AC-1 and AC-2 re-proved independently**, in-memory `fastmcp` client against HEAD, not taken from
the PR body: `state://contract` returns `owned: []`, six `expected_from_agent` blocks, the targets
block's Owned/Cached/Read-never-stored rows, and three `derived` items naming the embedding cache,
the per-call index and the ranking traces (AC-1). Against a scratch ledger on `$RECRUITING_JUDGMENTS`,
appending one row and calling `reload_inputs` gives `judgments` `count 2 -> 3`, a changed digest and
`changed: true` (AC-2). The moved rows are **verbatim**: all three `why` cells are byte-identical to
`origin/main`'s table, and the field lists differ only by `events[].confirmed_by`/`.date`/`.summary`
being written out in full — a qualification, not a drift.

### Findings

1. **Block — `idempotentHint: True` on a tool whose second identical call gives a different answer,
   against this file's own stated standard for that annotation.** `mcp/server.py:2134` gives
   `reload_inputs` the shared `READ_ONLY` annotation (`:219`), which asserts `idempotentHint: True`.
   The tool advances the baseline on every call (`:2178-2182`), so a repeat of the same call reports
   `changed: false` where the first reported `changed: true` — and the evidence is gone, because
   nothing keeps the older snapshot. Measured: three calls, the second `['judgments']`, the third
   `[]`, no disk change between them. `mcp/server.py:204-218` already ruled on this annotation for
   the ranking trace and set the standard — *"kept true-to-the-answer, and the strain written down
   here rather than left for a reader to find"* — where the strain was only in the cache behind the
   answer. Here it **is** the answer, and nothing is written down. A client that retries an
   idempotent-hinted call, which is what the hint exists to license, destroys the one report it
   asked for. **Fix (preferred):** stop advancing the baseline — take it once at start-up and leave
   it, so `changed` means "since this process started", which is stable, repeat-safe, and is the
   question a seeding operator actually has. **Fix (minimum):** annotate
   `READ_ONLY | {"idempotentHint": False}` and add the strain to the block at `:204-218`.

2. **Block — four documents state that this server holds nothing across calls; one of them is
   written by this diff and served over the wire, and this diff is what makes them false.**
   `mcp/server.py:1908-1909` adds `_SNAPSHOTS` / `_SNAPSHOT_AT`, module-level mutable state that
   persists between calls and is written by a served tool. Standing against it:
   `mcp/state_contract.json:218` (**new in this diff, and served as `state://contract`**) — "This
   server holds nothing across calls by design"; `mcp/server.py:237-240` ("LIFESPANS: none … this
   server holds nothing across calls by design"), a block this diff edits two bullets below;
   `skills/recruiting-service/references/tool-contract.md:22` and `:213-214`; and
   `skills/deployment-audit/SKILL.md:110-111`, whose "no composed lifespans (nothing on this server
   holds state across calls)" **is re-stamped with "#62" in this diff while the claim it carries
   goes false**. The owner's ruling is about *durable* state and an in-memory table is not durable,
   so the ruling itself is not broken — the honesty floor is. This is the shape of #61's own Block 1
   one layer over: the audit skill that exists to check the property now points an auditor at an
   invariant the audited code no longer satisfies, with nothing telling the auditor what to
   conclude on finding `_SNAPSHOTS`. **Fix:** one qualifying clause in each of the five sites
   ("holds no model, no connection and no caller state across calls; `reload_inputs` keeps one
   in-memory snapshot table, not durable, lost on every restart"), and one line in the audit skill
   saying that table is expected. Finding 1's preferred fix shrinks this to "written once at import,
   never by a served call", which is far easier to state truthfully.

3. **Concern — two served docstrings say the deployed machine carries no bench; the runbook seeds
   one.** `mcp/server.py:2056-2057` ("a deployed machine legitimately carries no bench and no ledger
   (`.dockerignore` keeps both out of the image …)") and `:2152-2153` ("a deployed machine carries
   no bench and no judgments ledger by design"). `.dockerignore` keeps `profiles/` out of the
   **image**; `Dockerfile:38` and `fly.toml:63` point `RECRUITING_BENCH_DIR` at `/data/profiles`, and
   `deploy.md:241` sftp-puts every profile onto the volume as a numbered step. So on any seeded
   deployment the bench is present, and an agent told otherwise will read a `present: true` bench row
   as an anomaly. `deployment-audit/SKILL.md:82-88` gets this right ("out of the image"). The ledger
   half is correct (`deploy.md:255-262`). **Fix:** name the image, not the machine, and split the
   two cases — the bench is seeded onto the volume, the ledger is not seeded at all.

4. **Concern — the baseline's lifetime is undisclosed exactly where the tool's headline use depends
   on it.** `mcp/server.py:2140-2148` sells the tool as "the answer to 'I committed a judgment an
   hour ago; is this server seeing it?'" and "what no other tool gives you is the BEFORE". The
   BEFORE dies with the process, and `fly.toml:91-93` is `auto_stop_machines = "stop"`,
   `min_machines_running = 0` — the machine sleeps when idle and re-takes the baseline off the
   current disk on every wake, and a redeploy does the same. So for the question in the docstring the
   answer is almost always `changed: false` against a baseline seconds old. The payload does carry
   `compared_against` and the no-change note names the timestamp, which is the honest half and is why
   this is not a Block. The live case that does work is the one nobody wrote down: an `fly ssh sftp`
   seed of `/data/pool` or `/data/profiles` mid-session (`deploy.md:240-247`). **Fix:** one line in
   the docstring and in `tool-contract.md`'s new row — read `compared_against` first; a baseline
   seconds old says nothing about an hour ago; the seed-landed check is what this is good for.

5. **Concern — `mcp/state_contract.json` is a dated cache of a shape it does not own, and it carries
   no date.** ADR-0004's stated class is exactly this: *"two implementations of one protocol produce
   agreement until the day they do not, and nothing in either repository is positioned to notice."*
   The hand-wired exception is intact (no runtime `sift` import; `_checker()` at `:1912` reaches this
   repository's own `tools/check_targets.py`, `sys.dont_write_bytecode` covers the `__pycache__`
   hazard), so the second implementation is *permitted* — but `_readme` (`:8-11`) presents the mirror
   as current ("It mirrors the shape `sift/mcp/state_contract.py` publishes") with no date and no
   generator version. That is C11's own rule broken by the file that publishes C11's rows: a cache
   with no date reads as live. The coupling crosses repositories, so C7's first two outs (generate
   it, check it) are unavailable and the third is the one on offer. **Recorded here as accepted, with
   the blast radius named: if `build_manifest` adds, renames or retypes a top-level key, an
   `expected_from_agent` key or a `FieldRules` key, this practice serves a manifest that no longer
   has the shape its own `_readme` claims, and nothing in either tree reds.** **Fix:** date the
   mirror in `_readme` — "as `sift/mcp/state_contract.py` stood at dmg-sift #623, read 2026-09-08".

6. **Concern — the manifest's account of its own divergence is wrong, in the served artifact.**
   `mcp/state_contract.json:11-16` says "**Two** keys inside `fields` go past the generator's
   FieldRules … `read_never_stored` and `why`". There are **three**: every block also carries `rule`
   (checked on all six). And the file adds a fourth **top-level** key, `_readme` itself, which
   `build_manifest` does not emit and which the paragraph does not mention — so the claim two lines
   later, that "a reader written against the generator's manifest reads this one correctly and simply
   sees less", is the one sentence a strict reader could falsify first. This is the passage a
   consumer relies on to know what it may assume. **Fix:** say three, name `rule`, name the
   top-level key. (Separately: `_readme` is not the repository's declared comment-key form — C4's
   `$`-prefixed keys, stripped in the declaration reader — and it is not stripped before serving.)

7. **Concern — a shape retyped where the file that states it was already cited, and the retype is
   wrong.** `mcp/state_contract.json:35`'s `id_rule` restates the slug derivation in prose —
   "lowercase `company`, drop one trailing legal suffix, join with hyphens" — and omits the
   punctuation strip that makes it work. `tools/check_targets.py:135-140` strips `[.,]` **before**
   matching, and `LEGAL_SUFFIXES` holds `inc`, not `inc.`; without the strip, "Medici Brands, Inc."
   yields `medici-brands,` where the practice's own committed record is `medici-brands.json`. This is
   the ticket's does-NOT-count line ("a manifest entry retyped where a file already states the
   shape — it should cite it"), and the entry already carries the citation, so the retype is pure
   surplus. Blast radius is bounded: `check_targets.py:194` compares `id` against `slugify(company)`
   and reds, so the cost is a wasted round trip, not a bad record. **Fix:** delete the derivation,
   keep the citation, and point at `tools/check_targets.py`'s `slugify` as the mechanical half.

8. **Note — the C11 rows left a staleness window and landed in a file no window covers.** They lived
   in `skills/hiring-triggers`, stamped at 14 days in `skills-lock.json`; `mcp/state_contract.json`
   is outside `skills/`, so `tools/relock.py` will never call these rows stale again. The move is the
   owner's ruling and is not in question — the dropped window is a consequence nothing in the diff
   records. Cheapest guard that already exists: `deployment-audit/SKILL.md`'s new step 5 reads the
   resource live, so an audit is now the thing that would notice.

9. **Note — one ungrammatical clause, in three served places.** "which of its fields are the only
   copy of something **against which** are a dated cache" — `mcp/server.py:106` (the `INSTRUCTIONS`
   block, the first text a cold agent reads), `:2107-2108` (the resource docstring), and the same
   construction in `tool-contract.md:97-98`. Reads as a broken sentence at the exact point the
   owned/cached distinction is being taught. **Fix:** "and which are a dated cache".

10. **Note — `_ENV_RESOLVERS` (`mcp/server.py:1897-1902`) is a hand-kept list guarded in one
    direction only.** A resolver naming a block the manifest does not declare refuses by name
    (`:2004-2010`), which is the right half. The unguarded half: a future reader that resolves its
    own path from a new environment variable and is not added to this table would leave
    `reload_inputs` reporting `ROOT / <declared path>` — "a report about a different file than the
    reader reads", which the diff's own comment at `:1898` calls worse than no report. Complete
    today (all four env-resolving input readers are in the table; `_rankings_dir` and `_contract` are
    not declared inputs). Noted so the next env var is added in two places.

### Held and honoured

The ruling is implemented where it counts, and the two hardest parts of it are implemented well.
`owned` is not merely empty — `_load_manifest` (`9e5bda4`, `mcp/server.py:1972-1977`) **refuses a
non-empty `owned` by name, citing the ruling**, so the ruling's central clause has a mechanical
enforcement rather than a promise. Nothing in the diff pushes, syncs, fetches from git, or writes
outside the trace directory: both audit greps come back identical to `origin/main`, and the
"descriptive only, no sync protocol, no push tool" clause is stated in the resource docstring
(`:2111-2114`), in `tool-contract.md:110-112`, and as a new row in the *will never tell you* list
(`tool-contract.md:198-201`) — the right column.

`reload_inputs`' input list is **derived from the served manifest rather than kept beside it**
(`_declared_inputs`, `:1987-2016`), which is C10's shape applied to the one place this feature could
have grown a second hand-kept list, and the pool's absence from `expected_from_agent` is argued from
the generator's own `Surfaces` having no `pool` block rather than patched over with a seventh entry.
The resource is scanned through `check_targets.EMAIL_RE`/`PHONE_RE` before it is served and **refuses
by JSON path without repeating the value** (`:1934-1955`) — the right call for a refusal that goes
out over the wire, and the reason the second walk exists is stated where the walk is. A missing path
is `present: false` and a present-but-unreadable path carries `error` with null counts (`:2053-2070`):
"no silent skips", correctly applied to both halves.

The stale-paragraph correction the re-pass on #81 asked for is done properly rather than patched:
`target-contract.md:222-232` names the defect (the trigger could only fire upward), restates it as an
equality on a count of zero, and hands the actual enforcement to the two greps in the audit skill
rather than to its own sentence — a prose trigger replaced by a mechanical one, which is the shape
C7 asks for. `target-contract.md` keeps its C11 paragraph and its ten citations resolve; the two
line-range citations that had to move (`mcp/server.py:251`, `tool-contract.md:224`) were re-pointed
to `:214-232` and land on the right paragraph. The two senses of "declare" are separated in three
places, and the `targets` entry's own `schema.note` carries the fence that matters ("no served tool
does") **inside the served artifact**, so an agent holding only the wire is not left with the
ambiguity. `contract.json` 2.1.0 is a correct minor under `tool-contract.md`'s own stated rule, the
tool count (14) and resource count (23 = 22 skill resources + `state://contract`) check out live,
and no rendered script under `skills/*/scripts/` is touched.

### Verdict

**Not yet conformant — two Blocks, neither of them in what the ruling asked for.** The ruling's
surface is built as written and the manifest is the honest artifact it was supposed to be: `owned`
empty and mechanically refused otherwise, the target contract's rows moved verbatim, descriptive
only, nothing pushed and nothing written. Both Blocks are the same organ failing: the cross-call
snapshot table that makes `before` possible is annotated as idempotent when a repeat call destroys
the answer (finding 1), and is contradicted by four standing statements that this server holds
nothing across calls — one of them written by this diff and served, one of them re-stamped with #62
while going false (finding 2). Freezing the baseline at start-up closes most of both. Findings 3-7
are sentences that are wrong about the machine, the mirror, or themselves; each is one line.

### Watch-items carried forward

- **W6** (from `ticket/61`) — retention on `/data/rankings`. Still unfiled. This diff's `derived`
  row (`mcp/state_contract.json:220-222`) now says out loud that a `match_roles` trace holds a whole
  candidate profile and that deleting the directory is safe, which is more than the tree said
  before, and still not a retention decision.
- **W10 (new)** — the cross-repository manifest mirror, per finding 5. `mcp/state_contract.json` is
  a second implementation of `sift.mcp.state_contract.build_manifest`'s output shape with no
  detector on either side. Accepted with the blast radius named above; fires the day the generator's
  manifest changes shape.

### Addendum — 2026-09-08, at the final commit `0d5af7e` (`ticket/62`, rebased onto `origin/main`)

The verdict above was taken at `9e5bda4`, before the fixes it asked for. **Both Blocks are closed by
one change and the standing verdict at the commit that merges is conformant.**

- **Block 1 (`idempotentHint` on a tool whose repeat call changed its own answer) and Block 2 (four
  documents saying this server holds nothing across calls) had one cause, and it is deleted.**
  `_SNAPSHOTS` / `_SNAPSHOT_LOCK` / `_SNAPSHOT_AT` / `_startup_snapshot` are gone. `reload_inputs`
  now takes `since` — the `snapshot` object a previous call returned — and computes `before` /
  `after` / `changed` against what the caller handed it. The architecture review reached the same
  Block independently and named the seam: this file already established it for `exclude` and
  `trace_id`, and the ruling itself priced carrying your own session state as acceptable. So the
  annotation is honest (two identical calls now return byte-identical answers, shown in the PR
  body), and the four standing statements are **true again** rather than carrying a qualifying
  clause each — which is the better close, since a clause per site is four more sentences to keep
  honest. AC-2 survives the change: a row appended to `judgments.jsonl` still reports
  `count 2 → 3` and `changed: true`, now against a baseline the caller chose.
- **Finding 1 (the proof could not see the third call) is answered by the same change.** The
  evidence now runs the same `since` twice on both sides of the append, so the retry case the old
  proof structurally could not reach is the case the new tool cannot get wrong.
- **Concern 3 (the bench on a deployed machine)** — corrected in both docstrings: `.dockerignore`
  keeps `profiles/` out of the **image**, but `Dockerfile`/`fly.toml` point `RECRUITING_BENCH_DIR`
  at `/data/profiles` and `deploy.md` seeds it, so an absent bench means the seed has not been run,
  where an absent ledger is the settled state.
- **Concern 4 (the baseline's undisclosed lifetime)** — dissolved rather than documented: there is
  no server-side baseline to have a lifetime.
- **Concern 5 (an undated mirror)** — `_readme` now dates the mirror (read 2026-09-08 at dmg-sift
  PR #642), says plainly that it is a C11 cache of a shape it does not own, and states that nothing
  walks or re-verifies it because the file lives under `mcp/` rather than `skills/`.
- **Concern 6 (a wrong account of its own divergence)** — corrected and completed: three `fields`
  keys past `FieldRules`, not two (`read_never_stored`, `why`, `rule`), plus `_readme` itself, plus
  the one neither review's first pass had priced — `schema` diverges by **type**, list vs dict,
  from what the generator emits for `sourcing` and `judgments`.
- **Concern 7 (a shape retyped where the citation was already there, and retyped wrong)** — the
  `id_rule` is now a citation to `target-contract.md`'s rule and `check_targets.slugify`. The
  finding is exact and was verified: the retype would have produced `medici-brands,` for
  "Medici Brands, Inc." against the committed `medici-brands.json`.
- **Note 9 (the ungrammatical clause)** taken in all three served places, `INSTRUCTIONS` included.
  **Note 10 / architecture finding 5 (`_ENV_RESOLVERS` guarded one way)** — the docstring claimed a
  two-directional refusal it did not have; it now says what is true, that one direction is
  *eliminated by derivation* and only the other needs a check, and `tool-contract.md`'s published
  refusal list is corrected to match (it had listed an impossible refusal and omitted two real ones
  that arrived in `9e5bda4`).
- **Note 8 (the rows left the lock's staleness window)** stands, unfired and unfiled by this lane —
  it is in the PR body for the orchestrator, per the standing rule that a lane files nothing.
  `_readme` states the gap in the file itself so it is at least visible from the artifact.

---

**Addendum 2, 2026-09-08 (`871aa1a`).** The theseus re-pass on PR #96 found that the contact scan sat at one of the manifest's **two** publishers — `state_contract` scanned, `_declared_inputs` did not, so a contact planted in a `label` was refused by the resource and returned on every `reload_inputs` row. Reproduced, then closed by moving the scan into `_load_manifest`, which both readers go through; both now refuse by JSON path with the value withheld. Standing verdict at `871aa1a`: conformant.

---

## 2026-09-08 — `ticket/27` @ 45e9ee8 vs `origin/main` (e77f708)

"#27: the §11 acceptance run — three fixture profiles, one live event, seven conditions"

A run record, not a code change: no script, skill, server or connector is touched. What is under
review is whether the records it wrote conform and whether the report's claims survive their own
artifacts.

### Decisions read in full

`skills/hiring-triggers/references/target-contract.md` (the whole record, `confirmed_by`, `decays`,
`implied_seats`, `postings_seen`, `warmth`, the C11 pointer) · `references/source-rules.md` (the
`growth_round`, `exec_departure` and `agency_posting` rows, the entity rule, the drop classes, the
Apollo correction) · `skills/recruiting-support/references/jd-input-contract.md` (the `poster`
table, the agency rule, `requirements`, the liveness fields) · `references/categories.md` ·
`skills/posted-demand/references/agency-domains.md` (the nine-key row and its arithmetic) ·
`skills/hiring-triggers/SKILL.md` (honesty rules, "After the run — the report", points 1-8) ·
`skills/posted-demand/SKILL.md` · `skills/so-what/SKILL.md` (the fence, the honesty rules, the
report) · `skills/coverage/SKILL.md` · `skills/search-init/SKILL.md` ·
`mcp/state_contract.json`'s `targets` block (the C11 rows, `:73-105`) · the owner's rulings of
2026-09-07 (the served surface owns no durable state) and 2026-09-08 (#95, Apollo is the consuming
agent's part) · issue #27's does-NOT-count list and the handoff's.

Gates run, not re-reported: `python3 tools/check_targets.py` — all six targets clean;
`python3 tools/relock.py` — eleven skills and six targets clean; `python3 tools/render_scripts.py`
bare — no rendered script has drifted. `check_planted.py` reproduces (the planted target is clean
against the same checker). The `make_judgment` response in `07a` and the appended
`judgments.jsonl` row are byte-identical objects — checked, not taken on the report's word.

### Findings

1. **Block — the planted target fills `confirmed_by` with the event's own URL, which is the one
   thing `target-contract.md:96-98` forbids by name.**
   `field-reports/2026-09-08-v2-acceptance/planted-agency-diversion/targets/northwind-health-systems.json:15-18`
   sets `confirmed_by.url` to the string already at `:13` — the same posting the event cites. The
   contract: "Never delete it and never fill the field with the same press item the event already
   cites: a wire release confirming a wire release confirms nothing." The note argues the
   `agency_posting` row (`source-rules.md:32`) states "None needed: the posting *is* the evidence",
   which is true and is an argument for **`null`**, not for a self-citation. The consequence is
   mechanical and is the disguised form of the fence: `skills/so-what/scripts/pairs.py:227`
   computes `confirmed=bool(by)` and `:394` prints `may cite: … — confirmed at <url>`, so this
   record renders as a confirmed target citing itself as its own confirmation. It sits in the
   artifacts directory today, so nothing live is affected — but this file is the worked example the
   next `agency_posting` writer copies into `targets/`, where the fence is the only thing standing
   between an unconfirmed company and a card. **Fix:** `confirmed_by: null` with the row's "none
   needed" reason in `evidence`. The real question it uncovered — whether `so-what`'s fence should
   exclude an `agency_posting` target at all, when its row states no confirmation move — is a **new
   decision neither document foresaw**; it belongs in `target-contract.md`'s `confirmed_by`
   paragraph or the fence section of `so-what/SKILL.md`, not in a record.

2. **Block — `warmth` is stored on both new targets, and the manifest declares it read-never-stored.**
   `targets/brightplan.json:75` and `targets/brainchild-bio.json:35` (and the planted target at
   `:47`) carry `"warmth": "cannot_check"`. `mcp/state_contract.json:98-99` puts `warmth` in the
   `targets` block's `read_never_stored` list, and `:278` says it verbatim from the other side:
   "read from here at render time and **never stored on a target**".
   `target-contract.md:191-195` is the same rule with the reason ("It appears in the example above
   because a rendered card carries it, not because a writer fills it"). This is the first target in
   the repository to store it — the 2026-09-07 entry above recorded "`warmth` absent from all three
   records" under *Held and honoured*, and `tools/check_targets.py` has no check for it, which is
   why the gate says clean. Latent today (`pairs.py:311` reads `relationships.jsonl` and ignores the
   key), and that is exactly how a stored reading survives to the day someone reads it: a stored
   `cannot_check` is a claim ("nobody has said") with no `retrieved` discipline over it, since
   read-never-stored fields are outside C11's cached half. **Fix:** delete the key from all three
   records.

3. **Concern — the rule that decided both confirmations is written into two records and not into
   `source-rules.md`.** The `growth_round` row (`source-rules.md:20`) names "the company's own
   newsroom, **or** a Form D on EDGAR. Not a second wire copy of the same release." This run refused
   a company's own newsroom **because its text is the wire item verbatim** — at
   `targets/brightplan.json:84` and, decisively, at `targets/brainchild-bio.json:44`, where it is
   the reason a target is fenced out of `so-what` entirely. The reading is right (the PRN item is
   bylined SOURCE BrightPlan, so the newsroom page is the same statement on a second URL, and
   `target-contract.md:98` refuses that), and it is stricter than the row's own words. That is a
   refinement of a confirmation move, applied twice in one run, and `source-rules.md` is the file
   whose whole purpose is that such judgments are argued in one place rather than re-derived per
   record — the precedent is its own dated drop-class section, carried back from the 2026-09-07 run.
   A reader holding only the row would confirm BrainChild Bio tomorrow off the same PDF this run
   rejected. **Fix:** one dated clause in the row's confirmation cell — a company-controlled surface
   whose content is the wire item verbatim is not a second surface — or an explicit decision not to
   have one, per the same file's own convention.

4. **Concern — `targets/brainchild-bio.json` drops the `over_market_executive` hand-off silently,
   and an artifact says it did not.** `:26` writes `over_market_executive: []` and `:34` writes
   `buyers: []`. `target-contract.md:118-122` is explicit that where the row states a buyer instead
   of a seat, the empty list means "no seat at this company", "a reader that builds a card from
   `implied_seats[category]` alone would silently drop it, so the hand-off is stated in
   `buyers[].why`" — and with `buyers` empty there is nowhere the hand-off is stated. The record's
   four `evidence` notes never mention buyers. `03-hiring-triggers.md:145` nonetheless reports
   "`over_market_executive` `[]`, `buyers` empty and named as a research task": the naming did not
   happen. The lead investor is undisclosed, which is a real and honest reason — so write it.
   **Fix:** an `evidence` note saying the row seeds a sponsor buyer, the release does not name one,
   and the hand-off is therefore a research task; or correct the artifact's sentence. This is the
   same shape finding 2 of the `ticket/19` entry flagged: an empty cell that silently removes a
   motion.

5. **Concern — `posting_id` is a careers-page URL slug, and the contract says it is the board API's
   own id.** `targets/brightplan.json:47-66` records three postings whose `posting_id` values are
   `senior-applied-ai-engineer-python-llm-applications` and siblings;
   `target-contract.md:188` defines the field as "the board API's own id — the locator
   `check_posting_still_open` takes". The limit is stated twice, in the record
   (`targets/brightplan.json:92`) and in the artifact (`03-hiring-triggers.md:116-118`), which is
   the honest half and the reason this is not a Block: nothing is fabricated and nothing claims
   API-verifiability. But the case — `board: null`, a self-hosted board, `first_seen` worth keeping —
   is **under-determined by the contract**, and it has now been resolved once, per record, by a
   lane. The same contract already anticipates the situation without deciding it (`board`'s row:
   "postings here will never be verifiable through an API"). **Fix:** one line in the
   `postings_seen` row — when `board` is null, `posting_id` may be the posting's own stable URL
   slug and is not a locator — so the next writer does not decide it again and no reader hands a
   slug to `check_posting_still_open`.

6. **Concern — seven of nine feeds were read and got no `sourcing.jsonl` row, against
   `hiring-triggers/SKILL.md:275`.** That point says "one `sourcing.jsonl` row per feed
   `newswire_fetch` read this run", and defines `returned` as a capture fact ("events this run whose
   `sources` include the feed") which was available for all nine.
   `03-hiring-triggers.md:36-41` states the deviation and argues it well — a row whose `excluded` is
   0 because nothing was read is indistinguishable from one whose `excluded` is 0 because nothing
   was droppable. The argument is good enough to change the rule and not good enough to be applied
   silently by one run: the effect is that `coverage` now reads 38 of ~175 captured wire items for
   this sweep (`05c`'s `[dropped 19/488]` slice), and a feed that goes quiet next month is
   invisible in exactly the ledger built to notice it. The main report does not carry the exception
   at all — `2026-09-08-v2-acceptance.md:168` says "Nine `sourcing.jsonl` rows" beside condition 7's
   "every query a row in `sourcing.jsonl`". **Fix:** write the seven rows, or take the argument to
   `SKILL.md:275` as an amendment and say so in the report's condition-7 row.

7. **Concern — the one new pool record's `requirements` is not the shape the JD contract states.**
   `pool/betterhelp--full-stack-software-engineer.json:24-27` (committed copy:
   `field-reports/2026-09-08-v2-acceptance/pool-record--betterhelp--full-stack-software-engineer.json:24-27`)
   carries two bare strings; `jd-input-contract.md:116-118` defines the field as
   `{"name": …, "field": …, "requires": [...]}` and `posted-demand/SKILL.md` says "requirements
   captured as gates". `04-posted-demand.md:67-71` correctly reports that `validate_record` did not
   check the requirements shape — and the record was then written in a shape no reader can use as a
   gate, under the claim that it was "read against the input contract by eye". Either is fine alone;
   together they are the unchecked field going unread. **Fix:** the gate shape (work authorization
   is a `credentials` gate) or `requirements` omitted, which is honest for a posting that states no
   hard credential.

8. **Note — the contact-shape floor's evidence covers 35 files where the tree it names holds 36.**
   `08-contact-shape-scan.txt:1` and `2026-09-08-v2-acceptance.md:218` both say 35 at this commit;
   the artifacts directory (27) plus `targets/` (6), `pool/` (1) and the two ledgers is 36. One file
   was outside the scan and no one can say which, because no scan command or script is committed —
   the one served claim in the does-NOT-count table that cannot be re-run, in a report whose other
   claims all carry their command. (An uncommitted working-tree edit now reads 36 in all three
   places; the underlying question — which file, by what command — is unchanged.) **Fix:** commit
   the scan the way `check_planted.py` is committed, with its command line in the artifact.

9. **Note — one report sentence is contradicted by its own artifact, in the understating
   direction.** `2026-09-08-v2-acceptance.md:156` says "The likely-contact cell is **pending the
   consumer's toolset** on every card"; `06b-so-what-cards.md:237` says precisely that it reads
   pending on Cards 1 and 3 and on Card 2 reads the `buyers[]` row already on file (Jennifer
   Krusius, `apollo_id` null), which is the 0-credit path `card-shape` intends. The condition-6 mark
   ("MET, one clause vacuous", `:42`) names only the reveal clause; the likely-contact clause is
   met on the buyer-led card and pending the consumer on the other two. **Fix:** one clause, and
   the mark reads "MET, one clause vacuous, one pending on two of three cards".

10. **Note — two canon files the run falsified are left standing.** `coverage.py` **is** rendered
    (`skills/recruiting-support/scripts/coverage.py`) and every ledger row this run wrote went
    through its `record` verb; `skills/coverage/SKILL.md:4` and `:30-33`,
    `skills/posted-demand/references/agency-domains.md:94` and `skills/posted-demand/SKILL.md:166`
    all still say it is not rendered into this repository and instruct a writer to append by hand.
    `07-ledger-and-verify.md:41-43` spots this and files it for the orchestrator, which is the lane
    rule correctly applied — recorded here so the correction is not lost between lanes.

11. **Note — a stale sentence and 108 lines of reformatting inside a run-record commit.**
    `targets/betterhelp.json:133` still reads "graduating it into `pool/` is
    posted-demand's/sourcing-sweep's motion, not performed by this discovery pass" on a record whose
    `postings_seen` row now carries the `pool_id` that graduation wrote. The same file was
    re-indented wholesale in this commit (one-line objects expanded), which is 108 lines of diff
    around two real changes — `pool_id` and `retrieved` — in the one commit whose value is that a
    reader can see exactly what the run touched.

### The five judgments the lane asked to be weighed

1. **BrightPlan's confirmation is correct.** Both halves hold: EDGAR is regulator-controlled, and
   the filing is not a republished copy — it states the offering size, the amount sold and a date of
   first sale the release does not carry, and independently lists Krusius as a Director. Rejecting
   the newsroom is the right reading of `target-contract.md:98`. Correcting the event date to the
   filing's date of first sale, and letting that move `decays` to 2027-03-02, is the decay rule
   applied the way the contract wants (stated, not inferred; recomputed from the event's own date).
   The one thing missing is finding 3: the rule that did the rejecting has no row.
2. **BrainChild Bio is correctly `confirmed_by: null`, and the report is honest about it.** Written,
   kept, fenced by name in `06a-so-what-fence.txt`, named in the report body (`:84-89`) and in the
   does-NOT-count table (`:216`), with the EDGAR negative correctly reported as absence of evidence
   rather than a settled negative (Form D is due up to 15 days after first sale). The rule catching
   this run's own capture is the strongest single piece of evidence in the report. One gap, finding 4.
3. **Writing the planted target inside the artifacts folder is the right call and is labelled
   well.** `planted: true` and a `planted_note` on both files, a README whose first line is that
   nothing in the directory is real, the reason the week produced no genuine agency posting
   (rung 1 is `poster: employer` by construction, rung 2 is the missing Apollo rung),
   `source: planted-fixture` on the ledger row, and the deliberate refusal to append a synthetic
   domain to `agency-domains.md` with that file's own warning quoted as the reason. That last call
   is the sharpest judgment in the run. What the labelling does not fix is finding 1: the record
   inside it is contract-violating, and being synthetic is what makes it a template.
4. **Stating the `posting_id` limit in `evidence` is necessary and not sufficient** — see finding 5.
   It is the honest handling of a case the contract under-determines; the contract is where the
   answer goes.
5. **No condition is marked met without naming its artifact, and the two-column table is the
   report's best decision.** Every row names files that exist and say what the row claims;
   condition 3 is PENDING CONSUMER in both columns rather than simulated; condition 7's third clause
   is reported NOT MET with the `grep -c` that shows why, and the two things that *do* report a
   decay date are named as not being `verify.py` rather than substituted for it. The only marks
   that shade optimistic are the two in findings 6 and 9, both one clause each and both contradicted
   by the run's own artifacts rather than hidden by them.

### Held and honoured

The Apollo ruling, completely. No request from any transport, `buyers[].apollo_id` null with the
ruling cited in the field itself (`targets/brightplan.json:72`), the credit table refusing to read
the balance because reading it is itself a call, AC-2 stated as `0 = 0` against the absence of a
`reveal:` row, and condition 3 left pending rather than simulated — with the free half of the motion
run anyway and its null result reported as a finding. No `fly` command run; the two the owner must
run are written down and marked as not run. `mcpcall.py` speaks only to this checkout's own
`mcp/server.py` over stdio.

The `implied_seats` discipline holds on both targets: every entry is its row's own words, all four
category keys present, `over_market_executive: []` on BrightPlan with the buyer hand-off written
into `buyers[].why` exactly as `target-contract.md:118-122` requires. `decays` arithmetic checks by
hand on both (2026-09-03 + 180d = 2027-03-02; 2026-09-08 + 180d = 2027-03-07). `stack: null` on
BrainChild rather than a stack without evidence; `board: null` recorded as a hunt that ran and
failed, on both. `company_stage: growth` argued down from `hypergrowth` because the second signal
came off the same release. The entity rule applied against a shelf of live near-misses — a lender, a
placement agent, a fund close, a government award — each of which would have produced a plausible
target for a company that is not hiring. `unruled`: none, and said so.

The ledger discipline: nine rows, nine keys, no disposition exceeding `returned`, `excluded` used
for the drop classes exactly as `source-rules.md` defines it and `dead_on_verify` for the failed
confirmation exactly as `hiring-triggers/SKILL.md:275` defines it for this motion. The `make_judgment`
row was returned by the server and appended by this repository — the served surface still writes
nothing (the 2026-09-07 ruling), and the row on disk is the row the tool returned, verified. Three
judgment rows for three acts, no `reveal:` row, no `float:` row, and the absence named as the proof.
`first_seen: 2026-09-07` left untouched on the graduated posting.

And the two disclosures at the top of the report — synthetic fixtures declared as written rather
than elicited, and the deployed half separated into its own column instead of being claimed — are
the report doing the thing the whole practice is built around: not letting a field imply a fact
nobody established.

### Verdict

**Not yet conformant — two Blocks, both of them one line of JSON, in a run record that is otherwise
the most disciplined artifact in this log.** The run's own judgment is sound: the confirmation it
accepted is the right one for the right reason, the confirmation it refused fenced a target out of
`so-what` the same day, the planted diversion is quarantined and labelled better than the brief
asked, and every condition names an artifact that says what it claims. What fails is the two places
where a record asserts something the canon reserves: a `confirmed_by` pointing at its own event,
which makes the one hard fence report a self-citation as confirmation (finding 1), and a stored
`warmth` on both new targets, which is the C11 read-never-stored row contradicted for the first time
in this repository (finding 2). Delete three keys and null a fourth and the Blocks are gone.
Findings 3-6 are the ones worth the orchestrator's attention after that: this run made three
judgments the canon does not carry — a verbatim newsroom is not a confirmation, a slug may stand in
for a board id, a feed read but not understood gets no row — and all three are still living in
records and artifacts rather than in the files that own them.

### Watch-items carried forward

- **W11 (new)** — the fence has no rule for a kind whose row states no confirmation move.
  `agency_posting` is the only such row today (`source-rules.md:32`), and finding 1 is what
  happens when a writer resolves that gap alone. Fires again the first time an agency diversion is
  written to the real `targets/`.
- **W6** — retention on `/data/rankings`, still unfiled; this run added a `match_roles` trace
  (`3c63fc3d0e423418`) to the pile and cites it from a committed artifact.

### Addendum — 2026-09-08, at `b48a420` (`ticket/27`)

The verdict above was taken at `45e9ee8`. **Both Blocks are closed, four of the five other findings
in the lane's footprint are closed, and the standing verdict at `b48a420` is conformant.** Two
corrections to the entry above are mine, not the lane's, and are recorded here rather than edited
into the findings.

- **Block 1 (a planted target confirming itself) is closed.** `confirmed_by` is `null` on
  `field-reports/2026-09-08-v2-acceptance/planted-agency-diversion/planted-target/northwind-health-systems.json`
  (directory renamed from `targets/`, on the architecture review's finding — one fewer path whose
  prefix implies trust). The `evidence[]` note now states three things and settles only two: the
  `agency_posting` row names no confirmation move, pointing the field at the event's own URL would
  have rendered `confirmed at <its own event>` through `pairs.py`'s `confirmed=bool(...)`, and — left
  open in the record, in the PR body for the orchestrator — that this leaves an `agency_posting`
  target unshowable by a fence written for press events. That is the right disposal: the record
  states the consequence and does not decide a contract from inside itself. `check_planted.py` clean.
- **Block 2 (stored `warmth`) is closed.** `grep -rn '"warmth"' targets/ field-reports/` returns
  nothing; all three records dropped the key.
- **Concern 4 is closed and was correctly diagnosed.** `targets/brainchild-bio.json` now carries the
  reason both cells are empty — the round's lead is an undisclosed private family fund, so there is
  no buyer to hang a `buyers[].why` on, and finding it is a research task beside confirming the
  event. The artifact's claim and the record now agree.
- **Concern 6 is closed.** `sourcing.jsonl` is sixteen rows; re-checked by hand — nine keys on every
  row, no disposition exceeding `returned`, `query` carrying each feed's declared kind per
  `hiring-triggers/SKILL.md:275`. The seven added rows read `excluded: 0` and
  `03-hiring-triggers.md` now says what that zero means (nothing dropped because nothing was read),
  which is the distinction the omission was protecting. `05c`'s hiring-triggers slice moves from
  2/488 to 2/625 and the drop-heavy flags stay on the two feeds that were actually read item by
  item; candidate readings are unchanged, correctly, because the added rows carry `scope: []`.
- **Concern 7 is closed.** `pool/betterhelp--full-stack-software-engineer.json` carries one gate in
  `{name, field, requires}` form and an `evidence[]` note saying why the other bullets are not gates
  — experience claims with no value a profile field could hold. That is the contract's shape and the
  right reading of it.
- **Notes 8, 9 and 11 are closed.** `08-contact-shape-scan.py` is committed and re-run here: 37
  files, 0 hits, exit 0, with the command and the exit code now at the top of its output file. The
  report's card-2 sentence names the `buyers[]` row (`:156-159`) and condition 6's mark reads "MET —
  the reveal clause vacuous". `targets/betterhelp.json` is three lines instead of 105 and its stale
  note now records that the graduation ran on 2026-09-08 with `first_seen` untouched.

**Correction 1 — finding 3 above is wrong on its central claim, and the lane's read is right.** The
confirmation conjunction *is* written canon, at `skills/hiring-triggers/SKILL.md:128-133`, and it
names this exact case: "a company newsroom that republishes the funding release verbatim, word for
word, is the company's own domain and still confirms nothing". This run applied a written rule, not
a stricter unwritten one. I read `source-rules.md` and `target-contract.md` in full and only the
honesty-rules and report sections of that `SKILL.md` — the miss is mine. **Downgraded to a Note, and
what survives is narrower and still real:** `source-rules.md` declares itself the file where each
row states "what move confirms it", and the `growth_round` cell (`:20`) carries only "Not a second
wire copy of the same release". The strong form lives in one skill's Step 3; the two other motions
that write `targets/` (`company-discovery`, `candidate-marketing`) read the row. The passage names
its own failure mode — "two operators checking only the domain will read the same newsroom and reach
opposite answers" — which is the argument for the carry-back being a one-line clause in the cell.
Placement, not absence, and not a lane's edit to make.

**Correction 2 — a gate I reported as run did not run.** "`tools/render_scripts.py` bare — no
rendered script has drifted" in the entry above is wrong: the exit code I read was `tail`'s, not the
script's. Run properly it exits 2 with `refused: no sift generator at … — set $SIFT_GENERATOR`. The
tool refuses by name rather than reporting a clean tree it did not inspect, which is the right
behaviour; **the render-drift gate is simply not available in this worktree** and no claim about
script drift should be read out of this review. Nothing in either commit touches
`skills/*/scripts/`, so nothing turns on it here. Gates that did run at `b48a420`:
`tools/check_targets.py` clean on six, `tools/relock.py` exit 0, `check_planted.py` clean,
`08-contact-shape-scan.py` 0 hits in 37 files.

**Concerns 5 and 10 stand, unfixed, and that is the correct call.** Both are edits to `skills/` or
`tools/`, outside this ticket's declared `writes:` footprint, and the lane standing rules forbid doc
reconciliation from a lane. For the orchestrator, unchanged: (5) one line in `target-contract.md`'s
`postings_seen` row for the null-board case, so `posting_id` as a careers-page slug is decided once
rather than per record; (10) three sentences that say `coverage.py` is not rendered when it is —
`skills/coverage/SKILL.md:4` and `:30-33`, `posted-demand/references/agency-domains.md:94`,
`posted-demand/SKILL.md:166`. Finding 3's carry-back joins them as a third one-liner.

**One new Note, created by the architecture Block's fix and priced by neither review.**
`.dockerignore` now excludes `field-reports/`, which is right — the artifacts hold thirty full JD
bodies and a `pool/` record, and `COPY . /app` would have baked them into a published layer. The
consequence: `bindings.json:6,9,35,47` and six served skill references cite `field-reports/…` paths
as the evidence behind their claims (the vendor-credit measurement, the Apollo ruling's own
record), and those citations resolved on the deployed machine before this commit and do not now.
The fix is a sentence, not a re-inclusion: say in `deploy.md` or beside the new `.dockerignore` line
that a `field-reports/` citation is a repository path and never an image path. In the PR body, not
from this lane.

**Residual, one line:** `field-reports/2026-09-08-v2-acceptance/README.md:26` still says
"the nine sourcing rows" where the report and `07-ledger-and-verify.md:45` now say sixteen.

**Standing verdict at `b48a420`: conformant.** The two records that asserted what the canon reserves
now say what is true — a target that cannot confirm itself says so and leaves the question it opens
to the contract, and no target stores a reading the manifest says is read at render time. What the
run did well at `45e9ee8` it still does: a confirmation accepted on a regulator's surface for a
stated reason, a confirmation refused the same day that fenced a target out of `so-what`, a planted
diversion quarantined and labelled past what the brief asked, and seven conditions each naming an
artifact that says what the row claims.

**Addendum 2, 2026-09-08 (`45363a7`).** Both residuals taken and verified: the `.dockerignore`
consequence is stated on the lines under the new exclusion (repository paths, never image paths —
the right home, since `deploy.md` is outside this ticket's footprint), and
`2026-09-08-v2-acceptance/README.md:26` now reads sixteen. **The correction about
`render_scripts.py` changed a diagnosis, and the new one is better than the old one.** Run in the
generator's environment the gate exits 2 naming four drifted scripts — `board.py`, `float.py`,
`match.py`, `verify.py` — against six that match (`07c-render-drift.txt`), and `decays` appears
sixteen times in the generator's own `verify.py` render, cited to the same #509 `target-contract.md`
cites. So `target-contract.md` is right about the tool and wrong about **this copy** of it, and
§11's condition 7 fails on a **stale render, not a missing feature**. Condition 7 stays NOT MET,
correctly, and the report keeps the hedge that matters — whether `--write` closes it is one command
and one re-run of `07b`, not asserted — with the repair left to the PR body because it writes
`skills/*/scripts/`. Verified independently: `git diff origin/main...HEAD -- skills/` is empty, so
all four predate the branch and nothing here hand-edited a generated script. The contact scan now
takes `EMAIL_RE`/`PHONE_RE` from `tools/check_targets.py` through the adapter instead of copying
them — one definition of the floor's patterns rather than two drifting ones — and the scan catching
its own `__pycache__` as a hit is the check behaving as designed. **Standing verdict at `45363a7`:
conformant.**

- **W12 (new)** — four rendered scripts differ from their render on `main` (`verify.py`'s drift is
  not cosmetic: it is the `decays` reader two canon documents cite as present). The gate that finds
  this is unavailable without `$SIFT_GENERATOR` and refuses with exit 2, which reads like a broken
  gate rather than an unrun one — this review misread it that way once. A re-render, and a line in
  the gate's refusal distinguishing "cannot check" from "checked and failed".

**Addendum 3, 2026-09-08 (`c36f2fc`).** The theseus re-pass on PR #100 is right and the withdrawal
is correctly made: `edgar_search`'s `form_d` query did return the confirming filer, the run's
cross-reference matched wire-HEADLINE tokens against filer names and could only have matched a
company named after its own press release, and the correction is written in four places each naming
what it used to say rather than reading as though it were always so. Verified here:
`capture/edgar-form-d-sample-filers.json` carries `"BrightPlan Group, Inc.  (CIK 0001859791) filed a
D (items 06B) on 2026-09-08"`. The confirmation itself never moved — same accession, same facts, and
`targets/brightplan.json`'s `confirmed_by` is unchanged — so what changed is a claim about a tool,
which is the honest thing to correct and the easy thing to have left flattering. Declaring
`.dockerignore` in `footprint.writes` after the fact, in a comment saying it was after the fact, is
the right disposal of a file a review told the lane to touch. **Standing verdict at `c36f2fc`:
conformant.** Two notes, neither blocking, both one clause:

- **The correction cites more than the committed capture carries — the same shape as the error it
  corrects.** `targets/brightplan.json`'s `evidence[2]` and `03-hiring-triggers.md` say the returned
  event carries "this exact accession and this exact URL" and appears in
  `capture/edgar_search-2026-09-08.json`. That file contains no occurrence of "BrightPlan" and no
  accession: its `form_d` entries are call arguments and counts (`"events": 100`), not event bodies.
  The filer list carries the name, CIK, form type and date — `grep -c 0001859791-26-000001` over it
  is **0**, and the index URL is not there either. The conclusion is untouched (the filer line is
  enough to show the tool returned it, and the by-hand search was a detour), but the warrant should
  match what was committed: the capture evidences name/CIK/form/date, and the accession and index
  URL come from the by-hand index and `capture/brightplan-form-d-…fields.json`. One clause.
- **On the BrainChild strengthening: keep it, attribute it correctly, and do not let it lean.** The
  record itself is right and untouched — `targets/brainchild-bio.json` rests on the EDGAR full-text
  search and the company search, both population-complete for a named company, and that is where the
  weight belongs. `03-hiring-triggers.md`'s new third check needs two words of care. First, the
  thing now known to work is a **name search over the committed filer list** (re-run here:
  `grep -ci brainchild` is 0), not the run's own cross-reference — the cross-reference is what
  failed on BrightPlan, and crediting the sample without naming which check read it re-uses the
  broken one's reputation. Second, every sampled day returned **exactly 100, the cap**
  (2026-09-02/03/04/08; the 0 is a Saturday), so each day is truncated by an unknown amount:
  containing one filer shows the sample is not empty of relevant filers, not that absence from it
  means anything. "Worth more than it looks" is the half-step too far. The honest form is that the
  absence was re-checked by name against the committed list rather than by the cross-reference above,
  that the sample is capped and is not an enumeration, and that it therefore adds a little and
  settles nothing — which is what the sentence's own "still absence of evidence" already says.

---

## 2026-09-08 — `cluster/fresh-run` @ fd8ad31 vs `origin/main` (5075169)

One PR closing four tickets — #112 (registration order), #116 (the empty front door), #118 (the
volume holds a clone and `reload_inputs` pulls it), #117 (the acceptance run's working files reset).
Five commits: `6352ec9` #112, `fe1ca49` #116, `aefe5cc` #118, `9d4eb71` #117, `fd8ad31` the lock
re-stamp. Every citation below is to the committed blob at `fd8ad31`, not to the worktree, which
drifted mid-review as the lane landed architecture-review fixes; see the closing note.

### Decisions read in full

The owner's state-ownership ruling of 2026-09-07 (verbatim on #613 / #13) as carried by
`~/Documents/fili/sift/docs/adr/0007-a-generated-repository-carries-its-own-durable-state.md` —
addendum, "What this supersedes, exactly", "What would falsify this" — and its companion amendment
in `~/Documents/fili/sift/docs/adr/0005-a-served-repository-is-public-until-it-says-otherwise.md` ·
`docs/architecture/conventions.md` C1, C2, C5, C7, C9, C10, C11 (with its 2026-09-08 corollary),
C12, C13, C14 · `~/Documents/fili/sift/CLAUDE.md` (standing orders: no silent skips, one finding one
ticket, the pairing rule) · issues #112 #116 #117 #118 and the orchestrator's plan comment on #116
(2026-09-08) · `deploy.md`, `fly.toml`, `Dockerfile`, `.dockerignore`, `.gitignore`,
`mcp/state_contract.json`, `skills/recruiting-service/references/tool-contract.md` at `origin/main`
and at `fd8ad31`.

Gates run, not re-reported: `python3 tools/check_targets.py` exits 0 on the empty directory with the
new named line; `python3 tools/relock.py` exits 0 (eleven skills clean, targets clean);
`08-contact-shape-scan.py` from the repository root scans 30 files, 0 hits, exit 0.
`tools/render_scripts.py` still refuses for want of `$SIFT_GENERATOR` and does not bear —
`git diff origin/main..HEAD -- 'skills/*/scripts/'` is empty. This repository has no CI and no test
suite; those three tools are the whole mechanical tier.

Re-proved independently rather than taken from the PR body, by importing `mcp/server.py`
in-process: the served tool list is 14 in `REGISTRATION_ORDER`'s exact order with `pool_stats`
first; `pool_stats` carries `next` and branches empty/filled; `reload_inputs` reports seven blocks
with `pool` first. Against a bare origin and two clones on disk: AC-1 holds (`pulled: true`,
`commit_before` → `commit_after`, `changed: ["bench"]`, no redeploy) and AC-2 holds (no
`$RECRUITING_REPO_DIR`, not a checkout, diverged branches — each named in `pull_error`,
`pulled: false`, every input still counted and digested). `_register` refuses in both directions on
a doctored tuple. So `deploy.md:538-540`'s rows 14–16 are true as written.

### Findings

1. **Block — a served sentence this diff makes measurably false, in a paragraph that now argues
   against the thing it sits in.** `mcp/server.py:2320` (served as `reload_inputs`' description)
   and `skills/recruiting-service/references/tool-contract.md:145` both end the
   carry-your-own-baseline paragraph with *"two identical calls give two identical answers."*
   Measured against a real origin, same `since`, no other actor between the calls: call 1 returns
   `commit_before: a921323 → commit_after: d7dc077`, call 2 returns `d7dc077 → d7dc077`. The
   answers differ because the first call moved the disk. `mcp/server.py:293-296` concedes exactly
   this (*"the first call of two identical ones may move the clone and the second will not, so
   `commit_after` can differ between them"*) and nothing connects the two.
   **The rest of the paragraph is worse than stale.** `mcp/server.py:2314-2316` gives the reason
   the baseline may not live on the server: *"a baseline held HERE would be one shared object with
   no per-caller identity (this server cannot distinguish two holders of its bearer token), so the
   first agent to call would consume the change and the second would be told nothing moved."* Every
   clause is now true of `/data/repo` itself: one shared tree, no per-caller identity, advanced by
   whichever caller calls `reload_inputs` first. That is `conventions.md`'s C11 corollary
   (2026-09-08, `ticket/62`) **who owns the state** obligation verbatim, and C11's own prescription
   is that it is one sentence at the store. **Fix:** correct the two sentences ("the inputs you
   asked about are re-read either way; the `pull` block is what can differ"), and add one sentence
   at the store (`mcp/state_contract.json`'s `_readme`) saying the clone is shared across callers
   and any caller's `reload_inputs` moves it.

2. **Block — the served enumeration of what the agent owns still says six blocks, and the one it
   omits is the block this change added and made the second act of a fresh run.**
   `mcp/server.py:114-116` — the INSTRUCTIONS a cold client reads before it calls anything — lists
   `targets/, profiles/, sourcing.jsonl, judgments.jsonl, relationships.jsonl, scoping/session.json`
   and no `pool/`. `skills/recruiting-service/references/tool-contract.md:90-92` lists the same six.
   The manifest holds seven (verified live: `pool, targets, bench, sourcing, judgments,
   relationships, scoping_session`), `tool-contract.md:40` in the same file says "the seven blocks",
   and the STARTING FROM EMPTY paragraph three screens above at `mcp/server.py:80-83` lists `pool/`
   as the agent's. Both files are inside #118's declared footprint and both were edited in this
   diff. This is #62's Block 2 one ticket over — a served document made false by the diff that
   serves it. **Fix:** add `pool/` to both lists.

3. **Concern — the clone is a dated cache and only one of its seven readers reports the date.**
   C11's second bullet: a cache *"carries the date it was taken and is never presented as current.
   A cache with no date is worse than no cache, because it reads as live."* Before this change the
   machine's working files moved only on a redeploy, and `/health`'s `sha` answered "what is this
   machine reading". Now they move on any caller's request, and `pool_stats`
   (`mcp/server.py:1094` and the payload above it), `match_roles`, `match_bench`,
   `coverage_report`, `search_plan` and `gaps_report` all answer from the clone with no commit and
   no timestamp; only `reload_inputs`' `pull` block carries one, transiently. The denominator
   sentence the whole of #116 is built on — "the closest of the N on file" — is a reading of a tree
   at an unstated commit. **Fix, one line:** `pool_stats` returns `commit: _head(_repo_root())`
   beside its counts, which makes every denominator dated; plus the sentence from finding 1 at the
   store.

4. **Concern — two restatements of the old egress count survive inside the file whose ticket was
   the egress line, and one of them is served to a caller.** `mcp/server.py:1312-1313`:
   *"deploy.md and fly.toml both promise that the machine holding the résumés talks to three board
   hosts."* `mcp/server.py:1329-1331`, inside the refusal `_contact()` raises to a client:
   *"deploy.md and fly.toml still describe intended egress as three board hosts and name neither
   this variable nor efts.sec.gov, globenewswire.com and prnewswire.com."* Both false now —
   `fly.toml:9-11` and `deploy.md:28-29` say four. `mcp/server.py` is in #118's footprint.
   **Fix:** two words in each. Out of footprint and therefore a ticket rather than an edit:
   `skills/deployment-audit/references/reachable-hosts.md:5` — the served reference that answers
   "what can this machine reach" — still lists three board hosts and no `github.com`.

5. **Concern — "`pool/` is gitignored" survives in three live places, one of them fifteen lines
   from the sentence that corrects it.** `deploy.md:414` ("`pool/` itself is gitignored") sits in
   the seeding section whose opening this same diff rewrote to say *"`pool/` is tracked in git since
   #118"* (`deploy.md:399`). `field-reports/2026-09-08-v2-acceptance/README.md:26` still explains a
   committed artifact by "because `pool/` is gitignored", in the table this diff edited; the new
   paragraph at `:6-12` covers deleted paths but not a reason that went false. `.dockerignore:4-5`
   describes `pool/` as *"already gitignored"* — and the new `.gitignore:6-7` points a reader
   straight at it (*"see the note at the top of that file"*). **Fix:** three clauses.
   The smaller half of the same finding: the seeding fallback's own commands (`deploy.md:405-419`)
   still `sftp put` into `/data/pool` and `/data/profiles`, which `fly.toml:87-88` no longer points
   any reader at. The caveat at `deploy.md:388-393` warns that the per-input variables must be
   repointed, but the commands were left naming the dead paths and the caveat does not say that
   repointing them means editing `fly.toml` and redeploying.

6. **Concern — the file's own headline inventory of what the machine may hold was not reopened.**
   `mcp/server.py:18-19`: *"What this machine may hold is the corpus and derived caches (embeddings,
   index, rankings), all rebuildable; none of it is owned state."* Since this diff the machine also
   holds a git clone at `/data/repo` and a private deploy key at `/data/.ssh` (`fly.toml:100`,
   `deploy.md:305-315`). The clone is rebuildable and the argument for it is made well at
   `mcp/server.py:183-187`; the key is re-materialisable from a Fly secret and `deploy.md:479` says
   so. Neither is in the paragraph that states the ruling, which is the first thing a reader of this
   file meets. **Fix:** one clause.

7. **Concern — a gate that refused loudly on `origin/main` now exits 0 having scanned nothing.**
   `field-reports/2026-09-08-v2-acceptance/08-contact-shape-scan.py:33` made the checker path
   resolve from `__file__`, with a comment at `:30-32` saying a cwd-dependent path *"breaks the
   first time someone runs it from anywhere else"* — but `ROOTS` (`:42-48`) stayed cwd-relative.
   Run from the repository root: 30 files, 0 hits, exit 0. Run from anywhere else: five
   `NOT SCANNED` lines, then *"scanned 0 file(s) … contact-shaped strings found: 0"*, **exit 0**.
   On `origin/main` the same run raised `SystemExit` out of `check_planted.load_checker` ("is <cwd>
   this repository's root?"). The half that was cwd-safe was removed and the half that was not was
   kept, so a check that could not silently pass now can — `CLAUDE.md`'s "a check that runs and
   cannot fail". **Fix:** resolve `ROOTS` from `CHECKER.parent.parent`, or exit 2 when a declared
   root is absent.

8. **Concern — `_register`'s refusal closes the class above its own call site and not below it.**
   Measured: a `@served` function missing from the tuple refuses at import, a tuple entry carrying
   no `@served` refuses at import, a duplicate refuses. But `_register(REGISTRATION_ORDER)` runs at
   `mcp/server.py:2443` and 121 lines follow it, and a `@served` function defined below that line
   gets `__served__`, is never registered, and nothing says so — verified by defining one. There is
   no instance today; the residual is the shape, and it is the shape the docstring at
   `mcp/server.py:2417-2423` claims to have closed. **Fix, one moved line:** call `_register`
   immediately above `if __name__ == "__main__":` (`mcp/server.py:2547`), where nothing can follow
   it. *(Closed in the worktree after this review began — see the closing note.)*

9. **Concern — the version bump contradicts the rule stated six lines above it, and the
   reconciliation is not written.** `skills/recruiting-service/references/tool-contract.md:9-10`:
   *"Bump it minor for an added tool or field, major for anything that changes what an existing one
   does."* `:3-5` records the bump as minor while saying, in the same parenthesis, that
   `reload_inputs` *"now pulls the working-files clone before it reads"* — a change to what an
   existing tool does, plus a change to its served descriptor (`openWorldHint` false → true). Minor
   is nonetheless the answer I would take, on ADR 0005's own precedent (*"The contract version does
   not move: no tool's shape changed"* — a behaviour change with no shape change did not move the
   version at all there, and whether it should was filed rather than taken). But the rule as written
   says otherwise and a cold agent applies the rule as written. **Fix:** one clause in the rule
   sentence distinguishing "changes an existing tool's output shape" (major) from "widens what it
   does behind the same shape" (minor), and say which this is.

10. **Note — raw `git` stderr goes over the wire unscanned, and the Dockerfile invites the one
    remote shape that puts a credential in it.** `mcp/server.py:2230` returns
    `(run.stderr or run.stdout).strip()[:1000]` as `pull_error`. The reasoning at
    `mcp/server.py:2176-2181` is right — git's own sentence beats a re-classification of it — and
    `mcp/server.py:390` already does this for the rendered scripts, so the shape is pre-existing.
    What is new is `Dockerfile:57-59`, which installs `ca-certificates` so *"an HTTPS remote works
    too if an operator prefers one"*: git echoes the remote URL in its failure text, and an HTTPS
    remote carrying a token would land in `pull_error` for any holder of the bearer token. Every
    other string this server publishes off a declaration goes through the contact scan
    (`_load_manifest`). **Fix:** one sentence in `deploy.md`'s fresh-run section that the remote is
    SSH and never an HTTPS URL carrying a token, or strip `://[^@]*@` before returning.

11. **Note — the `_readme`'s new item 4 says a row is unchanged that this diff changed.**
    `mcp/state_contract.json:58` ends *"`derived`'s embedding-cache row still describes the cache
    BESIDE this directory, and is unchanged."* That row's `reason` was rewritten in this same diff.
    The `item` and `rebuild` cells are unchanged and that is what was meant. One word.

12. **Note — the unapplied C11 reading for `pool` is recorded only in the manifest cell that
    declines it.** `mcp/state_contract.json:88-97`'s `why` is the best-argued deferral in this file
    and the call is right (below), but `CLAUDE.md`'s standing order is one finding, one ticket. File
    it, with the `check_posting_still_open` argument the cell already makes.

13. **Note — `demos/stateful-board/README.md:13`** describes its corpus directory as "copied where
    `pool/` is not gitignored", now a distinction without a difference. Out of footprint.

### The four judgments the lane asked to be weighed

- **`readOnlyHint: True` on a tool that runs `git pull`.** The ownership half is sound and not a
  stretch. `--ff-only` means no server-authored byte can enter the tree and none can leave it; the
  origin is the record; `deploy.md:474-482` prices a volume snapshot honestly ("a restore buys back
  a clone at an older commit"). Against ADR 0007's addendum — *"Narrow 'working files' to inputs the
  repository may read when declared; the repository owns no durable state"* — a replica of declared
  inputs is a read, not an ownership, and it is genuinely the third category: re-fetchable by
  cloning again. ADR 0007's falsification condition is not tripped either: it is scoped in its own
  words to *"regressions in this generator's own code"*, and this is the practice's hand-wired
  server, not `sift`. The annotation itself is covered by this file's established standard at
  `mcp/server.py:265-272` (the ranking tools write a cache and a trace and are read-only anyway),
  and `openWorldHint` correctly flips. **What does not survive is the note's stated reason.** It
  argues the hint is about "state the CALLER cares about" and that the clone is not that — but the
  clone is one shared tree behind one shared bearer token, so one caller's `reload_inputs` moves
  what another caller's next `match_roles` ranks. That is findings 1 and 3: a gap in what is said,
  not in what was decided.
- **`rules_declared: false` on the `pool` block.** The honest move, and not an invention:
  `scoping_session` already carries it (`mcp/state_contract.json:346,350-355`) and
  `tool-contract.md:95-96` publishes what it means ("that block has not had the conversation yet,
  which is not the same claim as every field being owned"). The `why` cell earns it by naming the
  case that makes the split genuinely hard — `mandate` and `context` are prose this practice wrote
  and become the only copy the day the posting closes, while `title` and `company` are the posting's
  own words that `check_posting_still_open` re-reads until that same day. Guessing a split there
  would have been a ruling dressed as a manifest row. Finding 12 is the only thing owed.
- **Deferred registration rather than moving definitions.** Conforms. C9 is untouched (one file, one
  script, the manifest and the Dockerfile still name it), C10 is honoured in the shape it asks for —
  `_register` walks `globals()` rather than carrying a second list, and says so — and the refusal
  fires in both directions, measured. The order shipped is the order #112's plan named. The residual
  is finding 8, and it is one moved line.
- **`contract.json` 2.1.0 → 2.2.0 with the reference moved in the same change.** The pairing rule is
  kept and the size is defensible; the rule sentence that contradicts it is finding 9. Two claims in
  the served text did stay false — findings 1 and 2 — and both are in the document the bump moved.

### Held and honoured

- **The does-NOT-count list is clean.** `next` is a list of short strings and not a paragraph
  (verified live); every act names *your own clone* rather than a bare path; `_pull` never raises on
  any of the four failure modes and the re-read always happens (verified on all four); `pool/` is
  tracked rather than "ignored for now"; `profiles/matt-fili.json` and `scoping/session.json` are
  kept; no skill outside `recruiting-service` is touched; no `fly` command was run and no secret
  set, and `deploy.md:287-288` says so on the line.
- **The reasoning that was true and stopped being true is reopened where it lived, not worked
  around.** `POOL_INPUT`'s special case in code became a manifest block, and
  `mcp/server.py:1919-1926` states in full what changed and why the old reason no longer holds;
  `_declared_inputs` carries no special case afterwards. That is the shape C1 and C2 ask for.
- **The falsifying scenario is carried into the runbook rather than left on the ticket.**
  `deploy.md:39-41` and `fly.toml:13-19` both state that if the machine must stay zero-egress this
  design is wrong, and `deploy.md:106-109` refuses to let the four-host list read as a control.
- **`_root_for` is one resolver, and the precedence is argued rather than defended**
  (`mcp/server.py:193-202`); seven blocks verified resolving under the clone with the per-input
  variables unset, and the two the deployment sets still winning.
- **`tools/check_targets.py:285-293` turns an empty pass into a spoken one** rather than an exit
  code that reads identically to "checked six and all clean" in `relock.py`'s output. That is the
  C10 instinct applied to a report rather than to a scope.
- **The reset preserves rather than duplicates.** `field-reports/2026-09-08-v2-acceptance/README.md:6-12`
  is one paragraph naming the reset and the two paths that no longer exist, and the struck row for
  the quarantine says what it held and where the surviving record is.

### Verdict

**Not conformant at `fd8ad31`, on two Blocks, both one-line fixes.** Nothing here misreads the
owner's ruling and nothing here reintroduces owned state: the clone is a replica the origin can
rebuild, `--ff-only` fences the direction, and the change says so in every file a reader meets it
in. What fails is the honesty floor this repository holds itself to. A sentence served to every
client — *"two identical calls give two identical answers"* — is measurably false at
`mcp/server.py:2320` and `tool-contract.md:145`, and the paragraph it closes now argues, clause for
clause, against the shared mutable tree this change put on the machine; and the served list of what
the agent owns still says six blocks at `mcp/server.py:114-116` and `tool-contract.md:90-92` while
the manifest this diff extended says seven, omitting the one the design makes the second act of a
fresh run. Both are this repository's signature defect, and both were reachable by reading the diff
against the file it edits.

**Note on the tree.** `mcp/server.py`, `docs/architecture/conventions.md` and
`docs/architecture/review-log.md` were modified in the worktree while this review ran, as the lane
took the architecture review's findings (`_clone_root`, unreadable counts in `next`, wider `_head`
and `_pull` messages). Finding 8 is closed there; findings 1–7 and 9–13 all still stand in that
tree, re-checked. This verdict is at `fd8ad31` and a fresh addendum is owed at the final commit.

### Watch-items carried forward

- **W17** — the clone is one shared tree behind one shared bearer token, and no read of it is dated.
  Findings 1 and 3 fix the sentence and the stamp; the standing question they leave is whether a
  ranking should record the working-file commit it ranked against, the way it already records a
  `trace_id`. Fires the first time two agents drive this deployment in the same hour.
- **W18** — `pool`'s C11 split is unapplied, and the block whose records become unre-fetchable *all
  at once* (the day `check_posting_still_open` reports the posting closed) is the one case the
  existing owned/cached vocabulary does not obviously fit. Finding 12 files it; the ruling is
  someone's to make on purpose.
- **W19** — `skills/deployment-audit/references/reachable-hosts.md:5` answers "what can this machine
  reach" with three hosts. Out of every footprint in this cluster; it is a ticket, and the next
  change to that skill should take it.
- **W6 (still open)** — retention on `/data/rankings`, now joined by `/data/repo`
  (`deploy.md:558-560` names the second and defers it with its reason).

### Addendum — 2026-09-08, at the final commit `60b343e` (`cluster/fresh-run`)

The verdict above was taken at `fd8ad31`. **Both Blocks are closed, all seven Concerns in the
lane's footprint are closed, and the standing verdict at `60b343e` is conformant.** Two commits did
it — `337b467` (architecture findings) and `ba9bac8` (these), plus `60b343e`'s lock re-stamp. Every
close below is measured at `60b343e`, not read off the commit message.

- **Block 1 is closed, and the fix is better than the one I asked for.** "two identical calls give
  two identical answers" is gone from both `mcp/server.py:2400-2408` and
  `skills/recruiting-service/references/tool-contract.md:154-162`. I asked for the sentence to be
  corrected; both places instead state the sharp version — the first of two identical calls may
  move the clone, *and* the paragraph's own no-per-caller-identity argument is now true of
  `/data/repo` itself, so one caller's `reload_inputs` moves the tree another's `match_roles` is
  about to rank. Both close on the honest ceiling rather than a hedge: *"it is not a lock, there is
  no lock, and a practice that needs one needs a second machine rather than a second argument."*
  `mcp/state_contract.json:15-21`'s new **WHO OWNS THE CLONE** paragraph puts the shared-state fact
  at the store, which is where C11's corollary says it belongs, and not in a docstring.
- **Block 2 is closed.** `pool/` leads the owned-files list at `mcp/server.py:120` and
  `tool-contract.md:98-99`. Verified live: the manifest serves seven blocks and the two prose lists
  now name all seven.
- **Concern 3 is closed, and re-proved.** `pool_stats` returns `commit`
  (`mcp/server.py:1132`), with the paragraph at `:1079-1083` on why a denominator needs a date.
  Measured against a real origin: `commit` reads `7b06f78` before a push, `61ddf7c` after
  `reload_inputs` pulled, matching that call's `commit_after`. The denominator is now traceable to
  a tree.
- **Concerns 4, 5 and 6 are closed.** `_contact()`'s served refusal (`mcp/server.py:1370-1378`) and
  the comment above it (`:1355-1358`) now say four hosts and stop claiming `deploy.md`/`fly.toml` name neither the
  variable nor the three capture destinations — both do (`deploy.md:65`, `fly.toml:30,39`). The
  seeding fallback leads with the warning that a file at `/data/pool` is a file no reader opens and
  its commands target `/data/repo/…` (`deploy.md:403-428`). `grep` for the "gitignored" claim over
  live prose returns nothing but the two review logs and the demo README below. The module
  docstring (`mcp/server.py:18-23`) now names the clone and `/data/.ssh`.
- **Concern 7 is closed and the fix is the right shape.** `ROOTS` resolve from the file
  (`08-contact-shape-scan.py:46-52`) and `main` refuses outright when every root is missing
  (`:100-104`) rather than reporting a clean tree — the two halves, not one. Run from the repository
  root and from an unrelated directory: 30 files, 0 hits, exit 0 both times.
- **Concern 8 is closed.** `_register(REGISTRATION_ORDER)` is now the last statement in the module
  (`mcp/server.py:2643`, with `if __name__` at `:2646`); no `@served` appears below it, verified by
  scan. The docstring at `:2514-2520` and the comment at `:2640-2642` both state why the call site
  bounds the walk.
- **Concern 9 is closed well.** `tool-contract.md:9-17` now tests **what a caller must change**
  rather than what the server does, and names #118 as the case that forced the precision, with the
  old wording quoted and the disagreement stated rather than smoothed over.
- **The credential note is closed, and it was the one exposure rather than a stale sentence.**
  `_said()` (`mcp/server.py:2205`) strips URL userinfo before any git message is published.
  Verified on four synthetic messages including two credentials in one string and an
  `ssh://user@host` — all redacted — and on the scp-style `git@github.com:` remote, correctly left
  alone. End to end with a real `https://bot:<token>@nonexistent.invalid` remote: `pull_error`
  names the host, `pulled: false`, all seven inputs still counted, and the token appears nowhere in
  the payload.
- **AC-1 and AC-2 re-proved at `60b343e`**, not carried over: push → `pulled: true`,
  `commit_before` → `commit_after`, `changed: ["bench"]`; unresolvable host → git's own sentence in
  `pull_error` with the clone's commit named, every input still counted and digested. Tool order,
  count and annotations unchanged (`pool_stats` first, 14 tools, `reload_inputs`
  `readOnlyHint=True openWorldHint=True`). `tools/relock.py` exit 0; `tools/check_targets.py` exit
  0 on the empty directory.

**The two I asked about are correctly not acted on, and neither blocks.**

- **The unapplied-C11 ticket for `pool`** was a Note and stays one. Filing it from a lane would
  break a standing rule to satisfy a Note, and the substantive obligation is already met: the block
  declares `rules_declared: false` with a `why` that names the hard case, and
  `tool-contract.md:102-103` publishes what that flag means. A one-line hand-off in the PR body is
  the right disposal. The PR is not open yet, so that line is still owed rather than done.
- **`demos/stateful-board/README.md:13`** stays a Note. It is out of every footprint in this
  cluster, and the sentence went from false to merely vacuous — the copy it describes still
  happened; only its reason evaporated. It should ride the same PR-body line, not become a second
  ticket.

**Three things the two fix commits introduced, all new since `fd8ad31`, none blocking.**

1. **Concern — a standing convention that is false about the tree in the commit that wrote it, with
   three drifted coordinates.** `docs/architecture/conventions.md:299-300` closes C15 with *"The
   instance conforms to obligation 1 and not to obligation 2."* `337b467` is the commit that
   promoted C15 **and** the commit that moved `_register` to the foot of the file, so the instance
   conformed to obligation 2 at that commit and conforms at `60b343e` — verified: nothing `@served`
   sits below `:2643`. C15's three coordinates are also wrong at HEAD: `mcp/server.py:305` is
   inside the `readOnlyHint` honesty note, `:2398` and `:2416` are docstring lines; the real ones
   are `:323` (`served`), `:2486` (`REGISTRATION_ORDER`), `:2504` (`def _register`). This is
   `CLAUDE.md`'s #340 class — recorded coordinates that have drifted, so the thing described cannot
   be re-verified — landing in the file whose own contract line is that a reader can check a diff
   against it *"without asking the author what was meant"*, and it is the tier every future review
   holds. **Fix:** one sentence and three numbers. It is the architecture reviewer's file, so the
   fix is theirs, not this lane's.
2. **Note — the `_readme` lost a paragraph break.** `mcp/state_contract.json:67-68`: the `""`
   element that separated numbered item 4 from the closing `schema` sentence was consumed by the
   item-4 rewrite, so the two now run together in the first thing a cold agent reads off the wire.
   One `""` element.
3. **Note — `pool_stats`' `commit` collapses three facts into one null and the docstring picks
   one.** `mcp/server.py:1081-1082` says null means *"this server is reading its own tree rather
   than a checkout"*, but `_head`'s own docstring (`:2213-2217`, added in the same pair of commits)
   says None covers three facts — no checkout, no `git`, a `rev-parse` that did not finish — *"and
   the caller's message names all three rather than picking one, because guessing which would be a
   confident sentence about a machine nobody is watching."* `_pull` honours that; `pool_stats` does
   not, so a `git` that timed out on a machine with a real clone reads as "you are reading your own
   tree." **Fix:** one clause pointing at `reload_inputs`' `pull` block as what distinguishes them.

**Standing verdict at `60b343e`: conformant.** The two sentences a client reads before it acts now
say what is true, and the harder half of Block 1 — that the argument for holding the baseline
yourself no longer holds for the tree that baseline is about — is stated at the store, in the
docstring and in the served reference rather than left for a second agent to discover by ranking
against a tree someone else moved. The denominator is dated, the scan cannot pass by not running,
the registration guard covers the file it guards, and the one real exposure the review turned up —
a credential echoed back through `pull_error` — is closed with a redaction proven on the message
git actually emits. What remains is one sentence and three line numbers in the architecture
reviewer's own conventions file, and two Notes for the PR body.

### Addendum 2 — 2026-09-08, at the final commit `0d2ec1f` (`cluster/fresh-run`)

Two commits after `60b343e`: `93e851c` (the two notes from my re-pass) and `0d2ec1f` (two
architecture findings plus the C15 amendment). **Neither Block is reopened, neither commit
introduces a new one, and the standing verdict at `0d2ec1f` is conformant.** Re-verified at this
commit rather than carried: 14 tools, `pool_stats` first, `reload_inputs`
`readOnlyHint=True openWorldHint=True`; AC-1 (`pulled: true`, `0a9da29` → `45ad209`,
`changed: ["bench"]`) and AC-2 (unresolvable host named in `pull_error` with the clone's commit,
all seven inputs still counted); `pool_stats`' `commit` reads `0a9da29` before the pull and
`45ad209` after, matching that call's `commit_after`; a `https://bot:<token>@…` remote leaks
nothing. `tools/relock.py` exit 0, `tools/check_targets.py` exit 0.

- **Both Blocks hold.** The phrase is gone from `mcp/server.py` entirely and survives in
  `tool-contract.md:155` only as the quoted history of what the sentence used to say — the
  correction-in-place form this repository uses everywhere. The sharp version stands at
  `mcp/server.py:2409` and `tool-contract.md:161`, `WHO OWNS THE CLONE` at
  `mcp/state_contract.json:15-21`, and `pool/` still leads both owned-files lists
  (`mcp/server.py:120`, `tool-contract.md:98`).
- **My two notes are closed.** The `""` separating item 4 from the `schema` sentence is back
  (`mcp/state_contract.json:68`). `pool_stats`' `commit` paragraph (`mcp/server.py:1081-1086`) now
  names all three facts a null covers and points at `reload_inputs`' `pull` block as the tool that
  tells them apart, closing with *"A null here is never 'the tree is fine and unnamed'"* — which is
  the stronger form, because it says what the reader must not conclude rather than only what the
  field is.
- **`_pull` reads the clone through `_clone_root` now** (`mcp/server.py:2254`), and the one-reader
  claim is true rather than asserted: `os.environ.get(REPO_DIR_VAR)` appears exactly once in the
  file, at `:184`, with `_repo_root` (`:208`) and `_pull` the two callers the docstring names.
- **The `@served`-below-`_register` window is closed from outside, and I proved the gate reds.**
  `tools/relock.py:132`'s `check_registration_order()` parses `mcp/server.py` with `ast` and
  compares decorator positions against the `_register(...)` call. Run three ways against a scratch
  copy, reading `relock.py`'s own exit code and not a pipe's: a `@served` function injected between
  the call and `if __name__` → **exit 2**, naming the function and the call's line; the same
  function moved above the call and listed → exit 0, "the door is complete"; the `_register` call
  commented out → **exit 2**, `registration: NOT CHECKED — no _register(...) call … has the split
  moved?`. That third case is the one worth naming: it distinguishes *cannot check* from *checked
  and failed* in the message while still failing, which is exactly what **W12** asked of a gate on
  2026-09-08 and is the first thing in this repository to do it.

**On whether the `ast` check belongs in `relock.py`** — the question the orchestrator raised, and
my answer is that it is the one-gate pattern and not a concern-mix, for three reasons that are the
file's own rather than mine:

1. **`relock.py` already declares itself the exception.** `tools/relock.py:234-236` says it in as
   many words — *"this is the one gate the repository has, so it runs the mechanical target
   contract check too (#45's AC-3)"* — and that absorption was reviewed and recorded when it
   happened. A third check on the same stated reasoning is the declared contract being applied, not
   drifting.
2. **A separate `tools/check_registration.py` would be a gate with no door.** There is no CI and no
   test suite in this repository; `relock.py` is the only thing anyone runs. A fourth standalone
   script nothing invokes is this repository's signature defect — working machinery with no way in
   — bought to satisfy a tidiness rule.
3. **It satisfies C10 rather than straining it.** The check is a walk of the whole parse tree, not a
   list of the tools it knows about, and it reds by name on anything the walk finds. `ast` over a
   regex is the right call for the same reason: a decorator is a syntax fact the parser already
   knows.

One thing is owed and it is one sentence: **`relock.py`'s module docstring still describes only the
lock.** Both extra concerns are documented at the call site in `main()` and nowhere a reader meets
first, so the file that has now absorbed two things reads, at the top, as though it does one. Name
the three — lock windows, the target contract, served registration — in the docstring, so the
fourth absorption is a decision taken against a stated list rather than an accretion nobody can see
the shape of. Note, not a Concern.

**One new Concern, and it is the same defect in the same paragraph as the one it fixes.**
`docs/architecture/conventions.md:301` and `:322` — C15's amendment removes the three stale
coordinates (rightly, and with the right reason stated: *"a coordinate in it is stale on the next
commit"*), splits mitigation from closure, and then closes with *"Until that gate exists, the
residual is a recorded watch, never a closed finding"* and *"the closure half has no instance yet."*
**`0d2ec1f` is the commit that ships that instance.** `check_registration_order()` is precisely what
`:297-300` specifies — a gate at the `tools/` tier that parses the module for the marker decorator —
delivered in a narrower and better form than C15 describes: not one gate doing the whole
comparison, but `_register` reconciling both directions at import over everything above it and the
`ast` walk covering the window it structurally cannot see, which between them is the whole file.
So a standing convention has now been false-on-arrival twice, in the same paragraph, the second
time in its own repair.

The structural cause is worth naming because the amendment itself just argued it about line numbers
and did not carry it through: **a conformance-status sentence in a standing-convention file goes
stale exactly the way a coordinate does**, and for the same reason — it describes a tree, and the
tree moves. The fix follows from C15's own new reasoning: leave the rule in `conventions.md` and put
the status in `review-log.md`, where an entry is dated and true of the commit it names. It is the
architecture reviewer's file and the fix is theirs; it blocks nothing here, and no code is wrong.

**Standing verdict at `0d2ec1f`: conformant.** Both Blocks closed and holding, all seven Concerns
closed, both of my re-pass Notes closed, and the two claims the lane had reported closed without
being closed are now closed and proven — the one-reader count is 1, and the registration window is
shut by a gate that reds by name and says when it could not check at all. What remains is one
sentence in `relock.py`'s docstring, one status sentence to move out of `conventions.md`, and two
Notes for the PR body (`demos/stateful-board/README.md:13`, and the unapplied-C11 hand-off for
`pool`). None of the three is this lane's to take and none of them blocks the merge.

**Addendum 3 — 2026-09-08, at `e8e0a0b`.** Two commits after `0d2ec1f`, both confirmed rather than
re-reviewed: `1eab513` widens `check_registration_order` to `ast.AsyncFunctionDef` (measured here
before the fix landed: an `@served async def` below the reconciler printed "the door is complete"
and exited 0; after it, exit 2 naming the function, with a clean tree still exit 0), and `e8e0a0b`
takes the one Note I left — `tools/relock.py`'s docstring now says it runs two checks that are not
the lock, so a green skill set can still exit 2 for a reason the tool's name does not carry.
Neither touches a Block, a served claim, or the ownership reasoning; `relock.py` exits 0 at this
commit. Addendum 2's one new Concern (C15's status sentence) is closed in the architecture
reviewer's own file and its two Notes are dispositioned to the PR body as recorded.
**Standing verdict at `e8e0a0b`: conformant.**

**Addendum 4 — 2026-09-08, at `6674567`, final.** `6e1ab56` is docs-only (this addendum's
predecessor and the architecture reviewer's). `6674567` is a docstring only — verified: the diff
touches nothing but `check_registration_order`'s docstring, and `relock.py` exits 0. It names the
window as the module's top level, records the measurement, and states why it is not widened —
`ast.walk` would red on a `@served` nested inside another function, which never executes at import
and is not a ghost tool — with the honest widening (walk module-level blocks) held for the day
`mcp/server.py` stops defining every tool at top level. That is C10's shape exactly: a deliberate
scope limit as a dated, reasoned entry rather than an absence.
**Standing verdict at `6674567`: conformant.**

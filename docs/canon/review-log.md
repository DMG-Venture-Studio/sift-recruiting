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

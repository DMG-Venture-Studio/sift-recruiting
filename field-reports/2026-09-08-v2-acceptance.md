# The §11 acceptance run — 2026-09-08

Spec §11, run once, with no human in the loop after elicitation. Three fixture profiles, one live
event captured this week from the free wires and confirmed on EDGAR, seven pass conditions.
Every artifact the conditions name is under `2026-09-08-v2-acceptance/`.

**Two things are true of this run before any condition is read, and both change what "pass" can
mean today.**

**One — the fixtures are synthetic by declaration, not elicited by the owner.** §11's own text says
the two synthetic profiles are *"elicited by the owner in one sitting so `elicitation_status:
elicited` is honest"*. That sitting has not happened. The three files under `profiles/fixtures/`
were authored by the #24 working session; each carries `"fixture": true` and an
`elicitation_notes.fixture` line saying so and naming its author, and each `answer_literal` is
**written, not recorded**. So `elicitation_status: elicited` is honest about the *record* and not
about a person, and this report says so rather than letting the field imply an interview.

**Two — this is the local half.** §11 says *"against the deployed practice"*. The deployed machine
(`sift-recruiting.fly.dev`) runs the pre-ruling image and holds no fixture profiles: `.dockerignore`
keeps `profiles/` out of the image, and the volume is seeded by hand. Redeploying and seeding are
the owner's actions, not a lane's — this brief forbids a deploy and forbids a `fly` command. So the
table below carries **two columns per condition**: *local*, run today from this checkout over stdio
against the same `mcp/server.py`, the same rendered scripts and the same files; and *deployed*,
pending the two owner commands at the end of this report.

**Constraints held for the whole run, and the evidence is the absence of a call.** Zero vendor
credits, because **no Apollo request of any kind was made from any transport** — the owner's ruling
of 2026-09-08 (#95) makes Apollo the consuming agent's toolset part, and that part is not built.
Nothing revealed, nothing enrolled, nothing sent. No `fly` command. No deploy.

---

## The seven conditions

| # | condition | local | deployed | artifact |
|---|---|---|---|---|
| 1 | `search-init` writes three plans whose categories and thickness differ, **and says so** | **MET** | pending seed | `01-search-init-derive.txt`, `02-search-init-sweep.txt` |
| 2 | `hiring-triggers` captures the live event, applies a source rule, confirms it, writes a target with `implied_seats` for all four categories and a board read | **MET** | pending deploy | `03-hiring-triggers.md`, `capture/`, `targets/brightplan.json` |
| 3 | `company-discovery` produces an `origin: discovery` target for the IC's stack **from Apollo people-search at 0 credits**, with `stack.evidence` filled | **PENDING CONSUMER** | pending consumer | §3 below; `sourcing.jsonl`'s `company-discovery` / `laravel-partner-directory` row |
| 4 | `posted-demand` writes `poster` on every new pool record and diverts at least one agency posting | **MET, one half planted** | pending seed | `04-posted-demand.md`, `planted-agency-diversion/`, `pool-record--betterhelp--full-stack-software-engineer.json` |
| 5 | `coverage_report` emits a different reading for the IC and the over-market executive, and the `coverage` skill states the move | **MET IN PART** | pending seed | `05-coverage.md`, `05a`–`05c` |
| 6 | `so-what` renders one card per surviving pair with the *why this company, why now* sentence and the likely contact at 0 credits; a reveal states estimated and actual cost; the `draft` tier produces a draft and a talk track; nothing enrolled or sent | **MET** — the reveal clause vacuous | pending seed | `06a-so-what-fence.txt`, `06b-so-what-cards.md`, `06c-…trace….json` |
| 7 | Every reveal, draft and float is a row in `judgments.jsonl`; every query a row in `sourcing.jsonl`; **`verify.py` reports one target's decay date** | **NOT MET** — the third clause | pending deploy | `07-ledger-and-verify.md`, `07a`, `07b` |

### 1 — three plans, three derivations, and the derivation says which

`plan.py derive --profiles profiles/fixtures --dry-run --force`. Categories differ (`["ic"]`,
`["executive"]`, `["executive", "over_market_executive"]`) and so do the thicknesses: `thick`
(expected 8 in 30d) against `thin` (expected 1). **And it says so, per plan, in its own words** —
`thickness from: the 'ic' row states 'thick'` for Priya, and for Morgan `thickness from: the thinner
of executive=thin, over_market_executive=thin (categories.md's multi-category rule)`.

**Stated rather than glossed:** two of the three thicknesses are the same word. Dana and Morgan both
read `thin`, by different routes — one row for Dana, the multi-category *thinner-of* rule for Morgan
— and the derivation names the route in both cases. The categories differ three ways; the thickness
differs two ways. The run also derived **two gaps by name** rather than filling them: Dana's
`cash_floor_stated` is `false` because her file records no answer at
`elicitation_notes.comp_structure.cash_floor_stated`, so the brief must say *not asked*; and Priya's
`hiring_triggers.sectors` is `null` because her file carries no `sector` and the row reads it *"from
the profile, else unset"*.

### 2 — BrightPlan, captured live and confirmed on a regulator's surface

Nine feeds read, none refused, none empty; 164 events; 400 Form D filings sampled day by day plus 50
8-K Item 5.02 events. The item taken forward is **BrightPlan's Series C first closing**, captured
from `prn/vc` on 2026-09-08.

The confirmation is the part worth reading, because the obvious surface failed. BrightPlan's own
newsroom carries the release **word for word from the wire**, and the wire is bylined SOURCE
BrightPlan — one surface, not two, and the second half of the source rules' conjunction fails. The
row's other confirmation move is a Form D on EDGAR — and `edgar_search` had already returned it that
morning, in this run's own capture, in both the window call and the 2026-09-08 daily call:
**accession `0001859791-26-000001`, filed 2026-09-08 by BrightPlan Group, Inc., CIK 0001859791**,
stating a **$20,000,000 offering with $13,750,000 sold**, a date of first sale of **2026-09-03**, and
Jennifer Krusius among the related persons as a Director. That is a regulator-controlled surface
adding facts the release does not carry. **Confirmed.**

*(Corrected 2026-09-08 by the theseus re-pass on PR #100: this paragraph said `edgar_search` could
not find the filing and that EDGAR's company search was needed. The capture committed as this run's
evidence contains the filing, so the claim was false against the artifact beside it. The run's
cross-reference matched wire-headline tokens against filer names and could not have matched. The
confirmation itself is unchanged — same accession, same facts — and it is now known to have been
reachable through the declared tool with no by-hand step.)*

The event date was corrected off the filing — 2026-09-03, not the wire's 2026-09-08 — which moved
`decays` to **2027-03-02**. `implied_seats` carries all four category keys, every entry traceable to
the `growth_round` row's own cell, with `over_market_executive` empty and the buyer hand-off written
in `buyers[].why`. The board read found three postings on a self-hosted careers page; `board` is
`null` because it is not one of the four ATS the tools can read, and the target says so.

**A second target was written and is deliberately not shown.** BrainChild Bio's $116M Series A
(`globenewswire/financing`, the same morning) failed confirmation the same way BrightPlan nearly
did — the PDF on the company's own press page is the wire release verbatim — and no Form D is on
file yet. `confirmed_by: null`, written, kept, and **refused by the `so-what` fence three hours
later by name**. The rule caught this run's own capture, which is the strongest evidence for it in
the report.

### 3 — pending the consumer's toolset, and not simulated

§11's condition 3 names the surface: *"from Apollo people-search at 0 credits"*. That surface is the
consuming agent's toolset part and does not exist yet. **No discovery target was produced from it,
and none was faked.**

What *was* run is the free half of the same motion, and its result is a finding in its own right:
the `company-discovery` ecosystem surfaces were worked for Priya's Laravel stack — the Laravel
partner directory, read live, **twelve named partners across four regions**. Eight of their careers pages
were then hunted for a board — six answered 200 and two 404'd, and **not one of the six carries a
greenhouse, ashby, lever or workday tell.** So even the company-first widening this practice would reach for cannot produce a board
the tools can read for this stack, and the Apollo rung is not a convenience here — it is the only
rung that finds an employer without a slug.

### 4 — one real pool record with `poster`, one planted diversion

The sweep read three boards — the two slugs the practice holds and the one it gained this morning —
and **zero of thirty postings matched a swept title**. One of them was still the right seat:
BetterHelp's *Full Stack Software Engineer* names its own backend as *"Linux, nginx, Laravel (PHP),
MySQL, Redis"*, which is exactly Priya's stack. It was verified through BetterHelp's own Greenhouse
API (`check_posting_still_open` → **OPEN**), so **`poster: employer` by construction**, written in
the same moment as a real `verifier` block; it conformed; it entered `pool/`; and its `pool_id` was
written back onto `targets/betterhelp.json`'s `postings_seen` row, whose `first_seen` of 2026-09-07
was left untouched. **A title-only sweep would have missed it** — filed as a finding.

**The agency diversion is planted, and every artifact says so before it says anything else.** §11
permits it (*"plant one if the week has none"*) and the week had none for a structural reason: a
posting read through an employer's own board API is `poster: employer` by definition, so rung 1
cannot produce an agency posting, and rung 2 — the one that could — is the missing Apollo rung. The
planted posting classified `agency` on three tells, never entered `pool/`, had its employer
identified, and became an `agency_posting` event with `implied_seats` read off the posting and
`decays` set to the posting's own stated close. It was written to a `targets/` directory **inside
the artifacts folder**, not to the practice's own, and `tools/check_targets.py`'s own checker was
run against it and reports it clean.

### 5 — the readings differ, and they differ the wrong way round

On this run's own ledger: Priya reads **THIN_MARKET** (expects 8, found 1) and both executives read
**HEALTHY** (expect 1, found 1). §11 expects the opposite assignment, and the reason the executives
read healthy is a defect worth more than the condition: the single new record in the window is a
Laravel engineering req, it sits on a board-read row whose `scope` names all three candidates
because one read genuinely served all three plans, and **coverage credits that new record to every
candidate in the scope**. An executive whose expected thickness is 1 therefore reads `HEALTHY` off a
req they could never take. The nine-key row has nowhere to say which candidate a record was new
*for*. Filed for the orchestrator.

Read against the `coverage` skill's own shipped example ledger — which exists for exactly this pair
and carries two sweeps, so a yield trend is computable at all — the named pair appears exactly:
Priya **SOURCE_EXHAUSTED** (*widen to company-discovery for this stack, add boards*) and Morgan
**NOTHING_POSTED** (*say so to the recruiter plainly, propose the marketing motion*). Both readings
are reported, both labelled, and the example was never merged into `sourcing.jsonl`.

Also recorded: two of this week's feeds are **drop-heavy** — `globenewswire/financing` dropped 7 of
18 and `prn/vc` 12 of 20 — and the served `coverage_report` payload carries none of the
`excluded` / `dropped_share` / `drop_heavy` fields the skill documents, so a consumer holding only
the served tool cannot see it.

### 6 — three cards, three branches, and one card that says no

`posting` (Priya × BetterHelp, with a real ranking behind it — trace `3c63fc3d0e423418`, rank 1 of
1, the server's own *"closest of the 1 on file, not best in the market"* carried verbatim),
`buyer_led` (Morgan × BrightPlan, audience ABS Capital Partners, sector `want` missed and said
first), and `implied_seat` (Dana × BrightPlan, which **fails her one `must`** — her sector
preference — so no draft was written and the non-draft is the output).

The likely-contact cell is **pending the consumer's toolset** on cards 1 and 3, and on card 2 it is
the `buyers[]` row already on file — Jennifer Krusius, seeded by the source rule and corroborated by
the Form D — whose `apollo_id` is null for the same reason. **0 credits, because zero calls were
made.** **The reveal clause is vacuous and says so**: no reveal row exists, so there is
no estimated-and-actual cost line to show — and none could exist, because `apollo_people_match` is
not exposed by `connectors/apollo.connector.json` at all. Two drafts, two talk tracks, nothing
enrolled, nothing sent.

### 7 — two ledgers written, and the third clause does not hold

Three `judgments.jsonl` rows, all written the day the act happened — one **two-sided**, through the
served `make_judgment` validating against the ranking's own trace and returning the row for this
repository to append and commit, and two `--unlisted` because the pair is (candidate, target) and the
machine has no opinion. **No `reveal:` row and no `float:` row exist, and that absence is the proof
that nothing was revealed or sent.** Sixteen `sourcing.jsonl` rows, all through the rendered `coverage.py record` verb, which validates
before it writes: one per feed `newswire_fetch` read, one per `edgar_search` query, four for the
board sweep and one for the ecosystem-surface read. Seven of the nine feed rows carry `excluded: 0`
meaning *nothing was dropped because nothing was read*, and `03-hiring-triggers.md` says so rather
than leaving the distinction inside the number.

**`verify.py` does not report a decay date, and the reason is a stale render rather than a missing
feature.** `grep -c decays skills/recruiting-support/scripts/verify.py` is **0**, and run over
`targets/` it returns six `UNVERIFIABLE` with *"record has no source_url to fetch"* and no decay
section at all — but the generator's own `verify.py` render reads the key sixteen times, with a
`DECAYS_DATE_KEY`, a parsed field on its record type and a decaying-soon report, every one cited to
the same #509 `target-contract.md` cites. The contract is right about the tool and wrong about this
copy of it. `tools/render_scripts.py`, run in the generator's own environment, exits 2 and names
**four drifted scripts — `board.py`, `float.py`, `match.py` and `verify.py`** — against six that
match (`07c-render-drift.txt`); this branch changed no file under `skills/`, so all four predate
it. The repair is a re-render, not a
build: one command, writing `skills/*/scripts/`, which is outside this ticket's declared footprint.
Two other things here *do* report a target's decay date — `tools/check_targets.py`
recomputes and checks it, and `skills/so-what/scripts/pairs.py` prints and acts on it
(`decays 2027-03-02 (175d away)` for BrightPlan) — but **neither is `verify.py`**, so the condition
is reported not met rather than substituted.

---

## Credits, and AC-2

| | lead credits consumed | left |
|---|---|---|
| Before | 135 of 3,170 | 3,035 |
| After | **not read** | **not read** |
| **Delta** | **0** | |

The *before* number is the last measured value on file
(`field-reports/audits/2026-09-08-so-what-run.md`, the #23 lane's live read). **The *after* number
was not read, on purpose: reading the credit balance is itself an Apollo call**, and this run made
none. The delta is zero and the evidence is stronger than a balance read would be — **there is no
Apollo request in this run's transcript at all**, from any transport. `mount_apollo()` and its gate
variable were deleted by #95; nothing here mounts, proxies or reaches the vendor.

**AC-2 is met in the form this ruling leaves available**: no sequence was created, updated or
enrolled and no mail was sent, because no vendor call was made; and *"credits spent equals the sum
of recorded reveals"* holds as **0 = 0** — there is no `reveal:` row in `judgments.jsonl`.

Verifying the account state directly (listing sequences, reading the meter) is the owner's own
authorized session, exactly as the #23 lane did it, and is not this lane's to run.

## AC-1

The table above is AC-1's table: every condition marked met, met-in-part, pending-consumer or not
met, each naming its artifact. **The one that failed is condition 7's third clause**, and it opens no
new ticket from here — the lane standing rules put findings in the PR body as one-liners for the
orchestrator to file, and that is where it is.

## The does-NOT-count list, checked line by line

| line | checked how | result |
|---|---|---|
| a target whose `confirmed_by` is null being shown | `06a-so-what-fence.txt`, all three profiles | `brainchild-bio` and `medici-brands` are **NOT SHOWN** by name. No card cites either. |
| an `implied_seats` written without a source rule | `tools/check_targets.py`, which fails a non-empty cell whose category does not trigger on any of the record's event kinds | all six targets clean; every entry in both new targets quotes its row's own cell |
| any Apollo email or phone in a card before a recorded reveal | `08-contact-shape-scan.txt` over the artifacts directory, `targets/`, `pool/`, `judgments.jsonl`, `sourcing.jsonl` | **0 contact-shaped strings in 38 files.** No reveal row exists, and none could: the reveal is not exposed by the connector. |
| a vendor noun anywhere in `sift/` | there is no `sift/` directory in this repository — that floor is the generator's | n/a here; the vendor is named only in `connectors/apollo.connector.json`, the declaration the ruling left in place, and in skill prose describing it |
| (handoff) simulating condition 3 | condition 3 is marked PENDING CONSUMER in both columns | no discovery target was written from a simulated people-search |
| (handoff) a fabricated event | the one synthetic record is the planted agency posting, carrying `planted: true`, in the artifacts directory and **not** in `targets/` | `targets/` holds six records, every one captured from a real surface |
| (handoff) a condition marked met without naming its artifact | the table above | every row names its artifact |

---

## The deployed half — the two commands that are the owner's

Neither was run. Both are here so the second column of the table can be filled without re-deriving
them.

**1. Redeploy at this commit.** The machine runs a pre-ruling image; `#95` removed `mount_apollo()`
and `#26` made `/health` report the commit it was built from.

    fly deploy \
      --build-arg GIT_SHA="$(git rev-parse HEAD)" \
      --build-arg GIT_BRANCH="$(git branch --show-current)"

**2. Seed the fixture bench onto the volume.** `.dockerignore` keeps `profiles/` out of the image,
and `fly.toml` points `RECRUITING_BENCH_DIR` at `/data/profiles`, so the three fixtures have to be
pushed:

    fly ssh console -C "mkdir -p /data/pool /data/profiles"
    for f in profiles/fixtures/*.json; do fly ssh sftp put "$f" "/data/profiles/$(basename "$f")"; done
    fly ssh sftp put pool/betterhelp--full-stack-software-engineer.json \
                     /data/pool/betterhelp--full-stack-software-engineer.json

Then `reload_inputs()` reports path, count and sha256 before and after with `changed`, so the seed
can be confirmed without guessing, and `pool_stats()` names anything it could not parse.

**Two things the deployed column will still not carry, and they are decisions rather than steps.**
`targets/` and `sourcing.jsonl` are *not* in `.dockerignore`, so both travel in the image and the
deployed `coverage_report` will read this run's rows once the redeploy lands. `judgments.jsonl` is
excluded, so the deployed `pool_stats` will keep reporting the ledger absent by name — which
`deploy.md` already states is the machine's honest condition and not a temporary gap.

## What the two gate reviews changed

Both ran against the first commit of this run and are recorded in `docs/canon/review-log.md` and
`docs/architecture/review-log.md`. Five things moved, and they are named here because a report that
hides its own corrections is the thing this repository files as a class:

- **`.dockerignore` gained `field-reports/`** (architecture, Block). The artifacts directory holds a
  `list_board_openings(content=true)` capture — thirty full JD bodies — and a copy of the pool
  record. `Dockerfile` is `COPY . /app`, so both would have been baked into a published image layer
  at a path the four existing exclusions do not cover. It is the exact class those lines exist to
  prevent, reached by moving the content to a different path.
- **The planted target no longer confirms itself** (canon, Block). Its `confirmed_by` pointed at the
  same URL as its own event; `pairs.py` computes `confirmed=bool(...)` and would have rendered it as
  confirmed, citing itself. It is `null` now, which is what the `agency_posting` row's *"None
  needed: the posting IS the evidence"* actually means. That leaves a real question the record does
  not answer: an `agency_posting` target is now unshowable by a fence written for press events.
- **`warmth` was deleted from all three new targets** (canon, Block). `mcp/state_contract.json` lists
  it under the `targets` block's `read_never_stored` and `target-contract.md` says the same; these
  were the first records in the repository to store it, and nothing checks for it.
- **The pool record's `requirements` took the contract's `{name, field, requires}` gate shape**, with
  the bullets that cannot be gated on left out and the reason stated.
- **Seven `sourcing.jsonl` rows were added** so every feed `newswire_fetch` read has one, with the
  meaning of their `excluded: 0` stated rather than left in the number.

## Reader

Run by the §11 acceptance lane (#27) on 2026-09-08, locally, over stdio against this checkout.
Documentation, not a merge gate — nothing fails a build on this folder's contents.

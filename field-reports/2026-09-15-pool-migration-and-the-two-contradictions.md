# The data round: a stranded corpus recovered, and two rendered scripts that argued with their own contract

**Date:** 2026-09-15
**Acting on:** the 2026-09-15 review handoff (W1–W6), which read `origin/main` at `a4f144f` and
concluded the machinery was sound while the practice it serves was almost empty.
**Repositories touched:** this one, and `dmg-sift` (branch
`validate-agrees-with-rank-and-verify-names-its-caller`).

## The one-line version

The pool went from 3 records to 18, every one re-verified on the employer's own board that morning
— and to 17 by evening, when a `verify` run caught Clover Health's posting leaving its board.
Sixteen more records are held out of the pool by name rather than carried in on an invented date,
and two rendered scripts that disagreed with contracts this repository itself publishes were fixed
in the generator and re-rendered.

## What the handoff got wrong, and it mattered

**The August corpus was in no commit at all.** The handoff described the 35 records as living in an
old working tree, which read as "recoverable from history". They were not: `pool/` was still the
first line of `.gitignore` when they were captured and did not leave it until 2026-09-08 (#118).
One disk held the only copy of 35 records, 4 archived closures, a second candidate profile, and the
2026-08-28 bake-off decision record with its comparison table. Everything unique was copied out
before anything else happened, and all of it is now committed.

**`first_seen` and `poster` cannot be null, so the migration could not be a text transform.** The
handoff proposed filling `first_seen` from `retrieved` and setting `poster: null`. Both are
refused: `mcp/state_contract.json`'s pool block makes them OWNED fields and
`check_pool_record` refuses an owned field that is absent **or null**. And `first_seen` is the one
field `jd-input-contract.md` calls flatly unrecoverable — a board read weeks later cannot tell you
when a posting first appeared.

There is exactly one honest source, and it is the board's own first-published field. So the
migration inverted the handoff's order: **verification is not the step after the migration, it is
the only thing that makes a conforming record possible.** The same read that settles liveness
establishes `first_seen`, earns `poster: employer` BY CONSTRUCTION (the contract's own phrase, and
the only free case in its poster table), and writes the `verifier` in the same moment.

**Five entries are drifted under `relock.py`, not two.** `so-what` and `mcp/state_contract.json`
were already drifted before the two the handoff named. Confirmed against a pristine `origin/main`
extract, so none of it is this work's doing.

## The migration, and the sixteen held back

`tools/migrate_v1_records.py` — hand-built and one-shot, because the generator renders no
record-migration verb (checked against dmg-sift `07876cd`) and the shape it reads will not exist
again. Four boards: the three in `connectors/boards.declaration.json` (Greenhouse `first_published`,
Ashby `publishedAt`, Lever `createdAt`) plus Workday's CXS endpoint, which `posted-demand`'s board
table declares and the connector file does not (`startDate`).

| Disposition | Count | Why |
|---|---|---|
| `pool/` | 16 | verified OPEN on the employer's own board, with its first-published date |
| `archive/` | 2 | verified CLOSED — pointclickcare absent from Lever, unlearn absent from Ashby |
| `staged/` | 16 | no declared ATS behind `source_url` — no honest source for `first_seen` |
| held | 1 | surescripts answered 403; UNVERIFIABLE is never read as CLOSED |

The sixteen in `staged/` are the decision worth defending. Their postings sit on iCIMS,
SmartRecruiters, Workable, ADP, Oracle Cloud, `builtin.com` and employers' own careers pages. Every
one could have entered the pool with `first_seen` set to the 2026-08-28 sweep date and passed the
mechanical gate. That would have made one field mean two different things across one corpus — the
board's first-published date on half the records, "the day we happened to look" on the other — and
the field exists precisely because the second fact is worthless. They are held, `staged/README.md`
says why, and it says what would move one into the pool.

**The method checked itself.** HEAD already carried a Clover Health record swept fresh on
2026-09-11, with `first_seen: 2026-06-04`. The migration recovered 2026-06-04 for the same posting
independently, from the same board, four days later. HEAD's newer capture was kept and the migrated
duplicate dropped.

**And then that same record closed, the same day.** A `verify` run hours later found posting
7983258 absent from Clover's Greenhouse listing while the board answered normally with 65 other
openings; it is now in `archive/` with that evidence, and the pool stands at 17. This is the first
closure the practice has caught by *watching* a live pool rather than by importing an old one —
the behaviour the whole living-corpus apparatus exists for, demonstrated on the very record that
had validated the migration that morning. A good argument for `retrieved` dating every cached
field: the copy in the archive is now the only one that will ever exist.

Two roles turned out to be closing within six days — CVS Omnicare's CIDO and RayzeBio's VP Data,
both stating 2026-09-21. That came from Workday's `endDate`, corroborated on the CVS record by the
board's own `timeLeftToApply: "5 days left to apply"`, and Clario correctly got `closes: null`
because its posting states no deadline.

## Two rendered scripts that argued with their own contract

Both were found by running a real corpus through the machinery, which is the argument for doing
data rounds at all. Both are the same shape: a rendered script holding a different rule from the
one the practice it ships into publishes.

**`match.py validate` passed records `match.py rank` refuses** (the handoff's F3). The field
contract governs the structured fields; the ranking reads exactly one key off every record and
refuses anything without it. Nothing checked the second thing. Measured: all 35 August records
passed `validate`, and `rank` refused all 35 — each named in a note, and **a note is not a gate**.
A sweep gating on this verb pools records every ranking then silently drops.

The fix adds the reason to the *same* violation list rather than short-circuiting. The existing
code had a comment defending the old behaviour, and it was right about the principle and wrong
about the scope: a record can fail its field contract *and* carry no text, and refusing early
would hide the reasons the operator needs. `--text-field` now moves both verbs together so they
cannot be aimed at different keys.

**The first version of this fix wrote the rule twice and generator review caught it.** It retyped
the predicate and the message `read_record` already owned, and the two had *already* drifted by a
clause in the retyping — the exact failure the duplication invites, arriving immediately. The rule
now has one home, `unrankable_reason` in `match.py`, raised by `read_record` and listed by
`validate`. Worse, the first version added its new function to the generator's `_MATCH_HAND_WRITTEN`
set, which exists precisely to fail when a rule is hand-copied into that layer: registering the
function there turned the check off instead of satisfying it. Both corrections are upstream in
dmg-sift PR #743 and are what this repository now renders.

**`verify.py` fetched boards without naming its caller.** `urllib` sends no `User-Agent`, and
Ashby answers 403 to exactly that — a lesson already written down in this repository's own
`connectors/boards.declaration.json` from #150, which the rendered script did not follow. Every
Ashby-hosted role was therefore permanently UNVERIFIABLE however good its own `verifier` was: the
verifier rung took the 403, fell through to the URL-fetch floor, and the floor took another.

    before   18 records: 14 open, 0 closed, 4 unverifiable
    after    18 records: 18 open, 0 closed, 0 unverifiable

The default `User-Agent` is deliberately generic and deliberately not this repository's name, which
would put every operator's traffic behind one identity; `SIFT_USER_AGENT` is how an operator says
who they are. That is the declaration's own attribution rule, now obeyed by the code as well as the
prose.

**That variable was called `RECRUITING_USER_AGENT` when this was written, and generator review was
right to reject the name.** The reasoning had stopped one level too shallow: correct that no single
*repository's* name belongs in a generated artifact, but `RECRUITING_` is a single *domain's* name,
and the generator renders grants and supplier-dedup practices from the same module. Those operators
would have been told to set a recruiting variable. It is neutral `SIFT_USER_AGENT` on the generator
side now, with an instance's own name arriving through `render_verify_script(user_agent_env=...)` —
the keyword seam `record_url_paths` and the staleness windows already use. This repository passes
nothing and takes the neutral default on purpose: per-repository derivation from the slug is
dmg-sift #740, which will route it through the same `naming.py` the bearer-token and URL variable
names come from, and inventing a local override first is how one repository ends up with three
naming conventions.

**The re-render was larger than the two fixes, and that was chosen.** The scripts had fallen a full
generator cycle behind, so `render_scripts.py --write` rewrote nine of ten — 528 insertions. The
remainder is cycle 13, chiefly #639 and #640: a judgment row now names which authority produced its
rank and score, and `tier` is omitted rather than fabricated when a ranking cut no tie groups. That
is a row-schema change to the ledger, the ledger holds three rows, and it will never be cheaper.

## The measurements that were waiting

**#408 — the embedding configuration.** `all-MiniLM-L6-v2`, query embedded bare, wins over the full
18-record pool on separation above the off-domain floor: **0.4743** against 0.2130 and 0.2121 for
the two `bge-base-en-v1.5` configurations. Same winner as the 2026-08-28 subset run, so nothing
re-embeds; what changed is that `embedding.json` no longer has to carry a caveat saying the full
grid was never run.

**#410 — the lexical channel: no.** Fusing BM25 by reciprocal rank fusion drives separation above
floor **negative** (−0.0004): the deliberately off-domain probe outscores the real query. Ties in
the top 10 go 6 → 9, and 18 records compress into a band 0.005 wide. Full table in
`2026-09-15-embedding-bakeoff-full-pool.md`.

A trap for whoever runs this next: `--bakeoff` walks model × query-instruction only, so passing
`--hybrid` beside it changes *nothing* and silently looks like an answer. The hybrid question is a
separate axis.

**The cadence is measured now, and the number is misleading.** `verify.py` reports a 1-day
suggested cadence from a median time-to-close of 0.0 days over six dated closures. Four of the six
were captured and buried in the same 2026-08-28 session, so their closure date equals their
retrieval date. True about six rows, wrong about the market. `archive/README.md` says so where
someone reading the number will find it; it becomes meaningful once closures are found by verify
runs that post-date the capture, and the two from today are the first of that kind.

## What is still open

- **W6, the judgment ledger, is untouched and is the whole bottleneck.** Three rows against the
  thirty `train.py` needs, and `gaps.py` already says out loud that three is "too small to
  generalize". No amount of machinery substitutes. Record every float, pass, place and decline the
  day it happens.
- **`skills/recruiting-support` will drift on every re-render**, since its `scripts/` are
  generated. It is stamped now on a different basis from the others — 696 render tests, byte-
  identical render parity, both behavioural changes verified live — rather than on someone having
  read the code. Worth deciding whether generated content belongs under a lock whose stated purpose
  is making hand-written references rot visibly, because it will drift again on the next re-render
  and nobody will have read it then either.
- **The sixteen staged records** need their employers' board slugs hunted from their careers pages
  before they can be pooled, and some employers run no public board API at all.
- **Workday verifiers can report OPEN or UNVERIFIABLE but never CLOSED.** The CXS detail endpoint
  404s when a posting closes, and `verify.py` correctly refuses to read a failed fetch as CLOSED,
  so it falls through to the URL floor. Six pool records are in this position. A Workday *list*
  endpoint would settle it, but it is POST-only and the verifier rung does a plain GET.

## Green, at the close

Ten test suites in this repository and 699 render tests in the generator (696 plus the three that now red if a rendered script ships missing a header import). `relock.py` — this
repository's one gate, which also runs the target contract, the served-registration order, the
relative-link check, the conventions-citation check and the plugin manifest — exits 0 with every
lock entry clean. All ten scripts match their render, now against the reviewed generator branch
rather than this session's first draft of it. All 17 pool records pass `check_targets.py`, the
served `validate_record`, and the now-stricter CLI `validate`; `rank` returns 17 rows with zero
unreadable notes; `verify` settles all 17 against live boards. The working tree is clean at
`origin/main` plus this work, and the 339-commit-behind clone that held the only copy of the
corpus no longer exists as a trap.

The 18-record figures elsewhere in this report, and in the bake-off decision record beside it, are
left as measured. They were true of the pool the measurements ran against, and rewriting a
measurement to match a later pool is how a number stops meaning anything.

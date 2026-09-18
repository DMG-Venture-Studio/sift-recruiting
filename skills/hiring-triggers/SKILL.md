---
name: hiring-triggers
description: Turn a press item or an SEC filing into a company worth approaching — capture the event, apply its source rule, confirm it on a surface the company or a regulator controls, hunt the ATS board, and write a target with implied seats for all four categories. Use when the user asks what is happening in the market, wants companies to approach without a posting, mentions a funding round, a CEO change, a carve-out or a PE deal, or asks which companies to approach this week. Not for postings that already exist — that is posted-demand's job.
capability_slots:
  - name: record-source
    intent: returns press and regulator events, and one company's open postings
    cardinality: many
    required: true
  - name: record-enrichment
    intent: resolves a named company to a domain and its shape
    cardinality: one
    required: false
generated_from: hand-built 2026-09-07 (#19, wave 4). Implements spec §0 steps 1-3 and §4.3 of the recruiting v2 spec; the understanding layer is references/source-rules.md and the record is references/target-contract.md.
---

# Hiring triggers — capture, understand, QA, write

One run turns public events into **targets**: companies with evidence that a seat may exist, with
or without a posting. Four steps, in order, none optional. The whole value is in step 2 and step 3
— capture is mechanical and anybody can do it, and a target written without the understanding and
the QA is a plausible sentence about a company that is not hiring.

**The division of labor.** Since #156 this repository fetches nothing at all — you do, from your
own toolset, against the declarations below — and **you decide**. Items you pull from
`connectors/newswire.feeds.json`'s feeds or `connectors/edgar.openapi.json`'s queries carry a
`kind` on the declaration, and **that kind is a claim about the feed, not about the item**.
Measured on 2026-09-07: all 19 items on `globenewswire/financing` came back `growth_round`, and
among them were two Nasdaq inducement-grant notices, a distribution agreement and a mining company
paying its annual BLM claim fees. None of those is a raise. Reading the item against its row is
your job and it is the reason this skill exists.

## Step 0 — read the plan, every sweep

**Before any call that sources or enriches, resolve the bindings.** Call the served
`resolve_bindings(tools=<the tool list your own host handed you>)` — or read
`bindings.capabilities.json` by eye if you cannot — and put its `table` in front of the operator:
slot → capability → the tool YOUR host actually has → confidence → spends → cost. It matches by
the tool's own parameters first, then a name hint, then its description, and it never guesses
between two fits: an `unresolved` row means this motion has no reachable tool for that step, and
you say so rather than calling a name from a document. Confirm before any row whose `spends` is
true, stating the estimated cost before and the actual cost after (§9, 2026-09-17: nine of nine
names in `bindings.json` were Tower's, not the attached connector's, and a whole run routed
nothing).


Each swept profile's own `search_plan.hiring_triggers` block
(`../recruiting-support/references/candidate-profile-contract.md`) is what narrows this run for
**that** candidate — read it before Step 1, the way `posted-demand` reads
`search_plan.posted_demand` before its own first query (`../posted-demand/references/what-to-sweep.md`).

- **`kinds`** narrows which events Step 1 keeps for that candidate: an event outside the list is
  still captured and counted, never silently dropped, but does not carry into that candidate's
  targets.
- **`sectors`** scopes step 3's confirmation to the named industries.
- **A profile with no `search_plan` refuses this sweep by name** — say exactly what is missing and
  point the operator at `search-init` (#24); do not invent kinds or sectors from the profile's
  category or this skill's own judgment.
- **An unscoped sweep (no candidate named) runs every kind** and says so — `scope: []` on the
  sourcing row is that statement (`references/report.md`).
- **Say which kinds and sectors the run used**, per candidate, in the report's first line
  (`references/report.md`, "What was read").

## Step 1 — Capture

Three declared sources, fetched by your own toolset (#156 — this repository holds none of these
reaches itself), and the `source` string each declaration emits is the one in the source-rules
table's own first column, so an event lands on a row without anyone re-deriving the map. Step 0's
`kinds` narrows what a scoped run keeps; an unscoped run captures everything this table can
classify.

| Declaration | Build a call against | Emits |
|---|---|---|
| `connectors/newswire.feeds.json` | every feed listed (all nine unless you have a reason to narrow) | one item per feed entry — merge same-headline items across feeds yourself, the way the deleted `newswire_fetch` used to (`_merge_key`: case- and punctuation-insensitive headline match), so one release read from two feeds is one event, not two |
| `connectors/edgar.openapi.json` | its two declared `x-sift-queries`: `form_d` (raises) and `officer_change` (8-K Item 5.02) | one event per hit; `officer_change`'s `text_test` phrases are ANDed per EDGAR's own query syntax — run one request per phrase and union the hits, per kind, exactly as the declaration's `$comment` states |
| `connectors/boards.declaration.json` | one company's own ATS API, by board and slug | that board's open postings |

**Say what a feed or query gave you before you read the events.** A wire that was down, a wire
with nothing on it, and a wire nobody asked are three different facts, and all three differ from a
quiet market — name which you got, the way the deleted `newswire_fetch` used to in `refused_feeds`
and `empty_feeds`.

Two limits worth knowing, because neither announces itself:

- **EDGAR full-text search returns at most 100 hits per call and does not paginate.** Form D
  volume is above 100 a day, so any multi-day window is a **sample, not an enumeration** — never
  report "no Form D for X" from it. Absence of a hit is absence of evidence.
- **EDGAR's `_source.file_date` is the *filing* date.** The contract wants the date the event
  happened, and the two differ — Netcapital's two 8-Ks were filed days after the resignations they
  reported. **Open the filing and correct the date**, since it moves `decays`, what a reader acts
  on. EDGAR full-text search carries no document body; the filing itself is one fetch away.

Nothing in capture classifies. A source the table gives several rows arrives `unclassified`,
carrying `candidate_kinds` and the reason, waiting for you.

## The rest of the run, in order

2. **Understand: apply the source rule.** `references/source-rules.md` is the authority; read the
   row for this event's source × kind before writing anything. The entity rule is the one that
   silently ruins a target — read its three live failure cases before your first run.
   `references/understanding-the-event.md`.
3. **QA: confirm, resolve, hunt, read** — three moves, in order, none optional, all free.
   `references/qa-confirm-resolve-hunt-read.md`.
4. **Write the target** — one JSON file per company in `targets/`, shaped by
   `references/target-contract.md`, always `"origin": "trigger"`, and a company that already has a
   target is updated, never duplicated. `references/writing-the-target.md`.

**Where Apollo fits, and where it does not.** Detection is press and regulators; Apollo only
enriches a company already named and finds the seat's person, never the event. `references/apollo-fit.md`.

## Honesty rules

These decide whether a run counts; the first two are spec §11's does-NOT-count list, enforced here.

- **Never show a target whose `confirmed_by` is null** — enforced by `so-what`'s fence
  (`../so-what/scripts/pairs.py`, #78). Write it, keep it, work it as a research task, never a card.
- **Never write an `implied_seats` entry you cannot trace to a cell in `source-rules.md`.**
- **Never invent an entity.** If the release names two candidates and does not settle which is
  obligated, the event is `unruled`, not a coin flip.
- **Never infer a decay, a date, or a structured field.** Sourced or null. A field the source does
  not support is `null`, and if it matters to a candidate's stated preferences, that is a research
  task, not a guess.
- **Never drop an item silently.** Dropped, `unruled` and `unclassified` are three different facts
  and every one of them is named in the report.
- **Never spend a credit without saying so first**, and never reveal: no contact reaches a target file.
- **Never write a `buyers` name from a filing or a release** — `tools/check_targets.py` refuses a
  `buyers` row with no `apollo_id` (#131); the person is always the Apollo lookup, never the event's own text.
- **Say what you did not check.** A board you could not hunt, a newsroom you could not reach, a
  window you sampled rather than enumerated.

## Read next

- **`references/source-rules.md`** — read at step 2, before classifying a single event.
- **`references/target-contract.md`** — read at step 4, before saving any target.
- **`references/understanding-the-event.md`**, **`references/qa-confirm-resolve-hunt-read.md`**,
  **`references/writing-the-target.md`** — read each in order, as its step comes up.
- **`references/apollo-fit.md`** — read before any enrichment call.
- **`references/report.md`** — what to say after the run, before handing off to
  `../so-what/SKILL.md` and `../coverage/SKILL.md`.

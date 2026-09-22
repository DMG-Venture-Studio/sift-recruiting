---
name: hiring-triggers
description: Turn a press item or an SEC filing into a target with implied seats: capture, apply the source rule, confirm on a controlled surface, hunt the board. Use when asked what is moving in the market, or about a raise, a CEO change, a carve-out or a PE deal. Not for posted seats → posted-demand.
capability_slots:
  - name: record-source
    intent: returns press and regulator events, and one company's open postings
    cardinality: many
    required: true
  - name: record-enrichment
    intent: resolves a named company to a domain and its shape
    cardinality: one
    required: false
generated_from: hand-built
---

# Hiring triggers — capture, understand, QA, write

One run turns public events into **targets**: companies with evidence that a seat may exist, with
or without a posting. Four steps, in order, none optional; the value is in understanding and QA.

**You fetch, and you decide.** This repository reaches no host; build every call from your own
toolset against the declarations below. A `kind` on a declaration is a claim about the feed, not
the item: read every item against its source-rules row.
`why:` `docs/decisions/2026-09-22-hiring-triggers-rulings.md`

## Step 0 — the plan and the bindings

Call `resolve_bindings(tools=<your own tool list>)` before any call that sources or enriches, show
the operator its table, and confirm any row that spends with cost stated before and after.

Read each swept profile's `search_plan.hiring_triggers` first: **`kinds`** narrows which events
carry into that candidate's targets (an event outside the list is still captured and counted);
**`sectors`** scopes Step 3's confirmation. No `search_plan` refuses by name, pointing at
`search-init`; never invent kinds or sectors. Say which kinds and sectors each run used (`references/report.md`).

## Step 1 — capture

- **`connectors/newswire.feeds.json`** — every feed listed; merge same-headline items across
  feeds, so one release read twice is one event.
- **`connectors/edgar.openapi.json`** — its `x-sift-queries`, `form_d` and `officer_change`; one
  request per `text_test` phrase, hits unioned.
- **`connectors/boards.declaration.json`** — one company's ATS API, for its open postings.

**Say what each feed or query gave you** before reading events:
down, empty and not asked are three facts, and none is a quiet market.

Two limits: **EDGAR full-text search caps at 100 hits and does not paginate**, so a window is a
sample, never an enumeration. **EDGAR's `file_date` is the filing date**; open
the filing and correct the date; it moves `decays`.

Capture classifies nothing; a multi-row source arrives `unclassified` with its `candidate_kinds`.

## Steps 2–4

2. **Understand** — `references/source-rules.md` is the authority; read the row for this source ×
   kind before writing anything, and the entity rule (`references/source-rules-reading.md`). `references/understanding-the-event.md`.
3. **QA: confirm, resolve, hunt, read** — in order, all free.
   `references/qa-confirm-resolve-hunt-read.md`.
4. **Write the target** — one file per company in `targets/`, `origin: "trigger"`, per
   `references/target-contract.md`; a company on file is updated, never duplicated.
   `references/writing-the-target.md`.

Enrichment fills a company already named; it never detects the event. `references/apollo-fit.md`.

## Honesty rules

- **Never show a target whose `confirmed_by` is null**; `so-what`'s fence enforces it.
- **Never write an `implied_seats` entry that does not trace to a cell in `source-rules.md`.**
- **Never invent an entity.** Two candidates and no settled obligation is `unruled`.
- **Never infer a decay, a date or a structured field.** Sourced or null.
- **Never drop an item silently.** Dropped, `unruled` and `unclassified` are each named in the report.
- **Never spend a credit without saying so first**, and never reveal a contact into a target.
- **Never write a `buyers` name from a release**; the checker refuses a row with no `apollo_id`.
- **Say what you did not check** — a board, a newsroom, a window sampled rather than enumerated.

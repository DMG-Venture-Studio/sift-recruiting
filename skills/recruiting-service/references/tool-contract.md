# The served tools — input, output, refusal, and blind spot

`contract.json` carries this practice's `version` — `1.1.0` as of #25, its first stated value
(minor: `coverage_report` and `search_plan` added below, nothing removed). Bump it minor for an
added tool or field, major for anything that changes what an existing one does, whenever this file
changes with it.

Count them live (`tools/list`) rather than trusting a number here — it has drifted before. As of
this file's own last edit the count is 13, plus `vendor_*` when a host opts into Apollo (#16).

Every tool is pure request/response. The server is **stateless** (`stateless_http=True`), so nothing
you send is remembered between calls, and there is no session to build up.

## Read

| Tool | Takes | Returns | Refuses when | Will never tell you |
|---|---|---|---|---|
| `pool_stats()` | — | Corpus counts and the vocabulary actually in use | — | Whether the corpus is *representative*. Counts are not coverage. |
| `match_roles(profile_json, k=10)` | A whole candidate profile as a JSON string | `match.py rank --json`: rows with score, tier, marks, `gated_out`, model, `ranked_from`, `provenance_note`, and **`warnings`** | Pool empty or absent; the record carries no `narrative` | That a better role exists off-corpus. Rank 1 of N is closest of N on file. |
| `match_bench(jd_json, k=10)` | A whole role record as a JSON string | Same shape, bench side | Same | Same — and note marks are computed record-against-query, so which side you rank from changes what can fire. |
| `calibrate(profile_json, ablate_terms="")` | A profile, optional terms to ablate | What the ranking is actually keying on | As above | Whether the thing it keys on is the thing you meant. |
| `gaps_report()` | — | What the ledger's judgments imply is missing | — | Anything about `unlisted` rows — it excludes them by design. |
| `validate_record(record_json)` | A **role** record | What conformed, and **what it did not check** | Malformed JSON | Whether a *profile* conforms — it does not check profiles. Read the "did not check" list; it is the honest half of the answer. |
| `coverage_report(candidate_id="", window_days=0, expected_thickness=0)` | `candidate_id` alone (reads that candidate's own `search_plan.coverage`), or `window_days`+`expected_thickness` with no `candidate_id` (whole-practice) | The factory's reading over `sourcing.jsonl` per source and motion — thickness, yield trend, one of HEALTHY/SOURCE_EXHAUSTED/THIN_MARKET/NOTHING_POSTED — plus `scope`/`binding` | No `sourcing.jsonl` yet; a `candidate_id` with no bench profile, or one with no `search_plan.coverage`; neither a candidate nor both numbers | What to do about a reading — that is the `coverage` skill's own domain judgment (spec §4.6), never this tool's. |
| `search_plan(candidate_id)` | A candidate id | That candidate's own `search_plan` block (`contract.json`'s `query_fields.search_plan` schema), plus `scope`/`binding` | `not_elicited` (playbook never run), `plan_missing` (elicited, no plan — run search-init #24), `plan_stale` (`written` predates `elicited`); an unknown candidate | Whether the plan is still the right one for this market — only that it is not stale by its own dates. |

### `warnings` — read them, and pass them on

`match_roles` returns a `warnings` list beside the rows. **It is never a refusal** — every warning
is on a ranking worth running. Each names a fact that changes what the result *means* and that no
reader of the rows can recover afterwards:

- **the profile is not marked `elicited`** — its preferences were never confirmed through the
  playbook, and `float.py` would refuse to float this candidate without an escape flag
- **the profile has no `resume_source`** — the narrative that was embedded came from a conversation,
  an email body, or a description. The ranking cannot tell you how good its own input was
- **the profile states no preferences** — no row carries a mark, and absence means "never asked"
- **fixtures were ranked** — named by id. These are example records, not live openings, and
  presenting one as a real role is the exact failure this key exists to stop

An empty list means none of the above applied; it is not a quality score. Surface these to your user
in your own words — a warning absorbed silently is the same as one that never fired.

## Write — one tool, and it is the sharp one

| Tool | Takes | Returns | Refuses when | Will never tell you |
|---|---|---|---|---|
| `record_judgment(candidate_id, role_id, judgment, note="", unlisted=False)` | Two ids, a judgment word, free-text note | The ledger row that landed, plus `scope`/`binding` (see below) | Either id missing from bench/pool, naming the side, the id, the directory and how many records were in it. **Today the `unlisted` path skips this entirely — sift-recruiting#8 fixes it, undeployed as of 2026-09-04.** | That the row you just wrote is one `gaps` and `train` will exclude (`unlisted=True`), or that the candidate was never elicited |

The row schema is `candidate, role, judgment, note, recorded, machine` plus `unlisted` when set —
that is what lands in `judgments.jsonl`. **The tool's *response* additionally carries `scope`
(`candidate:<candidate_id>`) and `binding` (`"local"`)** on success only, never on a refusal —
wave 5's scope-and-provenance stamp (#25), mirrored on the response because the ledger's own
schema is the generator's file, not this repository's to change. **`recorded` is an ISO date, not
a timestamp** — day granularity, supplied by the caller. There is **no author field and no session
field on the ledger row itself**: it cannot say who wrote a row. If provenance matters to you, it
has to go in the note, deliberately.

## Outward — two tools, and they discover nothing

| Tool | Takes | Returns | Reality |
|---|---|---|---|
| `list_board_openings(board, slug)` | `board` ∈ greenhouse/ashby/lever/workday, and a slug | That employer's live postings | **You supply the employer.** This finds no companies. It is a reader for one board you already named. |
| `check_posting_still_open(board, slug, posting_id)` | The above plus a posting id | Whether that posting is still listed | The authoritative liveness surface — trust it over any HTML you fetched yourself. |

## Capture — three sources, one event vocabulary

Added 2026-09-07. Every one returns `{source, kind, text, url, date}` and **none of them
classifies**: `kind` is read off `skills/hiring-triggers/references/source-rules.md`, and a source
that table gives several rows comes back `kind: "unclassified"` with `candidate_kinds` and the
reason. Read the reason; it names the fork the table has already stated.

| Tool | Takes | Returns | Refuses when | Will never tell you |
|---|---|---|---|---|
| `edgar_search(query, since="", until="", limit=50)` | `query` ∈ `form_d`, `officer_change`; a YYYY-MM-DD window, both dates or neither | Events. `form_d` → `growth_round`. `officer_change` → `exec_departure` / `new_ceo` / `interim_in_seat` / `unclassified`, plus `counts` | `$SIFT_RECRUITING_CONTACT` unset (the SEC requires a contact in the User-Agent); the SEC blocks or throttles; an undeclared `query` | What the filing SAYS. EDGAR full-text search returns no document body, so `text` is EDGAR's own metadata and the text test runs *as the query*, inside the SEC's index. Open the `url` to read it. |
| `newswire_fetch(feeds=None, limit=200)` | Feed ids from `connectors/newswire.feeds.json`, all nine when omitted; `limit` caps events **after** merging (default 200 — nine feeds of twenty), the same meaning it has on `edgar_search`; anything truncated is counted in `withheld` | Events, plus `feeds_read`, `refused_feeds`, `empty_feeds`, `counts`, `deduplicated`, `withheld` | `$SIFT_RECRUITING_CONTACT` unset; an unknown feed id | Whether a quiet result is a quiet market. **Read `refused_feeds` and `empty_feeds` first** — one wire down does not stop the others, and both lists are the difference between "nothing happened" and "we did not look". A wrong subject code answers 200 with no items, which is why an empty feed is named rather than silently contributing nothing. |
| the `vendor_*` tools | see `bindings.json` | the vendor's own shapes, under this repository's namespace — `vendor_`, deliberately not `apollo_`, so a fenced tool cannot be mistaken for a raw one | The connector is unmounted (`$SIFT_RECRUITING_APOLLO` unset) — **list the tools rather than assuming either way** | That a raise happened. The vendor **enriches a company already named**; it never detects one. |

### Two things the capture surface will not do, by construction

- **The reveal is not reachable.** `people_match` — the only step that spends at the reveal — is
  not declared in `connectors/apollo.connector.json`, and the composition hides every undeclared
  **tool**. Not discouraged: absent. (Resources and prompts are a different surface and are not
  hidden by that mechanism; the vendor is not known to advertise either, and it has not been
  checked from a host holding a session.)
- **A funding filter is hidden, not ignored.** `vendor_org_lookup` offers three on the vendor's own
  surface; all three are hidden and the reason is in the tool's served description. Honest limit:
  this is a SCHEMA-level refusal — the parameter is gone, so there is no runtime message naming the
  correction when someone reaches for it. Detection of a raise is `edgar_search` and
  `newswire_fetch`. If you find yourself wanting to ask the vendor which companies raised, that is
  the correction talking to you.

**One release in two feeds is one event.** It carries `sources` with every feed that ran it. If
those feeds disagree about the kind, the event is `unclassified` and the reason says so — a second
wire copy is not a second event, and the source rules say it is not a confirmation either.

## What you cannot do from here at all

Name these plainly rather than approximating them:

- **Create or update a candidate profile.** No tool writes the bench. See `silent-success.md` §2.
- **Create or update a pool record.** `validate_record` checks one; nothing admits it.
- **Float a candidate through the guarded path.** `float.py` is not exposed. See §3.
- **Read a record back by id.** Every ranking tool takes the record *as input*; there is no getter.
- **Source, discover or search for roles.** There is no crawler. See the SKILL's own section.
- **Learn who called before you.** Stateless, no author fields, and one shared bearer token with no
  per-client identity — the server cannot distinguish two callers at all.

## What wave 5 declares here, and what it does not (#25)

The generator's `sift.mcp.composition.compose` gained lifespans, a scope-and-provenance
middleware, a skills provider and four target/coverage/plan tools gated on `surfaces.*` blocks.
This server is still the ADR-0004 hand-wired exception — no runtime `sift` dependency, no
`build_server` — so it states the same shape in its own terms rather than calling `compose()`:

- **Lifespans: none.** Nothing here holds a model or a connection open across calls; every tool
  re-reads its inputs fresh. Declared explicitly rather than left to look unimplemented.
- **Scope rule:** the `candidate_id` argument, `"bench"` as the session default when a call
  carries none — mirrored as the `scope`/`binding` stamp described in the provenance row above.
- **Skills root:** `skills/`, served one directory per skill. Count it live
  (`resources/list`) — as of this file's own last edit that is **nine** `SKILL.md`/`_manifest`
  pairs, not the seven an earlier note expected; wave 4 landed more skills than that note knew.
- **`surfaces.sourcing` → `coverage_report`, `surfaces.bench` → `search_plan`.**
  **`surfaces.targets` is deliberately not declared** — `list_targets`/`upsert_target` stay
  unserved. `targets/` stays written by skills through the filesystem, and `record_judgment`
  stays the surface's one write (chair's ruling 2026-09-07,
  `../../hiring-triggers/references/target-contract.md:212-218`; convention C11,
  `../../../docs/architecture/conventions.md`). A served `make_judgment` replacing
  `record_judgment` is filed as its own ticket, not this one's.

## What is arriving, and when — do not design around today's gaps

Four served-side capabilities are **factory work** (`@sift/mcp/`, spec §7), not this repository's.
They converge at the **wave-5 server rebuild**, when these tools move onto the factory's
`build_server` and inherit all of it. Declare against the level the factory will provide, and know
which half you are standing on today:

| Capability | Today | Arriving |
|---|---|---|
| **Typed, actionable errors** | A tool failure can surface as a dropped SSE stream, which you cannot reason about. Treat any transport drop as *unknown outcome*, never as failure — the write may have landed. | Machinery already exists factory-side (`errors.Refusal` subclasses fastmcp's `ToolError` and reaches the client verbatim). The gap is that this hand-wired server lets exceptions bubble. Wave 5. |
| **Request logging** (client address + tool name) | None. Uvicorn's default access log only, whose source address is always the platform proxy. Nothing can attribute a call. | New `on_call_tool` middleware, factory-side. Net-new. Wave 5. |
| **Row provenance** (server timestamp + caller identity) | No author, no session; `recorded` is a caller-supplied ISO **date**. `record_judgment`'s *response* (never the ledger row) now carries a `scope`/`binding` stamp (`candidate:<id>` / `"local"`) — #25's hand-wired mirror of the factory's scope-and-provenance shape, on the response only. | Middleware supplies who-and-when per call; the ledger writes those two server-owned fields. Net-new. Wave 5. |
| **Per-agent tokens** | One shared bearer, no scopes, no expiry, no issuer. Every holder is the same principal. | Net-new and the largest of the four. Until it lands, the honest "who" is *holder of the shared bearer at server clock* — better than nothing, not an identity. |

The practical consequence for you today: **you are the provenance.** Say in your own output which
binding served a call and what you could not verify, because the service cannot say it for you yet.

## Composing with your own tools

The service is deliberately narrow, so the useful pattern is *your tools for reach, this service for
judgment*:

- **Your email / document tools** get you the candidate material → **you** write the profile JSON to
  the contract → the service ranks it. The service will not fetch anything for you.
- **Your search tools** find a company → `list_board_openings` reads its board authoritatively →
  you format the JD to the input contract. Do not let a search result skip the board check; the
  board API is the surface that has been measured as truthful, and stale HTML is how 21% of a pool
  went dead in one day in the 2026-08-28 field runs.
- **Your own storage** is where anything the service cannot persist has to go, and you must say so
  out loud when you use it. "I could not save this; here it is" is a result. A note that nothing
  reads is not.

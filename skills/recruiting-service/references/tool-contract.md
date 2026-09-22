# The served tools — input, output, refusal, and blind spot

`contract.json` carries this practice's `version`; `state://contract` reports the one this machine
serves, and a caller pins against it. What each version changed for a caller is
`references/tool-contract-changelog.md`. This file is the live surface: every served tool, what it
takes, what it returns, what it refuses, and what it will never tell you. Count the served
protocol's own tools; never trust a number typed here.

## Read

| Tool | Takes | Returns | Refuses when | Will never tell you |
|---|---|---|---|---|
| `load_corpus(records=[])` | The pool or bench records you are about to rank against, as a list of JSON objects | `corpus_digest` (a content hash: the same records give the same digest, order-independent), `count`, `expires` | Never — an empty list is a legitimate corpus to push | Whether the digest will still be cached when you next call it. It is scrapped after its stated TTL and free to scrap sooner; treat every digest as perishable. |
| `pool_stats(pool_records=[], bench_records=[], practice={})` | The records you are about to `load_corpus()` and your own `practice.json` content — everything by value now (#157) | Corpus counts, the vocabulary actually in use, `practice`, and **`next`** — short lines saying what this state allows: on an empty practice the first acts in order, on a filled one the denominator every claim rests on | Never | Whether the corpus is *representative*. Counts are not coverage, and `next` is a first act, not a plan. Also cannot tell "you hold nothing yet" apart from "you did not pass what you hold" — say which is true when you report this. |
| `match_roles(corpus_digest, profile_json, k=10, exclude=[])` | The digest `load_corpus` gave you for the pool; a whole candidate profile as a JSON string; `exclude` names pool ids to leave out (the roles you have already acted on this session) | `match.py rank --json`: rows with score, tier, marks, `gated_out`, model, `ranked_from`, `provenance_note`, **`warnings`**, the pool-shape block (`pool_shape`, `pool_shape_thresholds`, `pool_shape_verdict`), plus `excluded` and `exclude_unmatched` — and, for a laned profile, **`lanes`** (see below) | `corpus_digest` names no corpus this server holds (never loaded, or its TTL expired); the corpus is empty; the record carries no `narrative` | That a better role exists off-corpus (rank 1 of N is closest of N *still in play* — the excluded ones were never ranked), and whether a role's own `requirements` are met — this tool never marks them; read them off the record yourself (dmg-sift #464). |
| `match_bench(corpus_digest, jd_json, k=10, exclude=[])` | The digest for the bench; a whole role record as a JSON string; `exclude` names bench ids | Same shape, bench side | Same | Same — and marks are computed record-against-query, so a dimension whose override reads a field on the *candidate* cannot fire here (it fires in `match_roles`); a remote-posture mark in this direction reads the role's posted default, never the candidate's stated preference (dmg-sift #466). |
| `calibrate(corpus_digest, profile_json, ablate_terms="")` | The digest for the pool; a profile; optional terms to ablate | What the ranking is actually keying on | As above | Whether the thing it keys on is the thing you meant. Reads only the record's own `narrative` text on both sides — the same prose the ranking embeds — never the rest of the record. |
| `resolve_bindings(tools=[])` | The tool list your own host handed you, as `[{name, description, input_schema}]`, passed through | `slots` (per slot, per capability: `resolved_tool`, `confidence` = schema / name_hint / description, `spends`, `gated`, or `unresolved` with the reason and any `candidates`), a flat `table` for the operator, `unresolved` names, and `tools_considered` | `tools` is not a list of objects with a `name` | Anything about a tool it did not see — pass the whole list, not the ones you think apply; and it calls nothing, so a resolved name is a name, not a proof the call will succeed. |
| `validate_record(record_json)` | A **role** record | What conformed, and **what it did not check**: the ranking contract (an `id`, and prose under `narrative`) and the living-pool one (`id`, `source_url`, an ISO `retrieved`, and a well-formed `verifier`/`closes` when present), both checked by importing the rendered scripts' own readers | Malformed JSON | Whether a *profile* conforms — it does not check profiles. Read the "did not check" list; it is the honest half of the answer. |
| `coverage_report(candidate_id="", bench_profile={}, sourcing_jsonl="", window_days=0, expected_thickness=0)` | `candidate_id` with the profile you hold for it as `bench_profile` (reads that candidate's own `search_plan.coverage`), or `window_days`+`expected_thickness` with no `candidate_id` (whole-practice); `sourcing_jsonl` is your own sourcing.jsonl content either way | The factory's reading over the rows you handed it, per source and motion — thickness, yield trend, one of HEALTHY/SOURCE_EXHAUSTED/THIN_MARKET/NOTHING_POSTED — plus `scope`/`binding`, and, for a laned candidate, **`lanes`** (see below) | `sourcing_jsonl` is empty; a `candidate_id` with no `bench_profile`, one whose own `id` does not match, or one with no `search_plan.coverage`; neither a candidate nor both numbers | What to do about a reading — that is the `coverage` skill's own domain judgment (spec §4.6), never this tool's. |
| `search_plan(candidate_id, bench_profile={})` | A candidate id, and the profile you hold for it as `bench_profile` | That candidate's own `search_plan` block (`contract.json`'s `query_fields.search_plan` schema), plus `scope`/`binding` | `not_elicited` (playbook never run), `plan_missing` (elicited, no plan — derive one with the search-init skill, `skill://search-init/SKILL.md`), `plan_stale` (`written` predates `elicited`); a missing `bench_profile`, or one whose own `id` does not match `candidate_id` | Whether the plan is still the right one for this market — only that it is not stale by its own dates. |

### `pool_stats` — the fields the table row has no room for

**There is no `commit` field any more (#157).** It used to date the answer against the clone's own
`HEAD`; there is no clone, so there is nothing for a commit to name. What dates the answer now is
whatever you passed as `pool_records`/`bench_records` — the same records you are about to
`load_corpus()` — so the honest provenance statement is "the records I handed pool_stats and
load_corpus a moment ago," which you already hold and do not need this tool to confirm.

**`pool.ids`/`bench.ids` are a handle, not just a count.** Every served tool that acts on a record
takes it BY ID (`search_plan(candidate_id=...)`, `match_roles`, `match_bench`) and none of them
takes a count, so these are sorted and capped at the first 50 when there are more — `readable`
above is the true count either way — never a record's body. **`malformed`** replaces the old
`unreadable` list: a `pool_records`/`bench_records` entry that is not a JSON object is counted, not
named by filename — there is no filename any more, since these arrive as a list rather than a
directory.

**`practice` carries the four act-on-it tiers and the reveal's per-session cap**, read fresh from
`practice.json` every call. Absent is named (`present: false` and the file's shape to write), not
guessed as every tier reading off.

**Staleness is deliberately absent.** It lives in `verify.py`, which reads this corpus's own
`retrieved` key and reports both stale records and a suggested re-check cadence — run that for it.

### `exclude` — the session you carry yourself

**`exclude` is removal, not filtering.** The ids you name are taken out of the directory *before*
`match.py rank` runs, so `k` and `ranked_from` both count what is left and `provenance_note` says
so. They come back in `excluded`; an id that matched no record comes back in `exclude_unmatched`
**and as a warning**, because an exclusion that silently matched nothing looks exactly like one that
worked. This is the ruling's known cost, priced deliberately: mid-session you carry the ids you
have already acted on into each ranking call, and at the scale one recruiting practice runs that
is a list of ids in a request body. Where those ids live between sessions is your pipeline's
business (a CRM, your own notes), never this server's: nothing here records what you did with a
row and nothing reads it back (the judgment ledger and the `trace_id` a ranking used to return
went together, 2026-09-17).


## Continued in

- `references/tool-contract-reading.md` — lanes, `warnings`, `state://contract`, `load_corpus` and `state://skill-versions`
- `references/tool-contract-boundaries.md` — the retired judgment tool, the outward and capture declarations, and what you cannot do from here at all
- `references/tool-contract-wave-5.md` — what wave 5 declares, what is arriving, and composing with your own tools
- `references/tool-contract-changelog.md` — the contract, version by version

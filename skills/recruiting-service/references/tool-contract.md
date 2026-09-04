# The nine tools — input, output, refusal, and blind spot

Every tool is pure request/response. The server is **stateless** (`stateless_http=True`), so nothing
you send is remembered between calls, and there is no session to build up.

## Read

| Tool | Takes | Returns | Refuses when | Will never tell you |
|---|---|---|---|---|
| `pool_stats()` | — | Corpus counts and the vocabulary actually in use | — | Whether the corpus is *representative*. Counts are not coverage. |
| `match_roles(profile_json, k=10)` | A whole candidate profile as a JSON string | `match.py rank --json`: rows with score, tier, marks, `gated_out`, model, `ranked_from`, `provenance_note` | Pool empty or absent; the record carries no `narrative` | That a better role exists off-corpus. Rank 1 of N is closest of N on file. |
| `match_bench(jd_json, k=10)` | A whole role record as a JSON string | Same shape, bench side | Same | Same — and note marks are computed record-against-query, so which side you rank from changes what can fire. |
| `calibrate(profile_json, ablate_terms="")` | A profile, optional terms to ablate | What the ranking is actually keying on | As above | Whether the thing it keys on is the thing you meant. |
| `gaps_report()` | — | What the ledger's judgments imply is missing | — | Anything about `unlisted` rows — it excludes them by design. |
| `validate_record(record_json)` | A **role** record | What conformed, and **what it did not check** | Malformed JSON | Whether a *profile* conforms — it does not check profiles. Read the "did not check" list; it is the honest half of the answer. |

## Write — one tool, and it is the sharp one

| Tool | Takes | Returns | Refuses when | Will never tell you |
|---|---|---|---|---|
| `record_judgment(candidate_id, role_id, judgment, note="", unlisted=False)` | Two ids, a judgment word, free-text note | The ledger row that landed | **Listed path only:** either id missing from bench/pool, naming the side, the id, the directory and how many records were in it | That the row you just wrote is one `gaps` and `train` will exclude (`unlisted=True`), or that the candidate was never elicited |

The row schema is `candidate, role, judgment, note, recorded, machine` plus `unlisted` when set.
**`recorded` is an ISO date, not a timestamp** — day granularity, supplied by the caller. There is
**no author field and no session field**: the ledger cannot say who wrote a row. If provenance
matters to you, it has to go in the note, deliberately.

## Outward — two tools, and they discover nothing

| Tool | Takes | Returns | Reality |
|---|---|---|---|
| `list_board_openings(board, slug)` | `board` ∈ greenhouse/ashby/lever/workday, and a slug | That employer's live postings | **You supply the employer.** This finds no companies. It is a reader for one board you already named. |
| `check_posting_still_open(board, slug, posting_id)` | The above plus a posting id | Whether that posting is still listed | The authoritative liveness surface — trust it over any HTML you fetched yourself. |

## What you cannot do from here at all

Name these plainly rather than approximating them:

- **Create or update a candidate profile.** No tool writes the bench. See `silent-success.md` §2.
- **Create or update a pool record.** `validate_record` checks one; nothing admits it.
- **Float a candidate through the guarded path.** `float.py` is not exposed. See §3.
- **Read a record back by id.** Every ranking tool takes the record *as input*; there is no getter.
- **Source, discover or search for roles.** There is no crawler. See the SKILL's own section.
- **Learn who called before you.** Stateless, no author fields, and one shared bearer token with no
  per-client identity — the server cannot distinguish two callers at all.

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

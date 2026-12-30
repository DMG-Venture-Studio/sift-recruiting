# The served contract, version by version

Continues `references/tool-contract.md`: what each `contract.json` version changed for a caller, oldest last. Kept verbatim; the current version is whatever `state://contract` reports.

`contract.json` carries this practice's `version` — **`5.3.0` as of 2026-12-30** (minor:
vocabulary only, for marketing and partner roles; `docs/decisions/2026-12-30-marketing-roles-vocabulary.md`.
Every existing value means what it meant). `5.2.0` was 2026-09-18 (minor: one tool
added, `resolve_bindings` — pure compute over the tool list YOU pass, saying which of your tools
serves each capability this practice's bindings declare, by schema fields, then name hints, then
descriptions, never guessing between two; directive §9. Every existing field means what it
meant). `5.0.0` was the same day's major (the
judgment ledger is retired, so `make_judgment` and `gaps_report` are **removed**, the two ranking
tools no longer return a `trace_id`, and `pool_stats` no longer takes `judgments_jsonl` — three
things a 4.x caller may have been using are gone. A rank is inferred from the candidate's stated
facets and never learns from what happened to earlier rows; where a pair stands lives wherever
you keep your pipeline, and nothing here records or reads it. Everything else means what it
meant). `4.1.0` was #155 (minor: two tools
added, `list_guidance` and `read_guidance` — the resources' own mirror for a caller that cannot
reach `resources/list`/`resources/read` at all, because a widely used agent framework calls those
as client-side methods the model itself never sees. `list_guidance()` returns every document these
instructions name (address, name, first sentence); `read_guidance(uri)` returns one, the same bytes
the resource itself would have served, truncated past 20,000 characters with `truncated: true` and
the real `total_chars` rather than relayed whole. Every existing field means what it meant, and an
untouched caller's replies are byte-for-byte what a 4.0.0 caller already knows). `4.0.0` was #157's
major: the corpus
arrives by value now, not by a clone this machine pulls. `reload_inputs` is **removed** — a tool a
3.x caller may have been calling is gone, the same test #156 already applies — and a new tool,
`load_corpus(records)`, replaces it: push the records you are ranking against and get back a
`corpus_digest`. Every ranking tool's *input* shape changed to match: `match_roles`, `match_bench`
and `calibrate` all gained a new, required-first `corpus_digest` argument, and refuse by name when
it names no corpus this server holds. `pool_stats`, `search_plan`, `coverage_report` and
`gaps_report` also changed shape — they take the records, ledger content and profile they used to
read off a directory as arguments instead (`pool_records`, `bench_records`, `judgments_jsonl`,
`sourcing_jsonl`, `bench_profile`, `practice`) — because there is no directory left for any of them
to read: this server reads no repository and reaches no host. `pool_stats` no longer returns
`commit` — there is no clone for a commit to name. A 3.x caller calling any ranking tool without
`corpus_digest` gets a schema mismatch, not a refusal with the old meaning; a 3.x caller reading
`pool_stats`' old `dir`/`unreadable`/`commit` fields finds them gone, renamed to `malformed`, or
simply absent. `3.0.0` was #156's major: `list_board_openings`,
`check_posting_still_open`, `edgar_search` and `newswire_fetch` are **removed**, the same move #61
made removing `record_judgment` and #95 made removing `mount_apollo()`. A 2.4.0 caller that called any
of the four now gets `tools/list` without it, not a refusal — the surface is narrower, not
differently shaped underneath. Nothing else about the remaining ten tools changed: every input,
output and refusal a 2.4.0 caller relied on still means what it meant. The four hosts these tools
reached are declarations now — `connectors/boards.declaration.json` (new), `connectors/edgar.openapi.json`
and `connectors/newswire.feeds.json` (both updated) — that a 2.x caller's own toolset builds its own
call from, per skill://posted-demand and skill://hiring-triggers). `2.4.0` was #160 / #159's version
half (minor: `contract.json` gained a stated `refusal` requirement — every refusal names an artefact
in the caller's own terms, tested by `mcp/refusal_naming_test.py` — and a new resource,
`state://skill-versions`, carries each served skill's own pinnable version, this contract's version
plus the skill's own `skills-lock.json` sha256; the same pair is now one line of `INSTRUCTIONS`'
own skill index. Every existing field means what it meant, and an untouched caller's replies are
byte-for-byte what a 2.3.0 caller already knows). `2.3.0` was #153 (minor: a laned
candidate's `match_roles` and `coverage_report` replies gained `lanes`, one ranking/reading per
kept lane, beside the unchanged whole-pool/whole-window one; `make_judgment`'s `scope` gained
`/lane:<id>` when the ranking judged was one of those; `gaps_report` gained an optional `lane`
argument. Every existing field means what it meant, and an unlaned profile's replies are
byte-for-byte what a 2.2.0 caller already knows). `2.2.0` was #118 (minor: `reload_inputs` gained a
`pull` block and now pulls the working-files clone before it reads; `pool_stats` gained `next`; the
manifest gained a seventh block, `pool`. Every existing field means what it meant).
`2.1.0` was #62 (one tool, `reload_inputs`, and one resource, `state://contract`, added). `2.0.0` was
#61's major: `record_judgment` **removed** and `make_judgment` in its place, and the two ranking
tools taking an `exclude` list and returning a `trace_id`; `1.1.0` was #25's, which only added two
tools. Bump it whenever this file changes with the surface. **The test is what a caller must
change, not what the server does**: minor for an added tool, an added field, or new behaviour a
caller written against the previous version does not have to know about; major when an existing
input, output or refusal means something different, so that caller breaks, **or a tool the caller
may have been calling is gone** — #156 is squarely this case, the same as #61's. That sentence read
"major for anything that changes what an existing one does" until #118, which is the case that
forced the precision — `reload_inputs` now pulls before it reads, which plainly changes what it
does, while every input, output and refusal a 2.1.0 caller relied on still means what it meant and
the `pull` block is a key such a caller ignores. Under the old wording that is a major; under the
rule the old wording was reaching for, it is not.

**The headline of 2.0.0: this surface has no write.** The owner ruled it on 2026-09-07 — *the served
surface owns no durable state; every served tool is read-only or pure compute* — so from 2.0.0 a
judgment was something the service **handed you** to append yourself, and from 5.0.0 nothing here
shapes one at all. Two consequences you have to plan for, both stated in the ruling
rather than discovered later: carry the ids you have already acted on into the next ranking through
`exclude`, because this server remembers nothing between calls; and a row you do not append is a row
nobody recorded.

Count them live (`tools/list`) rather than trusting a number here — it has drifted before. As of
this file's own last edit the count is 10, unchanged from #156 in total (`load_corpus` replaced
`reload_inputs` one-for-one, #157), down from 14 before #156: the board, EDGAR and newswire tools
are declarations now, not served tools — see the Capture section below. the connector was never among
them (#95). There are also two non-skill **resources**, `state://contract` and
`state://skill-versions` — see their own sections below.

Every tool is pure request/response. The server is **stateless** (`stateless_http=True`), so nothing
you send is remembered between calls, and there is no session to build up.

**Every refusal is a value, and it names an artefact.** A tool that cannot do what it was asked
returns `{"refused": <reason>}` on the reply, never an exception — check for that key before
reading anything else out of the payload. The reason itself is not free text: it names what was
missing or wrong in the caller's own terms — the file, the JSON path, the line, the id, or the
field — and where the next step is, so a caller can act on a refusal without reading this
repository's source to decode it (`contract.json`'s own `refusal` requirement, #160).
`mcp/refusal_naming_test.py` walks every served tool's own reachable refusal path and reds on one
that names nothing a caller could act on.

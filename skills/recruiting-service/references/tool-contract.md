# The served tools — input, output, refusal, and blind spot

`contract.json` carries this practice's `version` — **`2.4.0` as of #160 / #159's version half**
(minor: `contract.json` gained a stated `refusal` requirement — every refusal names an artefact in
the caller's own terms, tested by `mcp/refusal_naming_test.py` — and a new resource,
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
input, output or refusal means something different, so that caller breaks. That sentence read
"major for anything that changes what an existing one does" until #118, which is the case that
forced the precision — `reload_inputs` now pulls before it reads, which plainly changes what it
does, while every input, output and refusal a 2.1.0 caller relied on still means what it meant and
the `pull` block is a key such a caller ignores. Under the old wording that is a major; under the
rule the old wording was reaching for, it is not.

**The headline of 2.0.0: this surface has no write.** The owner ruled it on 2026-09-07 — *the served
surface owns no durable state; every served tool is read-only or pure compute* — so a judgment is
now something the service **hands you**, and appending it to your own `judgments.jsonl` and
committing it is yours to do. Two consequences you have to plan for, both stated in the ruling
rather than discovered later: carry the ids you have already judged into the next ranking through
`exclude`, because this server remembers nothing between calls; and a row you do not append is a row
nobody recorded.

Count them live (`tools/list`) rather than trusting a number here — it has drifted before. As of
this file's own last edit the count is 14. Apollo is never among them (#95) — see the Capture
section below. There are also two non-skill **resources**, `state://contract` and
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

## Read

| Tool | Takes | Returns | Refuses when | Will never tell you |
|---|---|---|---|---|
| `pool_stats()` | — | Corpus counts, the vocabulary actually in use, the judgment tallies of whatever ledger is declared as an input (`present: false` and a note when there is none), `commit`, `practice`, and **`next`** — short lines saying what this state allows: on an empty practice the first acts in order and where to write the files (your own clone), on a filled one the denominator every claim rests on | — | Whether the corpus is *representative*. Counts are not coverage, and `next` is a first act, not a plan. |
| `match_roles(profile_json, k=10, exclude=[])` | A whole candidate profile as a JSON string; `exclude` names pool ids to leave out (the roles you have already judged this session) | `match.py rank --json`: rows with score, tier, marks, `gated_out`, model, `ranked_from`, `provenance_note`, **`warnings`**, plus **`trace_id`**, `excluded` and `exclude_unmatched` — and, for a laned profile, **`lanes`** (see below) | Pool empty or absent; the record carries no `narrative` | That a better role exists off-corpus (rank 1 of N is closest of N *still in play* — the excluded ones were never ranked), and whether a role's own `requirements` are met — this tool never marks them; read them off the record yourself (dmg-sift #464). |
| `match_bench(jd_json, k=10, exclude=[])` | A whole role record as a JSON string; `exclude` names bench ids | Same shape, bench side | Same | Same — and marks are computed record-against-query, so a dimension whose override reads a field on the *candidate* cannot fire here (it fires in `match_roles`); a remote-posture mark in this direction reads the role's posted default, never the candidate's stated preference (dmg-sift #466). |
| `calibrate(profile_json, ablate_terms="")` | A profile, optional terms to ablate | What the ranking is actually keying on | As above | Whether the thing it keys on is the thing you meant. Reads only the record's own `narrative` text on both sides — the same prose the ranking embeds — never the rest of the record. |
| `gaps_report(lane="")` | Optionally a lane id, narrowing to judgments made against it | What the ledger's judgments imply is missing | No ledger to read where the server looks — it is a declared *input* now, not a file this service maintains | Anything about `unlisted` rows — it excludes them by design; and anything about a judgment you made but have not appended and deployed. |
| `validate_record(record_json)` | A **role** record | What conformed, and **what it did not check**: the ranking contract (an `id`, and prose under `narrative`) and the living-pool one (`id`, `source_url`, an ISO `retrieved`, and a well-formed `verifier`/`closes` when present), both checked by importing the rendered scripts' own readers | Malformed JSON | Whether a *profile* conforms — it does not check profiles. Read the "did not check" list; it is the honest half of the answer. |
| `coverage_report(candidate_id="", window_days=0, expected_thickness=0)` | `candidate_id` alone (reads that candidate's own `search_plan.coverage`), or `window_days`+`expected_thickness` with no `candidate_id` (whole-practice) | The factory's reading over `sourcing.jsonl` per source and motion — thickness, yield trend, one of HEALTHY/SOURCE_EXHAUSTED/THIN_MARKET/NOTHING_POSTED — plus `scope`/`binding`, and, for a laned candidate, **`lanes`** (see below) | No `sourcing.jsonl` yet; a `candidate_id` with no bench profile, or one with no `search_plan.coverage`; neither a candidate nor both numbers | What to do about a reading — that is the `coverage` skill's own domain judgment (spec §4.6), never this tool's. |
| `search_plan(candidate_id)` | A candidate id | That candidate's own `search_plan` block (`contract.json`'s `query_fields.search_plan` schema), plus `scope`/`binding` | `not_elicited` (playbook never run), `plan_missing` (elicited, no plan — derive one with the search-init skill, `skill://search-init/SKILL.md`), `plan_stale` (`written` predates `elicited`); an unknown candidate | Whether the plan is still the right one for this market — only that it is not stale by its own dates. |
| `reload_inputs(since={})` | Optionally the `snapshot` object a previous call returned | A **`pull`** block (`pulled`, `commit_before`, `commit_after`, and `pull_error` when it could not) and one row per declared input — the seven blocks in `state://contract`'s `expected_from_agent` — each with `machine_path`, `is_dir`, `after` (`present`, `count`, `sha256`) and, when you passed `since`, `before` and `changed`; plus `reloaded_at`, the `snapshot` to carry, the `changed` block list, and `unknown_blocks` for any name in `since` this server declares no input for | The manifest cannot be read, is not an object, is missing a section, has a section typed as anything but a list of objects, declares a non-empty `owned`, or omits a block this server resolves a path for. **A pull that fails never refuses the call** — it is reported in `pull_error` and the re-read happens anyway | **Whether the SERVED CODE is current.** It pulls and re-reads your working files, so a file you pushed a minute ago shows `changed: true`; a change to `skills/` or `mcp/` still needs a redeploy, and only the served SHA answers that. |

### `pool_stats` — the fields the table row has no room for

**`commit` dates the answer.** Every count is a reading of a working tree that is now a clone this
machine pulls, so "the closest of the N on file" is a claim about one commit, and this is which.
It is the clone's `HEAD` when there is one to read. **Null is three different facts, not one** —
this server is reading its own tree rather than a checkout, or `git` is not installed, or the read
did not finish — and `pool_stats` does not try to tell them apart: call `reload_inputs`, whose
`pull` block names which. Carry the commit beside any ranking you report: two callers behind one
bearer token share that tree, and the one who pulled last moved it.

**`pool.ids`/`bench.ids` are a handle, not just a count.** Every served tool that acts on a record
takes it BY ID (`search_plan(candidate_id=...)`, `match_roles`, `match_bench`) and none of them
takes a count, so these are sorted and capped at the first 50 when there are more — `readable`
above is the true count either way — never a record's body.

**`practice` carries the four act-on-it tiers and the reveal's per-session cap**, read fresh from
`practice.json` every call. Absent is named (`present: false` and the file's shape to write), not
guessed as every tier reading off.

**Staleness is deliberately absent.** It lives in `verify.py`, which reads this corpus's own
`retrieved` key and reports both stale records and a suggested re-check cadence — run that for it.

### `exclude` and `trace_id` — the two halves of a session you carry yourself

**`exclude` is removal, not filtering.** The ids you name are taken out of the directory *before*
`match.py rank` runs, so `k` and `ranked_from` both count what is left and `provenance_note` says
so. They come back in `excluded`; an id that matched no record comes back in `exclude_unmatched`
**and as a warning**, because an exclusion that silently matched nothing looks exactly like one that
worked. This is the ruling's known cost, priced deliberately: mid-session you carry your judged set
into each ranking call, and at the scale one recruiting practice runs that is a list of ids in a
request body.

**`trace_id` names the ranking, and a judgment belongs to one.** Every ranking is cached on the
machine under that id — the query record, every ranked row *before* the cut to `k`, `ranked_from`,
the model, and the exclusions — and `make_judgment` reads the machine's side of your judgment out of
it rather than ranking again. So the row you get records the ranking you were actually looking at,
including a row below your `k` cut. A trace is a derived cache, and it lives exactly as long as the
storage this server was given: on the deployed machine that is the volume (`fly.toml:64` points
`$RECRUITING_RANKINGS_DIR` at `/data/rankings`, and `:75-79` mounts the volume there), so a trace
**survives a redeploy** — a redeploy replaces the machine's rootfs, not its volume. Locally it is a
temporary directory and does not survive a reboot. Either way the trace can simply be gone, and
`make_judgment` refuses by name rather than pretending the id was malformed: rank again and judge
against the new one.

### Lanes — a laned profile's own ranking, coverage and judgment (#153)

A profile whose `search_plan.lanes` (`skill://search-init/SKILL.md`) carries a `kept` lane never
loses the plain, whole-pool/whole-window reading a one-lane practice already sees — every field
this file already documents means exactly what it meant. What is added sits beside it:

- **`match_roles`'s `lanes`** is one entry per kept lane: `lane_id`, `label`, the same shape `_cut`
  gives the top-level ranking (`rows`, `ranked_from`, `provenance_note`, `trace_id`, `excluded`,
  `warnings`), but ranked over the pool narrowed to records this lane's own titles or functional
  focus match (`skill://posted-demand/SKILL.md`'s matching-by-function paragraph) — never the whole
  pool re-sorted, and never the top-level ranking's own rows filtered after the fact. A lane with no
  matching pool record refuses by name in its own entry rather than failing the whole call.
- **`coverage_report`'s `lanes`** is one reading per kept lane, over `sourcing.jsonl` rows scoped to
  `<candidate>/<lane id>` (`skill://posted-demand/references/sourcing-jsonl.md`), against that
  lane's own `expected_thickness` — never the whole-window reading re-labelled. This is the fix for
  the class this ticket names: a thin lane inside a thick window used to read `HEALTHY`.
- **`make_judgment`'s `scope`** becomes `candidate:<id>/lane:<lane id>` when `trace_id` names a lane
  ranking, and the row's own `note` carries `[lane:<lane id>]` ahead of whatever you passed —
  `record.py`'s row has no field of its own for this (it is generated, not this repository's to
  extend), so `note` is the ledger's only carrier. See `judgment-ledger.md`.
- **`gaps_report(lane=...)`** narrows to judgments carrying that same `[lane:<id>]` note tag before
  handing the ledger to `gaps.py` — a scratch, filtered copy, never a second ledger you own.

None of this reaches an unlaned profile at all: `_kept_lanes` on a profile with no `search_plan.
lanes` (or none `kept`) returns nothing, and every reply above is exactly its 2.2.0 shape.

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

## `state://contract` — what you bring, and what this machine rebuilds

**Read this before you decide what to carry.** One resource, `state://contract`, served from
`mcp/state_contract.json` beside the server. Three sections, and the first is the shape of the other
two:

- **`owned`** is an empty list, and it is empty by ruling rather than by accident. The served
  surface owns no durable state (owner, 2026-09-07, verbatim on #13). There is nothing on this
  machine that is the only copy of anything.
- **`expected_from_agent`** is every working file **you** own in **your** repository, one entry per
  block: `pool` (the JD corpus, since #118 — tracked in git and written by you), `targets`,
  `bench` (`profiles/`), `sourcing`, `judgments`, `relationships`, `scoping_session`. Each carries `path`, `is_dir`, a `schema` naming the document that states the
  shape (never restating it), and `fields` — which of that record's fields are the only copy of
  something (`owned`) against which are a dated snapshot of somewhere else (`cached`), with the
  reason for each. `rules_declared: false` means that block has not had the conversation yet, which
  is not the same claim as every field being owned.
- **`derived`** is what this machine rebuilds and you should never carry — the embedding caches, the
  index one ranking builds, the ranking traces — each with the call that rebuilds it and why holding
  a copy would be wrong.

**The target contract's Owned/Cached rows live here now.** They were in
`../../hiring-triggers/references/target-contract.md` until #62; that file cites this manifest and no
longer states them, so there is one home rather than one per contract document (dmg-sift#609, #59).

**Descriptive only, and this is the part to plan around.** There is no sync protocol and no tool
that pushes a file to this server — the same ruling. Since #118 there is a path in the other
direction, which is not the same thing: the machine holds a **clone** of your repository and
`reload_inputs` **pulls** it, so a file you commit and push arrives when you ask for it. Nothing
here reaches back to you, nothing here writes a file you own, and a change to `skills/` or `mcp/`
is still a redeploy (`../../../deploy.md`) — the clone carries working files, never served code. A
`expected_from_agent` entry is **not** a promise that a tool here reads that block: `targets`,
`relationships` and `scoping_session` have no reader on this served surface at all today — the
skills read them through the filesystem — and the manifest is where you find out which is which
before you build on one.

**The manifest is scanned before anything from it is served — this resource and
`reload_inputs` both.** Every string leaf goes through the same contact-shape patterns
`tools/check_targets.py` runs over a target, and a hit refuses by JSON path **without repeating the
value**. Both surfaces read the file through one function and the scan is inside it, so a contact
planted in a `label` — which `reload_inputs` copies onto every row — refuses on both. It did not,
until the theseus re-pass on PR #96 found that the scan sat at one of the two call sites. A manifest
of field names should never trip it; the scan is what makes that a checked fact rather than a
confident sentence.

### `reload_inputs` — it pulls, then reads; you carry the baseline

**The loop it closes (#118).** Write in your own clone, `git commit`, `git push`, call this. It
runs `git pull --ff-only` in the machine's clone at `$RECRUITING_REPO_DIR` and then re-reads every
declared input, so the `pull` block's `commit_before` → `commit_after` and the row's `changed` are
the two halves of one answer. **A pull that cannot run is reported, never raised**: no clone
configured, not a checkout, no network, no key, diverged branches — each comes back in
`pull_error` in git's own words with `pulled: false`, and the counts and digests below it are
still true of the disk. A stale read that says it is stale beats an exception.

Call it with no arguments and you get `snapshot`: one entry per declared input, `present` / `count`
/ `sha256`. **Hand that same object back as `since` on your next call** and every row also carries
`before`, `after` and `changed`. Nothing is remembered here between the two calls.

That is the design and not a missing feature, for the same reason `exclude` is yours to carry. A
baseline held on the server would be **one shared object behind one shared bearer token with no
per-caller identity** — so the first agent to call would consume the change and the second would be
told nothing moved. It would also die on every idle stop (`fly.toml` stops this machine at zero) and
be re-taken at wake against whatever the disk held at that instant, so `changed: false` would mean
"since a moment you cannot observe" while reading like "since your last look". Held by you, the
window is the one you chose.

**Two things that argument stopped buying you when this tool started pulling (#118), both worth
planning around.** It used to end "two identical calls give two identical answers" — now the first
of two identical calls may move the clone and the second will not. And the reason a baseline may
not live on the server (one shared object, one shared bearer token, no per-caller identity, the
first caller consuming the change) **is now true of the clone itself**: two agents behind that
token share `/data/repo`, so one caller's `reload_inputs` moves the tree another caller's
`match_roles` is about to rank, and nothing tells either. Your baseline still means exactly what it
says about the inputs. It is not a lock, there is no lock, and a practice that needs one needs a
second machine rather than a second argument. `pool_stats` returns `commit` for the same reason:
so a ranking you report can name the tree it read.

Read `machine_path` as what it says: where **this machine** reads that input, which is not always
where your repository keeps it. The manifest's `path` is that one.

## `state://skill-versions` — the version a pinned copy compares against

One resource, `state://skill-versions`, computed fresh on every read from `contract.json`'s own
`version` and `skills-lock.json`'s per-skill entries — never a static file inside a skill directory,
so a version bump never touches (or drifts) a skill's own `tools/relock.py` hash. Two fields:

- **`contract_version`** — this whole server's own `contract.json` version, one value shared by
  every skill: a served reply's shape is this server's contract, not one skill's own.
- **`skills`** — one entry per directory under `skills/`, each `skills-lock.json`'s own `sha256`,
  `verified` and `stale_after_days`, verbatim (`mcp/skill_version_test.py` asserts the two never
  drift).

A consumer that downloaded a skill's `_manifest` and kept its own copy compares this resource's
`sha256` for that skill against what it kept: unequal means the served skill has moved since the
copy was taken, and `contract_version` says how far the whole surface has moved with it. Refuses by
name when `skills-lock.json` cannot be read, or is missing an entry for a directory this server
finds under `skills/` — the same drift `tools/relock.py` reds on.

**Why not on the auto-generated per-skill `_manifest` itself.** `SkillsDirectoryProvider`'s own
`_manifest` resource (`skill://<name>/_manifest`) is generated by `fastmcp`, not this repository,
purely from what it finds on disk (`path`, `size`, `hash` per file) — extending its shape means
subclassing or forking that provider, which is the rebuild #159's own scope note rules out. A
sibling resource, computed here, states the same fact without touching vendored code.

## The judgment tool — and it writes nothing

| Tool | Takes | Returns | Refuses when | Will never tell you |
|---|---|---|---|---|
| `make_judgment(trace_id, candidate_id, role_id, judgment, note="")` | The `trace_id` a ranking returned, the pair, a judgment word, free-text note | `record` (the finished `judgments.jsonl` row), `append_to`, `scope`/`binding` (`candidate:<id>/lane:<lane id>` when `trace_id` names a lane ranking — see below), and `ranked_at` (when that ranking ran) | The trace id is not one this server minted or is not on this machine; the query side is not the id the trace ranked for; the pair is not a row that ranking produced (and it says so if you excluded it); anything `record.py` itself refuses — the judgment word, the date, the ledger contract, or either id missing from bench/pool, naming the side, the id, the directory and how many records were in it | Whether you actually appended the row. **Nothing here writes: if you do not append it, nobody recorded it**, and the next `pool_stats` will not know either way |

**You append it.** `record` is one JSON line for your own repository's `judgments.jsonl`; write it
and commit it. The row schema is `candidate, role, judgment, note, recorded, machine` — shaped by
`record.py` itself against a scratch file that is deleted before the call returns, so it is
byte-for-byte the line the CLI would have appended.

**The server reads it back once you push it, and not before (#118).** That paragraph used to end
"a redeploy cannot supply this input", and it was true: `.dockerignore` keeps `judgments.jsonl` out
of the build context, so the deployed machine read no ledger at all. It reads one now — the ledger
inside the clone at `$RECRUITING_REPO_DIR` — which is the file you appended the row to and pushed.
`.dockerignore` is unchanged and still right: what it keeps practice data out of is a published
image registry, and a private repository read through a read-only deploy key is a different
audience. Until you push, `pool_stats` reports the ledger absent by name and `gaps_report` refuses
by name, which is the true answer and not a gap.

**`unlisted` is not a parameter any more, and cannot be.** The machine's side comes out of the
trace, so a pair in a trace always has one; a pair outside a trace is refused rather than recorded
without one. The deliberate off-corpus note stays available to a human at `record.py`, where it is
attributable to a person. **One wrinkle worth knowing before you read a refusal literally:** when an
id has left the corpus between the ranking and the judgment, the message you get is `record.py`'s
own, and its last clause offers `--unlisted` as a remedy. That flag is the CLI's, not this
surface's — from here the remedy is to admit the record and rank again.

**The response's own fields.** `scope` (`candidate:<candidate_id>`) and `binding` (`"local"`) are
wave 5's scope-and-provenance stamp (#25), on success only, never on a refusal. `ranked_at` is the
trace's own timestamp: a judgment made today against a week-old ranking is honest only if the week
is visible. **`recorded` is an ISO date, not a timestamp** — day granularity, and today's date on
the machine that shaped the row. There is **no author field and no session field on the row
itself**: it cannot say who made a judgment. If provenance matters to you, it has to go in the note,
deliberately.

## Outward — two tools, and they discover nothing

| Tool | Takes | Returns | Reality |
|---|---|---|---|
| `list_board_openings(board, slug)` | `board` ∈ greenhouse/ashby/lever/workday, and a slug | One compact row per opening — id, title, location, date, url, excerpt — capped at `LIST_ROW_CAP` (100); `openings_total` and `truncated_at` say when the board held more. Never the board's raw payload. | **You supply the employer.** This finds no companies. It is a reader for one board you already named. A 404 names how a real slug is found rather than just the failure. |
| `check_posting_still_open(board, slug, posting_id, content=False)` | The above plus a posting id, and optionally `content=True` | Whether that posting is still listed; with `content=True`, that one posting's own text too — plain, capped at 20,000 characters, `truncated: true` when cut | The authoritative liveness surface — trust it over any HTML you fetched yourself. The only way to read a posting's full text; `list_board_openings` never carries it. |

## Capture — three sources, one event vocabulary

Added 2026-09-07. Every one returns `{source, kind, text, url, date}` and **none of them
classifies**: `kind` is read off `skills/hiring-triggers/references/source-rules.md`, and a source
that table gives several rows comes back `kind: "unclassified"` with `candidate_kinds` and the
reason. Read the reason; it names the fork the table has already stated.

| Tool | Takes | Returns | Refuses when | Will never tell you |
|---|---|---|---|---|
| `edgar_search(query, since="", until="", limit=50)` | `query` ∈ `form_d`, `officer_change`; a YYYY-MM-DD window, both dates or neither | Events. `form_d` → `growth_round`. `officer_change` → `exec_departure` / `new_ceo` / `interim_in_seat` / `unclassified`, plus `counts` | `$SIFT_RECRUITING_CONTACT` unset (the SEC requires a contact in the User-Agent); the SEC blocks or throttles; an undeclared `query` | What the filing SAYS. EDGAR full-text search returns no document body, so `text` is EDGAR's own metadata and the text test runs *as the query*, inside the SEC's index. Open the `url` to read it. |
| `newswire_fetch(feeds=None, limit=200)` | Feed ids from `connectors/newswire.feeds.json`, all nine when omitted; `limit` caps events **after** merging (default 200 — nine feeds of twenty), the same meaning it has on `edgar_search`; anything truncated is counted in `withheld` | Events, plus `feeds_read`, `refused_feeds`, `empty_feeds`, `counts`, `deduplicated`, `withheld` | `$SIFT_RECRUITING_CONTACT` unset; an unknown feed id | Whether a quiet result is a quiet market. **Read `refused_feeds` and `empty_feeds` first** — one wire down does not stop the others, and both lists are the difference between "nothing happened" and "we did not look". A wrong subject code answers 200 with no items, which is why an empty feed is named rather than silently contributing nothing. |
| Apollo (`apollo_people_search`, `apollo_people_enrich`, …) | — | **Not served here at all.** `connectors/apollo.connector.json` is this practice's declaration of the vendor surface; the tools themselves are the consuming agent's own toolset part, on its own machine, with its own key (the 2026-09-08 ruling, `field-reports/2026-09-07-fly-headless-apollo-session.md`). `apollo-toolset.md` names which of the part's tools to call, by Tower's registered name, per motion, at what cost. | Always — this server mounts no Apollo connector and holds no Apollo credential. | That a raise happened. The vendor **enriches a company already named**; it never detects one. |

**`officer_change` never guesses between a departure and an appointment.** A filing whose own text
matches both the declared departure and appointment phrases, or whose declared `items` omit Item
5.02 entirely, comes back `unclassified` with the reason named rather than a picked side.

### Two things the capture surface will not do, by construction

- **The reveal is declared and gated, never free.** `apollo_people_enrich` — the only step that
  spends at the reveal — is declared in `connectors/apollo.connector.json` with `hitl: gate` since
  2026-09-09 (#130), landing with the approval hold: the card states the estimated cost before, the
  consumer's gate asks the person, the actual cost is recorded after in the ledger row, and
  `practice.json`'s per-session cap refuses by name when reached. This server still serves none of
  it; the consumer's own part does.
- **A funding filter is hidden, not ignored.** `apollo_org_lookup` — not in the consumer's part
  today — offers three on the vendor's own surface; all three are hidden and the reason is in the
  tool's declared description. Honest limit: this is a SCHEMA-level refusal — the parameter is gone,
  so there is no runtime message naming the correction when someone reaches for it. Detection of a
  raise is `edgar_search` and `newswire_fetch`. If you find yourself wanting to ask the vendor which
  companies raised, that is the correction talking to you.

**One release in two feeds is one event.** It carries `sources` with every feed that ran it. If
those feeds disagree about the kind, the event is `unclassified` and the reason says so — a second
wire copy is not a second event, and the source rules say it is not a confirmation either.

## What you cannot do from here at all

Name these plainly rather than approximating them:

- **Create or update a candidate profile.** No tool writes the bench. See `silent-success.md` §2.
- **Create or update a pool record.** `validate_record` checks one; nothing admits it.
- **Float a candidate through the guarded path.** `float.py` is not exposed. See §3.
- **Read a record back by id.** Every ranking tool takes the record *as input*; there is no getter.
- **Append a judgment, or anything else.** `make_judgment` hands you the row; the file it belongs
  in is yours. Nothing served here writes any file you own — that is the 2026-09-07 ruling, not a
  gap waiting to be filled.
- **Push a file to this machine.** There is no sync protocol and no push tool, by the same ruling.
  What you CAN do since #118 is make it fetch: `reload_inputs` pulls the machine's clone of your
  repository, so the move is `git push` and then that call, never a transfer through this surface.
  A change to `skills/` or `mcp/` is a redeploy and nothing else (`../../../deploy.md`).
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
  (`resources/list`) — as of this file's own last edit that is **eleven** `SKILL.md`/`_manifest`
  pairs (22 `skill://` resources), not the nine a note dated before wave 4 finished expected, and not
  the seven the note before that did. The number has been wrong twice; count it.
- **`surfaces.sourcing` → `coverage_report`, `surfaces.bench` → `search_plan`.**
  **`surfaces.targets` is deliberately not declared** — `list_targets`/`upsert_target` stay
  unserved. `targets/` stays written by skills through the filesystem (chair's ruling 2026-09-07,
  `../../hiring-triggers/references/target-contract.md:214-232`; convention C11,
  `../../../docs/architecture/conventions.md`).
- **The manifest declares six blocks and publishes none of them (#62).** `state://contract`'s
  `expected_from_agent` names `targets`, `bench`, `sourcing`, `judgments`, `relationships` and
  `scoping_session` — every working file this practice owns. **That is a different sense of
  "declare" from the line above, and confusing the two is the easy mistake here.** In the generator,
  declaring `surfaces.targets` in a config PUBLISHES `list_targets` and `upsert_target`; this
  hand-written manifest publishes nothing at all, because it is a description of what the agent
  brings, not a config a composer reads. `surfaces.targets` is still not declared in the
  server's sense, `upsert_target` is still unserved, and the manifest naming `targets` is the
  practice saying *this directory is yours and here is its shape* — which is the opposite claim.
- **And since #61, no served write at all.** `record_judgment` was the one, until the owner's
  ruling of the same day generalised the same principle to every file: *the served surface owns no
  durable state.* `make_judgment` replaced it as pure compute, the ranking tools took an `exclude`
  list so an agent can carry its own judged set, and `RECRUITING_JUDGMENTS` came out of both the
  `Dockerfile` and `fly.toml` — so `/data/judgments.jsonl` is read and written by nothing served.
  What the machine may hold is the corpus and derived caches (embeddings, index, `rankings/`).

## What is arriving, and when — do not design around today's gaps

Four served-side capabilities are **factory work** (`@sift/mcp/`, spec §7), not this repository's.
They converge at the **wave-5 server rebuild**, when these tools move onto the factory's
`build_server` and inherit all of it. Declare against the level the factory will provide, and know
which half you are standing on today:

| Capability | Today | Arriving |
|---|---|---|
| **Typed, actionable errors** | A tool failure can surface as a dropped SSE stream, which you cannot reason about. Treat any transport drop as *unknown outcome* — though since #61 nothing served writes, so a dropped call can have left nothing behind but a trace file. | Machinery already exists factory-side (`errors.Refusal` subclasses fastmcp's `ToolError` and reaches the client verbatim). The gap is that this hand-wired server lets exceptions bubble. Wave 5. |
| **Request logging** (client address + tool name) | None. Uvicorn's default access log only, whose source address is always the platform proxy. Nothing can attribute a call. | New `on_call_tool` middleware, factory-side. Net-new. Wave 5. |
| **Row provenance** (server timestamp + caller identity) | No author, no session; `recorded` is an ISO **date**. `make_judgment`'s response (never the row) carries the `scope`/`binding` stamp (`candidate:<id>` / `"local"`) — #25's hand-wired mirror of the factory's shape — plus `ranked_at`, the trace's own timestamp. | Middleware supplies who-and-when per call. Note what the state ruling changed here: the server never writes the row, so a server-owned "who wrote this" field has nowhere to land — the practice's own commit history is the provenance. Wave 5. |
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

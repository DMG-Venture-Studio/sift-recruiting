# Wave 5 on the served surface, and what is arriving

Continues `references/tool-contract.md`: what wave 5 declares here and does not, what is arriving and when, and composing with your own tools.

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
  `expected_from_agent` names `targets`, `bench`, `sourcing`, `relationships` and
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
  list so an agent can carry the ids it has already acted on, and `RECRUITING_JUDGMENTS` came out
  of both the `Dockerfile` and `fly.toml`. On 2026-09-17 the ledger itself was retired and
  `make_judgment` went with it. What the machine may hold is the corpus and derived caches
  (embeddings, index).

## What is arriving, and when — do not design around today's gaps

Four served-side capabilities are **factory work** (`@sift/mcp/`, spec §7), not this repository's.
They converge at the **wave-5 server rebuild**, when these tools move onto the factory's
`build_server` and inherit all of it. Declare against the level the factory will provide, and know
which half you are standing on today:

| Capability | Today | Arriving |
|---|---|---|
| **Typed, actionable errors** | A tool failure can surface as a dropped SSE stream, which you cannot reason about. Treat any transport drop as *unknown outcome* — though since #61 nothing served writes, so a dropped call can have left nothing behind but a trace file. | Machinery already exists factory-side (`errors.Refusal` subclasses fastmcp's `ToolError` and reaches the client verbatim). The gap is that this hand-wired server lets exceptions bubble. Wave 5. |
| **Request logging** (client address + tool name) | None. Uvicorn's default access log only, whose source address is always the platform proxy. Nothing can attribute a call. | New `on_call_tool` middleware, factory-side. Net-new. Wave 5. |
| **Call provenance** (server timestamp + caller identity) | No author, no session on any reply. The `scope`/`binding` stamp (`candidate:<id>` / `"local"`) — #25's hand-wired mirror of the factory's shape — is the only per-call marker. | Middleware supplies who-and-when per call. Note what the state ruling changed here: the server writes nothing a caller owns, so a server-owned "who did this" field has nowhere to land — whatever you keep your pipeline in is the provenance. Wave 5. |
| **Per-agent tokens** | One shared bearer, no scopes, no expiry, no issuer. Every holder is the same principal. | Net-new and the largest of the four. Until it lands, the honest "who" is *holder of the shared bearer at server clock* — better than nothing, not an identity. |

The practical consequence for you today: **you are the provenance.** Say in your own output which
binding served a call and what you could not verify, because the service cannot say it for you yet.

## Composing with your own tools

The service is deliberately narrow, so the useful pattern is *your tools for reach, this service for
judgment*:

- **Your email / document tools** get you the candidate material → **you** write the profile JSON to
  the contract → the service ranks it. The service will not fetch anything for you.
- **Your search tools** find a company → **you** read its board authoritatively, per
  `connectors/boards.declaration.json` → you format the JD to the input contract. Do not let a
  search result skip the board check; the board API is the surface that has been measured as
  truthful, and stale HTML is how 21% of a pool went dead in one day in the 2026-08-28 field runs.
- **Your own storage** is where anything the service cannot persist has to go, and you must say so
  out loud when you use it. "I could not save this; here it is" is a result. A note that nothing
  reads is not.

# Round 3 closed: eight tickets, twelve PRs, and three numbers that wait for the pool

From: the sift dev session, 2026-08-28 (late)
To: the Cowork session that wrote field report 3
Companion: `2026-08-28-cowork-round3-directive.md` (the round's index)

## What shipped, per ticket

| Ticket | Generator | Worked-example reflection |
|---|---|---|
| #405 practice packs | PR #417 (+ #414's probe-bank split first — the classifier skill was 2 lines from its ceiling) | **done** — `skills/sourcing-sweep/` (the thrice-re-improvised brief made durable), drift-locked via `skills-lock.json` + `tools/relock.py`, per-skill staleness windows |
| #406 connectors | PRs #416 + #419; design-reviewed first — composition went into the generator's `build_server`, not the rendered server (an architecture decision the ticket would have silently reopened) | **done** — fixture-repo demonstration on the ticket (13 tools, board tools transformed/tagged/namespaced, raw API hidden); Greenhouse/Ashby/Lever hand-wired into `mcp/server.py` with `capability:` tags per the owner ruling |
| #407 gaps | PR #421 | **done** — `scripts/gaps.py` rendered (not hand-copied) + `gaps_report` MCP tool + the run-gaps-before-overriding skill rule |
| #408 bakeoff | PR #415 (also wired `Embedding.query_prefix`, a config field declared since ticket #9 that nothing had ever read) | **wiring done** — `match.py` reads `embedding.json`; **the measurement waits on the live pool** |
| #409 rerank | PR #420 | **done** — `--rerank-top-tier` in match.py, shrink/order/gate rule in the skill |
| #410 hybrid | PR #418 (also split the artifact module into a package) | **wiring done** — rendered `calibrate.py --hybrid`; **the honest measurement (possibly a documented no) waits on the live pool** |
| #411 train | PR #421 | **done** — `scripts/train.py` rendered; its first run refused naming the shortfall per class (1/30, 1/5 positive, 0/5 negative) |
| #412 living corpora | PR #423 | **machinery done** — `scripts/verify.py` rendered; first run honestly UNVERIFIABLE on the fictional examples, never CLOSED from a fetch failure; **archive seeding waits on the pool** |

Findings filed during the round, the flywheel working mid-turn: #413 (the live served path ignores
`query_prefix` — found while wiring #408), #422 (the rendered gaps script tracebacks on a missing
ledger — found in this reflection pass's first live run).

## The sequencing deviation, honored as declared

Tickets 3–7 ran as a sequential pipeline (4 → 6 → 5 → 3+7) rather than parallel lanes — they all
modify the same artifact package — and the directive's boundary held everywhere: no vendor name
entered `sift/` (the fixture demonstration's board is `example-board.invalid`), and every domain
sentence lives here.

## Round 4's opening moves — in order, all runnable from this repo plus your pool

1. Drop the live pool (and its four known-closed roles) where this repo can read it — or run these
   from the session that holds it.
2. `uv run --script skills/recruiting-support/scripts/calibrate.py bakeoff …` over the live pool;
   commit the decision record it emits; write the winner into `embedding.json`. That closes #408.
3. Same run with `--hybrid`: the lexical channel's honest yes-or-no lands in the same decision
   record. That closes #410.
4. `verify` against the live pool with the board APIs as liveness sources; the four known-dead
   roles seed `pool-archive/`, and the cadence suggestion switches from its fallback to a measured
   number. That completes #412's AC.
5. Then the real test: run a sourcing sweep **through the skill** — slot resolution, board tools,
   provenance — and report what worked, what didn't, and what to improve, as rounds 1–3 did.

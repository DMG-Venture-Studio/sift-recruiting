# Fixture profiles — synthetic, and never on the bench

Spec §11's three archetypes, written so the acceptance scenario can run without a real person's
file: an IC with a niche stack, an enterprise CIO, and an over-market executive.

**They are not people.** Every file carries `"fixture": true` and an `elicitation_notes.fixture`
line saying so and naming who authored it. No name, employer, domain or contact here belongs to
anyone; the two ids (`priya-backend-ic`, `morgan-over-market-exec`) are the ones
`../../skills/coverage/assets/example-sourcing.jsonl` already scopes its example rows to, so the
coverage reading and the re-plan compose against the ledger the coverage skill ships.

**Why a subdirectory rather than a flag.** `mcp/server.py`'s bench reads `glob("*.json")`, which is
not recursive — so a fixture in here can never be listed by `search_plan`, `coverage_report` or any
other served tool that reads the bench, and `plan.py --profiles profiles/fixtures` is a separate
run from `plan.py --profiles profiles`. A `--fixtures` flag on the real bench would have put the
two one typo apart.

`plan.py derive` writes a real `search_plan` onto these, and that is the point: the plan a fixture
carries is the artifact AC-1 reads.

**Reading them through the served surface.** `mcp/server.py` takes its bench from
`$RECRUITING_BENCH_DIR`, so `RECRUITING_BENCH_DIR=profiles/fixtures` is how §11's served half is
exercised against these three — that is how this change proved the `search_plan` tool's three
refusals (`not_elicited`, `plan_missing`, `plan_stale`) and the plan that turns it green. The
default stays `profiles/`, so nothing here is on the bench unless someone says so out loud.

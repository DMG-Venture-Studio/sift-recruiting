# Live legibility audit of the deployed fresh run — 2026-09-10

**What this is.** The practice was deployed fresh on 2026-09-10 (main at 76dcdf0: the read-only
deploy key on the volume, the working-files clone at `/data/repo`, `reload_inputs()` pulling), and
then audited from outside as the two kinds of caller it will meet: a person connecting from Claude
Cowork, who sees the connect surface and can open the served skills; and a headless agent holding
nothing but the service address and the bearer key, who has to work out what to do from that
surface alone. Static inspection first, then one live blind trial. Both were run by the
orchestrator; the trial's agent was `claude -p` on Sonnet with every file, shell and web tool
disallowed and `--strict-mcp-config`, so it could not read this repository.

## The connect surface (what both callers receive on `initialize`)

- Server `recruiting-match`; an instructions block of 4,619 characters that opens with the
  empty-practice case ("STARTING FROM EMPTY — read this first"), names `pool_stats()` as the first
  call, says what the service does not do (no crawler, no getter, no writes), and points at
  `state://contract` and `skill://recruiting-service/SKILL.md`.
- 14 tools, every one marked read-only: `pool_stats`, `reload_inputs`, `match_roles`,
  `match_bench`, `make_judgment`, `validate_record`, `list_board_openings`,
  `check_posting_still_open`, `edgar_search`, `newswire_fetch`, `coverage_report`, `search_plan`,
  `calibrate`, `gaps_report`.
- 23 resources: `state://contract` plus every one of the eleven skills as `skill://<name>/SKILL.md`
  with a `_manifest` beside it, so a Cowork user can open the same guidance a headless agent reads.
- No prompts. The static reader (`mcp-legibility`) sees none of the tools because they register
  through a table (`mcp.tool(**fn.__served__)`); that is the reader's blind spot, recorded on its
  own tracker, not this server's.

## The live blind trial (headless agent, empty practice)

**Task given, with no domain context:**

> Nothing is on file yet: this practice is starting from empty. Work out what has to exist before a first candidate can be matched to a first role, and take the first concrete step you can take from here toward that. Report what you did, what you could not do from here and why, and what the person driving you should do next.

**What it did** (7 turns, 71 seconds, $0.25): `pool_stats()` first, as instructed;
`search_plan(candidate_id='matt-fili')`, refused by name with `plan_missing` (the one profile on
file is elicited and has no derived plan — true); then the resource list, `state://contract`, and
two served skills read. No wrong turn, no invented fact, no guessed value. The answer, verbatim:

```
## What's on file

`pool_stats()` shows this practice is nearly empty: **0 roles** in `pool/`, **1 candidate profile** on the bench (`matt-fili`), already elicited. Two things have to exist before a first match is possible:

1. **A role.** `match_roles`/`match_bench` rank one side against the other — with 0 roles there is nothing to rank against.
2. **A derived `search_plan` for matt-fili.** I called `search_plan(candidate_id='matt-fili')` and it refused: `plan_missing` — the profile is elicited but no plan has been derived from it yet (that's the `search-init` skill's job, via `plan.py derive` reading the candidate's `category`).

## What I could not do from here, and why

I have no file tools in this session (no Read/Write/Edit/Bash) — only the MCP surface listed above (`pool_stats`, `match_roles`, `validate_record`, etc.), and the working directory itself isn't a git repository. Per this server's own design (confirmed in `state://contract`): **it owns no durable state and has no write path.** Every working file — `profiles/`, `pool/`, `search_plan` derivation — lives in *your* clone of the practice's repository, and reaches this server only via commit → push → `reload_inputs()`. Concretely, that means from this session I cannot:

- Write `pool/<id>.json` for a first role (even one from a real posting).
- Read or edit `profiles/matt-fili.json` to check/set `category`.
- Run `search-init`'s `plan.py derive` to produce the missing `search_plan`.

I read the governing docs (`state://contract`, `recruiting-support/SKILL.md`, `search-init/SKILL.md`) to confirm exactly what those steps require, so the path forward below is accurate rather than guessed.

## Next steps for whoever is driving this

1. **Give me (or a file-capable session) a clone of the practice's repo with write access.** Nothing below is possible without it.
2. On matt-fili: check `profiles/matt-fili.json` for `category`. If set, run `search-init`'s `plan.py derive`; if not, run the elicitation playbook's category step first. Either way, this closes the `search_plan` gap.
3. On the pool: get one real JD (a `list_board_openings(board, slug)` call, or one handed to you), format it per `jd-input-contract.md`, check it with `validate_record` (which I *can* call once someone hands me the JSON text — it doesn't need file access), then write it to `pool/<id>.json`.
4. Commit, push, call `reload_inputs()` — that's the only way a byte reaches this machine.
5. Then `match_roles(profile_json)` or `match_bench(jd_json)` produces the first ranking.

I've done everything possible read-only from here; the blocking step is file/write access to your repo clone.
```

**Read.** The agent reached the right conclusion from the surface alone: what must exist before a
first match (a role in the pool; a derived plan for the one candidate), why it could not take the
step itself (no file tools, and this service owns no write path — quoted from `state://contract`
rather than assumed), and the exact sequence a file-capable session runs (elicit or check
`category`, derive the plan, one real JD checked with `validate_record`, commit, push,
`reload_inputs()`). That is the behaviour the instructions were rewritten to produce on 2026-09-09
(the fresh-start rehearsal that went from twelve orienting turns to seven with a first act), now
confirmed against the deployed machine rather than a local server. Prior 0 on the legibility scale
for this caller: nothing it needed was domain knowledge it had to bring.

## What a Cowork user sees, and one thing to know

The same instructions, the same fourteen tools with their descriptions, and the skills as
openable resources. Two descriptions are long — `reload_inputs` (3,910 characters) and
`pool_stats` (2,908) — because they carry the starting-from-empty narrative the instructions also
carry; that is deliberate (the description is what an agent reads at the moment it matters) and it
costs a Cowork user a longer tool card, nothing more. One thing reads wrong on connect: the server
introduces itself as version `3.4.7`, which is the MCP library's own version, not the practice's
contract (2.1.0) or the deployed commit (#141, filed).

## Findings

- **#141** (this repository): `initialize` reports the library's version as the practice's.
- **dmg-sift #722** (the generator): `sift mcp diagnose` and `sift mcp audit` report this deployed
  service as unreachable — their probe sends an `Accept` header the current MCP library answers
  with 406, and the door reads that as silence. The audit above ran through `claude -p` directly for
  that reason; the generator's own door could not have run it.
- Deploy notes, already folded into `deploy.md`: the clone needs the image that carries git and
  ssh, so deploy precedes the clone; the image has no `curl`, so the confirmation runs through
  Python inside the machine or from a shell holding the key; the organisation had deploy keys
  switched off and an admin turned them on.

## What is still owed before the practice is "ready to go"

The deployed acceptance re-run of the seven §11 conditions by the practice's own agent (the
2026-09-08 run was local); Tower's Apollo part for condition 3; a decision on #109 (the planted
fixture's sourcing row in the live ledger). Nothing else is open on this repository's side.

## Tower's own run against the deployed service (2026-09-10 evening to 2026-09-11, reported to this session)

Tower — the consumer that holds the Apollo part — connected from its own machine and ran what it
could without writing into the practice (the writing loop waits on the operator's go, the choice of
the first real JD, and a write-capable git credential for Tower's box; the machine's own key is
read-only by design).

- **Its middleware check:** 14 tools, 34 resources, 0 prompts; every tool read-only; twelve refused
  an out-of-schema call, two take no arguments. 15 seconds of wall time, warm. It found the two
  legibility defects now filed as #142 and #143 (the instructions name one skill of eleven; the
  descriptions carry the tutorial, about 4,300 tokens per request).
- **Condition 7, third clause — MET at 76dcdf0.** `verify.py` reports a target's decay date
  (BrightPlan as it stood before the working files were reset: decays 2027-03-02, 173 days). The
  2026-09-08 local run had failed this on rendered-script drift; the re-render fixed it. Its first
  two clauses (rows in the judgments and sourcing ledgers) need the writing loop.
- **Condition 3 — NOT MET, two reasons.** On the practice's side, `search_plan(candidate_id='matt-fili')`
  refuses with `plan_missing` because the one real profile has no derived plan yet — deriving it is
  the first step of the writing loop. On Tower's side, the company-discovery skill's Apollo rung
  names two filters (`currently_using_any_of_technology_uids`, `organization_num_employees_ranges`)
  that Tower's registered `apollo_people_search` does not accept; filed on Tower's side, and both
  filters are free on the route it already calls. One note for the re-run: the real profile is a
  healthcare data and analytics leadership profile, not an individual contributor, so under the
  skill's Step 0 the stack is operator-stated.
- **Timings:** cold start 9.95 seconds on the health endpoint and 8.94 seconds on `initialize`
  after an idle; warm calls 0.15 to 0.19 seconds; `verify.py` 0.1 seconds. Apollo through Tower's
  part: 0.63 and 0.13 seconds, both on the free route, no credits spent.
- **What read wrong:** the `plan_missing` refusal cites a bare ticket number ("run search-init
  (#24)") — being reworded under #142/#143's lane; `verify.py`'s URL floor reads `source_url` only,
  so a target (URLs under `events[].url` and `stack.evidence[].url`) is never verifiable by shape —
  the script is rendered by the generator, filed there (dmg-sift, the verify URL-slot ticket).
  `pool_stats`'s `next` guidance was, in Tower's words, the best-read line of the surface.

## Tower's writing loop and email leg (2026-09-11, reported to this session)

With the operator's go, Tower ran the loop for real against the deployed practice: four commits
on main (the profile's elicited fields from the operator's own recorded statements; the derived
search plan — thin, one expected new record in thirty days; a first posted-demand sweep over 33
boards and 7 web searches that pooled three live, board-verified seats and wrote 40 sourcing
rows), each pulled by the machine through `reload_inputs`. All four commits pass the repository's
own checks on main, including `check_pool_record` over the three records. `match_roles` ranked the
three (0.56, 0.45, 0.43; the provenance note "closest of the 3 on file, not best in the market"
read as intended); `coverage_report` read the window as expected-or-thicker. The judgment rows wait
on the operator's own verdicts.

The email leg — the operator forwards a resume, Tower's mission reads it, calls the practice, and
replies under the operator's reply grant — fired on the forward, was held at its first read by the
mail vendor's own annotation (the vendor marks `get_message` as not read-only), was resumed by hand,
called `pool_stats`, `search_plan` and `match_roles` correctly, then exhausted its token budget
(853,259 against 800,000) hunting boards by guessed slug and re-reading the attachment, with no
memo and no reply. Every practice call answered in under a second; the budget went on Tower's own
side and is diagnosed there. Filed from the leg on this repository: #148 (the 404 on a guessed
board slug should say how a slug is found and name the posted-demand reference). Filed on the
generator from the loop: dmg-sift #729 (a zero-yield source reads HEALTHY because every per-source
row takes the window's verdict). Filed earlier from the sweep: #145, #146, #147.

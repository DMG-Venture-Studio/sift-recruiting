# Deploying sift-recruiting as a wake-on-request MCP service

The shape is one Fly machine that sleeps until the practice asks it something, wakes on the
request, answers, and goes back to sleep. The topology is the owner's spec, recorded in
`field-reports/2026-09-01-fly-deploy-plan.md`; this file is the runbook for it. The fleet that
drives this needs to know two things and no more: a URL (`https://<app>.fly.dev/mcp`) and a key
name (`SIFT_RECRUITING_MCP_TOKEN`).

**The service is live.** `sift-recruiting.fly.dev/health` answers behind the bearer gate — an
unauthenticated probe gets a 401, exactly as designed — and the deployment-audit skill's worked
audit (`skills/deployment-audit/references/worked-audit-2026-09-04.md`) confirms real writes
reached the volume through it. **This file itself was written before that deploy happened**, with
`flyctl` installed and unauthenticated on purpose: everything below marked "unverified" or "the
operator's to confirm" describes what that first-deploy session could not check for itself, not
the service's current state. See [What was actually verified](#what-was-actually-verified) for
what was confirmed locally at the time, and **Redeploying**, below "First deploy", for what a
later change to this repository needs.

---

## Egress is empty, stated so the fact travels

The owner accepted a single-machine compromise while this ran a working-files clone, on the
condition that the compromise be said out loud; #157 closed it, so this section now says what is
plainly true rather than what is intended, and it is also written into `fly.toml` where an
operator will meet it again:

**This machine reaches no host at all.**

Until 2026-09-14 (#156) this list carried three board hosts, EDGAR and the two press wires; the
owner ruled that day that this server owns no egress at all, the same argument #95 already applied
to Apollo, extended to everything this machine still reached. `github.com` was the one host left
after that — the volume held a clone of this practice's repository and `reload_inputs` ran `git
pull --ff-only` in it, the only path a file the agent committed had to the machine that read it.
**#157 is what removed it.** There is no clone, no deploy key, and no `reload_inputs` any more: a
corpus reaches this machine by `load_corpus(records)`, pushed BY VALUE over the same MCP
connection every other tool already uses. The falsifying scenario #118 stated when the clone was
built — *if this machine must stay zero-egress, one more host is one too many and this design is
wrong* — is resolved by removing the host rather than by living with it.

Two things that would otherwise be on that list have been removed by construction rather than by
promise:

- **The model host.** The embedding model is baked into the image at build time, so no model is
  ever downloaded at run time.
- **PyPI.** Every `uv` environment the server needs is warmed at build time and `UV_OFFLINE=1` is
  set for the run stage, so a dependency fetch cannot happen on a running machine — it fails at
  build instead. Verified: the image ranks the example corpus under `docker run --network none`.

**Apollo is not on the list at all — and on 2026-09-08 that sentence was briefly false, then ruled
true again.** That morning the owner placed `APOLLO_API_KEY` in this app's Fly secrets through a
Doppler sync and this machine made one live authenticated call to `api.apollo.io` — the measurement
#34 asked for, and the proof that a headless path exists. That afternoon he ruled where that path
lives: **not here.** Apollo I/O belongs to the agent that drives the practice, as a declared part on
its own box, with its own key; this machine matches and holds no Apollo credential. The key placed
here that morning is removed as part of the same ruling. Evidence and ruling:
`field-reports/2026-09-07-fly-headless-apollo-session.md`.

**The three board hosts, EDGAR and the two press wires are gone the same way, since #156.** Cycle
8 (#14-#17) had declared EDGAR (`efts.sec.gov`) and the two press wires (`globenewswire.com`,
`prnewswire.com`) as capture connectors this server could reach, gated on
`$SIFT_RECRUITING_CONTACT`; the board hosts (`boards-api.greenhouse.io`, `api.ashbyhq.com`,
`api.lever.co`) carried no gate at all and were reached by construction whenever a sweep named a
slug. The owner's 2026-09-14 ruling (#156) applied #95's argument to all five: the variable is
**deleted, not merely unset**, and the four served tools that read those hosts
(`list_board_openings`, `check_posting_still_open`, `edgar_search`, `newswire_fetch`) are deleted
with it. `connectors/boards.declaration.json`, `connectors/edgar.openapi.json` and
`connectors/newswire.feeds.json` stay as declarations of those surfaces, read by
`skills/posted-demand` and `skills/hiring-triggers` so the consuming agent's own toolset knows what
to build — never mounted, proxied, or reached from this repository, the same shelf
`connectors/apollo.connector.json` has held since #95.

So today's egress list is empty, by construction rather than by promise, the same way the model
host, PyPI, the board hosts, EDGAR, the press wires and now `github.com` were all removed.
`api.apollo.io` is reached by the consuming agent's own declared part, from its own box, and is
not on this machine's list.

**Two surfaces, and only one of them refuses.** Measured 2026-09-07 and re-confirmed 2026-09-08:
*Apollo's hosted MCP*, `https://mcp.apollo.io/mcp`, which is what
`connectors/apollo.connector.json` proxies, genuinely cannot be held headlessly — Apollo advertises
`client_credentials` but strips it from a registered client and answers `unauthorized_client` when
it is used, offers no device-code flow, routes its only remaining grant through a browser consent
page behind a loopback redirect, and rejects a valid API key as a bearer with `401 invalid_token`.
Apollo's *REST API* has none of those problems: a static `x-api-key`, which Apollo's own docs point
headless agents at.

**On 2026-09-08 this machine used it, once, to prove it could.** `POST
api.apollo.io/api/v1/mixed_people/api_search` from machine `83e220f77d6668` in `iad` returned `200`
and 30,261 matches at **zero credits**, with last names masked and no email or phone in any row.
That is the measurement; it is not the deployment. The owner ruled the same day that Apollo I/O
lives with the consuming agent as a declared toolset part on its own machine — one key per agent
box, every call journaled under the agent's own identity, and by his requirement every candidate-
or hiring-manager-facing write held for a human before it dispatches — and not on the matcher. The
reasons, stated here because this section is where an operator meets them: the served MCP has one
shared bearer and attributes nothing, so an Apollo call made from here is a call nobody can
attribute; and a hosted service owns its domain, and this service's domain is matching, not Apollo
transport. (An earlier draft of this section said Apollo keys are "often master-scoped"; that was
wrong — they are scoped by default.) Full evidence and the ruling's record in
`field-reports/2026-09-07-fly-headless-apollo-session.md`.

**The four act-on-it tiers and the reveal are declared now (owner's ruling, 2026-09-09, #129 and
#130), and the gate is still the consumer's, never this machine's.**
`connectors/apollo.connector.json` marks five transforms `hitl: gate` and enabled —
`sequence_create`, `sequence_update`, `sequence_add_contacts`, `email_send`, and `people_match` (the
reveal) — and `practice.json` at the repository root holds which tiers this practice has chosen and
the reveal's per-session cap. Declaring a transform gated and enabled is this repository's statement
of what it would call; asking the person before it acts is Tower's part, on its own machine, and
this machine still mounts no Apollo connector, holds no Apollo credential, and sends nothing itself.

**Even an empty list is policy, not enforcement.** Fly has no built-in egress firewall, and
nothing in this repository blocks a single outbound packet. A process on this machine that wanted
to reach some other host could, and would not be stopped — what changed with #157 is that nothing
in this repository's own code tries: there is no deploy key left on this volume to abuse, no clone
to push into instead of pull from, and no host this server's own tools dial. That is a fact about
the code rather than a promise about behavior, and it is stronger than the read-only key ever was,
but it is still not a firewall.

What buys real enforcement is the two-machine split this round deliberately defers — a
zero-egress matcher holding the volume with the résumés, a boards-only sourcer holding nothing,
and a private network between them — or an egress proxy placed in front of this one machine.
Until one of those exists, this section is the whole of the control.

---

## Route 1 — try this first: `fly mcp launch`

Fly ships an experimental launcher that creates the machine, fronts a stdio MCP process with
HTTP, and sets bearer auth in one step. If it works for this repository it is strictly less to
maintain than route 2, so it is worth ten minutes before falling back.

    fly mcp launch "uv run --script mcp/server.py" \
        --name sift-recruiting --region iad \
        --auto-stop stop --bearer-token \
        --volume sift_recruiting_data:/data \
        --vm-size shared-cpu-2x --vm-memory 2048

Those flags are real — they are `flyctl mcp launch --help` on **flyctl v0.4.78**, which is what
this repository was prepared against. Notably `--volume` exists, so the launcher is not
disqualified by the volume mount the way the plan guessed it might be.

**What to expect, honestly.** The launcher builds a machine around a *stdio command*, and this
server's stdio command is not self-contained: it needs the repository's nine rendered scripts,
one warmed `uv` environment per script, and an 87 MB embedding model on disk before the first
tool call can return. `--setup` can run commands before launch and `--image` can supply a
prebuilt image, but by the time you have written either you have re-derived route 2's Dockerfile
in flags. So the realistic outcomes are:

- it works, and this repository's `Dockerfile`/`fly.toml` become unused — delete them and say so;
- or it fights the model bake, the script environments, or the mount, and you fall back below.

Route 1 was not run. It needs an authenticated Fly account, which this session did not have.

**What route 1 is not, so nobody pulls this thread twice.** `fly mcp launch`, `fly mcp wrap` and
`fly mcp proxy` authenticate the caller reaching *this* server — `--bearer-token`, `--user`,
`--password` — and Fly's own docs say of the alternative that "OAuth is substantial overkill for
this purpose". None of them obtains, holds or refreshes a session with an upstream service, and
`--secret` / `--file-secret` are plain `NAME=VALUE` storage rather than an OAuth client. So route 1
has no bearing on whether this machine could reach Apollo; that was researched separately on
2026-09-07 and answered no, above.

---

## Route 2 — the fallback, which is what this repository actually builds

Three artifacts, all committed here:

| file | what it is |
|---|---|
| `mcp/server.py` | grew an opt-in transport switch: `MCP_TRANSPORT=http` serves streamable HTTP; unset, it is stdio exactly as before |
| `Dockerfile` | uv base, repo copied, model baked, script environments warmed, `/data` expected |
| `fly.toml` | the topology above, with the egress caveat in its own comments |

The switch is additive and provably so. With `MCP_TRANSPORT` unset the module runs `mcp.run()`
and nothing else changes — a full stdio transcript (initialize, `tools/list`, a `pool_stats`
call) hashes identically across the change. The plugin manifest, which launches this server over
stdio, is untouched and needs no edit.

### Three decisions the plan did not spell out

**Bearer auth is a hand-written ASGI gate, not FastMCP's `StaticTokenVerifier`.** That class
exists and would have been one line, but its own docstring says "never use this in production".
The gate in `mcp/server.py` sits outside the MCP app, compares with `hmac.compare_digest`, and
returns `401` with a body that says only `{"error": "a bearer token is required"}` — no tool
name, no path, no count, because that body is the one thing an unauthenticated caller is
guaranteed to see. If `SIFT_RECRUITING_MCP_TOKEN` is unset the process **refuses to start**
rather than serving a résumé corpus through an open door.

**The service is stateless.** A stateful MCP session lives in the machine's memory, and
`auto_stop_machines = "stop"` guarantees the machine stops. Measured, not assumed: a session id
issued before a restart comes back `404 Session not found` afterwards. Every tool here is pure
request/response, so `stateless_http=True` costs nothing and lets a woken machine answer the
first request it is handed, with no re-initialisation dance in the fleet.

**No health check.** The only served path is `/mcp` and an unauthenticated probe of it gets a
401 by design, so a check would have to carry the key. A passing check on a timer would also
wake the machine forever, which is the opposite of the point. The liveness signal for this
service is a real request.

---

## First deploy

Everything below is the operator's to run; none of it has been run.

**1. Create the app and its volume.** The volume's region must match `primary_region` in
`fly.toml`, and the app name there must be free across Fly — edit both before starting.

    fly apps create sift-recruiting
    fly volumes create sift_recruiting_data --region iad --size 1 \
        --scheduled-snapshots --snapshot-retention 7

**2. Issue and set the bearer key.** Generate it locally; it should never be typed by a human or
committed anywhere.

    fly secrets set SIFT_RECRUITING_MCP_TOKEN="$(openssl rand -hex 32)"

Read it back once, to hand to the fleet, from wherever you generated it — Fly will not show you
a secret's value again. `fly secrets list` shows names and digests only, which is the point.

**3. Deploy, passing the commit you're building from.** `Dockerfile` takes `GIT_SHA` and
`GIT_BRANCH` as build arguments and bakes them in; `/health` reports them back (#26). Neither has
a default worth trusting for a real deploy — the Dockerfile's own default is `unknown`, for a
plain `docker build .` with no args — so always pass them explicitly:

    fly deploy \
      --build-arg GIT_SHA="$(git rev-parse HEAD)" \
      --build-arg GIT_BRANCH="$(git branch --show-current)"

**4. There is nothing to seed.** The volume starts empty and stays that way until a caller pushes
a corpus. See [Starting a fresh run](#starting-a-fresh-run) for what the consuming agent does —
there is no clone to put on the volume and no operator step here at all (#157).

**5. Confirm the four things that matter.** The first three are the plan's own acceptance
checks; run them in this order.

    URL=https://sift-recruiting.fly.dev/mcp
    TOKEN=<the key from step 2>

    # a. a request with no key is refused, and the refusal says nothing about the corpus
    curl -sS -i -X POST "$URL" -H 'Content-Type: application/json' \
      -H 'Accept: application/json, text/event-stream' \
      -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"curl","version":"0"}}}'

    # b. a request with the key wakes a stopped machine and round-trips a tool
    curl -sS -X POST "$URL" -H 'Content-Type: application/json' \
      -H 'Accept: application/json, text/event-stream' -H "Authorization: Bearer $TOKEN" \
      -d '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"pool_stats","arguments":{}}}'

    # c. the machine puts itself back to sleep when idle, and wakes again on the next request
    fly machine list          # watch it reach `stopped`
    # ...then repeat (b) and watch it start

    # d. the image just deployed is the commit step 3 built from
    curl -sS -H "Authorization: Bearer $TOKEN" https://sift-recruiting.fly.dev/health
    # -> {"status": "ok", "sha": "<the GIT_SHA passed to fly deploy above>", "branch": "..."}

Expect (b) to be slow the first time after a stop — that is the cold start, and it is the cost
the topology trades for a zero idle bill.

**An explicit stop and an idle stop are not the same event for a client** (measured by the
consuming agent, 2026-09-14). Stopped on purpose under an open session, the next call fails at
once. Left to the platform's idle timer under an open session, the next call hung 177 seconds
before failing — the explicit stop closes the connection, while the idle path can leave it
half-open, and a half-open connection is what a client waits on forever. Write any timeout or
retry against the slow case, not the fast one. Since 2026-09-14 this machine suspends rather than
stops, which removes most of this for a client holding a session; the caution stands for anything
that still meets a stop.

**An open session does not keep the machine awake, measured 2026-09-14** on a machine running this
same posture (stop when idle, no minimum running). A client held one connection open and idle, then
called again on it: at 5 and at 10 minutes the call answered in 0.2 seconds; at 16 minutes it hung
for 177 seconds and failed with the connection closed; at 24 minutes it failed immediately. So the
machine stops between ten and sixteen minutes even while a session is open, and the first call after
that does not wake it — it fails, and the caller must reconnect. Any consumer that holds a session
across a quiet period meets this. Reconnect rather than retry on a closed session, and treat a hung
call on an old session as the stop rather than as the service being slow. `fly logs` shows the wake.

---

## Redeploying

**A redeploy is required after any change to `skills/` or `mcp/`** — the image is built once and
served from what it baked; editing a file in this repository changes nothing already running
until `fly deploy` runs again. Repeat step 3 above with the new commit's SHA and branch, then
check (d) — that is the whole redeploy.

**A redeploy is NOT how a corpus reaches the machine, and never has been since #157.**
`targets/`, `profiles/`, `pool/`, `sourcing.jsonl`, `judgments.jsonl`, `relationships.jsonl` and
`scoping/session.json` are the practice's own working files, in its own repository, and none of
them lives on this volume at all — the pool and bench a ranking runs against arrive by
`load_corpus(records)`, pushed BY VALUE on the call that needs them, no deploy, no operator, no
clone, no sftp. The image carries the code and the skills; the caller carries everything else,
every time.

`skills/deployment-audit/scripts/served-sha.sh` runs check (d) as a standing audit rather than a
one-off: it compares `/health`'s reported SHA against `origin/main`'s head and says `MATCH` or
`DRIFT` by name, so "are the served skills current?" never again needs guessing from `deploy.md`
or the image reference (which encodes no SHA either).

---

## Starting a fresh run

**Since #157 there is no clone, no deploy key, and no operator step before an agent can start.**
A corpus reaches this machine by `load_corpus(records)` alone, pushed BY VALUE over the same MCP
connection every other tool already uses. The machine is ready the moment it is deployed.

### The owner's one-time action

**Retire the deploy key #118 issued** — it authenticated a `git pull` that no longer runs anywhere
in this server. This is the operator's to run; nothing in this repository calls `fly` or `gh` on
your behalf, and this session did not run these either:

    fly secrets unset SIFT_RECRUITING_DEPLOY_KEY
    gh repo deploy-key list --repo DMG-Venture-Studio/sift-recruiting
    gh repo deploy-key delete <id> --repo DMG-Venture-Studio/sift-recruiting --yes

The key materialized on the volume at `/data/.ssh/id_ed25519` goes with it — `fly.toml` no longer
mounts `/data/.ssh` at all, so a redeploy leaves nothing there to clean up by hand.

### The agent's loop

The agent needs three things now, not four: an MCP config carrying the URL and the bearer key, its
own working files (wherever it keeps them — no clone of this repository required any more), and
its own toolsets for anything this machine does not reach — Apollo especially, which lives with
the agent by the 2026-09-08 ruling (#95) and never here.

    pool_stats()                                  # read `next` — on an empty practice it names the first act
    <elicit or load>                              # a candidate record, or a role checked with validate_record()
    load_corpus(records)                          # pushes the corpus by value; returns corpus_digest
    match_roles(corpus_digest, ...) / match_bench(corpus_digest, ...)

There is no `reload_inputs` any more and nothing to carry as a baseline between calls: a
`load_corpus` call is itself the arrival of a corpus, not a re-read of one that moved on its own.

### What this changes about the machine, said plainly

- **It reaches no host at all** (#157). The egress section above is where that is argued.
- **It does not reach back to you.** There is still no push tool and no served write; a cached
  corpus is a copy of records the caller already owns, re-fetchable by calling `load_corpus`
  again.
- **`.dockerignore` is unchanged in spirit.** `pool/`, `profiles/` and `judgments.jsonl` still stay
  out of the image — the reason was always the published-registry audience, never the transport
  this section used to describe.
- **What `targets/` holds, said plainly (ruled 2026-09-09, #131, dissolving #55).** A company, the
  public events that put it on file, and — where a buyer or a likely decision-maker is known — an
  Apollo-sourced people snapshot (name, title, Apollo id, firm), never a contact detail and never a
  name lifted from a filing or a release. `targets/`, `relationships.jsonl` and `scoping/` were
  never read by a served tool even before #157 (`surfaces.targets` is deliberately unserved,
  chair's ruling 2026-09-07); `sourcing.jsonl` was, and `coverage_report` takes its content by
  value now instead.
- **`skills/` and `mcp/` are still served from the image.** `SkillsDirectoryProvider` and every
  script path resolve against `/app`. So a skill edit is still a redeploy, and `served-sha.sh` is
  still the thing that tells you whether the served skills are current.

---

## What the volume holds

**There is nothing to seed any more (#157), and this section replaces "Seeding the volume".**
Until #157 an operator could put files on the volume by hand for a machine with no git access — a
fallback beside the clone `reload_inputs` pulled. There is no clone left to fall back from: every
tool that used to read a directory now takes its records as an argument, so a file placed on the
volume by hand is a file no reader on this machine would ever open. The only way a corpus reaches
this machine is `load_corpus(records)`, from a caller that already holds the records — there is no
operator step, no scratch deployment special-case, and no restore path that seeds a corpus,
because the corpus was never this volume's to hold in the first place.

**What the volume holds instead:** `/data/corpus` (whatever `load_corpus` has cached, keyed by
digest, `CORPUS_TTL_HOURS` old at most) and its embedding caches, and `/data/rankings` — one JSON
file per ranking, written by `match_roles` and `match_bench` so a later `make_judgment` can
validate a pair without ranking it again. Since #82 a ranking trace carries the query record's
`id` and a hash of it, never the record's own body. Every one of these is derived and rebuildable
by calling the tool that made it again; nothing enforces `CORPUS_TTL_HOURS` beyond
`load_corpus`'s own best-effort sweep and nothing prunes `/data/rankings` at all, so **how to
prune either by hand**: `rm -rf /data/corpus /data/rankings` (or, to keep recent ones, `find
/data/rankings -name '*.json' -mtime +N -delete` for whatever `N` days an operator picks)
reclaims the space, and the next `load_corpus` or ranking call recreates what it needs — there is
no state to lose.

**The judgments ledger was never on this volume, and #61 is why.** The owner ruled on 2026-09-07
that the served surface owns no durable state: `make_judgment` validates a judgment against the
ranking that produced it and *returns* the row, and the practice appends it wherever it keeps its
own `judgments.jsonl`. Nothing served reads or writes `/data/judgments.jsonl`, and neither
`Dockerfile` nor `fly.toml` sets `RECRUITING_JUDGMENTS` any more — it does not exist as a variable
at all since #157, the same as every other per-input variable the clone used to need.

---

## Snapshots and restore

Fly snapshots the volume daily on its own; `snapshot_retention = 7` in `fly.toml` (and
`--snapshot-retention 7` at create time) keeps a week of restore points.

    fly volumes list
    fly volumes snapshots list <volume-id>
    fly volumes snapshots create <volume-id>        # before anything risky

Restoring makes a *new* volume from a snapshot rather than rewinding the old one:

    fly volumes create sift_recruiting_data --region iad --size 1 \
        --snapshot-id <snapshot-id> --scheduled-snapshots --snapshot-retention 7

Then destroy the stale volume once the machine is running against the new one and `pool_stats`
reports what you expect. Take a manual snapshot before any restore, so the state you are
abandoning is still recoverable if the restore turns out to be the wrong one.

**These snapshots are worth almost nothing now, and that is progress.** The judgments ledger used
to be ground truth that existed nowhere else; since #61 it lives in the practice's own repository
under version control, which is a better home than a nightly volume snapshot (`train.py` still
unlocks at thirty two-sided rows, but on the copy the practice committed). Since #157 the same is
true of everything else this volume holds: `/data/corpus` and `/data/rankings` are both derived
caches a caller rebuilds by calling `load_corpus` or a ranking tool again, and there is no
`/data/repo` and no `/data/.ssh` left to restore at all. What a restore buys back is a warm cache
— nothing a fresh call would not recreate on its own, just slower the first time after.

## Key rotation

The key is a shared secret with no expiry, so rotation is a deliberate act, not a schedule Fly
runs for you. There is exactly one key and one machine, so a rotation is a brief outage for any
fleet still holding the old value — do it in this order:

    fly secrets set SIFT_RECRUITING_MCP_TOKEN="$(openssl rand -hex 32)"   # restarts the machine
    # hand the new value to the fleet
    # confirm with check (a) and (b) above

Rotate when the value has been seen by anyone or anything that should not keep it, when someone
with access leaves, and when a fleet that held it is retired. `fly secrets list` will tell you
the digest changed; it will not tell you who still has the old one.

---

## What was actually verified

All of it locally, with no Fly account and nothing deployed *at the time this was written* — see
the correction below the table. Reproduce it with the commands in each row.

| # | Check | Result |
|---|---|---|
| 1 | stdio unchanged: full transcript (initialize, `tools/list`, `pool_stats`) diffed across the change | identical, same sha256 |
| 2 | `MCP_TRANSPORT=http` with no token | refuses to start, names the variable |
| 3 | misspelled `MCP_TRANSPORT` | refuses; never falls back to stdio silently |
| 4 | POST `/mcp` with no token / a wrong token | `401`, `www-authenticate: Bearer`, body names nothing about the corpus |
| 5 | POST `/mcp` with the token | initialize handshake returns; 9 tools listed, the same 9 as stdio |
| 6 | tool round-trip over HTTP: `pool_stats`, then `match_roles` | real ranking, 3 rows, the declared MiniLM model |
| 7 | a tool call carrying no session id at all | served — this is what a woken machine gets |
| 8 | `Host: sift-recruiting.fly.dev` against the bound socket | `200`; the Fly proxy's Host header will not be rejected |
| 9 | `docker build` | succeeds |
| 10 | image contents | no `pool/`, no `profiles/`, no `*.embeddings.json`, no ledger; `contract.json` present; 87 MB of baked model |
| 11 | `docker run --network none` + seeded volume, `match_roles` through MCP | ranks, and returns the host's exact scores (0.5240 / 0.5045 / 0.3355) |
| 12 | the image's own `CMD` on 8080 against `/data` | serves; refuses without the token; refuses to start with it unset |
| 13 | every `fly.toml` key and enum value | present in flyctl v0.4.78's own config schema |

**What could not be verified without the operator's Fly account, at the time this was written**:
the deploy itself; the cold start waking on first request; a `rank` through the served tool
against the *real* seeded volume; the machine stopping itself and waking on a second request;
and route 1 (`fly mcp launch`) doing anything at all. Those were checks 3 and 4 of the plan's own
verification list.

*Corrected: the deploy has since happened* — the service is live (see the note at the top of
this file) — *so most of this list is no longer open; it is kept as the record of what this
session itself could check without Fly access.* Whether route 1 was ever tried is not recorded
anywhere this file's author could find; route 2, above, is what is actually deployed.

**What #118 verified, and where** (2026-09-08, locally, against a bare repository and two clones —
no Fly, no secret, no deploy):

| # | Check | Result |
|---|---|---|
| 14 | every declared input resolves under `$RECRUITING_REPO_DIR` | 7 blocks, all under the clone; the per-input variables still win when set |
| 15 | agent writes a profile, commits, pushes, calls `reload_inputs` | `pulled: true`, `commit_before` → `commit_after`, `changed: ["bench"]`, no redeploy (AC-1) |
| 16 | the pull cannot run — no `$RECRUITING_REPO_DIR`, not a checkout, host unresolvable, diverged branches | each named in `pull_error`, `pulled: false`, and every input still counted and digested (AC-2) |

**What #118 did NOT verify, and it is the operator's:** everything in "Starting a fresh run" as it
stood then — the deploy key, the clone onto the volume, the redeploy, and a pull over SSH from the
machine. **None of that exists any more (#157)** — the deploy key, the clone and the pull are all
deleted, and "Starting a fresh run" describes `load_corpus(records)` instead. Rows 14-16 above are
kept as the record of what #118 itself measured, not as a description of the current mechanism.

**What #157 verified, and where** (2026-09-14, locally, `docker build` against this repository's
own Dockerfile — no Fly, no secret, no deploy):

| # | Check | Result |
|---|---|---|
| 17 | `docker build` with `git`/`openssh-client`/`ca-certificates` removed | succeeds — `uv` fetches its own build-time dependencies over its own bundled TLS, needing neither |
| 18 | `docker run --network none`, `load_corpus` then `match_roles` over the served HTTP transport | `load_corpus` returns a `corpus_digest`; `match_roles` against it ranks the pushed record and returns real scores — no host reachable, no clone, no repository read |

---

## Deliberately deferred

- **Egress enforcement.** Policy only, as set out above. The two-machine split is the fix.
- **The two-machine split** — a zero-egress matcher and a boards-only sourcer on a private
  network. This round is one machine by the owner's decision.
- **Running as a non-root user.** The container runs as root, which matches the ownership of a
  Fly volume mount and keeps the volume's derived caches — `/data/rankings` and the embedding
  caches beside the corpus — writable without a chown dance at boot. (It used to say "the ledger";
  since #61 there is no ledger on the volume, and the smaller claim is the true one.) Worth doing
  properly when the split above happens.
- **A retention or size policy for `/data/rankings`.** Nothing prunes it: a window is a decision
  nobody has made. `/data/corpus` no longer carries this deferral (#157) — `load_corpus` states a
  TTL (`CORPUS_TTL_HOURS`) and sweeps stale digests on every call — but the ranking-trace directory
  still has no retention policy at all.
- **Factory-side provisioning.** `fly.toml` and the `Dockerfile` live here, in the generated
  repository. Scoping Fly as a target — "launch to infrastructure" as an aspect of the CLI — is
  filed separately in dmg-sift, with this deployment as its worked example.

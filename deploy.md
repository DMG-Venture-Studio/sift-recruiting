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

## The egress compromise, stated so the caveat travels

The owner accepted the single-machine compromise on the condition that it be said out loud, so
here it is, and it is also written into `fly.toml` where an operator will meet it again:

**The machine that holds the résumés is also the machine that talks to the internet.**

Intended egress is three board hosts and nothing else — `boards-api.greenhouse.io`,
`api.ashbyhq.com`, `api.lever.co`. Two things that would otherwise be on that list have been
removed by construction rather than by promise:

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
its own box, with its own key; this machine matches and holds no vendor credential. The key placed
here that morning is removed as part of the same ruling. Evidence and ruling:
`field-reports/2026-09-07-fly-headless-apollo-session.md`.

**Since #14-#17 (cycle 8) the code also *declares* two more capture connectors that this server can
reach** — EDGAR (`efts.sec.gov`) and the two press wires (`globenewswire.com`, `prnewswire.com`) —
gated on one variable this deployed image sets to nothing:

- `$SIFT_RECRUITING_CONTACT` unset means EDGAR and both press wires stay unreached. Setting it
  (e.g. `sift-recruiting (you@example.com)`, the SEC's own required form) would open all three.

**Apollo is not one of them, and carries no gate at all (#95, the 2026-09-08 ruling).**
`mount_apollo()` and the `$SIFT_RECRUITING_APOLLO` variable that gated it are deleted: nothing on
this machine mounts, reaches, or holds a session with Apollo by any transport.
`connectors/apollo.connector.json` stays only as the practice's declaration of the vendor surface,
read by the served Apollo skill (`skills/recruiting-service/references/apollo-toolset.md`) so the
consuming agent's own toolset part knows what to call, by flat name — never mounted, proxied, or
reached from this repository.

So today's intended egress is the three board hosts above, by construction rather than by promise,
the same way the model host and PyPI were removed. `api.apollo.io` is reached by the consuming
agent's own declared part, from its own box, and is not on this machine's list.

**Two surfaces, and only one of them refuses.** Measured 2026-09-07 and re-confirmed 2026-09-08:
the *vendor's hosted MCP*, `https://mcp.apollo.io/mcp`, which is what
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
shared bearer and attributes nothing, so a vendor call made from here is a call nobody can
attribute; and a hosted service owns its domain, and this service's domain is matching, not Apollo
transport. (An earlier draft of this section said Apollo keys are "often master-scoped"; that was
wrong — they are scoped by default.) Full evidence and the ruling's record in
`field-reports/2026-09-07-fly-headless-apollo-session.md`.

**Everything else about that list is policy, not enforcement.** Fly has no built-in egress
firewall, and nothing in this repository blocks a single outbound packet. A process on this
machine that wanted to reach some other host could, and would not be stopped. Do not read the
three-host list as a control; read it as a documented intention that the operator upholds.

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

**4. Seed the volume** — it starts empty. See the next section.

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
the topology trades for a zero idle bill. `fly logs` shows the wake.

---

## Redeploying

**A redeploy is required after any change to `skills/` or `mcp/`** — the image is built once and
served from what it baked; editing a file in this repository changes nothing already running
until `fly deploy` runs again. Repeat step 3 above with the new commit's SHA and branch, then
check (d) — that is the whole redeploy.

`skills/deployment-audit/scripts/served-sha.sh` runs check (d) as a standing audit rather than a
one-off: it compares `/health`'s reported SHA against `origin/main`'s head and says `MATCH` or
`DRIFT` by name, so "are the served skills current?" never again needs guessing from `deploy.md`
or the image reference (which encodes no SHA either).

---

## Seeding the volume

The volume starts empty, and the image deliberately contains no corpus at all: `.dockerignore`
excludes `pool/`, `profiles/`, `judgments.jsonl` and the `*.embeddings.json` files. That
exclusion is load-bearing — a Docker build context is read off the filesystem, not off git, so
without it a working copy's real pool would be baked into a published image layer. Résumés do
not belong in a registry.

**From the operator's connected copy** (the normal case). Create the directories, then push:

    fly ssh console -C "mkdir -p /data/pool /data/profiles"

    for f in pool/*.json;     do fly ssh sftp put "$f" "/data/pool/$(basename "$f")";     done
    for f in profiles/*.json; do fly ssh sftp put "$f" "/data/profiles/$(basename "$f")"; done

`fly ssh sftp shell` gives an interactive session if you would rather drive it by hand.

**For a scratch deployment**, this repository's committed 3-and-1 example corpus is the fallback
seed. Note where it actually lives: the three example roles are skill assets, not corpus, and
`pool/` itself is gitignored.

    for f in skills/recruiting-support/assets/example-jds/*.json; do
        fly ssh sftp put "$f" "/data/pool/$(basename "$f")"
    done
    fly ssh sftp put profiles/matt-fili.json /data/profiles/matt-fili.json

**The ledger is not seeded, and since #61 nothing served reads or writes one on this volume.** The
owner ruled on 2026-09-07 that the served surface owns no durable state: `make_judgment` validates
a judgment against the ranking that produced it and *returns* the row, and the practice appends it
to its own `judgments.jsonl` and commits it. Nothing served reads or writes `/data/judgments.jsonl`,
and neither `Dockerfile` nor `fly.toml` sets `RECRUITING_JUDGMENTS` any more.

**So say the consequence plainly, because it is the state of the deployed machine and not a
temporary gap: this deployment reads no judgments ledger.** `pool_stats` reports it absent by name
(`present: false` with a note) and `gaps_report` refuses by name. `_ledger()` falls back to the
repository's own `judgments.jsonl` under `/app`, and `.dockerignore` excludes that file from the
image the same way it excludes `pool/` and `profiles/` — so a redeploy cannot supply this input
either, and nothing in this runbook pretends otherwise.

**Two ways to change that, both decisions rather than steps, so neither is written as a command
here.** Ship the practice's committed ledger inside the image (drop one line from `.dockerignore`
— which puts practice data in a published image layer, the thing that file exists to prevent), or
put a copy on the volume and point `$RECRUITING_JUDGMENTS` at it as a **read-only input** (which
puts the ledger back on the machine the ruling just took it off, though nothing served would write
it). #62's `reload_inputs` is the mid-session refresh for whichever input is declared; it does not
decide this. Until someone decides, the readers honestly report that they have nothing to read.

An old `/data/judgments.jsonl` from before this change is inert — nothing reads it and nothing
writes it. Take a snapshot, copy it into the practice's repository, then delete it.

**Where the pool and the bench live is not settled here.** They stay on the volume in this change;
whether résumés belong on the machine at all is #62's and the owner's, not this runbook's to
answer.

**What the volume holds now:** the corpus (`/data/pool`, `/data/profiles`), the embedding caches
beside them, and `/data/rankings` — one JSON file per ranking, written by `match_roles` and
`match_bench` so a later `make_judgment` can validate a pair without ranking it again. Every one of
those is derived and rebuildable; nothing prunes `/data/rankings` yet, so delete the directory to
reclaim the space (the next ranking recreates what it needs) rather than treating it as state.

**Confirm the seed landed** by calling `pool_stats` (step 5b above). It reports what it can read
and names any file it could not parse, rather than skipping it quietly.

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

The corpus is what these snapshots are for now. The judgments ledger used to be — it was ground
truth that existed nowhere else — and since #61 it lives in the practice's own repository under
version control, which is a better home than a nightly volume snapshot: `train.py` still unlocks at
thirty two-sided rows, but on the copy the practice committed. The pool and the bench can be
re-seeded from the operator's copy, and `/data/rankings` and the embedding caches are derived, so
what a restore really buys you is the corpus as of that day.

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
- **Factory-side provisioning.** `fly.toml` and the `Dockerfile` live here, in the generated
  repository. Scoping Fly as a target — "launch to infrastructure" as an aspect of the CLI — is
  filed separately in dmg-sift, with this deployment as its worked example.

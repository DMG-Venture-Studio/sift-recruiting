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

Intended egress is one host — `github.com` — and even that one is pending removal (#157). Until
2026-09-14 this list also carried three board hosts, EDGAR and the two press wires; the owner ruled
that day (#156) that this server owns no egress at all, the same argument #95 already applied to
Apollo, extended to everything this machine still reached.

**`github.com` is the line that design turns on, since #118.** The volume holds a clone of this
practice's repository and `reload_inputs` runs `git pull --ff-only` in it, which is the only path a
file the agent commits has to the machine that reads it. Before it, a declared input had no path
from its owner to its reader at all: an agent could elicit a candidate, commit the profile, push,
call `reload_inputs`, and be told bench count 0 forever, because the only thing that could change
that disk was an operator's `fly ssh sftp put`. The reach is read-only in both senses — a read-only
deploy key, and a fast-forward-only pull that can never write back — and it carries working files
only: a change to `skills/` or `mcp/` is still a redeploy. #118 records the falsifying scenario in
as many words: **if this machine must stay zero-egress, one more host is one too many and this
design is wrong**; #157 is what removes even this one host, replacing the clone with
corpus-by-digest.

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

So today's intended egress is `github.com` alone, by construction rather than by promise, the same
way the model host, PyPI, the board hosts, EDGAR and the press wires were all removed. `api.apollo.io`
is reached by the consuming agent's own declared part, from its own box, and is not on this
machine's list.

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

**Everything else about that list is policy, not enforcement.** Fly has no built-in egress
firewall, and nothing in this repository blocks a single outbound packet. A process on this
machine that wanted to reach some other host could, and would not be stopped. Do not read the
one-host list as a control; read it as a documented intention that the operator upholds. Nothing
stops a process here pushing to `github.com` rather than pulling from it — what stops it is that
the key on the volume is read-only, which is a property of the key and not of this machine.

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

**4. Put the working-files clone on the volume** — it starts empty. See
[Starting a fresh run](#starting-a-fresh-run), which is the normal path; "Seeding the volume"
below it is the fallback for a machine with no git access.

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

**A redeploy is NOT how a working file reaches the machine any more, and has not been since
#118.** `targets/`, `profiles/`, `pool/`, `sourcing.jsonl`, `judgments.jsonl`,
`relationships.jsonl` and `scoping/session.json` live in the clone at `$RECRUITING_REPO_DIR` and
arrive by `git push` plus a `reload_inputs()` call — no deploy, no operator, no sftp. The split is
worth holding in mind because the clone and the image are the same repository at two commits: the
clone carries the working files and the image carries the code and the skills, and only the second
of those needs you.

`skills/deployment-audit/scripts/served-sha.sh` runs check (d) as a standing audit rather than a
one-off: it compares `/health`'s reported SHA against `origin/main`'s head and says `MATCH` or
`DRIFT` by name, so "are the served skills current?" never again needs guessing from `deploy.md`
or the image reference (which encodes no SHA either).

---

## Starting a fresh run

**This is the normal path since #118, and it replaces seeding as the way working files reach the
machine.** The shape: the volume holds a **clone of this repository**, the agent writes into **its
own** clone and pushes, and `reload_inputs()` pulls. Nothing between those two is an operator.

Two halves. The first is yours and you do it once; the second is the agent's and it is the loop.

### The owner's one-time actions

**Run on 2026-09-10 against the live app, in the order below — which is not the order this
section first listed.** The clone needs `git` and `ssh` on the machine, and only the image step 3
deploys carries them (the image before it had neither, and step 2 failed there with "command not
found"), so deploy first, then materialise the key and clone. Two more things the run found: the
organisation had deploy keys switched off (`deploy_keys_enabled_for_repositories`), and an
organisation admin turned it on before the key could be registered; and the image carries no
`curl`, so the confirmation in step 4 runs through `python3` inside the machine or from your own
shell with the bearer key. The key is registered read-only on this repository as "fly volume
(read-only)", the private half is on the volume at `/data/.ssh/id_ed25519` and in the Fly secret,
and the local copy was deleted.

**1. A read-only deploy key for this repository.** Generate it locally, add the *public* half to
this repository's deploy keys on GitHub **with write access off**, and put the *private* half into
Fly as a secret. The private key never enters this repository and never enters the image.

    ssh-keygen -t ed25519 -N '' -C 'sift-recruiting fly volume (read-only)' -f ~/.ssh/sift_recruiting_deploy
    gh repo deploy-key add ~/.ssh/sift_recruiting_deploy.pub \
        --repo DMG-Venture-Studio/sift-recruiting --title 'fly volume (read-only)'
    fly secrets set SIFT_RECRUITING_DEPLOY_KEY="$(cat ~/.ssh/sift_recruiting_deploy)"

`fly secrets set` restarts the machine. `fly secrets list` will show the name and a digest, never
the value — which is the point, so keep the local copy until step 2 is done and then delete it.

**2. Deploy, because the image changed.** It installs `git` and `openssh-client` now — the clone in
step 3 needs both — and its environment points every declared input under `/data/repo`. Step 3 of
**First deploy**, unchanged:

    fly deploy \
      --build-arg GIT_SHA="$(git rev-parse HEAD)" \
      --build-arg GIT_BRANCH="$(git branch --show-current)"

**3. Materialise the key on the volume, and clone** — after step 2, on the image that carries `git` and `ssh`. The key has to be a *file* for `ssh -i` to
use it, and it has to live on the volume rather than in the image, so this writes it once out of
the secret Fly already holds. `fly.toml` points `$GIT_SSH_COMMAND` at both paths it creates.

Open a shell on the machine and paste the script. `fly ssh console -C` with this much nested
quoting is how an operator gets a mangled private key and a confusing failure three steps later:

    fly ssh console

    mkdir -p /data/.ssh && chmod 700 /data/.ssh
    printf '%s\n' "$SIFT_RECRUITING_DEPLOY_KEY" > /data/.ssh/id_ed25519
    chmod 600 /data/.ssh/id_ed25519
    ssh-keyscan -t ed25519 github.com > /data/.ssh/known_hosts

    ssh-keygen -y -f /data/.ssh/id_ed25519 > /dev/null && echo "the key survived"

    export GIT_SSH_COMMAND="ssh -i /data/.ssh/id_ed25519 -o IdentitiesOnly=yes -o UserKnownHostsFile=/data/.ssh/known_hosts"
    git clone git@github.com:DMG-Venture-Studio/sift-recruiting.git /data/repo

The `ssh-keygen -y` line is the cheap check: it prints nothing and exits 0 if the private key
survived the round trip out of the environment variable, and fails loudly if it did not. That
round trip was checked locally on 2026-09-08 and is byte-identical; the `fly` half is yours to
confirm. The `export` is for this shell only — the running server takes `$GIT_SSH_COMMAND` from
`fly.toml`.

**4. Confirm.** `skills/deployment-audit/scripts/served-sha.sh` says `MATCH` or `DRIFT` against
`origin/main`'s head. Then call `reload_inputs` once and read its `pull` block: `pulled: true`
with a `commit_after` is the whole confirmation, and any failure is named there in git's own words
rather than swallowed.

    curl -sS -X POST "$URL" -H 'Content-Type: application/json' \
      -H 'Accept: application/json, text/event-stream' -H "Authorization: Bearer $TOKEN" \
      -d '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"reload_inputs","arguments":{}}}'

**Two refusals you may meet, both reported rather than raised.** `detected dubious ownership`
means the clone's owner differs from the process's — `git config --global --add safe.directory
/data/repo` inside `fly ssh console` settles it. `Diverging branches can't be fast-forwarded`
means something wrote a commit into `/data/repo` that origin does not have; the clone is a reader,
so the fix is to discard the local commit (`git -C /data/repo reset --hard origin/main`), not to
merge it.

### The agent's loop

The agent needs four things, and a person has to give it all four: **its own clone** of this
repository, an MCP config carrying the URL and the bearer key, its own file tools, and its own
toolsets for anything this machine does not reach — Apollo especially, which lives with the agent
by the 2026-09-08 ruling (#95) and never here.

    pool_stats()            # read `next` — on an empty practice it names the first act
    <elicit or load>        # profiles/<id>.json, or pool/<id>.json after validate_record()
    git commit && git push  # in the AGENT's clone; this is the only path to the machine
    reload_inputs()         # pulls, re-reads, and reports `changed` per input
    match_roles / match_bench

`reload_inputs` takes the `snapshot` from a previous call back as `since`, and then every row
carries `before`, `after` and `changed`. The baseline is carried by the caller on purpose — this
server cannot tell two holders of its bearer token apart, so a baseline held here would be
consumed by whichever agent called first.

### What this changes about the machine, said plainly

- **It reaches `github.com`** (read-only, one deploy key, `--ff-only`). Since #156 that is the
  *only* host this machine reaches at all, and the egress section above is where that is argued.
- **It does not reach back to you.** There is still no push tool and no served write; the clone is
  a copy of files the agent owns, re-fetchable by cloning again.
- **`.dockerignore` is unchanged, on purpose.** `pool/`, `profiles/` and `judgments.jsonl` stay
  out of the image, and `pool/` being tracked in git now does not change that: what that file
  keeps résumés out of is a **published image registry**. A private git host and a private volume
  are not a registry, and the question of who may read them is answered by the deploy key and by
  Fly, not by a build-context exclusion.
- **What `targets/` holds, said plainly (ruled 2026-09-09, #131, dissolving #55).** A company, the
  public events that put it on file, and — where a buyer or a likely decision-maker is known — an
  Apollo-sourced people snapshot (name, title, Apollo id, firm), never a contact detail and never a
  name lifted from a filing or a release. Since 2026-09-09 `targets/`, `sourcing.jsonl`, `relationships.jsonl` and
  `scoping/` are in `.dockerignore` beside `pool/` and `profiles/`: the machine reads every declared
  input from the clone on its volume, so the image carries none of them.
- **`skills/` and `mcp/` are still served from the image.** The clone on the volume contains them
  too, and nothing reads that copy — `SkillsDirectoryProvider` and every script path resolve
  against `/app`. So a skill edit is still a redeploy, and `served-sha.sh` is still the thing that
  tells you whether the served skills are current.

---

## Seeding the volume

**This is the fallback, not the path.** Since #118 the working files reach the machine as a git
clone the server pulls — [Starting a fresh run](#starting-a-fresh-run), above. Use what follows
when that is not available: a machine with no git access, a scratch deployment, or a one-off
restore. Files put here by hand are outside the clone the readers now resolve under, so if you use
this route you must also point the per-input variables at where you put them — otherwise the
readers look inside `/data/repo` and honestly report nothing.

The volume starts empty, and the image deliberately contains no corpus at all: `.dockerignore`
excludes `pool/`, `profiles/`, `judgments.jsonl` and the `*.embeddings.json` files. That
exclusion is load-bearing — a Docker build context is read off the filesystem, not off git, so
without it a working copy's real pool would be baked into a published image layer. Résumés do
not belong in a registry. `pool/` is tracked in git since #118 and that does not soften this: git
here is a private repository read through a read-only deploy key, and a published image layer is
a different audience with a different answer.

**The paths below are inside the clone, and that is not cosmetic.** `fly.toml` points
`RECRUITING_POOL_DIR` and `RECRUITING_BENCH_DIR` at `/data/repo/pool` and `/data/repo/profiles`
since #118, so a file put at `/data/pool` is a file no reader on this machine opens. If you are
seeding because there is no clone at all, `mkdir` will make one that is not a git checkout and
`reload_inputs` will say so by name in `pull_error` on every call — which is honest, and still not
what you want. Prefer "Starting a fresh run".

**From the operator's connected copy.** Create the directories, then push:

    fly ssh console -C "mkdir -p /data/repo/pool /data/repo/profiles"

    for f in pool/*.json;     do fly ssh sftp put "$f" "/data/repo/pool/$(basename "$f")";     done
    for f in profiles/*.json; do fly ssh sftp put "$f" "/data/repo/profiles/$(basename "$f")"; done

`fly ssh sftp shell` gives an interactive session if you would rather drive it by hand.

**For a scratch deployment**, this repository's committed 3-and-1 example corpus is the fallback
seed. Note where it actually lives: the three example roles are **skill assets, not corpus** — they
live under `skills/recruiting-support/assets/example-jds/` and are marked `fixture`, so a ranking
warns that it ranked them. `pool/` itself is tracked in git since #118 and is empty on a fresh
practice, which is why the fallback still reaches for the assets rather than for it.

    for f in skills/recruiting-support/assets/example-jds/*.json; do
        fly ssh sftp put "$f" "/data/repo/pool/$(basename "$f")"
    done
    fly ssh sftp put profiles/matt-fili.json /data/repo/profiles/matt-fili.json

**The ledger is not seeded, and since #61 nothing served reads or writes one on this volume.** The
owner ruled on 2026-09-07 that the served surface owns no durable state: `make_judgment` validates
a judgment against the ranking that produced it and *returns* the row, and the practice appends it
to its own `judgments.jsonl` and commits it. Nothing served reads or writes `/data/judgments.jsonl`,
and neither `Dockerfile` nor `fly.toml` sets `RECRUITING_JUDGMENTS` any more.

**That paragraph named an open decision, and #118 closed it.** It used to end "this deployment
reads no judgments ledger", because the ledger reached the machine by no path at all and the two
ways to change that were both bad — ship practice data in a published image layer, or put a copy
on the volume that only an operator could ever update. Neither is needed now: the ledger the
practice commits is inside the clone at `/data/repo/judgments.jsonl`, so `_ledger()`'s own default
finds it and `$RECRUITING_JUDGMENTS` stays unset. `pool_stats` and `gaps_report` still report an
absent ledger by name, which on a fresh practice is the true answer rather than a gap.

An old `/data/judgments.jsonl` from before this change is inert — nothing reads it and nothing
writes it. Take a snapshot, copy it into the practice's repository, then delete it.

**Where the pool and the bench live IS settled now**, and by the same change: inside the clone,
written by the agent, committed and pushed. Whether résumés belong on this machine at all is still
the owner's question and not this runbook's — what changed is only that they arrive by git rather
than by sftp, and that they are the agent's copy rather than the machine's.

**What the volume holds now:** the working-files clone (`/data/repo`, which is where the corpus
and the bench live), the deploy key and its known_hosts (`/data/.ssh`), the embedding caches
beside the corpus, and `/data/rankings` — one JSON file per ranking, written by `match_roles` and
`match_bench` so a later `make_judgment` can validate a pair without ranking it again. Since #82 a
ranking trace carries the query record's `id` and a hash of it, never the record's own body, so
`/data/rankings` is not the résumé-bearing directory on this volume — that copy is only in the
clone. Every one of these is derived and rebuildable; nothing prunes `/data/rankings` yet, so **how
to prune it**: `rm -rf /data/rankings` (or, to keep recent ones, `find /data/rankings -name
'*.json' -mtime +N -delete` for whatever `N` days an operator picks) reclaims the space, and the
next ranking recreates what it needs — there is no state to lose.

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

**These snapshots are worth much less than they were, and that is progress.** The judgments
ledger used to be ground truth that existed nowhere else; since #61 it lives in the practice's own
repository under version control, which is a better home than a nightly volume snapshot
(`train.py` still unlocks at thirty two-sided rows, but on the copy the practice committed). Since
#118 the same is true of every other working file: `/data/repo` is a clone, and the origin is the
record. `/data/rankings` and the embedding caches are derived. So what a restore buys back is a
clone at an older commit — re-cloneable in a minute — plus `/data/.ssh`, which is re-materialised
from the Fly secret in one command.

The one thing a snapshot still protects is a file somebody put on this volume by hand and never
committed anywhere, which is precisely the state the fresh-run shape exists to stop.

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

**What #118 did NOT verify, and it is the operator's:** everything in "Starting a fresh run" —
the deploy key, the clone onto the volume, the redeploy, and a pull over SSH from the machine.
The commands are written; none has been run.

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
- **A retention or size policy for `/data/repo`.** The clone grows with the practice's history
  and nothing prunes it, the same posture `/data/rankings` has and for the same reason: a window
  is a decision nobody has made. A shallow clone is the obvious lever if it ever matters.
- **Factory-side provisioning.** `fly.toml` and the `Dockerfile` live here, in the generated
  repository. Scoping Fly as a target — "launch to infrastructure" as an aspect of the CLI — is
  filed separately in dmg-sift, with this deployment as its worked example.

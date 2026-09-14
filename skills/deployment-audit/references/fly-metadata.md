# What this Fly deployment exposes, and what it does not

App `sift-recruiting`, one machine, one volume, `iad`. Everything below was run on 2026-09-04; the
shapes are stable, the values will not be.

## Free — no machine start, no spend

| Surface | Command | What it actually gives you |
|---|---|---|
| **Account** | `flyctl auth whoami` | Who you are acting as. Run it first; an audit under the wrong account is silently empty rather than refused. |
| **App state** | `flyctl apps list` / `flyctl status -a sift-recruiting` | Name, owner, **status**, hostname, deployed image, and the machine table. |
| **Machine state** | `flyctl machine list -a sift-recruiting` | Id, STATE, region, image, **VOLUME id**, CREATED and **LAST UPDATED**. |
| **Logs** | `flyctl logs -a sift-recruiting --no-tail` | See the hard limits below. |
| **Snapshots** | `flyctl volumes snapshots list <vol-id> -a sift-recruiting` | Daily automatic snapshots, `snapshot_retention` = 7 days. The only historical state that exists. |
| **Config** | `fly.toml` in the repo | `[env]` paths, the `[[mounts]]` block, and the autostop settings that explain machine behaviour. |

**`LAST UPDATED` on a stopped machine is real evidence.** It is when the machine last changed state,
so a stopped machine with a recent timestamp *ran* recently — which survives the log rotating away.
On 2026-09-04 the machine read `stopped`, `LAST UPDATED 2026-09-04T13:25:16Z`, and that alone
established the service had served traffic that day.

## The log — four limits, all load-bearing

`flyctl logs --no-tail` returns the recent buffer. On this deployment that meant **one boot window**
(13:17:51–13:25:15Z), because the machine wakes on request and stops when idle.

1. **No archive and no sink.** Grep `fly.toml` and `deploy.md` for `logtail|datadog|sentry|axiom|betterstack` — zero hits. Once the buffer rolls, the requests are gone. In the 2026-09-04 audit the writes under investigation (01:42Z) were already unrecoverable twelve hours later.
2. **The source IP is always the Fly proxy.** Every access line read `172.16.25.42:<port>`. Uvicorn logs its peer, and its peer is the edge proxy. Fly does forward `Fly-Client-IP` / `X-Forwarded-For`, but `mcp/server.py` reads only the `authorization` header and logs nothing. **Every caller is byte-identical in this log.**
3. **No user agent and no tool name.** Uvicorn's default access format is method, path, status. `POST /mcp 200 OK` is all you get — never which of the nine tools ran.
4. **Boot and shutdown noise is most of it.** The FastMCP banner, the volume fsck, the autostop line and a `KeyboardInterrupt` traceback on SIGINT are all normal. The traceback on shutdown is not an error; do not report it as one.

What the log *is* good for: proving the machine was up in a window, and reading the autostop line that explains why it went away.

## The volume — the only durable state

Mount `sift_recruiting_data` → `/data`. From `fly.toml [env]` (#157: no `RECRUITING_POOL_DIR`,
`RECRUITING_BENCH_DIR` or `RECRUITING_JUDGMENTS` any more — there is no directory on this volume
for any of them to name):

    RECRUITING_CORPUS_CACHE_DIR = /data/corpus
    RECRUITING_RANKINGS_DIR     = /data/rankings

Reading it needs a **started** machine — `flyctl ssh console` refuses with *"app has no started VMs"*
otherwise. `scripts/volume-inventory.sh` does the start / read / stop cycle.

What the volume can tell you, and only this:

- **File existence.** The strongest evidence available. A claim that something was written is settled by whether the file is there.
- **mtime.** When a file was *last* written. See the SKILL's note on reading one honestly.
- **Content and counts.** Row counts, ids, field values.

What it cannot tell you: who wrote anything, in what order within one file, or through which surface.

## The four things this deployment does not have

State these as absences, not as things you failed to find. **All four are factory work
(`@sift/mcp/`), converging at the wave-5 server rebuild** — so report them as "not built yet, and
assigned", not as neglect:

1. **Per-caller identity.** `BearerGate` (`mcp/server.py`) is one `hmac.compare_digest` against one secret. Its own docstring: *"a shared-secret gate and nothing more — no scopes, no expiry, no issuer... a caller who holds the token is fully trusted by everything downstream."*
2. **Request logging with attribution.** No middleware beyond `BearerGate`; nothing records a forwarded address or a tool name.
3. **Row provenance.** Ledger schema is `candidate, role, judgment, note, recorded, machine` (+ `unlisted`). No author, no session, no server-stamped time.
4. **Session continuity.** `stateless_http=True`, deliberately — the machine stops when idle, and a stateful session would die with it (measured 2026-09-01: the caller's next request got `404 Session not found`). A stream dropped mid-call is in the same family and is worth testing before blaming the client.

## Escalating past what you have

If the question genuinely needs pre-incident state, the snapshots are the only route: fork one to a
scratch volume, attach a throwaway machine, diff. That creates infrastructure and it is the
operator's call, never a peer's. Do not read snapshot **stored size** as evidence of anything —
it is compressed and incremental, so a smaller snapshot does not mean less data.

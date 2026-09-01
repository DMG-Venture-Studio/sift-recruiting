# Fly deployment plan: sift-recruiting as a wake-on-request MCP service

Written 2026-09-01 from the owner's spec, verbatim where it was concrete. Single machine this
round; the two-machine split (a zero-egress matcher holding the volume with the résumés, a
boards-only sourcer holding nothing, private network between them) is the full-bore shape this
deliberately defers. The fleet that drives this knows only a URL and a key name.

## The topology, per the owner's spec

- **App**: one Fly machine, `shared-cpu-2x` / 2 GB. Embeddings are in-process and small at this
  corpus size.
- **Wake-on-request**: `auto_stop_machines = "stop"`, `auto_start_machines = true`,
  `min_machines_running = 0`. Restart policy `on-failure` — it only matters for crashes.
- **Volume**: one, 1–3 GB, mounted at `/data`, daily snapshots on. The three living state trees
  point into it: `RECRUITING_POOL_DIR=/data/pool`, `RECRUITING_BENCH_DIR=/data/profiles`,
  `RECRUITING_JUDGMENTS=/data/judgments.jsonl`. **The contract stays in the image**
  (`RECRUITING_CONTRACT` defaults to the repo's own `contract.json`): it is authored practice
  knowledge that ships with the code, not living state — the same reason the skills are not on
  the volume. All four env vars are already read by `mcp/server.py:55-70`; nothing to wire.
- **Model baked at build**: the Dockerfile downloads the fastembed model
  (`sentence-transformers/all-MiniLM-L6-v2`) into the image. First wake needs no model host,
  cold start stays fast, and egress can exclude the model host.
- **Serving**: streamable HTTP, not SSE — plain request/response survives Fly's proxy and,
  probably, the gateway. `force_https = true`, concurrency soft limit 5 (the tools are CPU-bound
  bursts). Port 8080 internal. **The served path is `/mcp`** (fastembed's FastMCP default), so
  the fleet's URL is `https://<app>.fly.dev/mcp`.

## Two routes, in order

**Route 1 — try first: `fly mcp launch "<stdio command>"`.** Fly's launcher creates the machine,
installs the server, fronts the stdio process with HTTP, and sets bearer auth in one step —
possibly zero code changes to this repo. Fall back if it fights the volume mount.

**Route 2 — the fallback, one small change plus a plain `fly.toml`:** `mcp/server.py` grows an
opt-in transport switch — `MCP_TRANSPORT=http` (with `MCP_HOST`/`MCP_PORT`, defaults
`0.0.0.0:8080`) runs `mcp.run(transport="http", ...)`; unset, it stays stdio so the plugin
manifest and every local use are byte-identically unchanged. Bearer auth on this route comes
from fronting with `fly mcp wrap`/proxy or FastMCP's auth hook — whichever is less code; the
key name is **`SIFT_RECRUITING_MCP_TOKEN`** either way, set as a Fly secret, never in the image.

Both routes produce: a `Dockerfile` (uv base, repo copied, model baked, `/data` expected), a
`fly.toml` per the topology above, and a `deploy.md` runbook section (first deploy, seeding the
volume from the operator's connected copy, snapshot restore, key rotation).

## The egress compromise, stated so the caveat travels

The owner accepted the single-machine compromise **on the condition it is said out loud**: the
machine that holds the résumés also talks to the internet. Intended egress is the three board
hosts only (Greenhouse, Ashby, Lever APIs) plus nothing else — the model host is excluded by
baking, and Apollo lives with whatever agent drives the practice, never on this machine. Fly has
no built-in egress firewall, so this round the restriction is **policy, not enforcement**:
documented in the runbook and in `fly.toml` comments, with enforcement (an egress proxy or the
two-machine split) named as what the full-bore shape buys. Do not fake an enforcement that is
not real; say exactly this in the deploy docs.

## Seeding

The volume starts empty. `deploy.md` documents the one-time seed: copy the operator's connected
copy's `pool/`, `profiles/`, and (when it exists) `judgments.jsonl` onto `/data` via
`fly ssh sftp` or a seed script. This repo's committed 3-and-1 example corpus is the fallback
seed for a scratch deployment. Never bake corpus data into the image — résumés do not belong in
an image registry.

## Verification before handing the URL over

1. Local: `MCP_TRANSPORT=http uv run mcp/server.py` (route 2) or the launcher's local check
   (route 1); `curl` the `/mcp` initialize handshake; confirm a tool call round-trips.
2. Stdio unchanged: the plugin-manifest launch still works byte-identically.
3. On Fly (needs the operator's auth): deploy, watch a cold start wake on first request, run one
   `rank` through the served tool against the seeded volume, confirm the machine stops itself,
   and confirm a second request wakes it.
4. The bearer key: a request without it is refused; the refusal names nothing about the corpus.

## What this plan does not do

- No factory changes: `fly.toml` and the Dockerfile live here, in the generated repo. The
  factory-side question — scoping and provisioning Fly as a target, "launch to infrastructure"
  as an aspect of the CLI — is filed separately in dmg-sift with this deployment as its worked
  example.
- No fleet/agent code, no Apollo on this machine, no ledger data in the image.
- The actual `flyctl` run is the operator's: flyctl is installed here but unauthenticated.

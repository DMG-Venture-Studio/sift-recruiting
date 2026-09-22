---
name: mcp-local-test
description: Connect a local Claude Code session to the served MCP with the Doppler-resolved bearer and prove the connection. Use when sift-recruiting-live shows failed in /mcp, an answer looks stale, or around a deploy. Not for the machine → deployment-audit; not for tool meaning → recruiting-service.
generated_from: hand-built
---

# Testing the served MCP from a local session

The served MCP sits behind one shared bearer token that lives in Doppler (project `sift-dev`,
config `dev`) and nowhere else. Every command here runs under
`doppler run --project sift-dev --config dev --`; exporting the token by hand is the one thing this
skill exists to make unnecessary.

## The entry is a bridge

`.mcp.json` starts `scripts/bridge.py serve <url>` under `doppler run`: a stdio MCP server that
forwards every request to the live URL with the bearer attached. Claude Code expands `${VAR}` in a
config only from its own environment, so a stdio command is what resolves the token on every
session however Claude Code was started. The bridge mirrors the backend's own name, version and
instructions, because a bare proxy reports the library version and drops the skill index;
`scripts/bridge_test.py` holds the config to this shape.
`why:` `docs/decisions/2026-09-22-mcp-local-test-rulings.md`

## Three probes, cheapest first

1. **The working tree over stdio, no token.** The plugin manifest's own launch shape; proves the
   code you are about to deploy.
   `uv run --python 3.13 --script skills/mcp-local-test/scripts/bridge.py probe mcp/server.py`
2. **The live service, through the same proxy `.mcp.json` uses.** Wakes the machine as a real
   caller would.
   `doppler run --project sift-dev --config dev -- uv run --python 3.13 --script skills/mcp-local-test/scripts/bridge.py probe https://sift-recruiting.fly.dev/mcp`
3. **The working tree behind the bearer gate.** Start the server as Fly does, then probe it as in 2
   with `http://127.0.0.1:8080/mcp`; both halves under `doppler run`.
   `MCP_TRANSPORT=http MCP_HOST=127.0.0.1 MCP_PORT=8080 doppler run --project sift-dev --config dev -- uv run --python 3.13 --script mcp/server.py`

## Reading the report

- **identity** must read `recruiting-match` plus the tree's `contract.json` version. `DRIFT` means
  the served image carries another contract; a contract change is a redeploy (`deploy.md`). For
  the commit-level answer run `../deployment-audit/scripts/served-sha.sh` under `doppler run`.
- **instructions** must be non-zero with one `skill://` line per served skill. `BRIDGE FAULT`
  means the hop lost them: fix the bridge, the server is not at fault.
- **pool_stats** answers on an empty practice by design; its `next` block is the first thing a
  consumer reads, so a refusal here is a real defect.

## What not to do

- Do not export `SIFT_RECRUITING_MCP_TOKEN` in a shell file or paste it into `.mcp.json`.
- Do not expect `/mcp` reconnect to pick up a token: environment is fixed at process start. With
  the bridge that no longer matters; without it, relaunch.
- Do not add the working-tree server as a standing `.mcp.json` entry: it loads the embedding stack
  on every session start. Probe it on demand (probe 1) instead.

## Read next

- `scripts/bridge.py` — the bridge and the probe, one file, two subcommands.
- `scripts/bridge_test.py` — `uv run --python 3.13 --script skills/mcp-local-test/scripts/bridge_test.py`.
- `../recruiting-service/references/tool-contract.md` — what the served tools mean.
- `../deployment-audit/SKILL.md` — the machine, the volume, and what the deployment cannot say.

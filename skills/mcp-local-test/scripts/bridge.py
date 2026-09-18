#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = ["fastmcp>=3,<4"]
# ///
"""bridge.py -- a local stdio session onto the served MCP, with the bearer resolved by Doppler.

`serve <url>` is what `.mcp.json` runs: a stdio MCP server that forwards every request to `<url>`
carrying `Authorization: Bearer $SIFT_RECRUITING_MCP_TOKEN`. Claude Code expands `${VAR}` in a
config only from its own environment, so an HTTP entry with a header only worked when Claude Code
itself was launched under `doppler run`; a stdio command that starts under `doppler run` resolves
the token on every session, however Claude Code was started (2026-09-18). The proxy mirrors the
backend's own name, version and instructions -- without that a client sees fastmcp's library
version and no skill index, the drift `mcp/server_test.py` guards against on the server itself.
Refuses by name when the token is empty, because that means the process was not started under
`doppler run`.

`probe <url | script.py>` is one connection and one report: identity, whether instructions came
through, tool and resource counts, and `pool_stats()` on nothing. A URL is probed through the same
proxy `serve` builds; a script path is run over stdio under uv, needs no token, and is the working
tree's own server. Exit 1 names a served contract version that differs from the tree's.

Run: `doppler run --project sift-dev --config dev -- uv run --python 3.13 --script
skills/mcp-local-test/scripts/bridge.py probe https://sift-recruiting.fly.dev/mcp`.
"""

from __future__ import annotations

import asyncio
import json
import sys
from collections.abc import Mapping
from pathlib import Path

from fastmcp import Client, FastMCP
from fastmcp.client.transports import StdioTransport, StreamableHttpTransport
from fastmcp.server import create_proxy

TOKEN_VAR = "SIFT_RECRUITING_MCP_TOKEN"
ROOT = Path(__file__).resolve().parents[3]
CONTRACT = ROOT / "contract.json"
DOPPLER_PREFIX = "doppler run --project sift-dev --config dev --"


def token_refusal(env: Mapping[str, str]) -> str | None:
    """Why `serve` cannot start, by name, or None when it can."""
    if env.get(TOKEN_VAR):
        return None
    return (
        f"refusing: ${TOKEN_VAR} is empty, so this process was not started under `{DOPPLER_PREFIX} …` "
        "(which .mcp.json does). Never export the token by hand; see skills/mcp-local-test/SKILL.md."
    )


def bearer_transport(url: str, token: str) -> StreamableHttpTransport:
    """The backend transport: streamable HTTP with the shared bearer on every request."""
    return StreamableHttpTransport(url, headers={"Authorization": f"Bearer {token}"})


def stdio_transport(script: Path) -> StdioTransport:
    """Run `script` as its own stdio MCP server under uv -- the plugin manifest's launch shape."""
    return StdioTransport("uv", ["run", "--python", "3.13", "--script", str(script)])


async def identity(backend) -> dict:
    """One initialize against `backend`: the name, version and instructions the proxy must mirror."""
    async with Client(backend) as client:
        init = client.initialize_result
        return {
            "name": init.serverInfo.name,
            "version": init.serverInfo.version,
            "instructions": init.instructions or "",
        }


def build_proxy(backend, ident: Mapping[str, str]) -> FastMCP:
    """A proxy over `backend` that presents the backend's own identity rather than fastmcp's."""
    return create_proxy(
        backend, name=ident["name"], version=ident["version"], instructions=ident["instructions"]
    )


async def probe_report(target) -> dict:
    """Connect once to `target` (a server, proxy or transport) and read what a client would see."""
    async with Client(target) as client:
        init = client.initialize_result
        tools = await client.list_tools()
        resources = await client.list_resources()
        stats = await client.call_tool("pool_stats", {})
        data = stats.data if isinstance(stats.data, dict) else {}
        return {
            "name": init.serverInfo.name,
            "version": init.serverInfo.version,
            "instruction_chars": len(init.instructions or ""),
            "skill_index_lines": (init.instructions or "").count("skill://"),
            "tools": len(tools),
            "resources": len(resources),
            "next": json.dumps(data.get("next"), separators=(",", ":"))[:120],
        }


def tree_contract_version() -> str:
    """The contract version the working tree carries -- what a served identity is compared against."""
    return str(json.loads(CONTRACT.read_text(encoding="utf-8")).get("version", "unknown"))


def verdict(report: Mapping[str, object], tree_version: str) -> str:
    """One line: OK, or the drift by name. Instructions lost is the bridge's fault, never the server's."""
    if report["instruction_chars"] == 0:
        return "BRIDGE FAULT -- no instructions came through; the skill index (#142) is lost on this hop"
    if str(report["version"]) != tree_version:
        return (
            f"DRIFT -- served contract {report['version']}, tree {tree_version}: a contract change is a "
            "redeploy (deploy.md); for the commit-level answer run deployment-audit's served-sha.sh"
        )
    return f"OK -- served contract {report['version']} is the tree's"


def render(report: Mapping[str, object], target: str, line: str) -> str:
    """The probe's report, one fact per line."""
    return "\n".join([
        f"target:       {target}",
        f"identity:     {report['name']} {report['version']}",
        f"instructions: {report['instruction_chars']} chars, {report['skill_index_lines']} skill:// lines",
        f"tools:        {report['tools']}",
        f"resources:    {report['resources']}",
        f"pool_stats:   next={report['next']}",
        line,
    ])


def serve(url: str, env: Mapping[str, str]) -> int:
    """Stdio in, bearer-gated HTTP out. Everything said aloud goes to stderr: stdout is the protocol."""
    refusal = token_refusal(env)
    if refusal:
        print(refusal, file=sys.stderr)
        return 2
    try:
        ident = asyncio.run(identity(bearer_transport(url, env[TOKEN_VAR])))
    except Exception as exc:  # noqa: BLE001 -- any failure here is "the backend is not there", said by name
        print(f"refusing: could not initialize against {url}: {exc!r}", file=sys.stderr)
        return 2
    print(f"bridging stdio -> {url} as {ident['name']} {ident['version']}", file=sys.stderr)
    build_proxy(bearer_transport(url, env[TOKEN_VAR]), ident).run(show_banner=False)
    return 0


def probe(target: str, env: Mapping[str, str]) -> int:
    """Probe a URL through the same proxy `serve` builds, or a script over stdio; print the report."""
    if target.startswith(("http://", "https://")):
        refusal = token_refusal(env)
        if refusal:
            print(refusal, file=sys.stderr)
            return 2
        backend = bearer_transport(target, env[TOKEN_VAR])
        ident = asyncio.run(identity(backend))
        report = asyncio.run(probe_report(build_proxy(bearer_transport(target, env[TOKEN_VAR]), ident)))
        label = f"{target} (through the proxy)"
    else:
        report = asyncio.run(probe_report(stdio_transport(Path(target))))
        label = f"{target} (stdio, working tree)"
    line = verdict(report, tree_contract_version())
    print(render(report, label, line))
    return 0 if line.startswith("OK") else 1


def main(argv: list[str], env: Mapping[str, str]) -> int:
    """`serve <url>` or `probe <url | script.py>`; anything else is refused with the usage."""
    if len(argv) == 2 and argv[0] == "serve":
        return serve(argv[1], env)
    if len(argv) == 2 and argv[0] == "probe":
        return probe(argv[1], env)
    print("usage: bridge.py serve <url> | probe <url | script.py>", file=sys.stderr)
    return 2


if __name__ == "__main__":
    import os

    sys.exit(main(sys.argv[1:], os.environ))

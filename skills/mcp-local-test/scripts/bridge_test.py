# /// script
# requires-python = ">=3.11"
# dependencies = ["fastmcp>=3,<4"]
# ///
"""Tests for `bridge.py` -- run with `uv run --python 3.13 --script skills/mcp-local-test/scripts/bridge_test.py`.

Three claims, mechanized (2026-09-18): `.mcp.json` runs THIS script under `doppler run` with no
`${VAR}` to expand (the cross-file coupling convention C7 asks a checker for); the proxy presents
the backend's own name, version and instructions rather than fastmcp's (the drift
`mcp/server_test.py` guards on the server itself); and `serve` refuses by name without the token.
Plain asserts, no framework, like every other test in this tree.
"""

from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import bridge
from fastmcp import FastMCP
from fastmcp.server import create_proxy

ROOT = HERE.parents[2]


def fixture_backend() -> FastMCP:
    """A stand-in for the served practice: its own name, version and a skill index line."""
    server = FastMCP("fixture-practice", instructions="index: skill://a/SKILL.md", version="9.9.9")

    @server.tool
    def pool_stats() -> dict:
        """The one tool the probe calls."""
        return {"pool": {}, "bench": {}, "next": {"step": "load_corpus"}}

    return server


def test_mcp_json_runs_this_bridge_under_doppler() -> None:
    """The committed entry starts this file under doppler and leaves nothing for Claude Code to expand."""
    config = json.loads((ROOT / ".mcp.json").read_text(encoding="utf-8"))
    entries = [
        entry for entry in config["mcpServers"].values()
        if any(str(arg).endswith("scripts/bridge.py") for arg in entry.get("args", []))
    ]
    assert len(entries) == 1, ".mcp.json must run bridge.py in exactly one server entry"
    entry = entries[0]
    assert entry["command"] == "doppler", entry
    assert entry["args"][:6] == ["run", "--project", "sift-dev", "--config", "dev", "--"], entry["args"]
    assert not any("${" in str(arg) for arg in entry["args"]), "no ${VAR}: the token resolves in doppler"
    script = next(arg for arg in entry["args"] if str(arg).endswith("scripts/bridge.py"))
    assert (ROOT / script).resolve() == (HERE / "bridge.py").resolve(), script
    assert entry["args"][-2] == "serve" and entry["args"][-1].endswith("/mcp"), entry["args"][-2:]


def test_proxy_mirrors_backend_identity() -> None:
    """Through the bridge a client sees the practice's own identity, and the verdict reads it."""
    backend = fixture_backend()
    ident = asyncio.run(bridge.identity(backend))
    assert ident == {
        "name": "fixture-practice", "version": "9.9.9", "instructions": "index: skill://a/SKILL.md",
    }, ident
    report = asyncio.run(bridge.probe_report(bridge.build_proxy(backend, ident)))
    assert (report["name"], report["version"]) == ("fixture-practice", "9.9.9"), report
    assert report["instruction_chars"] > 0 and report["skill_index_lines"] == 1, report
    assert report["tools"] == 1 and "load_corpus" in report["next"], report
    assert bridge.verdict(report, "9.9.9").startswith("OK")
    assert bridge.verdict(report, "1.0.0").startswith("DRIFT")
    assert bridge.verdict({**report, "instruction_chars": 0}, "9.9.9").startswith("BRIDGE FAULT")


def test_bare_proxy_would_lose_the_version() -> None:
    """Negative control: an unmirrored proxy reports fastmcp's own version, which is why the mirror exists."""
    report = asyncio.run(bridge.probe_report(create_proxy(fixture_backend())))
    assert report["version"] != "9.9.9", report


def test_serve_refuses_without_token() -> None:
    """An empty token is named as 'not started under doppler run', never silently served."""
    refusal = bridge.token_refusal({})
    assert refusal and bridge.TOKEN_VAR in refusal and "doppler run" in refusal, refusal
    assert bridge.token_refusal({bridge.TOKEN_VAR: "x"}) is None
    assert bridge.main(["serve", "https://example.invalid/mcp"], {}) == 2
    assert bridge.main(["probe", "https://example.invalid/mcp"], {}) == 2
    assert bridge.main(["nonsense"], {}) == 2


if __name__ == "__main__":
    tests = [fn for name, fn in sorted(globals().items()) if name.startswith("test_")]
    for test in tests:
        test()
        print(f"ok  {test.__name__}")
    print(f"{len(tests)} passed")

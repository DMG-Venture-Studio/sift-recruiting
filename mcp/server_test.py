# /// script
# requires-python = ">=3.11"
# dependencies = ["fastmcp>=3,<4", "fastembed>=0.4,<1", "numpy>=1.26,<3", "starlette>=0.40,<2"]
# ///
"""`initialize`'s `serverInfo.version` must be this practice's own `contract.json` version, never
fastmcp's own library version.

#141's done-means, mechanized: a client connecting this server (or a headless agent reading the
handshake) sees a version it can compare against `/health` and `contract.json` and get the same
story. Drives a real `initialize` over an in-memory transport (`fastmcp.Client`) against the built
server object — never a hand-typed expectation — so a future default-losing refactor reds here
first. Run with `uv run --script mcp/server_test.py`.
"""

from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path

from fastmcp import Client

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "mcp"))
import server as srv  # noqa: E402 -- sibling module, path set immediately above

FAILURES = 0


def _fail(message: str) -> None:
    global FAILURES
    FAILURES += 1
    print(f"FAIL {message}")


def _ok(message: str) -> None:
    print(f"ok   {message}")


async def _initialize_result():
    async with Client(srv.mcp) as client:
        return client.initialize_result


def main() -> int:
    """`initialize`'s `serverInfo.version` equals `contract.json`'s `version`, exactly."""
    contract_version = json.loads((ROOT / "contract.json").read_text(encoding="utf-8"))["version"]
    served_version = asyncio.run(_initialize_result()).serverInfo.version

    if served_version != contract_version:
        _fail(
            f"initialize reports serverInfo.version {served_version!r}, contract.json says "
            f"{contract_version!r}"
        )
    else:
        _ok(f"initialize reports serverInfo.version {served_version!r}, matching contract.json")

    if contract_version in srv.INSTRUCTIONS:
        _ok("INSTRUCTIONS' first line names the contract version too")
    else:
        _fail("INSTRUCTIONS never names the contract version — the three numbers should be one story")

    print(f"\n{FAILURES} failure(s)" if FAILURES else "\ninitialize reports this practice's own version")
    return 2 if FAILURES else 0


if __name__ == "__main__":
    raise SystemExit(main())

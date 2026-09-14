# /// script
# requires-python = ">=3.11"
# dependencies = ["fastmcp>=3,<4", "fastembed>=0.4,<1", "numpy>=1.26,<3", "starlette>=0.40,<2"]
# ///
"""Every served tool description stays inside its per-tool and per-request budget.

#143's done-means, mechanized: a caller pays for these descriptions on every request that
binds this server, and the tutorial that used to live in them moved to
skills/recruiting-service/references/tool-contract.md instead of shrinking by deleting the refusal
a caller must expect. This imports the real server and measures what it actually serves — never a
hand-counted total (twelve as of #155, up from ten: `list_guidance` and `read_guidance` are the
tool-only caller's own mirror of the resources). Run with `uv run --script mcp/server_descriptions_test.py`.
"""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "mcp"))
import server as srv  # noqa: E402 -- sibling module, path set immediately above

PER_TOOL_LIMIT = 600
TOTAL_LIMIT = 6000

FAILURES = 0


def _fail(message: str) -> None:
    global FAILURES
    FAILURES += 1
    print(f"FAIL {message}")


def _ok(message: str) -> None:
    print(f"ok   {message}")


async def _tools():
    return await srv.mcp.list_tools()


def main() -> int:
    """Every served tool's description under 600 chars, and all of them together under 6,000."""
    tools = asyncio.run(_tools())
    if len(tools) != len(srv.REGISTRATION_ORDER):
        _fail(
            f"served {len(tools)} tool(s), REGISTRATION_ORDER names "
            f"{len(srv.REGISTRATION_ORDER)} -- one of the two has drifted from the other"
        )
    total = 0
    for tool in sorted(tools, key=lambda t: t.name):
        length = len(tool.description or "")
        total += length
        if length > PER_TOOL_LIMIT:
            _fail(f"{tool.name}: description is {length} chars, over the {PER_TOOL_LIMIT}-char per-tool limit")
        else:
            _ok(f"{tool.name}: description is {length} chars")
    if total > TOTAL_LIMIT:
        _fail(f"the {len(tools)} descriptions total {total} chars, over the {TOTAL_LIMIT}-char request budget")
    else:
        _ok(f"the {len(tools)} descriptions total {total} chars, under the {TOTAL_LIMIT}-char request budget")
    print(f"\n{FAILURES} failure(s)" if FAILURES else "\nall served descriptions fit their budget")
    return 2 if FAILURES else 0


if __name__ == "__main__":
    raise SystemExit(main())

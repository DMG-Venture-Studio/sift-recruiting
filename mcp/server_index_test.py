# /// script
# requires-python = ">=3.11"
# dependencies = ["fastmcp>=3,<4", "fastembed>=0.4,<1", "numpy>=1.26,<3", "starlette>=0.40,<2"]
# ///
"""Every served skill URI must be named in this server's own instructions.

#142's done-means, mechanized: a client that reads only `INSTRUCTIONS` and the tool list must
already know every skill `SkillsDirectoryProvider` serves exists and how to fetch it. This imports
the real server, asks it for its own resource list — never a hand-kept count — and reds by name on
any `skill://.../SKILL.md` the instructions do not mention. Also #155's own instructions-half: a
caller that cannot open any of those addresses must be told, in the same text, which tool opens
one for it. Run with `uv run --script mcp/server_index_test.py`.
"""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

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


async def _resources():
    return await srv.mcp.list_resources()


def main() -> int:
    """Every served `skill://.../SKILL.md` and `state://contract` named in `INSTRUCTIONS`."""
    resources = asyncio.run(_resources())
    skill_main_files = sorted(
        str(r.uri) for r in resources
        if str(r.uri).startswith("skill://") and str(r.uri).endswith("/SKILL.md")
    )
    if not skill_main_files:
        _fail("no skill://.../SKILL.md resources were served at all -- has SkillsDirectoryProvider moved?")
    for uri in skill_main_files:
        if uri in srv.INSTRUCTIONS:
            _ok(f"{uri} is named in INSTRUCTIONS")
        else:
            _fail(f"{uri} is served but INSTRUCTIONS never names it")
    if "state://contract" in srv.INSTRUCTIONS:
        _ok("state://contract is named in INSTRUCTIONS")
    else:
        _fail("state://contract is served but INSTRUCTIONS never names it")
    if "state://skill-versions" in srv.INSTRUCTIONS:
        _ok("state://skill-versions is named in INSTRUCTIONS")
    else:
        _fail("state://skill-versions is served but INSTRUCTIONS never names it")
    for tool_name in ("list_guidance", "read_guidance"):
        if tool_name in srv.INSTRUCTIONS:
            _ok(f"{tool_name} is named in INSTRUCTIONS")
        else:
            _fail(f"{tool_name} is served but INSTRUCTIONS never tells a tool-only caller to call it")
    print(f"\n{FAILURES} failure(s)" if FAILURES else "\nevery served resource is named in the instructions")
    return 2 if FAILURES else 0


if __name__ == "__main__":
    raise SystemExit(main())

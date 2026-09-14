# /// script
# requires-python = ">=3.11"
# dependencies = ["fastmcp>=3,<4", "fastembed>=0.4,<1", "numpy>=1.26,<3", "starlette>=0.40,<2"]
# ///
"""A tool-only caller can read every document the instructions tell it to read (#155).

AC-1's done-means, mechanized: drives `list_guidance()` and `read_guidance(uri)` over a real
in-memory session (`fastmcp.Client`, the same transport a deployed HTTP client speaks) against the
built server — never a hand-typed address list — and confirms every entry `list_guidance()` names
opens, a document named only in `INSTRUCTIONS`' own prose opens too, an unknown address refuses by
name, and a document over the stated cap (AC-2) comes back truncated and says so, on a real
document this repository actually carries rather than a synthetic fixture. Run with
`uv run --script mcp/guidance_test.py`.
"""

from __future__ import annotations

import asyncio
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


async def _run() -> None:
    async with Client(srv.mcp) as client:
        listed = await client.call_tool("list_guidance", {})
        entries = listed.data.get("guidance", [])
        if not entries:
            _fail("list_guidance() named no documents at all")
        for entry in entries:
            uri = entry.get("uri")
            for field in ("uri", "name", "first_sentence"):
                if not entry.get(field):
                    _fail(f"{uri}: list_guidance() entry is missing {field!r}")
            read = await client.call_tool("read_guidance", {"uri": uri})
            if read.data.get("refused"):
                _fail(f"{uri}: read_guidance() refused a document list_guidance() just named: {read.data['refused']}")
            elif not read.data.get("text"):
                _fail(f"{uri}: read_guidance() returned no text")
            else:
                _ok(f"{uri}: read_guidance() returned {len(read.data['text'])} char(s)")

        # AC-1: a document INSTRUCTIONS points to in prose, never listed by list_guidance() itself.
        deep_uri = "skill://recruiting-service/references/apollo-toolset.md"
        if deep_uri not in srv.INSTRUCTIONS:
            _fail(f"{deep_uri}: expected this address in INSTRUCTIONS' own prose -- has it moved?")
        deep = await client.call_tool("read_guidance", {"uri": deep_uri})
        if deep.data.get("refused") or not deep.data.get("text"):
            _fail(f"{deep_uri}: named only in INSTRUCTIONS' prose, and read_guidance() could not open it")
        else:
            _ok(f"{deep_uri}: named only in INSTRUCTIONS' prose, and read_guidance() opened it anyway")

        # A tool-only caller gets a named refusal, never an exception, on an address nothing serves.
        missing = await client.call_tool("read_guidance", {"uri": "skill://not-a-real-skill/SKILL.md"})
        if missing.data.get("refused"):
            _ok(f"an unknown address refuses by name: {missing.data['refused']}")
        else:
            _fail(f"an unknown address did not refuse: {missing.data}")

        # AC-2: state://contract (mcp/state_contract.json) is 26KB on this tree, over the 20,000
        # char cap -- a real document, not a synthetic fixture, actually exercises truncation.
        big = await client.call_tool("read_guidance", {"uri": "state://contract"})
        if not big.data.get("truncated"):
            _fail("state://contract is over DOCUMENT_CHAR_CAP on this tree and should read truncated=True")
        elif len(big.data["text"]) != srv.DOCUMENT_CHAR_CAP:
            _fail(f"state://contract: truncated text is {len(big.data['text'])} chars, not the {srv.DOCUMENT_CHAR_CAP}-char cap")
        elif not big.data.get("total_chars", 0) > srv.DOCUMENT_CHAR_CAP:
            _fail(f"state://contract: truncated but total_chars ({big.data.get('total_chars')}) doesn't say how much more there is")
        else:
            _ok(
                f"state://contract: truncated to {srv.DOCUMENT_CHAR_CAP} of "
                f"{big.data['total_chars']} char(s), and says so"
            )


def main() -> int:
    """Every document `list_guidance()` names opens through `read_guidance()`; one named only in
    prose opens too; an unknown address refuses by name; an over-cap document truncates and says so.
    """
    asyncio.run(_run())
    print(f"\n{FAILURES} failure(s)" if FAILURES else "\na tool-only caller can read every named document")
    return 2 if FAILURES else 0


if __name__ == "__main__":
    raise SystemExit(main())

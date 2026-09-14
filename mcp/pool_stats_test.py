# /// script
# requires-python = ">=3.11"
# dependencies = ["fastmcp>=3,<4", "fastembed>=0.4,<1", "numpy>=1.26,<3", "starlette>=0.40,<2"]
# ///
"""`pool_stats`' `next` names the posted-demand skill when a bench plan outreaches the pool (#148
AC-2), and stays silent once the pool meets it.

Moved out of `board_payload_test.py` (#156): that file's other checks all pinned board-fetch
behaviour (`list_board_openings`, `check_posting_still_open`), which is deleted along with the
tools themselves — the board APIs are now a declaration
(`connectors/boards.declaration.json`) the consuming agent's own toolset builds its call from,
not something this server fetches or a test here can pin. `_thin_pool_hint` is `pool_stats`'
own function and outlives that deletion untouched; this check moves with it, unchanged. Run with
`uv run --script mcp/pool_stats_test.py`.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "mcp"))
import server as srv  # noqa: E402 -- sibling module, path set immediately above

REFERENCE = "skill://posted-demand/references/what-to-sweep.md"
FAILURES = 0


def _fail(message: str) -> None:
    global FAILURES
    FAILURES += 1
    print(f"FAIL {message}")


def _ok(message: str) -> None:
    print(f"ok   {message}")


def check_thin_pool_hint() -> None:
    """`pool_stats`' `next` names the posted-demand skill when a bench plan outreaches the pool
    (#148 AC-2), and stays silent once the pool meets it.
    """
    bench_records = [{"id": "cand-1", "search_plan": {"coverage": {"expected_thickness": 5}}}]
    thin = srv._thin_pool_hint(2, bench_records)
    if thin and REFERENCE in thin:
        _ok("a thin pool against a bench plan names the posted-demand reference")
    else:
        _fail(f"a thin pool against a bench plan did not name {REFERENCE}: {thin!r}")
    met = srv._thin_pool_hint(10, bench_records)
    if met is None:
        _ok("a pool that already meets expected_thickness produces no hint")
    else:
        _fail(f"a pool that meets expected_thickness still produced a hint: {met!r}")


def main() -> int:
    """Every `pool_stats` thin-pool-hint behaviour #148 promises, checked against fixtures."""
    check_thin_pool_hint()
    print(f"\n{FAILURES} failure(s)" if FAILURES else "\nall pool_stats checks passed")
    return 2 if FAILURES else 0


if __name__ == "__main__":
    raise SystemExit(main())

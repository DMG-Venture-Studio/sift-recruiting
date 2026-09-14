# /// script
# requires-python = ">=3.11"
# dependencies = ["fastmcp>=3,<4", "fastembed>=0.4,<1", "numpy>=1.26,<3", "starlette>=0.40,<2"]
# ///
"""Every refusal names an artefact: a path, an id, a field, or an address — never bare prose.

#160's done-means, mechanized: `contract.json`'s `refusal` requirement says a refusal is a value
under `refused` that names what was missing or wrong in the caller's own terms. This walks the
refusal path of every served tool that can be triggered without a network call or a durable write
(fixture pool/bench/ledger directories, never this repository's own `pool/`/`profiles/`), and reds
on any `refused` string that names nothing a caller could act on.

`pool_stats` never refuses (its own docstring) and `reload_inputs` only refuses on a malformed
`mcp/state_contract.json`, which this repository's own tree never is — both are out of this walk's
reach without touching a file this lane does not touch. Run with
`uv run --script mcp/refusal_naming_test.py`.
"""

from __future__ import annotations

import os
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "mcp"))

FAILURES = 0

# At least one of: a backtick-quoted field, a quoted id/value, a path with a slash, an environment
# variable, a URL, or a JSON-decode location (`line 3 column 1`) — the shapes every compliant
# refusal in this file already uses. Loose on purpose: it is a regression net for a refusal that
# names NOTHING, not a style check on how it names something.
ARTIFACT_RE = re.compile(
    r"`[^`]+`"
    r"|'[^']+'"
    r'|"[^"]+"'
    r"|\$[A-Z_][A-Z0-9_]*"
    r"|https?://\S+"
    r"|\bline \d+\b"
    r"|/[\w.\-]+(?:/[\w.\-]+)*"
)


def _fail(message: str) -> None:
    global FAILURES
    FAILURES += 1
    print(f"FAIL {message}")


def _ok(message: str) -> None:
    print(f"ok   {message}")


def _check(label: str, reply: dict) -> None:
    """One tool's reply: must carry `refused`, and that value must name an artefact."""
    refused = reply.get("refused")
    if refused is None:
        _fail(f"{label}: expected a refusal, got no `refused` key at all: {reply!r}")
        return
    if not ARTIFACT_RE.search(str(refused)):
        _fail(f"{label}: refusal names no artefact (no path/id/field/address) -- {refused!r}")
        return
    _ok(f"{label}: refused, naming an artefact -- {str(refused)[:80]!r}")


def main() -> int:
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        pool, bench = tmp / "pool", tmp / "profiles"
        pool.mkdir()
        bench.mkdir()
        (tmp / "sourcing.jsonl").write_text("", encoding="utf-8")
        os.environ["RECRUITING_POOL_DIR"] = str(pool)
        os.environ["RECRUITING_BENCH_DIR"] = str(bench)
        os.environ["RECRUITING_RANKINGS_DIR"] = str(tmp / "rankings")
        os.environ["RECRUITING_SOURCING_LEDGER"] = str(tmp / "sourcing.jsonl")
        os.environ["RECRUITING_JUDGMENTS"] = str(tmp / "no-such-judgments.jsonl")
        os.environ["SIFT_RECRUITING_CONTACT"] = "sift-recruiting-test (test@example.com)"
        import server as srv  # noqa: E402 -- deferred: env vars above must be set first

        _check("match_roles", srv.match_roles("{}"))
        _check("match_bench", srv.match_bench("{}"))
        _check("make_judgment", srv.make_judgment("0" * 16, "no-such-candidate", "no-such-role", "floated"))
        _check("validate_record", srv.validate_record("not json"))
        _check("list_board_openings", srv.list_board_openings("no-such-board", "slug"))
        _check("check_posting_still_open", srv.check_posting_still_open("no-such-board", "slug", "id"))
        _check("edgar_search", srv.edgar_search("no-such-query"))
        _check("newswire_fetch", srv.newswire_fetch(feeds=["no-such-feed-id"]))
        _check("coverage_report", srv.coverage_report(candidate_id="no-such-candidate"))
        _check("search_plan", srv.search_plan("no-such-candidate"))
        _check("calibrate", srv.calibrate("{}"))
        _check("gaps_report", srv.gaps_report(lane="no-such-lane"))

    print(f"\n{FAILURES} failure(s)" if FAILURES else "\nevery reachable refusal names an artefact")
    return 2 if FAILURES else 0


if __name__ == "__main__":
    raise SystemExit(main())

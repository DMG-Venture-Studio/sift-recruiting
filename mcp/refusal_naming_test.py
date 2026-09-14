# /// script
# requires-python = ">=3.11"
# dependencies = ["fastmcp>=3,<4", "fastembed>=0.4,<1", "numpy>=1.26,<3", "starlette>=0.40,<2"]
# ///
"""Every refusal names an artefact: a path, an id, a field, or an address — never bare prose.

#160's done-means, mechanized: `contract.json`'s `refusal` requirement says a refusal is a value
under `refused` that names what was missing or wrong in the caller's own terms. This walks the
refusal path of every served tool that can be triggered without a network call or a durable write
(a `$RECRUITING_CORPUS_CACHE_DIR`/`$RECRUITING_RANKINGS_DIR` scoped to a temp directory, #157 —
there is no pool/bench directory of this server's own any more), and reds on any `refused` string
that names nothing a caller could act on.

`pool_stats` never refuses (its own docstring) — out of this walk's reach without touching a file
this lane does not touch. Run with `uv run --script mcp/refusal_naming_test.py`.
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
        os.environ["RECRUITING_CORPUS_CACHE_DIR"] = str(tmp / "corpus")
        os.environ["RECRUITING_RANKINGS_DIR"] = str(tmp / "rankings")
        import server as srv  # noqa: E402 -- deferred: env vars above must be set first

        _check("match_roles", srv.match_roles("no-such-digest", "{}"))
        _check("match_bench", srv.match_bench("no-such-digest", "{}"))
        _check("make_judgment", srv.make_judgment("0" * 16, "no-such-candidate", "no-such-role", "floated"))
        _check("validate_record", srv.validate_record("not json"))
        _check("coverage_report", srv.coverage_report(candidate_id="no-such-candidate", sourcing_jsonl="{}"))
        _check("search_plan", srv.search_plan("no-such-candidate"))
        _check("calibrate", srv.calibrate("no-such-digest", "{}"))
        _check("gaps_report", srv.gaps_report(lane="no-such-lane"))

    print(f"\n{FAILURES} failure(s)" if FAILURES else "\nevery reachable refusal names an artefact")
    return 2 if FAILURES else 0


if __name__ == "__main__":
    raise SystemExit(main())

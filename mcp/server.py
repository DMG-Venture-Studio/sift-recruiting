# /// script
# requires-python = ">=3.11"
# dependencies = ["fastmcp>=2", "fastembed>=0.4", "numpy>=1.26"]
# ///
"""The recruiting pool as MCP tools, for an agent that speaks protocol rather than shell.

Same three capabilities as scripts/match.py — match, stats, validate — over stdio, wrapping the
script's own functions so the two surfaces cannot disagree. The pool directory comes from
$RECRUITING_POOL_DIR (the plugin manifest sets it to the plugin's own pool/).

This is the tiny-corpus shape of the sift served protocol: the scoping verdict (no-infra.md) said
no service and no store, and this server honors it — everything runs in-process on request.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

# The script beside this server is the single implementation; import it by path so the plugin
# needs no package install. Both surfaces share contract, cache, and annotation logic.
_SCRIPTS = Path(__file__).resolve().parent.parent / "skills" / "recruiting-support" / "scripts"
sys.path.insert(0, str(_SCRIPTS))
import match as core  # noqa: E402

from fastmcp import FastMCP  # noqa: E402

mcp = FastMCP("recruiting-match")


def _pool_dir() -> Path:
    """The pool directory this server reads — one source of truth with the CLI script."""
    return Path(os.environ.get("RECRUITING_POOL_DIR", "pool"))


@mcp.tool()
def match_roles(profile_json: str, k: int = 10) -> dict:
    """Rank the JD pool against a candidate profile (the full profile JSON as a string).

    Returns ranked results with per-preference annotations (satisfied / missed / cannot_check),
    the pool size, and every rejected file with its named reasons — nothing filtered silently.
    """
    profile = json.loads(profile_json)
    if not profile.get("narrative"):
        return {"refused": "the profile has no narrative — the embedding has nothing to match on"}
    records, rejected = core.load_pool(_pool_dir())
    if not records:
        return {
            "refused": f"no conforming JD files in {_pool_dir()}",
            "rejected_files": [{"file": n, "errors": e} for n, e in rejected],
        }
    import numpy as np

    matrix = core.embed_pool(records, _pool_dir())
    query = core._embed([profile["narrative"]])[0]
    query = query / np.linalg.norm(query)
    scores = matrix @ query
    order = np.argsort(-scores)[:k]
    return {
        "results": [
            {
                "id": records[i]["id"],
                "title": records[i]["title"],
                "company": records[i]["company"],
                "score": round(float(scores[i]), 4),
                "preferences": core.annotate(records[i], profile.get("preferences", [])),
                "source_url": records[i]["source_url"],
            }
            for i in order
        ],
        "pool_size": len(records),
        "rejected_files": [{"file": n, "errors": e} for n, e in rejected],
    }


@mcp.tool()
def pool_stats() -> dict:
    """What the pool holds: conforming count, vocabulary in use, staleness, rejected files."""
    from datetime import date, datetime, timezone

    records, rejected = core.load_pool(_pool_dir())
    today = datetime.now(timezone.utc).date()
    return {
        "pool_dir": str(_pool_dir()),
        "conforming": len(records),
        "rejected": [{"file": n, "errors": e} for n, e in rejected],
        "sectors_in_use": sorted({r["sector"] for r in records if r.get("sector")}),
        "stale_over_60_days": [
            r["_file"]
            for r in records
            if (today - date.fromisoformat(str(r["retrieved"]))).days > core.STALE_DAYS
        ],
    }


@mcp.tool()
def validate_jd(jd_json: str) -> dict:
    """Check one JD document (as a JSON string) against the input contract before pooling it."""
    errors = core.contract_errors(json.loads(jd_json))
    return {"conforms": not errors, "errors": errors}


if __name__ == "__main__":
    mcp.run()

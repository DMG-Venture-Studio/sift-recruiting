# /// script
# requires-python = ">=3.11"
# dependencies = ["fastmcp>=2", "fastembed>=0.4", "numpy>=1.26"]
# ///
"""The recruiting pool and bench as MCP tools, for an agent that speaks protocol.

Wraps the same functions as scripts/match.py so the two surfaces cannot disagree: both match
directions (candidate→roles and role→bench), validation for either contract, stats, and judgment
recording. Directories come from $RECRUITING_POOL_DIR / $RECRUITING_BENCH_DIR /
$RECRUITING_JUDGMENTS (the plugin manifest sets the pool to the plugin's own pool/).

This is the tiny-corpus shape of the sift served protocol: the scoping verdict (no-infra.md) said
no service and no store, and this server honors it — everything runs in-process on request.
"""

from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

# The script beside this server is the single implementation; import it by path so the plugin
# needs no package install. Both surfaces share contracts, cache, ranking, and annotation.
_SCRIPTS = Path(__file__).resolve().parent.parent / "skills" / "recruiting-support" / "scripts"
sys.path.insert(0, str(_SCRIPTS))
import match as core  # noqa: E402

from fastmcp import FastMCP  # noqa: E402

mcp = FastMCP("recruiting-match")


def _pool_dir() -> Path:
    """The JD pool this server reads — one source of truth with the CLI script."""
    return Path(os.environ.get("RECRUITING_POOL_DIR", "pool"))


def _bench_dir() -> Path:
    """The candidate bench this server reads."""
    return Path(os.environ.get("RECRUITING_BENCH_DIR", "profiles"))


def _match(query: dict, target_dir: Path, kind: str, k: int) -> dict:
    """Both directions share this: rank, annotate, and always report size and provenance."""
    errors = core.contract_errors(query)
    if errors:
        return {"refused": f"the query record fails its contract: {'; '.join(errors)}"}
    records, rejected = core.load_records(target_dir, kind)
    if not records:
        return {
            "refused": f"no conforming {kind} files in {target_dir}",
            "rejected_files": [{"file": n, "errors": e} for n, e in rejected],
        }
    ranked = core._rank(core.narrative(query), records, target_dir, k)
    results = []
    for record, score in ranked:
        jd, prefs = (
            (record, query.get("preferences", []))
            if kind == "jd"
            else (query, record.get("preferences", []))
        )
        results.append(
            {
                "id": record["id"],
                "label": record.get("title") or record["id"],
                "company": record.get("company"),
                "score": round(score, 4),
                "preferences": core.annotate(jd, prefs),
            }
        )
    return {
        "direction": "candidate_to_roles" if kind == "jd" else "role_to_bench",
        "results": results,
        "ranked_from": len(records),
        "rejected_files": [{"file": n, "errors": e} for n, e in rejected],
        "provenance_note": (
            f"rank 1 of {len(records)} means closest of the {len(records)} on file, "
            f"not best in the market"
        ),
    }


@mcp.tool()
def match_roles(profile_json: str, k: int = 10) -> dict:
    """Candidate → roles: rank the JD pool against a candidate profile (full JSON as a string).

    Results carry per-preference marks (satisfied / missed / cannot_check) for STATED preferences
    only — an unstated preference produces no mark, and absence means "never asked". The response
    always states how many roles were ranked and that rank 1 is relative to what is on file.
    """
    return _match(json.loads(profile_json), _pool_dir(), "jd", k)


@mcp.tool()
def match_bench(jd_json: str, k: int = 10) -> dict:
    """Role → bench: rank the candidate profiles against one JD (full JSON as a string).

    The recruiter's primary motion: a role opens, who is worth floating. Marks still read each
    candidate's stated preferences against this role's fields, so a strong-fit candidate whose
    "must" the role misses is visible immediately.
    """
    return _match(json.loads(jd_json), _bench_dir(), "profile", k)


@mcp.tool()
def record_judgment(candidate_id: str, role_id: str, judgment: str, note: str = "") -> dict:
    """Append one human judgment (floated | passed | placed | declined) on a candidate-role pair.

    Every judgment is ground truth that outlives every model choice — record it the day it
    happens. Appends to the judgments file; nothing is ever overwritten.
    """
    if judgment not in core.JUDGMENTS:
        return {"refused": f"judgment must be one of {list(core.JUDGMENTS)}"}
    path = Path(os.environ.get("RECRUITING_JUDGMENTS", "judgments.jsonl"))
    entry = {
        "candidate": candidate_id,
        "role": role_id,
        "judgment": judgment,
        "note": note or None,
        "recorded": datetime.now(timezone.utc).date().isoformat(),
    }
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")
    return {"recorded": entry, "file": str(path)}


@mcp.tool()
def pool_stats() -> dict:
    """What is on file: pool and bench counts, staleness, judgment tallies, rejected files."""
    from datetime import date

    jds, jd_rejected = core.load_records(_pool_dir(), "jd")
    profiles, p_rejected = (
        core.load_records(_bench_dir(), "profile") if _bench_dir().exists() else ([], [])
    )
    today = datetime.now(timezone.utc).date()
    judgments_path = Path(os.environ.get("RECRUITING_JUDGMENTS", "judgments.jsonl"))
    counts: dict[str, int] = {}
    if judgments_path.exists():
        for line in judgments_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                j = json.loads(line)["judgment"]
                counts[j] = counts.get(j, 0) + 1
    return {
        "pool": {
            "dir": str(_pool_dir()),
            "conforming": len(jds),
            "rejected": [{"file": n, "errors": e} for n, e in jd_rejected],
            "sectors_in_use": sorted({r["sector"] for r in jds if r.get("sector")}),
            "stale_over_60_days": [
                r["_file"]
                for r in jds
                if (today - date.fromisoformat(str(r["retrieved"]))).days > core.STALE_DAYS
            ],
        },
        "bench": {
            "dir": str(_bench_dir()),
            "conforming": len(profiles),
            "rejected": [{"file": n, "errors": e} for n, e in p_rejected],
        },
        "judgments": {"file": str(judgments_path), "counts": counts},
    }


@mcp.tool()
def calibrate(profile_json: str, ablate_terms: str = "") -> dict:
    """Measure whether the pool ranking means anything for this profile (Finding 1's probes).

    `ablate_terms` is a comma-separated domain vocabulary chosen by the caller — supplying it is
    judgment, measuring it is not. Returns spread, tie structure, the off-domain floor, and (with
    terms) the ablation read: whether similarity is ranking domain or mere prose register.
    """
    import argparse as _argparse
    import contextlib
    import io

    args = _argparse.Namespace(
        profile=None, pool=str(_pool_dir()), ablate=ablate_terms or None, json=True
    )
    profile = json.loads(profile_json)
    errors = core.contract_errors(profile)
    if errors:
        return {"refused": f"the profile fails its contract: {'; '.join(errors)}"}
    tmp = Path(os.environ.get("TMPDIR", "/tmp")) / "recruiting-calibrate-profile.json"
    tmp.write_text(json.dumps(profile), encoding="utf-8")
    args.profile = str(tmp)
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = core.cmd_calibrate(args)
    if code != 0:
        return {"refused": "calibration refused — see the pool (too few records?)"}
    return json.loads(out.getvalue())


@mcp.tool()
def validate_record(record_json: str) -> dict:
    """Check one document (JD or candidate profile, as a JSON string) against its contract."""
    record = json.loads(record_json)
    errors = core.contract_errors(record)
    return {"kind": core.record_kind(record), "conforms": not errors, "errors": errors}


if __name__ == "__main__":
    mcp.run()

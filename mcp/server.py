# /// script
# requires-python = ">=3.11"
# dependencies = ["fastmcp>=2", "fastembed>=0.4", "numpy>=1.26"]
# ///
"""The recruiting pool and bench as MCP tools, for an agent that speaks protocol.

Wraps the same functions as scripts/match.py so the two surfaces cannot disagree: both match
directions serve `core.rank_with_annotations` verbatim (tiers, gates, denominator and all),
judgments go through the same two-sided, id-validated capture, and calibration returns the same
report — including the query-free pool self-similarity block and its named verdict. Directories
come from $RECRUITING_POOL_DIR / $RECRUITING_BENCH_DIR / $RECRUITING_JUDGMENTS (the plugin
manifest sets the pool to the plugin's own pool/).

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


@mcp.tool()
def match_roles(profile_json: str, k: int = 10) -> dict:
    """Candidate → roles: rank the JD pool against a candidate profile (full JSON as a string).

    The payload is `core.rank_with_annotations` verbatim — tier integers from the shared TIE_GAP
    (a machine caller cannot mistake a 0.0002 gap for an order), gate marks, and the denominator
    note. Marks cover stated preferences and the roles' requirement gates; an unstated preference
    produces no mark, and absence means "never asked".
    """
    return core.rank_with_annotations(json.loads(profile_json), _pool_dir(), "jd", k)


@mcp.tool()
def match_bench(jd_json: str, k: int = 10) -> dict:
    """Role → bench: rank the candidate profiles against one JD (full JSON as a string).

    The recruiter's primary motion: a role opens, who is worth floating. Same shared payload,
    same tiers, same marks — a gated candidate is shown as gated, never dropped.
    """
    return core.rank_with_annotations(json.loads(jd_json), _bench_dir(), "profile", k)


@mcp.tool()
def record_judgment(
    candidate_id: str, role_id: str, judgment: str, note: str = "", unlisted: bool = False
) -> dict:
    """Append one human judgment, two-sided and id-validated (field report 2, Finding 5).

    Both ids must resolve against the bench and pool (refused by name on a miss; `unlisted=True`
    is the explicit escape for a pair outside the corpora — its entry carries no machine side).
    On success the entry snapshots the machine's opinion of the pair — score, rank, pool size,
    model, marks — because roles close, files get enriched, and models change: without the
    snapshot, the machine's side of every past judgment is unreconstructable.
    """
    if judgment not in core.JUDGMENTS:
        return {"refused": f"judgment must be one of {list(core.JUDGMENTS)}"}
    bench, _ = core.load_records(_bench_dir(), "profile") if _bench_dir().exists() else ([], [])
    pool, _ = core.load_records(_pool_dir(), "jd") if _pool_dir().exists() else ([], [])
    candidate = next((p for p in bench if p["id"] == candidate_id), None)
    role = next((r for r in pool if r["id"] == role_id), None)
    if not unlisted:
        missing = []
        if candidate is None:
            missing.append(f"candidate {candidate_id!r} is not in the bench")
        if role is None:
            missing.append(f"role {role_id!r} is not in the pool")
        if missing:
            return {
                "refused": "; ".join(missing)
                + " — fix the id, or pass unlisted=True to record a pair outside the corpora"
            }
    machine = None
    if candidate is not None and role is not None:
        machine = core.machine_snapshot(candidate, role_id, _pool_dir())
    path = Path(os.environ.get("RECRUITING_JUDGMENTS", "judgments.jsonl"))
    entry = {
        "candidate": candidate_id,
        "role": role_id,
        "judgment": judgment,
        "note": note or None,
        "recorded": datetime.now(timezone.utc).date().isoformat(),
        "machine": machine,
    }
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")
    return {"recorded": entry, "file": str(path), "two_sided": machine is not None}


@mcp.tool()
def pool_stats() -> dict:
    """What is on file: pool, bench, staleness (threshold named), judgment tallies, rejections."""
    from datetime import date

    jds, jd_rejected = core.load_records(_pool_dir(), "jd")
    profiles, p_rejected = (
        core.load_records(_bench_dir(), "profile") if _bench_dir().exists() else ([], [])
    )
    today = datetime.now(timezone.utc).date()
    judgments_path = Path(os.environ.get("RECRUITING_JUDGMENTS", "judgments.jsonl"))
    counts: dict[str, int] = {}
    two_sided = 0
    if judgments_path.exists():
        for line in judgments_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                entry = json.loads(line)
                counts[entry["judgment"]] = counts.get(entry["judgment"], 0) + 1
                two_sided += 1 if entry.get("machine") else 0
    return {
        "pool": {
            "dir": str(_pool_dir()),
            "conforming": len(jds),
            "rejected": [{"file": n, "errors": e} for n, e in jd_rejected],
            "sectors_in_use": sorted(
                {r["sector"] for r in jds if isinstance(r.get("sector"), str)}
            ),
            # The key carries its threshold — a configurable window under a key naming "60"
            # reports the wrong claim the moment the override differs (report 2, Finding 8).
            "stale_over_days": {
                "threshold": core.STALE_DAYS,
                "files": [
                    r["_file"]
                    for r in jds
                    if (today - date.fromisoformat(str(r["retrieved"]))).days > core.STALE_DAYS
                ],
            },
        },
        "bench": {
            "dir": str(_bench_dir()),
            "conforming": len(profiles),
            "rejected": [{"file": n, "errors": e} for n, e in p_rejected],
        },
        "judgments": {"file": str(judgments_path), "counts": counts, "two_sided": two_sided},
    }


@mcp.tool()
def calibrate(profile_json: str, ablate_terms: str = "") -> dict:
    """Measure whether the pool ranking means anything for this profile.

    `ablate_terms` is a comma-separated domain vocabulary chosen by the caller — supplying it is
    judgment, measuring it is not. Returns spread, tie structure, the off-domain floor, the
    query-free pool self-similarity block with its named verdict when it fires, and (with terms)
    the ablation read — the same report the CLI's calibrate prints.
    """
    import argparse as _argparse
    import contextlib
    import io

    profile = json.loads(profile_json)
    errors = core.contract_errors(profile)
    if errors:
        return {"refused": f"the profile fails its contract: {'; '.join(errors)}"}
    tmp = Path(os.environ.get("TMPDIR", "/tmp")) / "recruiting-calibrate-profile.json"
    tmp.write_text(json.dumps(profile), encoding="utf-8")
    args = _argparse.Namespace(
        profile=str(tmp), pool=str(_pool_dir()), ablate=ablate_terms or None, json=True
    )
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = core.cmd_calibrate(args)
    if code != 0:
        return {"refused": "calibration refused — see the pool (too few records?)"}
    return json.loads(out.getvalue())


# --- board tools: hand-wired per the #406 owner ruling, tagged for slot resolution -------------
# The sourcing-sweep skill's step (c) finds these by tag, never by name. Field-proven endpoints
# (the 2026-08-28 runs: board APIs beat stale HTML — Ashby's HTML said open, its API said closed).

_BOARD_ENDPOINTS = {
    "greenhouse": "https://boards-api.greenhouse.io/v1/boards/{slug}/jobs?content=true",
    "ashby": "https://api.ashbyhq.com/posting-api/job-board/{slug}",
    "lever": "https://api.lever.co/v0/postings/{slug}?mode=json",
}


def _board_get(url: str) -> dict:
    """One JSON GET against a board API, refusing by name on any non-200 — never a guessed body."""
    import urllib.error
    import urllib.request

    try:
        with urllib.request.urlopen(url, timeout=30) as resp:  # noqa: S310 -- https endpoints only
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"board API answered {exc.code} for {url}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"board API unreachable: {url} ({exc.reason})") from exc


@mcp.tool(tags={"capability:record-source"})
def list_board_openings(board: str, slug: str) -> dict:
    """List a company board's open postings from the board's own API (greenhouse|ashby|lever).

    The record-source floor for sourcing sweeps: only postings the API itself returned, so a
    short honest list — never a padded one. Provenance is the caller's duty: whatever enters the
    pool carries this API's URL in source_url.
    """
    if board not in _BOARD_ENDPOINTS:
        return {"refused": f"board must be one of {sorted(_BOARD_ENDPOINTS)}"}
    url = _BOARD_ENDPOINTS[board].format(slug=slug)
    try:
        return {"board": board, "slug": slug, "source_url": url, "payload": _board_get(url)}
    except RuntimeError as exc:
        return {"refused": str(exc)}


@mcp.tool(tags={"capability:record-verifier"})
def check_posting_still_open(board: str, slug: str, posting_id: str) -> dict:
    """Confirm one posting is still live against the board's own API — the 21%-one-day-mortality
    lesson mechanized. OPEN / CLOSED / UNVERIFIABLE with evidence, never a guess from a fetch
    failure."""
    if board not in _BOARD_ENDPOINTS:
        return {"refused": f"board must be one of {sorted(_BOARD_ENDPOINTS)}"}
    url = _BOARD_ENDPOINTS[board].format(slug=slug)
    try:
        payload = _board_get(url)
    except RuntimeError as exc:
        return {"status": "UNVERIFIABLE", "evidence": str(exc), "checked_url": url}
    text = json.dumps(payload)
    status = "OPEN" if posting_id in text else "CLOSED"
    return {
        "status": status,
        "evidence": f"board API listing at {url} {'contains' if status == 'OPEN' else 'no longer contains'} id {posting_id}",
        "checked_url": url,
    }


@mcp.tool()
def gaps_report() -> dict:
    """Judgments that disagree with the marks, routed to proposed edits — the rendered gaps verb.

    Run it before overriding either side of a disagreement; the report proposes, the human
    disposes.
    """
    import subprocess

    script = _SCRIPTS / "gaps.py"
    run = subprocess.run(  # noqa: S603 -- our own rendered sibling script, fixed argv
        ["uv", "run", "--script", str(script), "gaps", "--ledger",
         os.environ.get("RECRUITING_JUDGMENTS", "judgments.jsonl"), "--json"],
        capture_output=True, text=True, timeout=120, check=False,
    )
    if run.returncode != 0:
        return {"refused": (run.stderr or run.stdout).strip()[:2000]}
    return json.loads(run.stdout)


@mcp.tool()
def validate_record(record_json: str) -> dict:
    """Check one document (JD or candidate profile, as a JSON string) against its contract."""
    record = json.loads(record_json)
    errors = core.contract_errors(record)
    return {"kind": core.record_kind(record), "conforms": not errors, "errors": errors}


if __name__ == "__main__":
    mcp.run()

# /// script
# requires-python = ">=3.11"
# dependencies = ["fastmcp>=3,<4", "fastembed>=0.4,<1", "numpy>=1.26,<3", "starlette>=0.40,<2"]
# ///
"""A laned profile's `match_roles`, `coverage_report` and `make_judgment` — run with
`uv run --script mcp/lanes_test.py`.

Ruled 2026-09-11 (#153): a generalist's plan carries lanes, so `match_roles` returns one ranking
per kept lane beside the unchanged whole-pool one, `coverage_report` returns one reading per kept
lane beside the unchanged whole-window one, and a judgment made against a lane's own ranking says
so in its `scope` and its ledger `note`. This runs the served functions in-process against fixture
pool/bench/ledger directories (`$RECRUITING_POOL_DIR` etc.) — never the real `pool/`/`profiles/` —
so it never depends on, or risks, this repository's own real records.
"""

from __future__ import annotations

import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "mcp"))

FAILURES = 0


def _fail(message: str) -> None:
    global FAILURES
    FAILURES += 1
    print(f"FAIL {message}")


def _ok(message: str) -> None:
    print(f"ok   {message}")


LANED_PROFILE = {
    "id": "generalist-fixture",
    "narrative": "A generalist candidate stated for two markets at once (#153's own fixture).",
    "elicitation_status": "elicited",
    "market": "fixture",
    "search_plan": {
        "written": "2026-09-11",
        "coverage": {"window_days": 30, "expected_thickness": 1},
        "lanes": [
            {
                "id": "data-analytics", "label": "Data & Analytics", "narrative": "...",
                "titles": ["VP Data & Analytics", "Head of Data"], "boards": "all",
                "expected_thickness": 1, "derived_from": ["functional_focus: 'fixture'"],
                "status": "kept", "judged": "2026-09-11", "judged_note": "fixture",
            },
            {
                "id": "sales-engineering", "label": "Sales & Engineering", "narrative": "...",
                "titles": ["VP Sales Engineering"], "boards": "all",
                "expected_thickness": 1, "derived_from": ["functional_focus: 'fixture'"],
                "status": "kept", "judged": "2026-09-11", "judged_note": "fixture",
            },
        ],
    },
}

UNLANED_PROFILE = {
    "id": "one-lane-fixture",
    "narrative": "A single-function candidate, no lanes at all (#153's own fixture).",
    "elicitation_status": "elicited",
    "market": "fixture",
}

POOL_RECORDS = {
    "data-role": {
        "id": "data-role", "title": "VP, Data Platform", "company": "Acme (example)",
        "mandate": "Own the data platform roadmap.", "context": "A growth-stage data team.",
        "narrative": "VP, Data Platform. Own the data platform roadmap. A growth-stage data team.",
        "source_url": "https://example.com/data-role", "retrieved": "2026-09-10",
        "first_seen": "2026-09-01", "fixture": True,
    },
    "sales-eng-role": {
        "id": "sales-eng-role", "title": "VP Sales Engineering", "company": "Acme (example)",
        "mandate": "Build the sales engineering function.", "context": "A pre-IPO SaaS company.",
        "narrative": (
            "VP Sales Engineering. Build the sales engineering function. A pre-IPO SaaS company."
        ),
        "source_url": "https://example.com/sales-eng-role", "retrieved": "2026-09-10",
        "first_seen": "2026-09-01", "fixture": True,
    },
}


def _write_fixtures(tmp: Path) -> tuple[Path, Path]:
    pool, bench = tmp / "pool", tmp / "profiles"
    pool.mkdir()
    bench.mkdir()
    for record_id, record in POOL_RECORDS.items():
        (pool / f"{record_id}.json").write_text(json.dumps(record), encoding="utf-8")
    (bench / f"{LANED_PROFILE['id']}.json").write_text(json.dumps(LANED_PROFILE), encoding="utf-8")
    (bench / f"{UNLANED_PROFILE['id']}.json").write_text(json.dumps(UNLANED_PROFILE), encoding="utf-8")
    return pool, bench


def test_match_roles_laned_vs_unlaned(srv) -> None:
    """Two rankings on a laned profile, none on an unlaned one — the top-level ranking unchanged
    either way (#153's own must-have: `a two-lane profile gets two rankings`)."""
    laned = srv.match_roles(json.dumps(LANED_PROFILE), k=10)
    if "refused" in laned:
        _fail(f"match_roles refused the laned fixture: {laned['refused']}")
        return
    if laned["ranked_from"] != len(POOL_RECORDS):
        _fail(f"top-level ranking should still cover the whole pool, got {laned['ranked_from']}")
    else:
        _ok(f"the top-level ranking is unchanged: closest of {laned['ranked_from']}")
    lanes = {lane.get("lane_id"): lane for lane in laned.get("lanes", [])}
    if set(lanes) != {"data-analytics", "sales-engineering"}:
        _fail(f"expected both kept lanes ranked, got {sorted(lanes)}")
        return
    data_ids = {row["id"] for row in lanes["data-analytics"].get("rows", [])}
    sales_ids = {row["id"] for row in lanes["sales-engineering"].get("rows", [])}
    if data_ids != {"data-role"}:
        _fail(f"data-analytics lane should rank only data-role, got {data_ids}")
    else:
        _ok("data-analytics lane ranks only the record its own titles match")
    if sales_ids != {"sales-eng-role"}:
        _fail(f"sales-engineering lane should rank only sales-eng-role, got {sales_ids}")
    else:
        _ok("sales-engineering lane ranks only the record its own titles match")

    unlaned = srv.match_roles(json.dumps(UNLANED_PROFILE), k=10)
    if "lanes" in unlaned:
        _fail(f"an unlaned profile's reply should carry no `lanes` key, got {unlaned['lanes']}")
    else:
        _ok("an unlaned profile's match_roles reply carries no `lanes` key at all")


def test_make_judgment_carries_the_lane(srv) -> None:
    """A judgment made against a lane's own trace says so in `scope` and in the ledger `note`."""
    laned = srv.match_roles(json.dumps(LANED_PROFILE), k=10)
    lane = next(lane for lane in laned["lanes"] if lane["lane_id"] == "sales-engineering")
    judged = srv.make_judgment(
        lane["trace_id"], LANED_PROFILE["id"], "sales-eng-role", "floated", note="strong fit"
    )
    if "refused" in judged:
        _fail(f"make_judgment refused a lane trace: {judged['refused']}")
        return
    expected_scope = f"candidate:{LANED_PROFILE['id']}/lane:sales-engineering"
    if judged["scope"] != expected_scope:
        _fail(f"expected scope {expected_scope!r}, got {judged['scope']!r}")
    else:
        _ok(f"make_judgment's scope carries the lane: {judged['scope']}")
    note = judged["record"]["note"]
    if not note.startswith("[lane:sales-engineering]"):
        _fail(f"the ledger row's own note should carry the lane, got {note!r}")
    else:
        _ok(f"the ledger row's note carries the lane: {note!r}")

    unlaned = srv.match_roles(json.dumps(UNLANED_PROFILE), k=10)
    plain = srv.make_judgment(
        unlaned["trace_id"], UNLANED_PROFILE["id"], "data-role", "passed"
    )
    if plain.get("scope") != f"candidate:{UNLANED_PROFILE['id']}":
        _fail(f"an unlaned judgment's scope should be unchanged, got {plain.get('scope')!r}")
    else:
        _ok("an unlaned judgment's scope is unchanged: no `/lane:` suffix")


def test_coverage_report_per_lane(srv, tmp: Path) -> None:
    """A laned candidate's `coverage_report` carries one reading per kept lane, correctly scoped."""
    ledger = tmp / "sourcing.jsonl"
    rows = [
        {"sweep": "2026-09-08T09:00Z", "motion": "posted-demand", "source": "greenhouse",
         "query": "title:VP Data & Analytics", "returned": 3, "new_to_pool": 1, "dead_on_verify": 0,
         "excluded": 0, "scope": [f"{LANED_PROFILE['id']}/data-analytics"]},
        {"sweep": "2026-09-09T09:00Z", "motion": "posted-demand", "source": "ashby",
         "query": "title:VP Sales Engineering", "returned": 2, "new_to_pool": 0, "dead_on_verify": 0,
         "excluded": 0, "scope": [f"{LANED_PROFILE['id']}/sales-engineering"]},
    ]
    ledger.write_text("\n".join(json.dumps(row) for row in rows) + "\n", encoding="utf-8")
    os.environ["RECRUITING_SOURCING_LEDGER"] = str(ledger)
    report = srv.coverage_report(candidate_id=LANED_PROFILE["id"])
    if "refused" in report:
        _fail(f"coverage_report refused the laned fixture: {report['refused']}")
        return
    if report["thickness"] != 1:
        _fail(f"the whole-window reading should see both lanes' rows, thickness={report['thickness']}")
    else:
        _ok("the whole-window reading is unchanged: both lanes' rows count toward it")
    lanes = {lane["lane_id"]: lane for lane in report.get("lanes", [])}
    if set(lanes) != {"data-analytics", "sales-engineering"}:
        _fail(f"expected a reading for both kept lanes, got {sorted(lanes)}")
        return
    if lanes["data-analytics"]["thickness_verdict"] != "AS_EXPECTED_OR_THICKER":
        _fail(f"data-analytics found its own expected thickness: {lanes['data-analytics']}")
    else:
        _ok("data-analytics lane reads AS_EXPECTED_OR_THICKER on its own scoped rows")
    if lanes["sales-engineering"]["thickness_verdict"] != "THINNER":
        _fail(f"sales-engineering found nothing new: {lanes['sales-engineering']}")
    else:
        _ok("sales-engineering lane reads THINNER — thin in this lane, inside a HEALTHY window")

    unlaned_report = srv.coverage_report(
        candidate_id=UNLANED_PROFILE["id"], window_days=30, expected_thickness=1
    )
    if "lanes" in unlaned_report:
        _fail(f"an unlaned candidate's coverage_report should carry no `lanes`, got {unlaned_report['lanes']}")
    else:
        _ok("an unlaned candidate's coverage_report carries no `lanes` key at all")


def main() -> int:
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        pool, bench = _write_fixtures(tmp)
        os.environ["RECRUITING_POOL_DIR"] = str(pool)
        os.environ["RECRUITING_BENCH_DIR"] = str(bench)
        os.environ["RECRUITING_RANKINGS_DIR"] = str(tmp / "rankings")
        import server as srv  # noqa: E402 -- deferred: env vars above must be set first

        test_match_roles_laned_vs_unlaned(srv)
        test_make_judgment_carries_the_lane(srv)
        test_coverage_report_per_lane(srv, tmp)
    print(f"\n{FAILURES} failure(s)" if FAILURES else "\nall lane fixtures behaved as named")
    return 2 if FAILURES else 0


if __name__ == "__main__":
    raise SystemExit(main())

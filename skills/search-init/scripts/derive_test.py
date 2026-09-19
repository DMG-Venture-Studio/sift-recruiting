# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Fixture tests for `derive.py`'s lanes — run with `python3 skills/search-init/scripts/derive_test.py`.

Ruled 2026-09-11 (#153): a generalist's plan carries one lane per function cluster in its own
`posted_demand.titles`, agent-judged before any sweep, ranking or coverage reading may read it. This
tests the algebra alone (`derive_lanes`, `plan_state`) against the real, committed
`profiles/matt-fili.json` and small synthetic profiles — the same "real fixture plus a crafted one
per rule" posture `tools/check_targets_test.py` already takes. Plain asserts, no test framework.
"""

from __future__ import annotations

import datetime as dt
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
import categories  # noqa: E402 -- sibling module, path set immediately above
import derive  # noqa: E402

FAILURES = 0


def _fail(message: str) -> None:
    global FAILURES
    FAILURES += 1
    print(f"FAIL {message}")


def _ok(message: str) -> None:
    print(f"ok   {message}")


def _derive(profile: dict, *, today: dt.date = dt.date(2026, 9, 16)) -> derive.Derivation:
    table, counts = categories.read_table()
    return derive.derive_plan(profile, table, counts, today=today, label="fixture")


def test_real_profile_proposes_its_own_lanes() -> None:
    """The real profile derives exactly the lanes its titles actually state (#153's own AC).

    Three since the 2026-09-16 re-elicitation added the AI titles and renamed the sales cluster;
    this list is the profile's own, so it moves whenever the committed profile's titles do.
    """
    profile = json.loads((ROOT / "profiles" / "matt-fili.json").read_text(encoding="utf-8"))
    profile.pop("search_plan", None)  # derive fresh, ignoring whatever is already judged on disk
    lanes = _derive(profile).plan["lanes"]
    ids = sorted(lane["id"] for lane in lanes)
    if ids != ["ai", "data-analytics", "sales-engineering-solutions"]:
        _fail(f"matt-fili.json should propose exactly its own three lanes, got {ids}")
        return
    _ok(f"matt-fili.json proposes exactly {ids}")
    for lane in lanes:
        if lane["status"] != "proposed":
            _fail(f"a freshly derived lane starts proposed, {lane['id']!r} is {lane['status']!r}")
        elif not lane["derived_from"]:
            _fail(f"lane {lane['id']!r} carries no derived_from — nothing to judge against")
        else:
            _ok(f"lane {lane['id']!r} is proposed with derived_from: {lane['derived_from'][0][:40]}...")
    sales = next(lane for lane in lanes if lane["id"] == "sales-engineering-solutions")
    expected = [
        "VP Sales Engineering", "VP Solutions Engineering", "Head of Sales Engineering",
        "VP Solutions Architecture", "Head of Solutions Engineering",
        "VP Sales Engineering & Solutions",
    ]
    if sales["titles"] != expected:
        _fail(f"sales-engineering-solutions lane holds the wrong titles: {sales['titles']}")
    else:
        _ok("sales-engineering-solutions lane holds exactly its own titles")


def test_one_title_is_one_lane() -> None:
    """An `ic` profile with a single title's worth of titles proposes exactly one lane."""
    profile = {
        "elicitation_status": "elicited", "elicited": "2026-09-01", "category": ["ic"],
        "titles": ["Senior Backend Engineer"], "stack": ["Python"],
        "sector": ["healthcare"], "remote_posture": "remote_friendly",
    }
    lanes = _derive(profile).plan["lanes"]
    if len(lanes) != 1 or lanes[0]["titles"] != ["Senior Backend Engineer"]:
        _fail(f"a one-title profile should propose exactly one lane, got {lanes}")
    else:
        _ok("a one-title profile proposes exactly one lane holding that title")


def test_plan_state_refuses_on_a_proposed_lane() -> None:
    """`plan_state` names `lanes_proposed` while any lane is unjudged, and clears once all are."""
    profile = json.loads((ROOT / "profiles" / "matt-fili.json").read_text(encoding="utf-8"))
    profile.pop("search_plan", None)
    profile["search_plan"] = _derive(profile).plan
    state = derive.plan_state(profile, "fixture")
    if not state or not state.startswith("lanes_proposed:"):
        _fail(f"plan_state should refuse a freshly proposed lane, got {state!r}")
    else:
        _ok(f"plan_state refuses while lanes are proposed: {state[:60]}...")
    for lane in profile["search_plan"]["lanes"]:
        lane["status"], lane["judged"], lane["judged_note"] = "kept", "2026-09-16", "fixture judge"
    state = derive.plan_state(profile, "fixture")
    if state is not None:
        _fail(f"plan_state should clear once every lane is judged, got {state!r}")
    else:
        _ok("plan_state clears once every lane is kept")


def test_a_judged_lane_survives_a_re_derive() -> None:
    """Re-deriving (e.g. because some other motion's answer changed) must not un-judge a lane
    whose own cluster did not change — `derive_lanes`'s carry-forward rule."""
    profile = json.loads((ROOT / "profiles" / "matt-fili.json").read_text(encoding="utf-8"))
    profile.pop("search_plan", None)
    profile["search_plan"] = _derive(profile).plan
    kept = profile["search_plan"]["lanes"][0]
    kept["status"], kept["judged"], kept["judged_note"] = "kept", "2026-09-16", "fixture judge"
    profile["search_plan"] = _derive(profile, today=dt.date(2026, 9, 17)).plan
    after = next(lane for lane in profile["search_plan"]["lanes"] if lane["id"] == kept["id"])
    if after["status"] != "kept" or after["judged_note"] != "fixture judge":
        _fail(f"a re-derive reset an already-judged, unchanged lane: {after}")
    else:
        _ok("a re-derive carries an already-judged, unchanged lane's status forward")


def test_checked_accepts_a_plan_with_lanes() -> None:
    """`checked()` (contract.json's `search_plan.shape`, with `lanes` declared) accepts what
    `derive_lanes` writes — the shape addition and the algebra addition must agree."""
    profile = json.loads((ROOT / "profiles" / "matt-fili.json").read_text(encoding="utf-8"))
    profile.pop("search_plan", None)
    plan = _derive(profile).plan
    try:
        derive.checked(plan, categories.plan_shape(), "fixture", categories.profile_field_declared)
    except derive.PlanError as exc:
        _fail(f"a freshly derived plan with lanes should satisfy contract.json's shape: {exc}")
    else:
        _ok("checked() accepts a freshly derived plan carrying lanes")


def main() -> int:
    test_real_profile_proposes_its_own_lanes()
    test_one_title_is_one_lane()
    test_plan_state_refuses_on_a_proposed_lane()
    test_a_judged_lane_survives_a_re_derive()
    test_checked_accepts_a_plan_with_lanes()
    print(f"\n{FAILURES} failure(s)" if FAILURES else "\nall lane fixtures behaved as named")
    return 2 if FAILURES else 0


if __name__ == "__main__":
    raise SystemExit(main())

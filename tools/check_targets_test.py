# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Fixture tests for `check_targets.py`'s cycle-11 rules — run with `python3 tools/check_targets_test.py`.

Two facts, both load-bearing (the lane's own done-means): `check_targets.py` passes on the real,
committed `targets/` directory (a real empty practice is a real green, #117), and it reds, by name,
on a fixture built for each rule this cycle added. Plain asserts, no test framework — the same
posture every script in this directory already takes (PEP 723, `requires-python`, no dependencies),
so this runs anywhere `python3 tools/check_targets.py` does, with nothing extra to install.

One fixture, one rule, one assertion on the exact problem string `check_target` prints — a test
that only asserts "some problem exists" would pass just as well if the wrong rule fired.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import check_targets as ct  # noqa: E402 -- sibling script, path set immediately above

BASE_TARGET = {
    "id": "acme",
    "company": "Acme",
    "origin": "trigger",
    "events": [
        {
            "kind": "growth_round",
            "date": "2026-09-03",
            "source": "globenewswire/financing",
            "url": "https://example.com/wire",
            "summary": "a raise",
            "confirmed_by": {"url": "https://acme.com/news", "note": "company newsroom"},
        }
    ],
    "implied_seats": {"ic": [], "functional_leader": [], "executive": [], "over_market_executive": []},
    "decays": "2027-03-02",
    "retrieved": "2026-09-03",
}

FAILURES = 0


def _check(patch: dict) -> list[str]:
    """`BASE_TARGET` with `patch` merged in, checked as `acme.json` in a fresh temp directory."""
    record = dict(BASE_TARGET)
    record.update(patch)
    directory = Path(tempfile.mkdtemp())
    path = directory / "acme.json"
    path.write_text(json.dumps(record), encoding="utf-8")
    tables = ct.load_reference_tables()
    manifest = ct.load_manifest_fields()
    return ct.check_target(path, tables, manifest)


def expect_problem(name: str, patch: dict, needle: str) -> None:
    """Fail loudly, by name, unless one problem in the fixture's output contains `needle`."""
    global FAILURES
    problems = _check(patch)
    if not any(needle in p for p in problems):
        FAILURES += 1
        print(f"FAIL {name}: expected a problem containing {needle!r}, got {problems}")
    else:
        print(f"ok   {name}")


def expect_clean(name: str, patch: dict) -> None:
    """Fail loudly, by name, unless the fixture checks clean."""
    global FAILURES
    problems = _check(patch)
    if problems:
        FAILURES += 1
        print(f"FAIL {name}: expected clean, got {problems}")
    else:
        print(f"ok   {name}")


def main() -> int:
    """Run every fixture, then the real `targets/` directory; print a tally and exit 2 on any fail."""
    # #111 — an undeclared top-level key (the acceptance run's own `planted`/`planted_note` bug).
    expect_problem(
        "undeclared top-level key (#111)",
        {"planted": True},
        "$.planted is a top-level key mcp/state_contract.json's targets.fields does not declare",
    )
    # #111 — a stored `warmth`, declared `read_never_stored`, not merely undeclared.
    expect_problem(
        "stored warmth is read_never_stored, not merely undeclared (#111)",
        {"warmth": "warm"},
        "read_never_stored",
    )
    # #102 — a board with a slug, and a posting_id in the wrong (URL) form for it.
    expect_problem(
        "wrong-form posting_id: board names a slug, posting_id is a URL (#102)",
        {
            "board": {"kind": "greenhouse", "slug": "acme"},
            "postings_seen": [
                {"posting_id": "https://acme.com/careers/1", "title": "t", "first_seen": "2026-09-01", "pool_id": None}
            ],
        },
        "looks like a URL, and board names a slug",
    )
    # #102 — a null board, and a posting_id that is not a URL (the board-API form, with no board).
    expect_problem(
        "wrong-form posting_id: board is null, posting_id is not a URL (#102)",
        {
            "board": None,
            "postings_seen": [
                {"posting_id": "4736521003", "title": "t", "first_seen": "2026-09-01", "pool_id": None}
            ],
        },
        "is not a URL, and board is null",
    )
    # #102 — the AC-1 positive case: a null board with a URL locator checks clean.
    expect_clean(
        "board null + URL posting_id is legal (#102 AC-1)",
        {
            "board": None,
            "postings_seen": [
                {"posting_id": "https://acme.com/careers/1", "title": "t", "first_seen": "2026-09-01", "pool_id": None}
            ],
        },
    )
    # #80 — a malformed date, named by field: `decays`.
    expect_problem(
        "malformed decays date, named by field (#80)",
        {"decays": "2027-13-02"},
        "decays is not a valid ISO date: '2027-13-02'",
    )
    # #80 — a malformed date, named by field: `retrieved`.
    expect_problem(
        "malformed retrieved date, named by field (#80)",
        {"retrieved": "2026-02-30"},
        "retrieved is not a valid ISO date: '2026-02-30'",
    )
    # #80 — a malformed date on a posting's `first_seen`.
    expect_problem(
        "malformed postings_seen[].first_seen date (#80)",
        {
            "board": None,
            "postings_seen": [
                {"posting_id": "https://acme.com/careers/1", "title": "t", "first_seen": "not-a-date", "pool_id": None}
            ],
        },
        "postings_seen[0].first_seen is not a valid ISO date",
    )
    # #80 — a malformed event date.
    expect_problem(
        "malformed event date (#80)",
        {"events": [{**BASE_TARGET["events"][0], "date": "2026-99-99"}]},
        "events[0].date is not a valid ISO date",
    )
    # #97 — buyers[].firm is now a cached field the manifest declares (PR #125); a filled one with
    # no `retrieved` reds under C11's mechanical half, proving the manifest is actually read.
    expect_problem(
        "buyers[].firm is a manifest-declared cached field (#97, #125)",
        {
            "retrieved": None,
            "buyers": [{"name": "n", "title": "t", "apollo_id": "a", "firm": "Some Firm", "why": "w"}],
        },
        "$.buyers[0].firm is a filled cached field and `retrieved` is absent",
    )
    # #131 — a buyer row with no apollo_id: never a name lifted from the event's own text.
    expect_problem(
        "buyer with no apollo_id is refused (#131)",
        {"buyers": [{"name": "n", "title": "t", "apollo_id": None, "firm": "f", "why": "w"}]},
        "buyers[0] has no `apollo_id`",
    )
    # #131 — the positive case: a buyer row with apollo_id and why checks clean (retrieved is set).
    expect_clean(
        "buyer with apollo_id and why is clean (#131)",
        {"buyers": [{"name": "n", "title": "t", "apollo_id": "abc123", "firm": "f", "why": "w"}]},
    )
    # #101 — the reference-table check: a blank confirmation-move cell is neither a move nor the
    # `none_needed` token. Exercised directly against the parser, not a target fixture — this is a
    # defect in `source-rules.md` itself, not in any one target.
    blank_row = ["", "`some_source`", "`some_kind`", "entity rule", "seats", "", "180d"]
    moves = ct._confirmation_moves([blank_row])
    if moves.get("some_kind") != ct._BLANK:
        global FAILURES
        FAILURES += 1
        print(f"FAIL blank confirmation-move cell classifies as _BLANK (#101): got {moves}")
    else:
        print("ok   blank confirmation-move cell classifies as _BLANK (#101)")
    # #101 — the real `agency_posting` row reads `none_needed`, proving the live table still parses.
    live_tables = ct.load_reference_tables()
    if live_tables.confirmation_moves.get("agency_posting") != ct.NONE_NEEDED:
        FAILURES += 1
        print(f"FAIL agency_posting reads none_needed off the live table (#101): got {live_tables.confirmation_moves.get('agency_posting')!r}")
    else:
        print("ok   agency_posting reads none_needed off the live table (#101)")

    # The other load-bearing fact: the real, committed targets/ (empty today) is a real pass.
    result = subprocess.run([sys.executable, str(ROOT / "tools" / "check_targets.py")], capture_output=True, text=True)
    if result.returncode != 0:
        FAILURES += 1
        print(f"FAIL check_targets.py on the real targets/: exit {result.returncode}\n{result.stdout}{result.stderr}")
    else:
        print("ok   check_targets.py passes on the real, committed targets/")

    print(f"\n{FAILURES} failure(s)" if FAILURES else "\nall fixtures behaved as named")
    return 2 if FAILURES else 0


if __name__ == "__main__":
    raise SystemExit(main())

# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Fixture tests for `check_targets.py`'s rules — run with `python3 tools/check_targets_test.py`.

Since #123, also `check_pool_record`'s rules: `_check_pool` and `BASE_POOL_RECORD` mirror `_check`
and `BASE_TARGET` exactly, and the worked examples at `skills/recruiting-support/assets/example-jds/`
are checked clean the same way the real `targets/` is below — a contract's worked examples that
fail its own checker are worse than no examples.

Two facts, both load-bearing (the lane's own done-means): `check_targets.py` passes on the real,
committed `targets/` directory (a real empty practice is a real green, #117), and it reds, by name,
on a fixture built for each rule this cycle added. Plain asserts, no test framework — the same
posture every script in this directory already takes (PEP 723, `requires-python`, no dependencies),
so this runs anywhere `python3 tools/check_targets.py` does, with nothing extra to install.

One fixture, one rule, one assertion on the exact problem string `check_target` prints — a test
that only asserts "some problem exists" would pass just as well if the wrong rule fired.
"""

from __future__ import annotations

import contextlib
import io
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import check_targets as ct  # noqa: E402 -- sibling script, path set immediately above

BASE_POOL_RECORD = {
    "id": "acme--vp-engineering",
    "title": "VP, Engineering",
    "company": "Acme",
    "mandate": "Lead the engineering org through a Series C scale-up.",
    "context": "Newly created role reporting to the CTO.",
    "narrative": "VP, Engineering. Lead the engineering org through a Series C scale-up. Newly created role reporting to the CTO.",
    "source_url": "https://acme.com/careers/vp-engineering",
    "retrieved": "2026-09-03",
    "first_seen": "2026-09-01",
    "poster": "employer",
}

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


def _check_pool(patch: dict) -> list[str]:
    """`BASE_POOL_RECORD` with `patch` merged in, checked as `<id>.json` in a fresh temp directory
    (#123) — same shape as `_check`, one loader (`load_pool_manifest_fields`) apart.
    """
    record = dict(BASE_POOL_RECORD)
    record.update(patch)
    directory = Path(tempfile.mkdtemp())
    path = directory / f"{record['id']}.json"
    path.write_text(json.dumps(record), encoding="utf-8")
    manifest = ct.load_pool_manifest_fields()
    return ct.check_pool_record(path, manifest)


def _run_main_over_pool(records: list[dict]) -> tuple[int, str]:
    """`ct.main()` with `ct.POOL` monkeypatched to a fresh temp directory holding `records` (#147).

    Proves the wiring itself — `main()`'s own walk — catches a bad record, not just
    `check_pool_record` called directly (already covered by `_check_pool` above): the ticket's
    whole complaint was that nothing walked the live directory with it. The temp directory is
    made under `ROOT` — `main()` prints every path via `path.relative_to(ROOT)` — and removed
    again once the run completes.
    """
    directory = Path(tempfile.mkdtemp(dir=ROOT))
    profiles = directory / "_profiles"
    profiles.mkdir()
    if records:
        # One candidate's folder, its dated search and its profile — the 2026-09-30 layout.
        (directory / "cand").mkdir()
        (directory / "cand.search.json").write_text(json.dumps(
            {"candidate": "cand", "searched": "2026-09-30", "motions": {}, "records": len(records)}), encoding="utf-8")
        (profiles / "cand.json").write_text("{}", encoding="utf-8")
    for record in records:
        (directory / "cand" / f"{record['id']}.json").write_text(json.dumps(record), encoding="utf-8")
    original_pool, original_profiles = ct.POOL, ct.PROFILES
    ct.POOL, ct.PROFILES = directory, profiles
    buffer = io.StringIO()
    try:
        with contextlib.redirect_stdout(buffer):
            exit_code = ct.main()
    finally:
        ct.POOL, ct.PROFILES = original_pool, original_profiles
        shutil.rmtree(directory)
    return exit_code, buffer.getvalue()


def expect_problem(name: str, patch: dict, needle: str, checker=_check) -> None:
    """Fail loudly, by name, unless one problem in the fixture's output contains `needle`.

    `checker` defaults to `_check` (a target fixture); pool fixtures (#123) pass `_check_pool`.
    """
    global FAILURES
    problems = checker(patch)
    if not any(needle in p for p in problems):
        FAILURES += 1
        print(f"FAIL {name}: expected a problem containing {needle!r}, got {problems}")
    else:
        print(f"ok   {name}")


def expect_clean(name: str, patch: dict, checker=_check) -> None:
    """Fail loudly, by name, unless the fixture checks clean.

    `checker` defaults to `_check` (a target fixture); pool fixtures (#123) pass `_check_pool`.
    """
    global FAILURES
    problems = checker(patch)
    if problems:
        FAILURES += 1
        print(f"FAIL {name}: expected clean, got {problems}")
    else:
        print(f"ok   {name}")


def check_pool_layout_fixtures() -> int:
    """The 2026-09-30 layout: a role loose in pool/, a folder with no dated search, a profile with
    no search, and a manifest naming someone else each red by name; the conforming shape passes."""
    failures = 0
    directory = Path(tempfile.mkdtemp(dir=ROOT))
    profiles = directory / "_profiles"
    profiles.mkdir()
    try:
        (profiles / "ana.json").write_text("{}", encoding="utf-8")
        (profiles / "ben.json").write_text("{}", encoding="utf-8")
        (directory / "ana").mkdir()
        (directory / "ana.search.json").write_text(json.dumps(
            {"candidate": "ana", "searched": None, "motions": {}, "records": 0}), encoding="utf-8")
        if ct.check_pool_layout(directory, profiles) != [
            (f"{directory.relative_to(ROOT)}/ben.search.json",
             "missing \N{EM DASH} profiles/ben.json has no dated search; write one with \"searched\": null until a search runs"),
        ]:
            failures += 1
            print(f"FAIL a profile with no search is the only problem: {ct.check_pool_layout(directory, profiles)}")
        else:
            print("ok   a never-searched candidate passes with searched: null; a profile with no manifest reds")
        (directory / "loose--role.json").write_text("{}", encoding="utf-8")
        (directory / "cara").mkdir()
        (directory / "ben.search.json").write_text(json.dumps(
            {"candidate": "ana", "searched": "last week", "motions": {}, "records": 0}), encoding="utf-8")
        text = " | ".join(p for _, p in ct.check_pool_layout(directory, profiles))
        for needle in ("a role in", "`candidate` must be 'ben'", "no " + directory.name + "/cara.search.json"):
            if needle not in text:
                failures += 1
                print(f"FAIL layout should name {needle!r}, got: {text}")
                break
        else:
            print("ok   a loose role, a folder with no dated search and a manifest for someone else each red by name")
    finally:
        shutil.rmtree(directory)
    return failures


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
            "buyers": [{"name": "n", "title": "t", "counterparty_id": "a", "firm": "Some Firm", "why": "w"}],
        },
        "$.buyers[0].firm is a filled cached field and `retrieved` is absent",
    )
    # #131 — a buyer row with no counterparty_id: never a name lifted from the event's own text.
    expect_problem(
        "buyer with no counterparty_id is refused (#131)",
        {"buyers": [{"name": "n", "title": "t", "counterparty_id": None, "firm": "f", "why": "w"}]},
        "buyers[0] has no `counterparty_id`",
    )
    # #131 — the positive case: a buyer row with counterparty_id and why checks clean (retrieved is set).
    expect_clean(
        "buyer with counterparty_id and why is clean (#131)",
        {"buyers": [{"name": "n", "title": "t", "counterparty_id": "abc123", "firm": "f", "why": "w"}]},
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

    # #123 — the pool's field rules: a clean pool record checks clean.
    expect_clean("clean pool record (#123)", {}, checker=_check_pool)
    # #123 — a missing owned field (`first_seen`) is refused by name, not merely absorbed as an
    # undeclared key, because the key IS declared — it is just empty on this record.
    expect_problem(
        "pool record missing an owned field: first_seen (#123)",
        {"first_seen": None},
        "$.first_seen is an owned field (mcp/state_contract.json's pool.fields.owned) and is missing",
        checker=_check_pool,
    )
    # #123 — an undeclared top-level key is refused by name, same shape as check_target's #111.
    expect_problem(
        "pool record with an undeclared top-level key (#123)",
        {"planted": True},
        "$.planted is a top-level key mcp/state_contract.json's pool.fields does not declare",
        checker=_check_pool,
    )

    FAILURES += check_pool_layout_fixtures()

    # #147 — main() itself walks pool/ with check_pool_record: a planted record missing an owned
    # field is caught by the module's own walk, exit 2, naming the file and field — not merely by
    # calling check_pool_record directly, which the fixtures above already cover.
    exit_code, output = _run_main_over_pool([{**BASE_POOL_RECORD, "first_seen": None}])
    if exit_code != 2 or "acme--vp-engineering.json" not in output or "$.first_seen is an owned field" not in output:
        FAILURES += 1
        print(f"FAIL main() walks pool/ and catches a missing owned field (#147): exit {exit_code}\n{output}")
    else:
        print("ok   main() walks pool/ and catches a missing owned field (#147)")

    # #147 — same walk, an undeclared top-level key.
    exit_code, output = _run_main_over_pool([{**BASE_POOL_RECORD, "planted": True}])
    if exit_code != 2 or "acme--vp-engineering.json" not in output or "$.planted is a top-level key" not in output:
        FAILURES += 1
        print(f"FAIL main() walks pool/ and catches an undeclared key (#147): exit {exit_code}\n{output}")
    else:
        print("ok   main() walks pool/ and catches an undeclared key (#147)")

    # #147 — the empty-pool line: main() says so explicitly rather than printing nothing, the same
    # posture #117 established for targets/. (The monkeypatched directory has a temp name, not
    # `pool/`, so this asserts the fixed suffix of the line rather than its full text.)
    exit_code, output = _run_main_over_pool([])
    if exit_code != 0 or "/: no records on disk — nothing to check, and that is a pass" not in output:
        FAILURES += 1
        print(f"FAIL main() states the empty-pool line explicitly (#147): exit {exit_code}\n{output}")
    else:
        print("ok   main() states the empty-pool line explicitly (#147)")

    # #123 — the worked examples `jd-input-contract.md` points to must themselves conform; a
    # contract with worked examples that fail its own checker is worse than no examples.
    example_jds = sorted((ROOT / "skills" / "recruiting-support" / "assets" / "example-jds").glob("*.json"))
    if not example_jds:
        FAILURES += 1
        print("FAIL skills/recruiting-support/assets/example-jds/: no example JDs found")
    else:
        pool_manifest = ct.load_pool_manifest_fields()
        for path in example_jds:
            problems = ct.check_pool_record(path, pool_manifest)
            if problems:
                FAILURES += 1
                print(f"FAIL {path.relative_to(ROOT)}: {problems}")
            else:
                print(f"ok   {path.relative_to(ROOT)} conforms to check_pool_record (#123)")

    # The other load-bearing fact: the real, committed targets/ (empty today) and pool/ (three
    # records, #147) are both a real pass.
    result = subprocess.run([sys.executable, str(ROOT / "tools" / "check_targets.py")], capture_output=True, text=True)
    if result.returncode != 0:
        FAILURES += 1
        print(f"FAIL check_targets.py on the real targets/ and pool/: exit {result.returncode}\n{result.stdout}{result.stderr}")
    else:
        print("ok   check_targets.py passes on the real, committed targets/ and pool/")

    print(f"\n{FAILURES} failure(s)" if FAILURES else "\nall fixtures behaved as named")
    return 2 if FAILURES else 0


if __name__ == "__main__":
    raise SystemExit(main())

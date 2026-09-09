# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Fixture tests for `pairs.py`'s cycle-11 rules — run with `python3 skills/so-what/scripts/pairs_test.py`.

Same posture as `tools/check_targets_test.py`: plain asserts, one fixture per rule, one assertion on
the exact string the rule is supposed to produce.
"""

from __future__ import annotations

import json
import sys
import tempfile
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "skills" / "so-what" / "scripts"))
sys.path.insert(0, str(ROOT / "tools"))
import pairs  # noqa: E402 -- sibling script, path set immediately above
import check_targets as ct  # noqa: E402

TODAY = date(2026, 9, 9)
FAILURES = 0

BASE_POOL_RECORD = {
    "id": "betterhelp--full-stack-software-engineer",
    "title": "Full Stack Software Engineer",
    "company": "BetterHelp",
    "mandate": "Own features end to end on a platform serving millions of users.",
    "context": "BetterHelp is a segment of Teladoc Health; the posting names Laravel and MySQL.",
    "narrative": "Full Stack Software Engineer. Own features end to end on a platform serving "
    "millions of users. BetterHelp is a segment of Teladoc Health; the posting names Laravel and "
    "MySQL.",
    "source_url": "https://job-boards.greenhouse.io/betterhelpcom/jobs/5395576008",
    "retrieved": "2026-09-08",
    "poster": "employer",
    "closes": None,
    "company_type": "corporate",
    "company_stage": "established",
    "sector": "healthcare_adjacent",
    "requirements": [
        {"name": "us-work-authorization", "field": "credentials", "requires": ["US work authorization"]}
    ],
    "evidence": [{"url": "https://job-boards.greenhouse.io/betterhelpcom/jobs/5395576008", "note": "the posting"}],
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


def _target_dir(records: dict[str, dict]) -> Path:
    """One `<id>.json` per `records` value, in a fresh temp directory."""
    directory = Path(tempfile.mkdtemp())
    for record_id, record in records.items():
        (directory / f"{record_id}.json").write_text(json.dumps(record), encoding="utf-8")
    return directory


def _relationships(lines: list[dict]) -> Path:
    path = Path(tempfile.mkdtemp()) / "relationships.jsonl"
    path.write_text("\n".join(json.dumps(line) for line in lines) + ("\n" if lines else ""), encoding="utf-8")
    return path


def _read(records: dict[str, dict], relationship_lines: list[dict], record_id: str) -> pairs.TargetRead:
    tables = ct.load_reference_tables()
    none_needed = frozenset(k for k, m in tables.confirmation_moves.items() if m == ct.NONE_NEEDED)
    directory = _target_dir(records)
    relationships = _relationships(relationship_lines)
    reads = {r.id: r for r in pairs.read_targets(directory, relationships, TODAY, none_needed, ct.slugify)}
    return reads[record_id]


def expect(name: str, condition: bool, detail: str = "") -> None:
    global FAILURES
    if not condition:
        FAILURES += 1
        print(f"FAIL {name}{': ' + detail if detail else ''}")
    else:
        print(f"ok   {name}")


def main() -> int:
    # #101 — an agency_posting target with confirmed_by: null is shown anyway, and cited as such.
    agency = dict(BASE_TARGET)
    agency.update(
        id="agency",
        company="Agency",
        decays=None,
        events=[
            {
                "kind": "agency_posting",
                "date": "2026-09-05",
                "source": "posted-demand",
                "url": "https://example.com/job",
                "summary": "posted a role",
                "confirmed_by": None,
            }
        ],
    )
    read = _read({"agency": agency}, [], "agency")
    expect("agency_posting target is eligible despite confirmed_by: null (#101)", read.eligible, str(read.excluded_because))
    expect(
        "agency_posting event is cited, marked none_needed (#101)",
        bool(read.confirmed_events) and read.confirmed_events[0].none_needed,
    )

    # #102 — a board: null target with postings is shown, labelled unverifiable, not "none".
    selfhosted = dict(BASE_TARGET)
    selfhosted.update(
        id="selfhosted",
        company="Selfhosted",
        board=None,
        postings_seen=[
            {"posting_id": "https://selfhosted.com/careers/1", "title": "VP Eng", "first_seen": "2026-09-01", "pool_id": None}
        ],
    )
    read = _read({"selfhosted": selfhosted}, [], "selfhosted")
    expect(
        "board: null target with postings labelled unverifiable_url, not none (#102)",
        read.posting_branch == pairs.POSTING_UNVERIFIABLE_URL,
        read.posting_branch,
    )

    # #77 — a missing --relationships path refuses by name.
    try:
        pairs.read_targets(_target_dir({"acme": BASE_TARGET}), Path("/nonexistent/relationships.jsonl"), TODAY, frozenset(), ct.slugify)
        expect("missing --relationships path refuses (#77)", False, "no exception raised")
    except pairs.WarmthRecordUnreadable:
        expect("missing --relationships path refuses (#77)", True)

    # #77 — the entity ↔ company join is exact after target-contract.md's slug rule.
    read = _read({"acme": BASE_TARGET}, [{"entity": "Acme, Inc.", "warmth": "warm", "basis": "b", "recorded": "2026-09-01"}], "acme")
    expect("entity 'Acme, Inc.' joins target company 'Acme' by slug (#77)", read.warmth.reading == "warm")

    # #80 — a malformed date on a target refuses naming the file and the field.
    malformed = dict(BASE_TARGET)
    malformed["decays"] = "2027-13-02"
    try:
        _read({"acme": malformed}, [], "acme")
        expect("malformed decays refuses naming file and field (#80)", False, "no exception raised")
    except pairs.MalformedDate as exc:
        expect(
            "malformed decays refuses naming file and field (#80)",
            "acme.json" in str(exc) and "decays" in str(exc),
            str(exc),
        )

    # #74 — a pool record renders the pool_record branch: role cell is mandate + context, and the
    # record's own id is the ledger row's role side.
    pool_dir = _target_dir({BASE_POOL_RECORD["id"]: BASE_POOL_RECORD})
    relationships = _relationships([])
    pool_reads = pairs.read_pool_records(pool_dir, relationships, ct.slugify)
    expect("one pool record renders one pool_record read (#74)", len(pool_reads) == 1, str(pool_reads))
    pool_read = pool_reads[0]
    expect(
        "the role cell is the record's own mandate (#74)",
        pool_read.mandate == BASE_POOL_RECORD["mandate"],
        pool_read.mandate,
    )
    expect(
        "the role cell's context is the record's own context, not an implied seat (#74)",
        pool_read.context == BASE_POOL_RECORD["context"],
        pool_read.context,
    )
    expect(
        "the company cell is the posting's employer (#74)",
        pool_read.company == "BetterHelp",
        pool_read.company,
    )
    expect(
        "the ledger row's role side is the pool id, unchanged (#74's AC-1)",
        pool_read.id == "betterhelp--full-stack-software-engineer",
        pool_read.id,
    )
    card = pairs.as_pool_record_dict(pool_read)
    expect(
        "the pool_record branch is named on the rendered card (#74)",
        card["branch"] == pairs.POOL_RECORD,
        card["branch"],
    )

    # #74 — a pool record missing a required narrative field refuses naming the file and field.
    incomplete = dict(BASE_POOL_RECORD)
    incomplete["id"] = "incomplete--role"
    del incomplete["mandate"]
    incomplete_dir = _target_dir({"incomplete--role": incomplete})
    try:
        pairs.read_pool_record(incomplete_dir / "incomplete--role.json", relationships, ct.slugify)
        expect("a pool record with no mandate refuses (#74)", False, "no exception raised")
    except pairs.PoolRecordUnreadable as exc:
        expect(
            "a pool record with no mandate refuses naming the file and field (#74)",
            "incomplete--role.json" in str(exc) and "mandate" in str(exc),
            str(exc),
        )

    print(f"\n{FAILURES} failure(s)" if FAILURES else "\nall fixtures behaved as named")
    return 2 if FAILURES else 0


if __name__ == "__main__":
    raise SystemExit(main())

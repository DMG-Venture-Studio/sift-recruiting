#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""What values each structured field actually holds across the corpus, and whether it can separate.

**The question this answers is "should this field be a contract dimension", and it is answerable
before any ranking exists.** A dimension is only useful if the records vary on it. `sector` did not:
25 of 41 records held `healthcare`, and every pool record satisfied the candidate's stated
preference. It marked `satisfied` 17 times out of 17 and read as reassurance rather than as a field
carrying no information (dmg-sift #749).

TWO MEASURES, AND THEY CATCH DIFFERENT FAILURES. This computes the second:

    satisfied-count   needs a query, measured at ranking time. Conflates two causes — the query
                      named everything, or the records are uniform.
    modal share       needs NO query, measured on the pool alone. Isolates one cause: the records
                      do not vary, so no query can discriminate on this field, ever.

Because modal share needs no query, a field that cannot discriminate is detectable when the contract
is written rather than after someone reads a ranking and fails to notice. The repairs differ, which
is why the two must never be reported as one number: a uniform corpus needs the vocabulary split
(what `sector` -> `industry` + `vertical` did), an over-broad profile needs re-asking the person.

READS THE FIELD LIST FROM THE MANIFEST, never a list of its own: `mcp/state_contract.json`'s pool
block already declares every field a record may carry, so a field added there shows up here without
this tool being edited.

Usage:
    uv run --script tools/field_spread.py [--dir pool] [--dir staged] [--top N]
"""

from __future__ import annotations

import argparse
import collections
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "mcp" / "state_contract.json"

# Fields whose spread says nothing about discrimination: free prose, identifiers, dates, and the
# research trail. Listed rather than inferred, because "is this field categorical" is a judgment.
NOT_CATEGORICAL = frozenset(
    {
        "id", "title", "company", "mandate", "context", "narrative", "source_url", "retrieved",
        "first_seen", "closes", "location", "comp_notes", "evidence", "verifier", "requirements",
        "remote_from_states", "closure_evidence", "closure_date",
    }
)


def declared_fields() -> list[str]:
    """Every field the pool block declares, owned and cached, in declaration order."""
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    for block in manifest.get("expected_from_agent", []):
        if block.get("block") == "pool":
            fields = block["fields"]
            return [*fields.get("owned", []), *fields.get("cached", [])]
    return []


def read_records(directories: list[str]) -> list[dict]:
    """Every record under the named directories, parsed."""
    records = []
    for directory in directories:
        for path in sorted((ROOT / directory).glob("*.json")):
            records.append(json.loads(path.read_text(encoding="utf-8")))
    return records


def spread(records: list[dict], field: str) -> dict:
    """One field's value distribution and the two numbers that decide whether it can separate.

    A list-valued field counts each element, so `vertical: ["payer", "provider"]` contributes to
    both -- which matches how `membership_mark` reads it. `coverage` is the share of records
    stating anything at all; `modal_share` is the share of *stating* records on the commonest value.
    """
    counts: collections.Counter[str] = collections.Counter()
    stating = 0
    for record in records:
        value = record.get(field)
        if value is None or value == [] or value == "":
            continue
        stating += 1
        counts.update(value if isinstance(value, list) else [str(value)])
    modal = counts.most_common(1)[0][1] if counts else 0
    return {
        "counts": counts,
        "distinct": len(counts),
        "stating": stating,
        "coverage": stating / len(records) if records else 0.0,
        "modal_share": modal / stating if stating else 0.0,
    }


def verdict(result: dict) -> str | None:
    """One prose sentence when this field cannot separate rows, `None` when it can.

    Returns `None` rather than "fine" on purpose, following `_self_similarity_verdict`'s shape in
    `calibrate.py`: a verdict that always says something trains a reader to skip it.

    No threshold is declared here. 61% (`sector`) could not separate and 44% (`vertical`) could, and
    one data point either side is not a cut -- so this names the number and the reason, and leaves
    where to draw the line to whoever has more than two corpora to draw it from.
    """
    if result["stating"] == 0:
        return "no record states it — every row would mark cannot_check"
    if result["distinct"] == 1:
        only = next(iter(result["counts"]))
        return f"every stating record says {only!r} — a query can only ever match all or none"
    # Denominator is ASSIGNMENTS, not records: a list-valued field puts several values on one
    # record, so counting records would flag `functional_focus` (12 values over 17 records but 28
    # assignments) as near-unique when it is not. On a scalar field the two are identical, which is
    # why the original 31-values-over-41-records pathology is still caught.
    assignments = sum(result["counts"].values())
    if result["distinct"] >= assignments * 0.6:
        return (
            f"{result['distinct']} distinct values over {assignments} assignment(s) — nearly one "
            "each, so a preference would have to enumerate the corpus to match anything"
        )
    if result["coverage"] < 0.5:
        return f"only {result['coverage']:.0%} of records state it — most rows would mark cannot_check"
    return None


def main() -> int:
    """Report every declared categorical field's spread, worst first."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--dir", action="append", dest="dirs", help="corpus directory; repeatable")
    parser.add_argument("--field", action="append", dest="fields", help="one field; repeatable")
    parser.add_argument("--top", type=int, default=6, help="values to show per field")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    directories = args.dirs or ["pool"]
    records = read_records(directories)
    if not records:
        print(f"refused: no records under {', '.join(directories)}")
        return 2

    fields = args.fields or [f for f in declared_fields() if f not in NOT_CATEGORICAL]
    results = {field: spread(records, field) for field in fields}

    if args.json:
        payload = {
            field: {k: (dict(v) if isinstance(v, collections.Counter) else v) for k, v in result.items()}
            for field, result in results.items()
        }
        print(json.dumps({"records": len(records), "dirs": directories, "fields": payload}, indent=2))
        return 0

    print(f"{len(records)} record(s) under {', '.join(directories)}\n")
    # Worst first: a reader scanning for "which of these cannot separate" should not have to look.
    for field in sorted(fields, key=lambda f: -results[f]["modal_share"]):
        result = results[field]
        said = verdict(result)
        head = (
            f"{field}  —  {result['distinct']} distinct, "
            f"{result['coverage']:.0%} stated, modal share {result['modal_share']:.0%}"
        )
        print(head)
        if said:
            print(f"    CANNOT SEPARATE: {said}")
        for value, count in result["counts"].most_common(args.top):
            print(f"      {count:3d}  {value}")
        if result["distinct"] > args.top:
            print(f"      ... {result['distinct'] - args.top} more")
        print()
    return 0


if __name__ == "__main__":
    sys.exit(main())

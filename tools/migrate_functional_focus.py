#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Apply the `functional_focus` vocabulary migration, reading the decision record as its input.

One-shot, hand-built, and deliberately not a rendered script: the historical shape it reads (31
free-text values across 41 records) will not exist again once this has run.

**The decision record IS the data.** `docs/decisions/2026-09-16-functional-focus-vocabulary.md`
carries the per-record table, and this tool parses it rather than holding a second copy — the same
move `tools/check_targets.py` makes when it reads its tables out of `source-rules.md`
(`_table_rows`), and for the same reason: a mapping a reader audits and a mapping that runs must not
be two different things that can drift.

WHY THE TABLE IS PER-RECORD AND NOT PER-VALUE, since that is the surprising part: one old value maps
to two different new ones depending on the role. `commercial_technology` covers both a quota-carrying
strategic-accounts seat and an internal revenue-analytics seat. A value→value table would silently
mislabel one of them, so there is no value→value table here at all.

Refuses rather than guesses: a record on disk with no row, a row naming a record not on disk, a
target value outside the declared fourteen, or a list longer than three each refuse by name and
write nothing.

Usage:
    uv run --script tools/migrate_functional_focus.py [--dry-run]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DECISION = ROOT / "docs" / "decisions" / "2026-09-16-functional-focus-vocabulary.md"
CORPUS_DIRS = ("pool", "staged", "archive")
FIELD = "functional_focus"
MAX_VALUES = 3

# The fourteen, stated here so a target outside them is refused rather than written. This is the one
# thing this tool holds that the decision record also states -- a vocabulary is a contract, and a
# migration that could write outside it would be no check at all. `_check_vocabulary_matches_record`
# asserts the two agree before anything is written, so the copy cannot drift silently.
VOCABULARY = frozenset(
    {
        "data_platform_engineering",
        "analytics_bi",
        "data_science_ml",
        "ai_engineering",
        "data_products",
        "product_management",
        "sales_engineering_solutions",
        "sales_leadership",
        "professional_services_consulting",
        "enterprise_it_applications",
        "clinical_informatics",
        "actuarial_finance_analytics",
        "people_analytics",
        "general_management",
    }
)


def _cells(line: str) -> list[str]:
    """One `| a | b | c |` row split by position, or [] for anything that is not such a row.

    Reads position, not headers — `check_targets.py`'s `_table_rows` states the reasoning: a
    table's column order is a declared contract, not something to re-detect per run.
    """
    if not line.startswith("| `") or "---" in line:
        return []
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def read_mapping(path: Path) -> dict[str, tuple[str, list[str]]]:
    """`{record_id: (old_value, [new_values])}` from the decision record's per-record table.

    Only the three-column rows whose first cell is a backticked id are read, which is what
    distinguishes the full table from the exceptions table above it (four columns) — so the
    exceptions narrative can grow without changing what this reads.
    """
    mapping: dict[str, tuple[str, list[str]]] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        cells = _cells(line)
        if len(cells) != 3:
            continue
        record_id = cells[0].strip("`")
        old = cells[1].strip("`")
        new = [value.strip().strip("`") for value in cells[2].split(",")]
        mapping[record_id] = (old, new)
    return mapping


def read_corpus(root: Path) -> dict[str, Path]:
    """`{record_id: path}` for every record under the corpus directories, id taken from the file."""
    found: dict[str, Path] = {}
    for directory in CORPUS_DIRS:
        for path in sorted((root / directory).glob("*.json")):
            record = json.loads(path.read_text(encoding="utf-8"))
            found[str(record.get("id", path.stem))] = path
    return found


def violations(mapping: dict, corpus: dict) -> list[str]:
    """Every reason this migration must not run, each naming the record or value at fault. Pure.

    Takes no root: `DECISION` and `ROOT` are module-level absolutes, and threading a caller's own
    (possibly relative) root through here only created a way for the refusal path itself to raise.
    """
    problems = []
    named = DECISION.relative_to(ROOT)
    for record_id in sorted(set(corpus) - set(mapping)):
        problems.append(f"{record_id}: on disk but has no row in {named}")
    for record_id in sorted(set(mapping) - set(corpus)):
        problems.append(f"{record_id}: has a row in the decision record but is not on disk")
    for record_id, (old, new) in sorted(mapping.items()):
        if record_id not in corpus:
            continue
        on_disk = json.loads(corpus[record_id].read_text(encoding="utf-8")).get(FIELD)
        # A record already holding exactly its target is migrated, not mismatched. Without this the
        # second run of a one-shot tool reports every record as evidence the table was written
        # against a different corpus -- true of a real mismatch, and badly misleading here, which is
        # the kind of message that sends someone hunting a defect that does not exist.
        if on_disk != old and on_disk != new:
            problems.append(
                f"{record_id}: the table says its old value is {old!r}, the record carries "
                f"{on_disk!r} — the table was written against a different corpus"
            )
        for value in new:
            if value not in VOCABULARY:
                problems.append(f"{record_id}: target {value!r} is outside the declared vocabulary")
        if len(new) > MAX_VALUES:
            problems.append(f"{record_id}: {len(new)} target values; the contract allows {MAX_VALUES}")
        if not new:
            problems.append(f"{record_id}: no target values at all")
    return problems


def _check_vocabulary_matches_record(path: Path) -> str | None:
    """The one drift this tool can check on itself: its `VOCABULARY` against the record's own list.

    The decision record states the fourteen in prose; this module states them as a set. Two copies,
    so this asserts they agree before anything is written rather than after someone notices.
    """
    text = path.read_text(encoding="utf-8")
    stated = {word.strip("`") for word in text.split("## The vocabulary (14)", 1)[-1].split("\n\n")[1].replace("·", " ").split()}
    named = {value for value in stated if value in VOCABULARY or "_" in value}
    if named != set(VOCABULARY):
        missing = sorted(set(VOCABULARY) - named)
        extra = sorted(named - set(VOCABULARY))
        return f"vocabulary drift — only in this tool: {missing}; only in the decision record: {extra}"
    return None


def main() -> int:
    """Rewrite `functional_focus` on every corpus record per the decision record's table."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--dry-run", action="store_true", help="report what would change, write nothing")
    args = parser.parse_args()

    if not DECISION.exists():
        print(f"refused: no decision record at {DECISION.relative_to(ROOT)}")
        return 2

    drift = _check_vocabulary_matches_record(DECISION)
    if drift:
        print(f"refused: {drift}")
        return 2

    mapping = read_mapping(DECISION)
    corpus = read_corpus(ROOT)
    problems = violations(mapping, corpus)
    if problems:
        for problem in problems:
            print(problem)
        print(f"\nrefused: {len(problems)} problem(s); nothing written")
        return 2

    changed = 0
    already = 0
    for record_id, (_old, new) in sorted(mapping.items()):
        path = corpus[record_id]
        record = json.loads(path.read_text(encoding="utf-8"))
        if record.get(FIELD) == new:
            already += 1
            continue
        record[FIELD] = new
        changed += 1
        print(f"{path.relative_to(ROOT)}: {_old!r} -> {new}")
        if not args.dry_run:
            path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")

    print()
    print(
        f"{len(mapping)} record(s) mapped, {changed} rewritten, {already} already at their target"
        + (" (dry run — nothing written)" if args.dry_run else "")
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Apply one field's vocabulary migration, reading a decision record as its input.

Replaces the single-field `migrate_functional_focus.py`: the same operation is due for `seniority`,
`industry`, `vertical`, `company_type` and `company_stage`, and five copies of one tool is how the
mapping a reader audits stops being the mapping that ran.

**The decision record IS the data.** Each migration has a file under `docs/decisions/` carrying two
things this reads: a `## The vocabulary (N)` heading followed by the allowed values, and a table of
`| record | old | new |` rows. Nothing is duplicated into this module — the same move
`tools/check_targets.py` makes reading its tables out of `source-rules.md`.

WHY A TABLE AND NOT A VALUE MAP. One old value can map to two different new ones depending on the
record: `commercial_technology` covered both a quota-carrying strategic-accounts seat and an internal
revenue-analytics seat. A value->value table would have mislabelled one silently. So every mapping
here is per record, and the decision record carries the reasoning for the rows where the obvious
reading is wrong.

A TARGET MAY BE NULL, AND THAT IS A RESULT. Some migrations are "sourced or null": `company_stage`
becomes a funding stage only where the record cites a round, and null everywhere else rather than a
guess. A `null` in the target cell clears the field. Null is not a value in the vocabulary and must
not be -- a record holding it marks `cannot_check`, which says "unknown", where any real value would
assert something. Writing `growth` for "venture-backed, rung unknown" would instead assert NOT early
stage, which is the false claim this spelling avoids.

A TABLE MAY BE PARTIAL. `functional_focus` renamed all 41 records; `seniority` changes 13 and leaves
28 alone. Both are legitimate, so this reports how many records the table did not name, with their
current values, rather than assuming the table is exhaustive -- an omission is then visible instead
of silent.

Usage:
    uv run --script tools/migrate_vocabulary.py --field seniority \\
        --decision docs/decisions/2026-09-16-seniority-vocabulary.md [--dry-run]
"""

from __future__ import annotations

import argparse
import collections
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CORPUS_DIRS = ("pool", "staged", "archive")
MAX_VALUES = 3
VOCAB_HEADING = re.compile(r"^## The vocabulary \((\d+)\)\s*$")


def read_vocabulary(text: str) -> tuple[frozenset[str], int]:
    """The declared values and the count the heading claims, from `## The vocabulary (N)`.

    The heading's own number is returned so the caller can refuse a record whose prose and whose
    list disagree -- the cheapest possible check that a value was added without updating the count.
    """
    lines = text.splitlines()
    for index, line in enumerate(lines):
        match = VOCAB_HEADING.match(line)
        if not match:
            continue
        # Only the first paragraph after the heading: the prose below it explains the vocabulary
        # and is full of snake_case identifiers (`membership_mark`, `first_of_function`) that read
        # exactly like values. Stopping at the blank line is what keeps the list the list.
        body: list[str] = []
        for following in lines[index + 1 :]:
            if following.startswith("##"):
                break
            if not following.strip():
                if body:
                    break
                continue
            body.append(following)
        words = " ".join(body).replace("·", " ").replace("`", " ").split()
        # A value may lead with a digit: `company_size`'s bands are `1_50`, `51_200`, … — the
        # `search_plan` bands the directive reuses so the two agree. The paragraph is still bounded
        # by the first blank line, so this admits no stray number from the prose below.
        return frozenset(w for w in words if re.fullmatch(r"[a-z0-9][a-z0-9_]+", w)), int(match.group(1))
    return frozenset(), 0


def read_mapping(text: str) -> dict[str, tuple[str, list[str]]]:
    """`{record_id: (old, [new])}` from every three-column row whose first cell is a backticked id.

    Three columns is what distinguishes the mapping table from the wider reasoning tables above it,
    so the prose can grow without changing what this reads.
    """
    mapping: dict[str, tuple[str, list[str]]] = {}
    for line in text.splitlines():
        if not line.startswith("| `") or "---" in line:
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) != 3:
            continue
        target = cells[2].strip().strip("`")
        if target.lower() in {"null", "none"}:
            # An explicit clear, distinct from a record the table simply does not name.
            mapping[cells[0].strip("`")] = (cells[1].strip("`"), None)
            continue
        new = [value.strip().strip("`") for value in cells[2].split(",")]
        mapping[cells[0].strip("`")] = (cells[1].strip("`"), new)
    return mapping


def read_corpus() -> dict[str, Path]:
    """`{record_id: path}` for every record under the corpus directories."""
    found: dict[str, Path] = {}
    for directory in CORPUS_DIRS:
        for path in sorted((ROOT / directory).glob("*.json")):
            record = json.loads(path.read_text(encoding="utf-8"))
            found[str(record.get("id", path.stem))] = path
    return found


def _stated_old(raw: object) -> str:
    """A record's current value rendered the way a decision-record cell writes it."""
    return "None" if raw is None else str(raw)


def violations(mapping: dict, corpus: dict, vocabulary: frozenset[str], field: str) -> list[str]:
    """Every reason this migration must not run, each naming the record or value at fault. Pure."""
    problems = []
    for record_id in sorted(set(mapping) - set(corpus)):
        problems.append(f"{record_id}: has a row in the decision record but is not on disk")
    for record_id, (old, new) in sorted(mapping.items()):
        if record_id not in corpus:
            continue
        on_disk = json.loads(corpus[record_id].read_text(encoding="utf-8")).get(field)
        if new is None:
            # Clearing to null: the only check that applies is that the table knows the old value.
            if _stated_old(on_disk) != old and on_disk is not None:
                problems.append(
                    f"{record_id}: the table says {field} was {old!r}, the record carries "
                    f"{on_disk!r} — the table was written against a different corpus"
                )
            continue
        # A record already holding exactly its target is migrated, not mismatched -- without this,
        # the second run of a one-shot tool reports every record as evidence the table was written
        # against a different corpus, which sends a reader hunting a defect that does not exist.
        if _stated_old(on_disk) != old and on_disk != new:
            problems.append(
                f"{record_id}: the table says {field} was {old!r}, the record carries "
                f"{on_disk!r} — the table was written against a different corpus"
            )
        for value in new:
            if value not in vocabulary:
                problems.append(f"{record_id}: target {value!r} is outside the declared vocabulary")
        if not new or len(new) > MAX_VALUES:
            problems.append(f"{record_id}: {len(new)} target value(s); the contract allows 1 to {MAX_VALUES}")
    return problems


def _report_untouched(corpus: dict, mapping: dict, field: str) -> None:
    """Name how many records the table did not mention, and what they currently hold.

    A partial table is legitimate; a partial table nobody noticed is not. This is the "no silent
    skips" rule applied to the migration itself.
    """
    unnamed = sorted(set(corpus) - set(mapping))
    if not unnamed:
        print(f"every record on disk is named in the table")
        return
    holding = collections.Counter(
        _stated_old(json.loads(corpus[r].read_text(encoding="utf-8")).get(field)) for r in unnamed
    )
    shape = ", ".join(f"{value} x{count}" for value, count in holding.most_common())
    print(f"{len(unnamed)} record(s) not named in the table, left unchanged — currently: {shape}")


def main() -> int:
    """Rewrite one field on every record the decision record's table names."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--field", required=True, help="the record field to rewrite")
    parser.add_argument("--decision", required=True, type=Path, help="the decision record to read")
    parser.add_argument("--scalar", action="store_true", help="write a single value rather than a list")
    parser.add_argument("--dry-run", action="store_true", help="report what would change, write nothing")
    args = parser.parse_args()

    decision = args.decision if args.decision.is_absolute() else ROOT / args.decision
    if not decision.exists():
        print(f"refused: no decision record at {args.decision}")
        return 2
    text = decision.read_text(encoding="utf-8")

    vocabulary, claimed = read_vocabulary(text)
    if not vocabulary:
        print(f"refused: {args.decision} has no `## The vocabulary (N)` section to read")
        return 2
    if len(vocabulary) != claimed:
        print(f"refused: the heading claims {claimed} values, the list holds {len(vocabulary)}")
        return 2

    mapping = read_mapping(text)
    if not mapping:
        print(f"refused: {args.decision} names no records to migrate")
        return 2
    corpus = read_corpus()

    problems = violations(mapping, corpus, vocabulary, args.field)
    if problems:
        for problem in problems:
            print(problem)
        print(f"\nrefused: {len(problems)} problem(s); nothing written")
        return 2

    changed = already = 0
    for record_id, (old, new) in sorted(mapping.items()):
        path = corpus[record_id]
        record = json.loads(path.read_text(encoding="utf-8"))
        value = None if new is None else (new[0] if args.scalar else new)
        if record.get(args.field) == value:
            already += 1
            continue
        record[args.field] = value
        changed += 1
        print(f"{path.relative_to(ROOT)}: {old!r} -> {value!r}")
        if not args.dry_run:
            path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")

    print()
    _report_untouched(corpus, mapping, args.field)
    print(
        f"{len(mapping)} record(s) named, {changed} rewritten, {already} already at their target"
        + (" (dry run — nothing written)" if args.dry_run else "")
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())

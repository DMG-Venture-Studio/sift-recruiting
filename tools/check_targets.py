# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Walk targets/*.json and red on every mechanical target-contract violation, by name.

`target-contract.md` is a 200-line contract with three writers (`hiring-triggers`,
`company-discovery`, `candidate-marketing` next) and no reader that checks it: `validate_record`
refuses a target outright (it is not a pool record) and `relock.py` hashes skill directories, never
`targets/`. The theseus re-pass on PR #42 (2026-09-07) found what that gap costs — a target claiming
a seat `categories.md` does not trigger on, and a discovery target with an empty `postings_seen`
after a board read that returned fifteen roles — caught by eye, in one pass, missing the other kind
of error in the same pass. This is the mechanical net: same PEP-723 shape and walk-not-list posture
as `tools/relock.py` (convention C10), mirroring `_source_map_check()`'s positional table parse
(`mcp/server.py`) over `source-rules.md`, and applying the same positional technique to
`categories.md`'s table — a second reader of both tables' column order, which neither doc names yet
(filed for the orchestrator, out of this ticket's footprint).

What this checks, each one a verifiable line against one target file: JSON parses; `id` equals the
filename stem; the filename equals the slug `target-contract.md`'s `id` row derives from `company`;
`origin` is in the closed set; a `trigger`-origin target has at least one event;
every event's (source, kind) pair is a cell `source-rules.md`'s table actually places together;
`decays` equals the latest (event date + that event's row's window); `implied_seats` carries exactly
the four categories; a non-empty `implied_seats[category]` traces to an event kind that category's
row in `categories.md` lists; every `postings_seen` row carries all four keys; every `buyers` row
carries its five keys and a non-empty `why`; a non-null `board` implies a non-empty `postings_seen`;
a non-null cached field — top-level, a posting's `title`, or a buyer's `name`/`title`/`apollo_id`/`firm` —
implies `retrieved` is present (C11's mechanical half); and no contact-shaped string appears anywhere
in the record (spec §11's floor).

What it never checks: whether a seat's sentence actually traces to its cell, whether `confirmed_by`
is really the company's own surface, or whether the entity is the right one. That is judgment, and
this is machinery.
"""

from __future__ import annotations

import json
import re
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TARGETS = ROOT / "targets"
SOURCE_RULES = ROOT / "skills" / "hiring-triggers" / "references" / "source-rules.md"
CATEGORIES_DOC = ROOT / "skills" / "recruiting-support" / "references" / "categories.md"

ORIGINS = {"trigger", "discovery", "marketing"}
# Required row, resolved by origin (2026-09-07): a trigger target's whole claim IS its events; a
# discovery or marketing target may have none beyond the motion that wrote it.
ORIGINS_REQUIRING_EVENTS = {"trigger"}

# target-contract.md's `id` row: lowercase `company`, drop one trailing legal suffix, hyphenate.
LEGAL_SUFFIXES = {"inc", "incorporated", "corp", "corporation", "llc", "ltd", "co", "plc", "llp", "lp"}

POSTING_KEYS = {"posting_id", "title", "first_seen", "pool_id"}
# The contract declares `buyers` as {name, title, apollo_id, firm, why}. Checked for the same
# reason postings_seen is: candidate-marketing (#21) made it a written surface, and a row missing
# `why` is a buyer with no stated reason, which is the whole field's value gone silently. `firm`
# (#73) is what a buyer-led card joins warmth on — a title string cannot be joined mechanically.
BUYER_KEYS = {"name", "title", "apollo_id", "firm", "why"}
CACHED_FIELDS = ("domain", "sector", "company_type", "company_stage", "stack", "board")
# target-contract.md's Cached row, the buyer-shaped half: re-fetchable from the same
# counterparty-source title pass at the same domain (C11). `why` stays out — it is Owned.
BUYER_CACHED_FIELDS = ("name", "title", "apollo_id", "firm")

EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[A-Za-z]{2,}")
PHONE_RE = re.compile(r"(?:\+\d{1,3}[\s.-]?)?\(?\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}\b")

_KIND_RE = re.compile(r"`([a-z0-9_]+)`")
_SOURCE_RE = re.compile(r"`([a-z0-9_/&-]+)`")


def _table_rows(path: Path, min_pipes: int) -> list[list[str]]:
    """Every `| a | b | ... |` row in `path`, split by position; header/separator rows dropped.

    Same shape as `mcp/server.py`'s `_source_map_check()`: a table's column order is a declared
    contract, not something to re-detect, so this reads position, not headers.
    """
    return [
        [cell.strip() for cell in line.split("|")]
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.startswith("| ") and line.count("|") >= min_pipes and "---" not in line
    ]


def _source_kind_map(rows: list[list[str]]) -> dict[str, set[str]]:
    """kind -> every source string the table's source column places it under."""
    out: dict[str, set[str]] = {}
    for row in rows:
        kind_match = _KIND_RE.search(row[2])
        if not kind_match:
            continue
        kind = kind_match.group(1)
        sources = set(_SOURCE_RE.findall(row[1]))
        out.setdefault(kind, set()).update(sources)
    return out


def _decay_windows(rows: list[list[str]]) -> dict[str, int | None]:
    """kind -> the row's decay window in days, or None when the row states a date instead."""
    out: dict[str, int | None] = {}
    for row in rows:
        kind_match = _KIND_RE.search(row[2])
        if not kind_match:
            continue
        window_match = re.match(r"(\d+)d\b", row[6])
        out[kind_match.group(1)] = int(window_match.group(1)) if window_match else None
    return out


def _category_trigger_kinds(rows: list[list[str]]) -> dict[str, set[str]]:
    """category -> the event kinds its `hiring-triggers` cell lists (categories.md column 6)."""
    out: dict[str, set[str]] = {}
    for row in rows:
        if len(row) < 7:
            continue
        cat_match = _KIND_RE.search(row[1])
        kinds_match = re.search(r"`kinds`:\s*(.*?)(?:\s*·|$)", row[6])
        if cat_match and kinds_match:
            out[cat_match.group(1)] = set(_KIND_RE.findall(kinds_match.group(1)))
    return out


def _load_reference_tables() -> tuple[dict[str, set[str]], dict[str, int | None], dict[str, set[str]]]:
    source_rows = _table_rows(SOURCE_RULES, min_pipes=6)
    category_rows = _table_rows(CATEGORIES_DOC, min_pipes=9)
    return (
        _source_kind_map(source_rows),
        _decay_windows(source_rows),
        _category_trigger_kinds(category_rows),
    )


def slugify(company: str) -> str:
    """Derive a target's `id`/filename from `company`, per target-contract.md's `id` row."""
    words = re.sub(r"[.,]", "", company.lower()).split()
    if words and words[-1] in LEGAL_SUFFIXES:
        words = words[:-1]
    return "-".join(words)


def _contact_shaped_strings(value: object, path: str = "$") -> list[str]:
    """Walk every string leaf in the record; report ones that look like an email or a phone number."""
    hits: list[str] = []
    if isinstance(value, dict):
        for key, sub in value.items():
            hits.extend(_contact_shaped_strings(sub, f"{path}.{key}"))
    elif isinstance(value, list):
        for i, sub in enumerate(value):
            hits.extend(_contact_shaped_strings(sub, f"{path}[{i}]"))
    elif isinstance(value, str):
        if EMAIL_RE.search(value) or PHONE_RE.search(value):
            hits.append(f"{path} looks contact-shaped: {value!r}")
    return hits


def _filled_cached_paths(target: dict) -> list[str]:
    """`$.`-path of every filled cached field: top-level, `postings_seen[].title`, `buyers[].*`.

    Mirrors `_contact_shaped_strings`'s walk-not-list posture (C10) so a cached field nested inside
    `buyers[]` is as visible to C11's mechanical half as a top-level one.
    """
    paths = [f"$.{field}" for field in CACHED_FIELDS if target.get(field) is not None]
    for i, posting in enumerate(target.get("postings_seen") or []):
        if posting.get("title") is not None:
            paths.append(f"$.postings_seen[{i}].title")
    for i, buyer in enumerate(target.get("buyers") or []):
        for key in BUYER_CACHED_FIELDS:
            if buyer.get(key) is not None:
                paths.append(f"$.buyers[{i}].{key}")
    return paths


def check_target(
    path: Path,
    source_kinds: dict[str, set[str]],
    decay_windows: dict[str, int | None],
    category_kinds: dict[str, set[str]],
) -> list[str]:
    """Every mechanical violation in one target file, as a standalone printable line."""
    try:
        target = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return [f"does not parse as JSON: {exc}"]

    problems: list[str] = []

    if target.get("id") != path.stem:
        problems.append(f"id {target.get('id')!r} does not equal the filename stem {path.stem!r}")

    company = target.get("company")
    if isinstance(company, str):
        expected_slug = slugify(company)
        if path.stem != expected_slug:
            problems.append(
                f"filename {path.stem!r} disagrees with the slug target-contract.md's id rule "
                f"derives from company {company!r} ({expected_slug!r})"
            )

    origin = target.get("origin")
    if origin not in ORIGINS:
        problems.append(f"origin {origin!r} is not one of {sorted(ORIGINS)}")

    events = target.get("events")
    if not isinstance(events, list):
        problems.append("events is not an array")
        events = []
    elif origin in ORIGINS_REQUIRING_EVENTS and not events:
        problems.append(f"origin {origin!r} requires at least one event, and events is empty")

    decay_candidates: list[date] = []
    for i, event in enumerate(events):
        kind, source = event.get("kind"), event.get("source")
        if kind in ("unclassified", "unruled"):
            continue  # capture's and the understanding layer's own sentinel states — never a red
        if kind not in source_kinds:
            problems.append(f"events[{i}].kind {kind!r} is not a kind source-rules.md's table declares")
            continue
        if source not in source_kinds[kind]:
            problems.append(
                f"events[{i}] pairs source {source!r} with kind {kind!r}, which source-rules.md's "
                f"table does not place together (that kind's sources: {sorted(source_kinds[kind])})"
            )
        window = decay_windows.get(kind)
        if window is not None:
            try:
                decay_candidates.append(date.fromisoformat(event["date"]) + timedelta(days=window))
            except (KeyError, ValueError) as exc:
                problems.append(f"events[{i}].date is not a valid ISO date: {exc}")

    if decay_candidates:
        expected = max(decay_candidates).isoformat()
        if target.get("decays") != expected:
            problems.append(f"decays is {target.get('decays')!r}, expected {expected!r} from its events")

    implied_seats = target.get("implied_seats")
    if not isinstance(implied_seats, dict) or set(implied_seats) != set(category_kinds):
        problems.append(
            f"implied_seats keys {sorted(implied_seats) if isinstance(implied_seats, dict) else implied_seats!r} "
            f"are not exactly the four categories {sorted(category_kinds)}"
        )
    else:
        event_kinds = {e.get("kind") for e in events}
        for category, seats in implied_seats.items():
            if seats and event_kinds.isdisjoint(category_kinds[category]):
                problems.append(
                    f"implied_seats[{category!r}] is non-empty but no event kind in "
                    f"{sorted(event_kinds)} is one {category!r} triggers on "
                    f"({sorted(category_kinds[category])})"
                )

    for i, posting in enumerate(target.get("postings_seen") or []):
        if set(posting) != POSTING_KEYS:
            problems.append(f"postings_seen[{i}] keys {sorted(posting)} are not exactly {sorted(POSTING_KEYS)}")

    for i, buyer in enumerate(target.get("buyers") or []):
        if set(buyer) != BUYER_KEYS:
            problems.append(f"buyers[{i}] keys {sorted(buyer)} are not exactly {sorted(BUYER_KEYS)}")
        elif not buyer.get("why"):
            problems.append(f"buyers[{i}] has no `why` — a buyer with no stated reason is not a buyer")

    if target.get("board") is not None and not target.get("postings_seen"):
        problems.append("board is non-null but postings_seen is empty")

    cached_paths = _filled_cached_paths(target)
    if cached_paths and not target.get("retrieved"):
        for path in cached_paths:
            problems.append(f"{path} is a filled cached field and `retrieved` is absent (C11's mechanical half)")

    problems.extend(_contact_shaped_strings(target))

    return problems


def main() -> int:
    """Verify every target in targets/; exit 2 naming the offending file and problem."""
    try:
        source_kinds, decay_windows, category_kinds = _load_reference_tables()
    except OSError as exc:
        print(f"check_targets: NOT CHECKED — reference table unreadable: {exc}")
        return 2

    failed = False
    targets = sorted(TARGETS.glob("*.json"))
    # An empty practice is a legitimate green and must not be a silent one: this walk printed
    # nothing and exited 0 before #117, which reads identically to "checked six and all clean" in
    # `relock.py`'s output, where this runs. Green for want of a target and green for having
    # checked one are different facts and now say so. Missing and empty are the same fact here —
    # git does not track an empty directory — so they are reported as one rather than split into a
    # distinction nobody can act on.
    if not targets:
        print(f"{TARGETS.relative_to(ROOT)}/: no targets on disk — nothing to check, and that is a pass")
        return 0

    for path in targets:
        problems = check_target(path, source_kinds, decay_windows, category_kinds)
        rel = path.relative_to(ROOT)
        if problems:
            failed = True
            for problem in problems:
                print(f"{rel}: {problem}")
        else:
            print(f"{rel}: clean")

    return 2 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())

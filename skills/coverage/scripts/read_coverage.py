#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""read_coverage.py — an interim CLI: one candidate's coverage reading, then this domain's move.

The rendered `coverage` verb (`scripts/coverage.py`, argparse `report`/`record`) is not in this
repository yet — it arrives with #25's wave-5 render bump, the same render pass that adds
`decays`. Until then this script is the interim, the read-side twin of
`../posted-demand/references/agency-domains.md`'s write-side interim (append the nine-key row by
hand rather than through a CLI that does not exist yet). The vendored section below is a
byte-for-byte copy of `sift/render/tiny_corpus_artifact/coverage.py` (dmg-sift #508) — nothing in
it is re-derived, per this ticket's own non-goal. Delete this file wholesale and call the real
render's `report` verb once #25 lands; do not patch around it.

Usage:
    read_coverage.py report --ledger sourcing.jsonl --profile profiles/<id>.json [--json]
    read_coverage.py report --ledger sourcing.jsonl --scope <candidate-id> \\
        --window-days 30 --expected-thickness 1 [--today YYYY-MM-DD] [--json]
    read_coverage.py report --ledger sourcing.jsonl --window-days 30 --expected-thickness 1
        # no --scope/--profile: the whole practice's rows, ungrouped by candidate

--profile reads a candidate's own `search_plan.coverage.{window_days,expected_thickness}`
(`../recruiting-support/references/candidate-profile-contract.md`) and scopes to that candidate's
`id` — the two arguments are never invented here. Without --profile, state both by hand and
--scope is optional (omitted: every row in the ledger, not one candidate's).
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import Final

# ============================================================================
# VENDORED, VERBATIM, FROM sift/render/tiny_corpus_artifact/coverage.py (dmg-sift #508).
# Nothing between this banner and its matching close is this skill's own logic — it is the
# factory's reading arithmetic, copied because the rendered verb is not here yet (see the module
# docstring above). Replace this whole block by deleting it, never by editing it in place.
#
# The generator module's own docstring, preserved for the reader rather than re-summarized:
#
# Are we finding what exists? One arithmetic, two groupings, four readings (#508).
#
# In one example. A practice sweeps two job boards for one seat over two weeks. The first board
# returned fourteen postings, then eleven, and not one of the twenty-five was new. The second
# returned nine and nine, and three of those were new. Is the first board finished, or was this
# market always thin? Those are different situations and nothing computed the difference — the
# operator had four numbers and a hunch. The same rows now read: the window found three distinct
# seats against the eight this bench expected, so the market is THINNER than expected; the first
# board found nothing across both sweeps, so its reading is NOTHING_POSTED; the second board's
# yield halved but it is still producing, so its reading is THIN_MARKET. Neither reading says what
# to do next — see below.
#
# The reading is this module's; what to do about it is not. Four named readings come out of here
# and nothing else. No field holds a suggested action and no sentence offers one. That belongs to
# the generated repository's own skill (this one), which knows what its sources actually are and
# what a person can do about one of them.
#
# Two numbers, read together, and that is the whole point. Yield alone lies in a thin market: a
# source that never had volume cannot lose it, so "yield fell" reads as a collapse when nothing
# collapsed. Thickness alone lies in a rich one: plenty of seats exist and this source stopped
# finding them. So every reading is one thickness verdict crossed with one yield trend.
#
# | thickness vs expected | yield trend | reading |
# |---|---|---|
# | as expected or thicker | flat, rising, or too few sweeps to say | HEALTHY |
# | as expected or thicker | collapsing, or zero across the window | SOURCE_EXHAUSTED |
# | thinner | anything but zero | THIN_MARKET |
# | thinner | zero across the window | NOTHING_POSTED |
#
# Thickness is one number for the window; yield is per slice. Distinct seats found across every
# source together is a property of the window, not of any one source — two sources returning the
# same posting found one seat between them. Yield is per source and per motion, because "this one
# stopped producing" is a sentence about one of them.
#
# expected_thickness is a number, never a word. How many seats a market's own word is in thirty
# days is a domain judgment this module cannot make and must not guess — this repository's own map
# is `../recruiting-support/references/categories.md`'s "market thickness" table, applied by
# `search-init` (#24) onto each profile's own `search_plan.coverage.expected_thickness` before this
# script ever runs.
# ============================================================================

SWEEP_KEY: Final = "sweep"
MOTION_KEY: Final = "motion"
SOURCE_KEY: Final = "source"
QUERY_KEY: Final = "query"
RETURNED_KEY: Final = "returned"
NEW_TO_POOL_KEY: Final = "new_to_pool"
DEAD_ON_VERIFY_KEY: Final = "dead_on_verify"
EXCLUDED_KEY: Final = "excluded"
SCOPE_KEY: Final = "scope"

COUNT_KEYS: Final = (RETURNED_KEY, NEW_TO_POOL_KEY, DEAD_ON_VERIFY_KEY, EXCLUDED_KEY)

SOURCE_GROUPING: Final = "source"
MOTION_GROUPING: Final = "motion"
GROUPINGS: Final = (SOURCE_GROUPING, MOTION_GROUPING)

COLLAPSE_FRACTION: Final = 0.5
MIN_SWEEPS_FOR_TREND: Final = 2
MIN_ZERO_SWEEPS: Final = 2


class CoverageContractError(ValueError):
    """One sweep row, or one report's inputs, is not a shape this can compute over."""


class YieldTrend(StrEnum):
    """What a slice's yield did across the window."""

    RISING = "RISING"
    FLAT = "FLAT"
    COLLAPSING = "COLLAPSING"
    ZERO = "ZERO"
    UNTRENDED = "UNTRENDED"


class ThicknessVerdict(StrEnum):
    """How many distinct seats the window found, against how many this bench expected."""

    AS_EXPECTED_OR_THICKER = "AS_EXPECTED_OR_THICKER"
    THINNER = "THINNER"


class CoverageReading(StrEnum):
    """One slice's reading: a named situation, never a move."""

    HEALTHY = "HEALTHY"
    SOURCE_EXHAUSTED = "SOURCE_EXHAUSTED"
    THIN_MARKET = "THIN_MARKET"
    NOTHING_POSTED = "NOTHING_POSTED"


@dataclass(frozen=True)
class SweepRow:
    """One (sweep, motion, source, query) row: what came back, and what became of it."""

    sweep: str
    swept_on: dt.date
    motion: str
    source: str
    query: str
    returned: int
    new_to_pool: int
    dead_on_verify: int
    excluded: int
    scope: tuple[str, ...]


def _required_text(raw: Mapping[str, object], key: str) -> str:
    """`raw[key]` as a non-empty string, or a refusal naming the key that is wrong."""
    value = raw.get(key)
    if not isinstance(value, str) or not value.strip():
        raise CoverageContractError(
            f"a sweep row's {key!r} must be a non-empty string, got {value!r}"
        )
    return value


def _count(raw: Mapping[str, object], key: str) -> int:
    """`raw[key]` as a count — a non-negative whole number, or a refusal naming the key."""
    value = raw.get(key, 0)
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise CoverageContractError(
            f"a sweep row's {key!r} must be a whole number of records, got {value!r}"
        )
    return value


def _parse_sweep_stamp(value: str) -> dt.date:
    """The date inside a sweep's own ISO timestamp, or a refusal quoting what was written."""
    try:
        return dt.datetime.fromisoformat(value).date()
    except ValueError as exc:
        raise CoverageContractError(
            f"a sweep row's {SWEEP_KEY!r}={value!r} is not an ISO timestamp \N{EM DASH} a row "
            "whose date cannot be read falls out of every window computed from it"
        ) from exc


def _parse_scope(raw: Mapping[str, object]) -> tuple[str, ...]:
    """`raw[SCOPE_KEY]` as record ids — absent means the sweep was not run for particular ones."""
    value = raw.get(SCOPE_KEY) or ()
    if not isinstance(value, list | tuple) or not all(isinstance(one, str) for one in value):
        raise CoverageContractError(
            f"a sweep row's {SCOPE_KEY!r} is a list of record ids, got {value!r}"
        )
    return tuple(value)


def parse_sweep_row(raw: Mapping[str, object]) -> SweepRow:
    """One raw row, checked and parsed — the same function the write path validates through."""
    if not isinstance(raw, Mapping):
        raise CoverageContractError(f"a sweep row is a JSON object, got a {type(raw).__name__}")
    stamp = _required_text(raw, SWEEP_KEY)
    counts = {key: _count(raw, key) for key in COUNT_KEYS}
    returned = counts[RETURNED_KEY]
    for key in COUNT_KEYS[1:]:
        if counts[key] > returned:
            raise CoverageContractError(
                f"a sweep row's {key!r} is {counts[key]}, more than the {returned} it says "
                f"{RETURNED_KEY!r} \N{EM DASH} a disposition cannot exceed what came back"
            )
    return SweepRow(
        sweep=stamp,
        swept_on=_parse_sweep_stamp(stamp),
        motion=_required_text(raw, MOTION_KEY),
        source=_required_text(raw, SOURCE_KEY),
        query=_required_text(raw, QUERY_KEY),
        returned=returned,
        new_to_pool=counts[NEW_TO_POOL_KEY],
        dead_on_verify=counts[DEAD_ON_VERIFY_KEY],
        excluded=counts[EXCLUDED_KEY],
        scope=_parse_scope(raw),
    )


def parse_sweep_jsonl(text: str) -> list[SweepRow]:
    """Every non-blank line of a sourcing ledger, parsed and validated, in order."""
    rows: list[SweepRow] = []
    for lineno, line in enumerate(text.splitlines(), start=1):
        if not line.strip():
            continue
        try:
            raw = json.loads(line)
        except json.JSONDecodeError as exc:
            raise CoverageContractError(f"sourcing line {lineno} is not valid JSON: {exc}") from exc
        try:
            rows.append(parse_sweep_row(raw))
        except CoverageContractError as exc:
            raise CoverageContractError(f"sourcing line {lineno}: {exc}") from exc
    return rows


@dataclass(frozen=True)
class CoverageSlice:
    """One source's or one motion's numbers, and the reading they and the thickness produce."""

    grouped_by: str
    name: str
    sweeps: int
    returned: int
    new_to_pool: int
    yield_rate: float
    yield_trend: YieldTrend
    reading: CoverageReading


@dataclass(frozen=True)
class CoverageReport:
    """One window's coverage: its thickness verdict once, and a slice per source and per motion."""

    window_days: int
    thickness: int
    expected_thickness: int
    thickness_verdict: ThicknessVerdict
    by_source: tuple[CoverageSlice, ...]
    by_motion: tuple[CoverageSlice, ...]
    rows_in_window: int
    rows_outside_window: int
    thresholds: str


def _yield_of(rows: Sequence[SweepRow]) -> float:
    """New records per record returned, over `rows` — zero when nothing came back at all."""
    returned = sum(row.returned for row in rows)
    return sum(row.new_to_pool for row in rows) / returned if returned else 0.0


def _trend(rows: Sequence[SweepRow]) -> YieldTrend:
    """What this slice's yield did across the window, one of five words."""
    by_sweep: dict[str, list[SweepRow]] = {}
    for row in rows:
        by_sweep.setdefault(row.sweep, []).append(row)
    sweeps = [by_sweep[stamp] for stamp in sorted(by_sweep)]
    if len(sweeps) >= MIN_ZERO_SWEEPS and not any(
        row.new_to_pool for sweep in sweeps for row in sweep
    ):
        return YieldTrend.ZERO
    if len(sweeps) < MIN_SWEEPS_FOR_TREND:
        return YieldTrend.UNTRENDED
    mid = len(sweeps) // 2
    earlier = _yield_of([row for sweep in sweeps[:mid] for row in sweep])
    later = _yield_of([row for sweep in sweeps[mid:] for row in sweep])
    if earlier and later <= earlier * COLLAPSE_FRACTION:
        return YieldTrend.COLLAPSING
    return YieldTrend.RISING if later > earlier else YieldTrend.FLAT


def reading_for(verdict: ThicknessVerdict, trend: YieldTrend) -> CoverageReading:
    """The one reading a thickness verdict and a yield trend produce — see the module's own table."""
    if verdict is ThicknessVerdict.THINNER:
        return (
            CoverageReading.NOTHING_POSTED
            if trend is YieldTrend.ZERO
            else CoverageReading.THIN_MARKET
        )
    if trend in (YieldTrend.COLLAPSING, YieldTrend.ZERO):
        return CoverageReading.SOURCE_EXHAUSTED
    return CoverageReading.HEALTHY


def _slice_for(
    grouped_by: str, name: str, rows: Sequence[SweepRow], verdict: ThicknessVerdict
) -> CoverageSlice:
    """One grouping's rows as a slice: its counts, its trend, and the reading they produce."""
    trend = _trend(rows)
    return CoverageSlice(
        grouped_by=grouped_by,
        name=name,
        sweeps=len({row.sweep for row in rows}),
        returned=sum(row.returned for row in rows),
        new_to_pool=sum(row.new_to_pool for row in rows),
        yield_rate=round(_yield_of(rows), 4),
        yield_trend=trend,
        reading=reading_for(verdict, trend),
    )


def _grouped(
    rows: Sequence[SweepRow], grouped_by: str, verdict: ThicknessVerdict
) -> tuple[CoverageSlice, ...]:
    """Every slice of `rows` under one grouping, named in a stable order."""
    buckets: dict[str, list[SweepRow]] = {}
    for row in rows:
        buckets.setdefault(getattr(row, grouped_by), []).append(row)
    return tuple(_slice_for(grouped_by, name, buckets[name], verdict) for name in sorted(buckets))


def _thresholds_sentence() -> str:
    """What every reading in this report was decided against, in the report itself."""
    return (
        f"collapsing = the window's later half yielding at most "
        f"{COLLAPSE_FRACTION:g}x its earlier half; zero = no new records across "
        f"{MIN_ZERO_SWEEPS}+ sweeps; a trend needs {MIN_SWEEPS_FOR_TREND}+ sweeps"
    )


def coverage_report(
    rows: Sequence[SweepRow],
    *,
    window_days: int,
    expected_thickness: int,
    today: dt.date | None = None,
) -> CoverageReport:
    """Every slice of `rows` inside the window, each with its own reading."""
    if window_days < 1:
        raise CoverageContractError(
            f"a coverage window is a positive number of days, got {window_days!r}"
        )
    if expected_thickness < 1:
        raise CoverageContractError(
            f"an expected thickness is a positive number of records, got {expected_thickness!r} "
            "\N{EM DASH} a bench that expects to find nothing has no coverage to read"
        )
    checked_on = today or dt.date.today()
    cutoff = checked_on - dt.timedelta(days=window_days)
    inside = [row for row in rows if row.swept_on > cutoff]
    thickness = sum(row.new_to_pool for row in inside)
    verdict = (
        ThicknessVerdict.THINNER
        if thickness < expected_thickness
        else ThicknessVerdict.AS_EXPECTED_OR_THICKER
    )
    return CoverageReport(
        window_days=window_days,
        thickness=thickness,
        expected_thickness=expected_thickness,
        thickness_verdict=verdict,
        by_source=_grouped(inside, SOURCE_GROUPING, verdict),
        by_motion=_grouped(inside, MOTION_GROUPING, verdict),
        rows_in_window=len(inside),
        rows_outside_window=len(rows) - len(inside),
        thresholds=_thresholds_sentence(),
    )


def _slice_dict(one: CoverageSlice) -> dict[str, object]:
    """One slice as the plain JSON a caller serializes."""
    return {
        "grouped_by": one.grouped_by,
        "name": one.name,
        "sweeps": one.sweeps,
        RETURNED_KEY: one.returned,
        NEW_TO_POOL_KEY: one.new_to_pool,
        "yield_rate": one.yield_rate,
        "yield_trend": one.yield_trend.value,
        "reading": one.reading.value,
    }


def coverage_report_dict(report: CoverageReport) -> dict[str, object]:
    """`report` as the plain JSON the rendered verb prints under --json."""
    return {
        "window_days": report.window_days,
        "thickness": report.thickness,
        "expected_thickness": report.expected_thickness,
        "thickness_verdict": report.thickness_verdict.value,
        "by_source": [_slice_dict(one) for one in report.by_source],
        "by_motion": [_slice_dict(one) for one in report.by_motion],
        "rows_in_window": report.rows_in_window,
        "rows_outside_window": report.rows_outside_window,
        "thresholds": report.thresholds,
    }


# ============================================================================
# END VENDORED SECTION. Everything below is this skill's own: spec §4.6's reading -> move table,
# and the CLI that reads sourcing.jsonl, calls coverage_report() above, and states the move. It
# never touches the arithmetic above.
# ============================================================================

READING_TO_MOVE: Final[dict[CoverageReading, str]] = {
    CoverageReading.HEALTHY: "keep sweeping — this is finding what was expected",
    CoverageReading.SOURCE_EXHAUSTED: "widen to company-discovery for this stack, add boards",
    CoverageReading.THIN_MARKET: (
        "confirm the plan's expected_thickness, raise the weight of hiring-triggers and "
        "candidate-marketing for this candidate"
    ),
    CoverageReading.NOTHING_POSTED: (
        "say so to the recruiter plainly, propose the marketing motion"
    ),
}
"""Spec §4.6's four moves, verbatim. The only meaning this skill adds to a factory reading."""

DROP_HEAVY_FRACTION: Final = 0.2
"""A slice whose own rules kept out at least this share of what a source returned reads drop-heavy.

Calibrated to the 2026-09-07 `globenewswire/financing` drop that motivated this reading (4 of 19,
~21%, `../hiring-triggers/references/source-rules.md`): a capture-quality signal, never
`SOURCE_EXHAUSTED`, which the factory reserves for yield collapse (#49). The move for a drop-heavy
feed is to narrow that feed's kind claim in `source-rules.md`, not to widen sourcing."""

DROP_HEAVY_LABEL: Final = "drop-heavy"


def _dropped_by_group(
    rows: Sequence[SweepRow], grouped_by: str, window_days: int, today: dt.date | None
) -> dict[str, tuple[int, int]]:
    """`(returned, excluded)` summed per group, over the same window `coverage_report` filters to.

    `excluded` has no home in the vendored `CoverageSlice` above, so this mirrors its cutoff filter
    rather than touching it — the reading arithmetic stays exactly what was vendored; this is new,
    reading-adjacent bookkeeping the CLI needs to print a slice's own drop share beside the reading.
    """
    cutoff = (today or dt.date.today()) - dt.timedelta(days=window_days)
    totals: dict[str, list[int]] = {}
    for row in rows:
        if row.swept_on <= cutoff:
            continue
        bucket = totals.setdefault(getattr(row, grouped_by), [0, 0])
        bucket[0] += row.returned
        bucket[1] += row.excluded
    return {name: (returned, excluded) for name, (returned, excluded) in totals.items()}


def _dropped_stats(returned: int, excluded: int) -> tuple[float, bool]:
    """A slice's dropped share and whether it crosses `DROP_HEAVY_FRACTION` — zero if nothing came back."""
    share = round(excluded / returned, 4) if returned else 0.0
    return share, returned > 0 and share >= DROP_HEAVY_FRACTION


def _load_profile_coverage(profile_path: Path) -> tuple[str, int, int]:
    """A profile's own id + search_plan.coverage.{window_days,expected_thickness} — never invented.

    Refuses by name when search_plan or its coverage block is absent — the same "run search-init
    first" refusal posted-demand gives for a missing search_plan.
    """
    raw = json.loads(profile_path.read_text(encoding="utf-8"))
    candidate_id = raw.get("id") or profile_path.stem
    plan = raw.get("search_plan")
    coverage_block = plan.get("coverage") if isinstance(plan, Mapping) else None
    if not isinstance(coverage_block, Mapping):
        raise CoverageContractError(
            f"{profile_path} has no search_plan.coverage block \N{EM DASH} run search-init (#24) "
            "to derive one before asking for a coverage reading; this skill never invents "
            "window_days or expected_thickness"
        )
    window_days = coverage_block.get("window_days")
    expected_thickness = coverage_block.get("expected_thickness")
    if not isinstance(window_days, int) or not isinstance(expected_thickness, int):
        raise CoverageContractError(
            f"{profile_path}'s search_plan.coverage must state window_days and expected_thickness "
            f"as whole numbers, got {coverage_block!r}"
        )
    return candidate_id, window_days, expected_thickness


def _rows_for_scope(rows: Sequence[SweepRow], candidate_id: str) -> list[SweepRow]:
    """Every row this candidate's own sweeps wrote — `scope` is how a shared ledger stays joinable."""
    return [row for row in rows if candidate_id in row.scope]


def _slice_lines(
    label: str, slices: Sequence[CoverageSlice], dropped: Mapping[str, tuple[int, int]]
) -> list[str]:
    """One printable line per slice: its reading, its numbers, its own drop share, and the move."""
    lines = []
    for one in slices:
        line = (
            f"{label} [{one.grouped_by}={one.name}]: {one.reading.value} (yield {one.yield_rate} "
            f"{one.yield_trend.value}, {one.new_to_pool}/{one.returned} new) -> "
            f"{READING_TO_MOVE[one.reading]}"
        )
        returned, excluded = dropped.get(one.name, (0, 0))
        if returned > 0:
            _, drop_heavy = _dropped_stats(returned, excluded)
            line += f" [dropped {excluded}/{returned}]"
            if drop_heavy:
                line += f" [{DROP_HEAVY_LABEL} {one.name}]"
        lines.append(line)
    return lines


def cmd_report(args: argparse.Namespace) -> int:
    """Read the ledger, scope it, call the vendored `coverage_report`, print the reading + move."""
    ledger_path = Path(args.ledger)
    if not ledger_path.exists():
        print(f"refused: no ledger at {ledger_path} \N{EM DASH} nothing has swept yet", file=sys.stderr)
        return 2
    try:
        rows = parse_sweep_jsonl(ledger_path.read_text(encoding="utf-8"))
        if args.profile:
            candidate_id, window_days, expected_thickness = _load_profile_coverage(
                Path(args.profile)
            )
        else:
            candidate_id = args.scope
            window_days = args.window_days
            expected_thickness = args.expected_thickness
        scoped_rows = _rows_for_scope(rows, candidate_id) if candidate_id else list(rows)
        today = dt.date.fromisoformat(args.today) if args.today else None
        report = coverage_report(
            scoped_rows, window_days=window_days, expected_thickness=expected_thickness, today=today
        )
    except (CoverageContractError, json.JSONDecodeError) as exc:
        print(f"refused: {exc}", file=sys.stderr)
        return 2

    label = candidate_id or "(whole practice)"
    no_reading = not report.by_source and not report.by_motion
    if no_reading:
        if report.rows_outside_window:
            note = (
                f"{report.rows_outside_window} sourcing.jsonl row(s) scoped to {label} exist, "
                f"but none within the last {report.window_days}d \N{EM DASH} no reading; sweep "
                "again or widen the window. Not the same thing as NOTHING_POSTED, which the "
                "factory reserves for rows that exist and yielded zero."
            )
        else:
            note = (
                f"no sourcing.jsonl rows are scoped to {label} \N{EM DASH} nothing has swept for "
                "them yet. Not the same thing as NOTHING_POSTED, which the factory reserves for "
                "rows that exist and yielded zero."
            )
        if args.json:
            print(json.dumps({"candidate": candidate_id, "no_reading": True, "note": note}, indent=2))
        else:
            print(f"{label}: {note}")
        return 0

    dropped_by_motion = _dropped_by_group(scoped_rows, MOTION_GROUPING, report.window_days, today)
    dropped_by_source = _dropped_by_group(scoped_rows, SOURCE_GROUPING, report.window_days, today)

    if args.json:
        payload = coverage_report_dict(report)
        payload["candidate"] = candidate_id
        payload["moves"] = [
            {"grouped_by": s["grouped_by"], "name": s["name"], "reading": s["reading"],
             "move": READING_TO_MOVE[CoverageReading(s["reading"])]}
            for s in (*payload["by_motion"], *payload["by_source"])
        ]
        for group_dicts, dropped in (
            (payload["by_motion"], dropped_by_motion),
            (payload["by_source"], dropped_by_source),
        ):
            for one in group_dicts:
                returned, excluded = dropped.get(one["name"], (0, 0))
                share, drop_heavy = _dropped_stats(returned, excluded)
                one[EXCLUDED_KEY] = excluded
                one["dropped_share"] = share
                one["drop_heavy"] = drop_heavy
        print(json.dumps(payload, indent=2))
        return 0

    print(
        f"{label}: {report.rows_in_window} row(s) in the last {report.window_days}d against an "
        f"expected thickness of {report.expected_thickness} (found {report.thickness}) \N{EM DASH} "
        f"{report.thickness_verdict.value}. {report.thresholds}."
    )
    for line in (
        *_slice_lines(label, report.by_motion, dropped_by_motion),
        *_slice_lines(label, report.by_source, dropped_by_source),
    ):
        print(f"  {line}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    r = sub.add_parser("report", help="a coverage reading + this domain's move, per motion and source")
    r.add_argument("--ledger", required=True, help="sourcing.jsonl to read")
    r.add_argument(
        "--profile",
        default=None,
        help="a candidate's profiles/<id>.json \N{EM DASH} reads its own search_plan.coverage "
        "and scopes to its id",
    )
    r.add_argument(
        "--scope",
        default=None,
        help="a candidate id to scope to, when not using --profile (omit for the whole practice)",
    )
    r.add_argument("--window-days", type=int, default=None, help="required without --profile")
    r.add_argument("--expected-thickness", type=int, default=None, help="required without --profile")
    r.add_argument(
        "--today",
        default=None,
        help='ISO date to treat as "today" (fixtures only; a real run omits it)',
    )
    r.add_argument("--json", action="store_true")
    r.set_defaults(fn=cmd_report)
    args = parser.parse_args()
    if args.command == "report" and not args.profile and (
        args.window_days is None or args.expected_thickness is None
    ):
        parser.error("report needs --profile, or both --window-days and --expected-thickness")
    return args.fn(args)


if __name__ == "__main__":
    raise SystemExit(main())

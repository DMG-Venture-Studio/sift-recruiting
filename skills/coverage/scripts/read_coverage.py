#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""read_coverage.py — one candidate's coverage reading, then this domain's move.

The reading arithmetic is the repository's own rendered
`skills/recruiting-support/scripts/coverage.py` (`tools/render_scripts.py`, dmg-sift #508),
imported in-process the way `mcp/server.py`'s `coverage_report` tool does (`_rendered`) — this
script keeps only what a CLI needs on top of it: profile scoping, the reading -> move table (spec
§4.6, read live off `../SKILL.md` rather than retyped here, #89), the dropped-share column and the
`drop-heavy` flag (#60). Every change to the factory's reading now reaches both callers on the next
render; nothing here is a second copy of it (#65).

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
import importlib
import json
import re
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Final

_RENDERED_SCRIPTS: Final = Path(__file__).resolve().parents[2] / "recruiting-support" / "scripts"


def _rendered_coverage():
    """The repository's own rendered `coverage.py`, imported in-process — the reading arithmetic
    lives there now (#65). Same adapter `mcp/server.py`'s `_rendered` uses: the scripts directory
    goes on `sys.path` once, then the module is imported by name.
    """
    if str(_RENDERED_SCRIPTS) not in sys.path:
        sys.path.insert(0, str(_RENDERED_SCRIPTS))
    try:
        return importlib.import_module("coverage")
    except ImportError as exc:
        print(
            f"refused: the rendered coverage.py could not be imported from {_RENDERED_SCRIPTS} "
            f"({exc}); render it with tools/render_scripts.py before asking for a coverage reading",
            file=sys.stderr,
        )
        raise SystemExit(2) from exc


_coverage = _rendered_coverage()

CoverageContractError = _coverage.CoverageContractError
CoverageReading = _coverage.CoverageReading
CoverageSlice = _coverage.CoverageSlice
SweepRow = _coverage.SweepRow
EXCLUDED_KEY: Final = _coverage.EXCLUDED_KEY
MOTION_GROUPING: Final = _coverage.MOTION_GROUPING
SOURCE_GROUPING: Final = _coverage.SOURCE_GROUPING
parse_sweep_jsonl = _coverage.parse_sweep_jsonl
coverage_report = _coverage.coverage_report
coverage_report_dict = _coverage.coverage_report_dict


def _prose(path: Path) -> str:
    """One reference file's text, or a refusal naming the path — an absent file is an input too."""
    try:
        return path.read_text(encoding="utf-8")
    except OSError as exc:
        raise CoverageContractError(f"cannot read {path}: {exc}") from exc


def _table_rows(text: str, *, pipes: int) -> list[list[str]]:
    """Every `| a | b | ... |` row with exactly `pipes` pipes, split by position; separators gone."""
    return [
        [cell.strip() for cell in line.split("|")]
        for line in text.splitlines()
        if line.startswith("| ") and line.count("|") == pipes and "---" not in line
    ]


SKILL_DOC: Final = Path(__file__).resolve().parent.parent / "SKILL.md"
_READING_RE = re.compile(r"`([A-Z_]+)`")
_BACKTICK_RE = re.compile(r"`([^`]*)`")
_MOVE_TABLE_PIPES: Final = 4  # "| reading | what it means | the move |"


def _read_reading_to_move(skill_doc: Path) -> dict[CoverageReading, str]:
    """The reading -> move table `../SKILL.md` states, read at run time, never retyped here (#89).

    One source: edit a move sentence in the skill and this prints the new one with no edit to this
    script. Backticked names inside the move column (`` `company-discovery` ``,
    `` `expected_thickness` ``) are inline code in the doc's own prose and are stripped for a plain
    CLI line.
    """
    rows = _table_rows(_prose(skill_doc), pipes=_MOVE_TABLE_PIPES)
    found = {
        match.group(1): _BACKTICK_RE.sub(r"\1", row[3]).strip()
        for row in rows
        if (match := _READING_RE.search(row[1]))
    }
    missing = [reading.value for reading in CoverageReading if reading.value not in found]
    if missing:
        raise CoverageContractError(
            f"{skill_doc}'s reading \N{RIGHTWARDS ARROW} move table states no move for {missing} "
            f"\N{EM DASH} the factory declares {[r.value for r in CoverageReading]} and every "
            "reading needs a move"
        )
    return {reading: found[reading.value] for reading in CoverageReading}


READING_TO_MOVE: Final[dict[CoverageReading, str]] = _read_reading_to_move(SKILL_DOC)
"""Spec §4.6's four moves — the skill's own table, read live rather than copied (#89)."""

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

    `excluded` has no home in the rendered `CoverageSlice`, so this mirrors its cutoff filter rather
    than touching it — the reading arithmetic stays exactly what was rendered; this is new,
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
    """Every row this candidate's own sweeps wrote — `scope` is how a shared ledger stays joinable.

    A laned candidate's sweep writes `<candidate>/<lane id>` (`../../posted-demand/references/
    sourcing-jsonl.md`, #153); an unlaned one writes the candidate id alone. Both belong to this
    candidate's own whole-window reading.
    """
    prefix = f"{candidate_id}/"
    return [
        row for row in rows
        if any(one == candidate_id or one.startswith(prefix) for one in row.scope)
    ]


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
    """Read the ledger, scope it, call the rendered `coverage_report`, print the reading + move."""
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

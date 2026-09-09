# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""plan.py — derive, orchestrate and re-plan a candidate's `search_plan`. Runs no motion, ever.

`search-init` is the entrant: a profile is `elicitation_status: elicited` and carries no
`search_plan` (or one whose `written` predates its `elicited` date), and this turns the category
the playbook elicited into the parameters each of the five motions reads. The derivation is a table
lookup, done by `categories.py` against `categories.md` at run time and never retyped.

Three verbs:

    plan.py derive  --profiles DIR [--only ID] [--today D] [--dry-run] [--json]
    plan.py sweep   --profiles DIR --dry-run [--today D] [--json]
    plan.py replan  --profile FILE --coverage-json FILE [--today D] [--dry-run] [--json]

`derive` writes the plan onto the profile after checking it against `contract.json`'s declared
`query_fields.search_plan.shape`; `--dry-run` prints it and writes nothing. `sweep` prints, per
candidate, the motions in the lifecycle order with the block each one is handed — and **requires**
`--dry-run`, because this skill orchestrates and never runs a motion; the bare verb refuses and
says which skill does. `replan` reads `skills/coverage`'s own `report --json` output and applies
`../references/replan-moves.md`.

**Refusals, by name, in this order** (spec 4.1): `not_elicited` — the profile records no
elicitation; `category_missing` — run the playbook's category step; `category_unknown` — the
four values and the file that holds them. A plan is never written from a guessed category.

Three files, one job each: `categories.py` reads the declarations, `derive.py` is the plan algebra
(pure — profile in, plan out, and every refusal), and this file is the verbs that open, stamp,
print and write.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import categories as table_reader  # noqa: E402 -- sibling modules, path set immediately above
import derive as algebra  # noqa: E402
from categories import (  # noqa: E402
    CATEGORY_KEY,
    COVERAGE_KEY,
    ELICITED_KEY,
    PLAN_KEY,
    CategoryTableError,
)
from derive import PlanError  # noqa: E402


def write_plan(path: Path, profile: dict, plan: dict) -> None:
    """Write the plan onto the profile in place; `written` cannot predate `elicited` by design.

    The date stamped is the run's own, and a run happens after the elicitation it reads, so the
    `plan_stale` state the served `search_plan` tool refuses on (`mcp/server.py`) is unreachable
    from here. It is still checked, because "cannot happen" is how it happens.
    """
    elicited = profile.get(ELICITED_KEY)
    if isinstance(elicited, str) and plan["written"] < elicited:
        raise PlanError(
            f"refusing to write a plan onto {path}: its {ELICITED_KEY} is {elicited} and this run "
            f"stamps {plan['written']}, which would be born stale (--today is for fixtures only)"
        )
    profile[PLAN_KEY] = plan
    path.write_text(json.dumps(profile, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


# --- the three verbs ----------------------------------------------------------------------------


def _read_profile(path: Path) -> dict:
    """One profile file, parsed. A file that is not a JSON object refuses, never half-plans."""
    try:
        profile = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise PlanError(f"cannot read {path}: {exc}") from exc
    if not isinstance(profile, dict):
        raise PlanError(f"{path} is not a JSON object")
    return profile


def _profile_paths(directory: Path, only: str | None) -> list[Path]:
    """Every `*.json` directly under `directory`, dotfiles excluded; `--only` narrows to one id."""
    if not directory.is_dir():
        raise PlanError(f"no profile directory at {directory}")
    paths = [p for p in sorted(directory.glob("*.json")) if not p.name.startswith(".")]
    if only:
        paths = [p for p in paths if p.stem == only]
        if not paths:
            raise PlanError(f"{only!r} names no profile in {directory}")
    return paths


def _today(args: argparse.Namespace) -> dt.date:
    return dt.date.fromisoformat(args.today) if args.today else dt.date.today()


def cmd_derive(args: argparse.Namespace) -> int:
    """Derive a plan for every profile that needs one. A refusal is per profile, never a skip."""
    table, counts = table_reader.read_table()
    shape = table_reader.plan_shape()
    results = []
    for path in _profile_paths(Path(args.profiles), args.only):
        profile = _read_profile(path)
        # A plan that is already fresh is not re-derived. `written` is the date the answers were
        # planned from, and re-stamping it on an unchanged plan would make every plan look freshly
        # derived when nothing was decided — and would quietly reset the staleness the served
        # `search_plan` tool refuses on. `--force` is for the case that really does need it: the
        # table itself changed, so every plan derived from it is out of date.
        if not args.force and algebra.plan_state(profile, path.name) is None:
            results.append({"profile": path.name, "fresh": profile[PLAN_KEY]["written"]})
            continue
        try:
            derived = algebra.derive_plan(
                profile, table, counts, today=_today(args), label=path.name)
            algebra.checked(derived.plan, shape, path.name, table_reader.profile_field_declared)
        except (PlanError, CategoryTableError) as exc:
            results.append({"profile": path.name, "refused": str(exc)})
            continue
        if not args.dry_run:
            write_plan(path, profile, derived.plan)
        results.append({
            "profile": path.name, "categories": profile[CATEGORY_KEY], "plan": derived.plan,
            "thickness_from": derived.thickness_from, "gaps": derived.gaps,
            "written_to_file": not args.dry_run,
        })
    return _report_derive(results, args)


def _report_derive(results: list[dict], args: argparse.Namespace) -> int:
    """Print the derivation side by side: the categories and thickness are what AC-1 reads."""
    if args.json:
        print(json.dumps(results, indent=2, ensure_ascii=False))
        return 0 if all("refused" not in one for one in results) else 2
    for one in results:
        if "refused" in one:
            print(f"{one['profile']}: REFUSED {one['refused']}")
            continue
        if "fresh" in one:
            print(f"{one['profile']}: already planned on {one['fresh']}, not re-derived "
                  "(--force re-derives, for when categories.md itself changed)")
            continue
        plan = one["plan"]
        print(
            f"{one['profile']}: {one['categories']} -> thickness {plan['market_thickness']!r} "
            f"(expected {plan['coverage']['expected_thickness']} in "
            f"{plan['coverage']['window_days']}d), visibility {plan['demand_visibility']}, "
            f"buyer {plan['buyer']}"
            + ("" if one["written_to_file"] else "   [--dry-run: nothing written]")
        )
        print(f"    thickness from: {one['thickness_from']}")
        for motion in (key for key in plan if isinstance(plan[key], dict)):
            print(f"    {motion}: {json.dumps(plan[motion], ensure_ascii=False)}")
        for gap in one["gaps"]:
            print(f"    gap: {gap}")
    return 0 if all("refused" not in one for one in results) else 2


def cmd_sweep(args: argparse.Namespace) -> int:
    """Print, per candidate, the motions in the lifecycle order with the block each is handed."""
    if not args.dry_run:
        print(
            "refused: `sweep` never runs a motion — search-init orchestrates and reports "
            "(spec 4.1: \"It never runs a motion itself\"). posted-demand, hiring-triggers, "
            "company-discovery and candidate-marketing are their own skills and are run from the "
            "operator's session; coverage reads sourcing.jsonl afterwards. Re-run with --dry-run "
            "to print the order and the block each motion is handed.",
            file=sys.stderr,
        )
        return 2
    table, _ = table_reader.read_table()
    blocks = list(next(iter(table.values())).blocks)
    runs = []
    for path in _profile_paths(Path(args.profiles), None):
        profile = _read_profile(path)
        if reason := algebra.plan_state(profile, path.name):
            runs.append({"profile": path.name, "refused": reason})
            continue
        plan = profile[PLAN_KEY]
        runs.append({
            "profile": path.name,
            "order": [
                {"motion": motion, "runs": motion != COVERAGE_KEY, "block": block}
                for motion, block in algebra.sweep_order(plan, blocks)
            ],
            "coverage": _coverage_reading(path, args.ledger) if args.ledger else None,
        })
    return _report_sweep(runs, args)


# The coverage skill's own script, run the way its SKILL.md documents it. Spec section 4.1 is
# explicit that a sweep "reports the coverage reading per candidate ... without remembering to
# look", and AC-2 requires the reading, not the block of parameters it was decided against. So the
# edge is crossed by RUNNING that skill (C12: state what you take — here, its whole output), never
# by re-implementing its arithmetic, which `skills/coverage` exists to own.
COVERAGE_SCRIPT = Path(__file__).resolve().parents[2] / "coverage" / "scripts" / "read_coverage.py"
COVERAGE_TIMEOUT = 120  # seconds; the reading is a file read and arithmetic, never a network call


def _coverage_reading(profile_path: Path, ledger: str) -> dict:
    """Every slice's reading and move for one candidate, from `skills/coverage`'s own script."""
    run = subprocess.run(  # noqa: S603,S607 -- a sibling skill's script, fixed argv, `uv` on PATH
        ["uv", "run", "--script", str(COVERAGE_SCRIPT), "report",  # noqa: S607 -- `uv` on PATH
         "--ledger", ledger, "--profile", str(profile_path), "--json"],
        capture_output=True, text=True, check=False, timeout=COVERAGE_TIMEOUT,
    )
    if run.returncode != 0:
        return {"refused": (run.stderr or run.stdout).strip()[:400] or "read_coverage.py failed"}
    payload = json.loads(run.stdout)
    if payload.get("no_reading"):
        return {"note": payload.get("note")}
    return {"moves": payload.get("moves", [])}


def _report_sweep(runs: list[dict], args: argparse.Namespace) -> int:
    """AC-2's structural half: every motion, for every candidate, in the lifecycle's order."""
    if args.json:
        print(json.dumps(runs, indent=2, ensure_ascii=False))
        return 0
    refused = 0
    for one in runs:
        if "refused" in one:
            refused += 1
            print(f"{one['profile']}: no sweep \N{EM DASH} {one['refused']}")
            continue
        print(f"{one['profile']}:")
        for step, entry in enumerate(one["order"], start=1):
            tail = "" if entry["runs"] else "   \N{EM DASH} the reading per candidate, not a motion"
            print(f"  {step}. {'run ' if entry['runs'] else 'read'}  {entry['motion']}{tail}")
            print(f"        {json.dumps(entry['block'], ensure_ascii=False)}")
        _print_reading(one["coverage"])
    # A refusal is not a clean sweep. Exiting 0 here would report "every motion ran for every
    # candidate" to a caller that only reads the status.
    return 2 if refused else 0


def _print_reading(coverage: dict | None) -> None:
    """The coverage reading per candidate — section 4.1's point: printed without being asked."""
    if coverage is None:
        print("     coverage: not read \N{EM DASH} pass --ledger sourcing.jsonl to read it here")
    elif "refused" in coverage:
        print(f"     coverage: could not read \N{EM DASH} {coverage['refused']}")
    elif "note" in coverage:
        print(f"     coverage: {coverage['note']}")
    else:
        for slice_ in coverage["moves"]:
            print(f"     coverage: [{slice_['grouped_by']}={slice_['name']}] "
                  f"{slice_['reading']} \N{EM DASH} {slice_['move']}")


def _readings(payload: dict) -> tuple[list[dict], list[str]]:
    """`read_coverage.py report --json`'s own `moves`, plus every drop-heavy slice, by name."""
    if not isinstance(payload, dict):
        raise PlanError("a coverage report is a JSON object; --coverage-json is not one")
    if payload.get("no_reading"):
        raise PlanError(f"no reading to re-plan from: {payload.get('note')}")
    slices = [*payload.get("by_motion", []), *payload.get("by_source", [])]
    _needs(payload.get("moves"), ("grouped_by", "name", "reading", "move"), "moves[]")
    _needs(slices, ("grouped_by", "name"), "by_motion[]/by_source[]")
    heavy = [
        f"{one['grouped_by']} {one['name']}: drop-heavy "
        f"({one.get('excluded', '?')}/{one.get('returned', '?')} dropped) \N{EM DASH} a capture-"
        "quality problem, not a thickness one. Nothing is re-planned from it; the move is to "
        "narrow that feed's kind claim in ../../hiring-triggers/references/source-rules.md."
        for one in slices if one.get("drop_heavy")
    ]
    return list(payload.get("moves") or []), heavy


def _needs(rows: object, keys: tuple[str, ...], where: str) -> None:
    """Refuse by name when a coverage row is missing a key this reads (C3, applied to a payload)."""
    for index, row in enumerate(rows or []):
        if not isinstance(row, dict) or (missing := [k for k in keys if k not in row]):
            raise PlanError(
                f"the coverage report's {where} row {index} is missing {missing} \N{EM DASH} it "
                "is not the shape `read_coverage.py report --json` emits; re-run that verb"
            )


def cmd_replan(args: argparse.Namespace) -> int:
    """Rewrite one candidate's plan from `skills/coverage`'s own reading (AC-3)."""
    table, _ = table_reader.read_table()
    one_row = next(iter(table.values()))
    motions, properties = set(one_row.blocks), set(one_row.properties)
    path = Path(args.profile)
    profile = _read_profile(path)
    if reason := algebra.plan_state(profile, path.name):
        print(f"refused: {reason}", file=sys.stderr)
        return 2
    try:
        payload = json.loads(Path(args.coverage_json).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise PlanError(f"cannot read the coverage report at {args.coverage_json}: {exc}") from exc
    readings, heavy = _readings(payload)
    rules = table_reader.read_replan_rules(motions, properties)
    plan, notes = algebra.replan(profile[PLAN_KEY], readings, table, rules, today=_today(args))
    algebra.checked(plan, table_reader.plan_shape(), path.name, table_reader.profile_field_declared)
    rewritten = plan != profile[PLAN_KEY]
    if rewritten and not args.dry_run:
        write_plan(path, profile, plan)
    if args.json:
        print(json.dumps(
            {"profile": path.name, "rewritten": rewritten, "written": plan["written"],
             "notes": notes, "drop_heavy": heavy, "search_plan": plan},
            indent=2, ensure_ascii=False))
        return 0
    print(f"{path.name}: {'re-planned' if rewritten else 'unchanged'}"
          + ("" if not rewritten or not args.dry_run else "   [--dry-run: nothing written]"))
    for line in (*notes, *heavy):
        print(f"  {line}")
    return 0


def main() -> int:
    """Parse the three verbs and run one; a refusal is a named line on stderr and exit 2."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    d = sub.add_parser("derive", help="write search_plan onto every profile that needs one")
    d.add_argument("--profiles", required=True, help="the bench directory to read")
    d.add_argument("--only", default=None, help="one profile id, instead of the whole directory")
    d.add_argument("--dry-run", action="store_true", help="print the plan and write nothing")
    d.add_argument("--force", action="store_true",
                   help="re-derive a plan that is already fresh \N{EM DASH} for when "
                        "categories.md changed, not for routine runs")
    d.set_defaults(fn=cmd_derive)

    s = sub.add_parser("sweep", help="the motions per candidate, in the lifecycle's order")
    s.add_argument("--profiles", required=True)
    s.add_argument("--ledger", default=None,
                   help="sourcing.jsonl \N{EM DASH} reports each candidate's coverage reading "
                        "through skills/coverage's own script (spec 4.1)")
    s.add_argument("--dry-run", action="store_true", help="required: this verb runs no motion")
    s.set_defaults(fn=cmd_sweep)

    r = sub.add_parser("replan", help="rewrite one plan from a coverage reading")
    r.add_argument("--profile", required=True, help="the profiles/<id>.json to re-plan")
    r.add_argument("--coverage-json", required=True,
                   help="output of `read_coverage.py report --profile <same file> --json`")
    r.add_argument("--dry-run", action="store_true", help="print the new plan and write nothing")
    r.set_defaults(fn=cmd_replan)

    for one in (d, s, r):
        one.add_argument("--today", default=None,
                         help='ISO date to stamp as `written` (fixtures only; a real run omits it)')
        one.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        return args.fn(args)
    except (PlanError, CategoryTableError) as exc:
        print(f"refused: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

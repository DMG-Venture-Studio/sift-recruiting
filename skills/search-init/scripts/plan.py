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
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import categories as table_reader  # noqa: E402 -- sibling modules, path set immediately above
import derive as algebra  # noqa: E402
from categories import CategoryTableError  # noqa: E402
from derive import (  # noqa: E402
    CATEGORY_KEY,
    COVERAGE_KEY,
    ELICITED_KEY,
    PLAN_KEY,
    PlanError,
)

ROOT = Path(__file__).resolve().parents[3]
REPLAN_MOVES = Path(__file__).resolve().parent.parent / "references" / "replan-moves.md"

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
        try:
            plan, gaps = algebra.derive_plan(
                profile, table, counts, today=_today(args), label=path.name)
            algebra.checked(plan, shape, path.name)
        except (PlanError, CategoryTableError) as exc:
            results.append({"profile": path.name, "refused": str(exc)})
            continue
        if not args.dry_run:
            write_plan(path, profile, plan)
        results.append({
            "profile": path.name, "categories": profile[CATEGORY_KEY], "plan": plan,
            "thickness_from": _thickness_from(profile[CATEGORY_KEY], table),
            "gaps": gaps, "written_to_file": not args.dry_run,
        })
    return _report_derive(results, args)


def _thickness_from(names: list[str], table: dict) -> str:
    """How the thickness was arrived at — AC-1's "and say so", for the multi-category case.

    One category reads its row. Two read both and take the thinner, which is a different fact from
    a single row that happens to say the same word, and a reader comparing two `thin` plans should
    be able to tell them apart without opening `categories.md`.
    """
    words = [table[name].properties["market_thickness"] for name in names if name in table]
    if len(words) == 1:
        return f"the {names[0]!r} row states {words[0]!r}"
    pairs = ", ".join(f"{name}={word}" for name, word in zip(names, words, strict=True))
    return f"the thinner of {pairs} (categories.md's multi-category rule)"


def _report_derive(results: list[dict], args: argparse.Namespace) -> int:
    """Print the derivation side by side: the categories and thickness are what AC-1 reads."""
    if args.json:
        print(json.dumps(results, indent=2, ensure_ascii=False))
        return 0 if all("refused" not in one for one in results) else 2
    for one in results:
        if "refused" in one:
            print(f"{one['profile']}: REFUSED {one['refused']}")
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
        })
    return _report_sweep(runs, args)


def _report_sweep(runs: list[dict], args: argparse.Namespace) -> int:
    """AC-2's structural half: every motion, for every candidate, in the lifecycle's order."""
    if args.json:
        print(json.dumps(runs, indent=2, ensure_ascii=False))
        return 0
    for one in runs:
        if "refused" in one:
            print(f"{one['profile']}: no sweep — {one['refused']}")
            continue
        print(f"{one['profile']}:")
        for step, entry in enumerate(one["order"], start=1):
            tail = "" if entry["runs"] else "   \N{EM DASH} the reading per candidate, not a motion"
            print(f"  {step}. {'run ' if entry['runs'] else 'read'}  {entry['motion']}{tail}")
            print(f"        {json.dumps(entry['block'], ensure_ascii=False)}")
    return 0


def _readings(payload: dict) -> tuple[list[dict], list[str]]:
    """`read_coverage.py report --json`'s own `moves`, plus every drop-heavy slice, by name."""
    if payload.get("no_reading"):
        raise PlanError(f"no reading to re-plan from: {payload.get('note')}")
    slices = {(one["grouped_by"], one["name"]): one
              for one in (*payload.get("by_motion", []), *payload.get("by_source", []))}
    heavy = [
        f"{key[0]} {key[1]}: drop-heavy ({one['excluded']}/{one['returned']} dropped) \N{EM DASH} "
        "a capture-quality problem, not a thickness one. Nothing is re-planned from it; the move "
        "is to narrow that feed's kind claim in ../../hiring-triggers/references/source-rules.md."
        for key, one in slices.items() if one.get("drop_heavy")
    ]
    return list(payload.get("moves", [])), heavy


def cmd_replan(args: argparse.Namespace) -> int:
    """Rewrite one candidate's plan from `skills/coverage`'s own reading (AC-3)."""
    table, _ = table_reader.read_table()
    path = Path(args.profile)
    profile = _read_profile(path)
    if reason := algebra.plan_state(profile, path.name):
        print(f"refused: {reason}", file=sys.stderr)
        return 2
    payload = json.loads(Path(args.coverage_json).read_text(encoding="utf-8"))
    readings, heavy = _readings(payload)
    plan, notes = algebra.replan(profile[PLAN_KEY], profile, readings, table, today=_today(args))
    algebra.checked(plan, table_reader.plan_shape(), path.name)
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
    d.set_defaults(fn=cmd_derive)

    s = sub.add_parser("sweep", help="the motions per candidate, in the lifecycle's order")
    s.add_argument("--profiles", required=True)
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

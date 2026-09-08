# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""derive.py — the plan algebra: profile in, plan out. Reads no file and writes none.

`plan.py` is the verbs — it opens profiles, stamps dates, prints and writes. Everything here is a
function of its arguments, which is why the derivation, the contract check and the widening can be
reasoned about (and refuted) without a bench on disk. The declarations themselves are
`categories.py`'s job; this module is handed what that reader returned.

The refusals live here too, because a refusal is a *decision about a profile* rather than an
outcome of reading one: `not_elicited`, `category_missing`, `category_unknown` (spec section 4.1),
and `plan_invalid`, which is `contract.json`'s own requirement rather than this skill's.
"""

from __future__ import annotations

import datetime as dt
import json
import re
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from categories import FromProfile  # noqa: E402 -- sibling module, path set immediately above

REPLAN_MOVES = Path(__file__).resolve().parent.parent / "references" / "replan-moves.md"

PLAN_KEY = "search_plan"
CATEGORY_KEY = "category"
ELICITED_KEY = "elicited"
STATUS_KEY = "elicitation_status"
ELICITED_VALUE = "elicited"
COVERAGE_KEY = "coverage"  # contract.json's own key for the reading column; the four before it run

# The profile field each "from the profile" cell reads. Neither categories.md nor the profile
# contract states this join — see the module docstring.
PROFILE_SOURCE = {"titles": "titles", "sectors": "sector", "stack": "stack"}

NOT_ELICITED = "not_elicited"
CATEGORY_MISSING = "category_missing"
CATEGORY_UNKNOWN = "category_unknown"
PLAN_INVALID = "plan_invalid"

_NAME_RE = re.compile(r"`([a-z0-9_.]+)`")
MOVES_PIPES = 4  # replan-moves.md's table is three columns, so four pipes; SKILL.md's are not


class PlanError(ValueError):
    """A profile this cannot plan from, or a plan that does not satisfy the declared shape."""


# --- deriving ----------------------------------------------------------------------------------


def profile_categories(profile: dict, vocabulary: tuple[str, ...], label: str) -> list[str]:
    """The profile's elicited categories, or the refusal that names what is missing."""
    if profile.get(STATUS_KEY) != ELICITED_VALUE:
        raise PlanError(
            f"{NOT_ELICITED}: {label} carries no recorded elicitation at {STATUS_KEY!r}, so there "
            "are no answers to plan from — run the elicitation playbook first"
        )
    stated = profile.get(CATEGORY_KEY)
    if isinstance(stated, str):
        stated = [stated]
    if not stated:
        raise PlanError(
            f"{CATEGORY_MISSING}: {label} is elicited but carries no {CATEGORY_KEY!r} — run the "
            "playbook's category step (skills/recruiting-support/references/elicitation-playbook."
            "md, step 0). A category read off a title is the mistake that rule exists to stop, so "
            "no plan is written."
        )
    if unknown := [one for one in stated if one not in vocabulary]:
        raise PlanError(
            f"{CATEGORY_UNKNOWN}: {label} states {unknown}, and a category is one of "
            f"{list(vocabulary)} — skills/recruiting-support/references/categories.md is the "
            "authority on all four, and nothing in this repository may spell a fifth"
        )
    return list(stated)


def _broader(values: list[Any]) -> Any:
    """The broader of several rows' values for one key (`categories.md`'s multi-category rule).

    Lists union in table order, objects union their stated flags, integers take the larger window,
    and a row that states nothing never narrows one that states something. A `FromProfile` cell
    wins over a `null` for the same key — a field the candidate can fill beats a field no row asks
    for — and two of them carry both cells' words so a gap can be reported in the table's terms.
    """
    stated = [value for value in values if value is not None]
    if not stated:
        return None
    if from_profile := [value for value in stated if isinstance(value, FromProfile)]:
        return FromProfile(" \N{MIDDLE DOT} ".join(dict.fromkeys(one.text for one in from_profile)))
    if all(isinstance(value, int) and not isinstance(value, bool) for value in stated):
        return max(stated)
    if any(isinstance(value, dict) for value in stated):
        return {flag: True for one in stated if isinstance(one, dict) for flag in one}
    union = list(dict.fromkeys(
        member for value in stated for member in (value if isinstance(value, list) else [value])
    ))
    scalars_only = all(not isinstance(value, list) for value in stated)
    return union[0] if len(union) == 1 and scalars_only else union


def _resolve(dotted: str, cell: FromProfile, profile: dict, label: str) -> tuple[Any, list[str]]:
    """A "from the profile" cell against the profile's own field — a value, or null and a gap.

    Never guessed and never composed from another field: the cell describes what the elicitation
    was supposed to produce, and a title this script invented would be exactly the inference the
    elicited-not-inferred rule forbids.
    """
    key = dotted.rsplit(".", 1)[1]
    source = PROFILE_SOURCE.get(key)
    value = profile.get(source) if source else None
    if value in (None, "", [], {}):
        weight = "requires" if cell.required else "reads"
        return None, [
            f"{PLAN_KEY}.{dotted} is null: the row {weight} it, in its own words "
            f"(\N{LEFT DOUBLE QUOTATION MARK}{cell.text}\N{RIGHT DOUBLE QUOTATION MARK}), and "
            f"{label} carries no {source!r}. The motion reading this block will say so; nothing "
            "is guessed."
        ]
    members = value if isinstance(value, list) else [value]
    gaps = []
    if cell.levels and not any(
        level.lower() in str(member).lower() for level in cell.levels for member in members
    ):
        gaps.append(
            f"{PLAN_KEY}.{dotted} carries none of the levels the row names "
            f"({', '.join(cell.levels)}) \N{EM DASH} check the elicitation, do not compose one here"
        )
    return list(members), gaps


def derive_plan(
    profile: dict, table: dict, counts: dict[str, int], *, today: dt.date, label: str
) -> tuple[dict, list[str]]:
    """One profile's `search_plan`, from its categories' rows. Returns the plan and its stated gaps.

    `market_thickness` takes the **thinner** of several categories (`categories.md`: "the sweep that
    will disappoint is the one to set expectations against"), read as the smaller count rather than
    through an ordering stated nowhere. `coverage.expected_thickness` is then that word through the
    word-to-count table, which is why it is not merged from the rows: two rows state 8 and 1 and
    neither is the answer for a candidate who carries both.
    """
    rows = [table[name] for name in profile_categories(profile, tuple(table), label)]
    rows.sort(key=lambda row: row.order)
    plan: dict[str, Any] = {"written": today.isoformat()}
    for key in rows[0].properties:
        plan[key] = _broader([row.properties[key] for row in rows])
    plan["market_thickness"] = min(
        (row.properties["market_thickness"] for row in rows), key=counts.__getitem__
    )
    gaps: list[str] = []
    for motion in rows[0].blocks:
        block = {}
        for key in rows[0].blocks[motion]:
            value = _broader([row.blocks[motion][key] for row in rows])
            if isinstance(value, FromProfile):
                value, found = _resolve(f"{motion}.{key}", value, profile, label)
                gaps += found
            block[key] = value
        plan[motion] = block
    plan[COVERAGE_KEY]["expected_thickness"] = counts[plan["market_thickness"]]
    return plan, gaps


# --- checking the written plan against contract.json's declared shape ---------------------------


def shape_violations(value: Any, shape: dict, path: str = PLAN_KEY) -> list[str]:
    """Every way `value` fails the shape `contract.json` declares, reported by dotted path.

    The wording is `candidate-profile-contract.md`'s own worked examples, and the traversal is
    nested to the leaf, because that document's promise is that a bad plan reads
    `search_plan.market_thickness is 'thinnish', not one of [...]`. Nothing in this repository ran
    that check before this script: the rendered `verify.py` reads the contract's `fields` block
    only and is flat, and `query_fields` stays authoritative in the generator until the wave-5
    rebuild renders its reader. This is the second reader of one declaration, not a copy of it.
    """
    violations: list[str] = []
    for key in sorted(shape):
        rule, here = shape[key], f"{path}.{key}"
        member = value.get(key) if isinstance(value, dict) else None
        if member in (None, "", [], {}):
            if rule.get("required"):
                violations.append(f"missing required field {here!r}")
            continue
        if "shape" in rule:
            if not isinstance(member, dict):
                violations.append(f"{here} is a {type(member).__name__}, not an object")
            else:
                violations += shape_violations(member, rule["shape"], here)
            continue
        violations += _value_violations(here, member, rule.get("vocabulary") or [])
    return violations


def _value_violations(path: str, value: Any, vocabulary: list[str]) -> list[str]:
    """One leaf against its vocabulary — a list member by member, so the reader is told which."""
    allowed = sorted(vocabulary)
    if not allowed:
        return []
    if isinstance(value, list):
        return [
            f"{path}[{index}] is {member!r}, not one of {allowed}"
            for index, member in enumerate(value)
            if member not in vocabulary
        ]
    return [] if value in vocabulary else [f"{path} is {value!r}, not one of {allowed}"]


def checked(plan: dict, shape: dict, label: str) -> dict:
    """`plan`, or a refusal naming every violation at once: a reader wants one list, not one."""
    if violations := shape_violations(plan, shape):
        raise PlanError(
            f"{PLAN_INVALID}: the plan derived for {label} does not satisfy contract.json's "
            f"query_fields.search_plan.shape:\n  " + "\n  ".join(violations)
        )
    return plan


# --- the sweep: which motions, in which order, with which block --------------------------------


def sweep_order(plan: dict, blocks: list[str]) -> list[tuple[str, dict]]:
    """The motions in the lifecycle order, each with the block it is handed.

    The order is `categories.md`'s own motion column order, which is the order spec section 8 fixes
    — posted-demand, hiring-triggers, company-discovery, candidate-marketing, then the coverage
    reading. It is read off the table rather than listed here, so re-ordering the table re-orders
    the sweep.
    """
    return [(motion, plan[motion]) for motion in blocks]


def plan_state(profile: dict, label: str) -> str | None:
    """Why this profile is not sweepable yet, in the served tool's own three words — or None."""
    if profile.get(STATUS_KEY) != ELICITED_VALUE:
        return f"{NOT_ELICITED}: {label} records no elicitation"
    plan = profile.get(PLAN_KEY)
    if not isinstance(plan, dict) or not plan:
        return f"plan_missing: {label} is elicited, carries no {PLAN_KEY} — run `plan.py derive`"
    written, elicited = plan.get("written"), profile.get(ELICITED_KEY)
    if isinstance(written, str) and isinstance(elicited, str) and written < elicited:
        return (
            f"plan_stale: {label} was elicited on {elicited} and planned on {written} — the plan "
            "predates the answers it claims to come from; re-derive it"
        )
    return None


# --- re-planning from a coverage reading --------------------------------------------------------


def read_replan_moves(path: Path = REPLAN_MOVES) -> dict[str, list[str]]:
    """`replan-moves.md`'s table: reading -> the dotted plan paths that reading widens."""
    rows = [
        [cell.strip() for cell in line.split("|")]
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.startswith("| ") and line.count("|") == MOVES_PIPES and "---" not in line
    ]
    moves = {
        match.group(1): [p for p in _NAME_RE.findall(row[2]) if "." in p]
        for row in rows
        if (match := re.search(r"`([A-Z_]+)`", row[1]))
    }
    if not moves:
        raise PlanError(f"{path} states no reading -> blocks table; nothing can be re-planned")
    return moves


def _at(plan: dict, dotted: str) -> Any:
    motion, key = dotted.split(".", 1)
    return plan.get(motion, {}).get(key)


def widen(plan: dict, dotted: str, rows: list) -> tuple[Any, str]:
    """One block widened to what `categories.md`'s table allows: the value, and what happened.

    Widening takes the union across **every** row, not one step down some ladder: the table's rows
    are ordered by seniority, not by breadth (an `ic`'s `company_discovery` is already wider than a
    `functional_leader`'s), so "the next row" would silently widen nothing for exactly the candidate
    whose sources have run dry. The table is the whole declared vocabulary; widening past your own
    row means taking in what the other rows allow, and there is nothing beyond it.

    A block already holding that union is reported unchanged rather than as a rewrite. The standing
    case is `posted_demand.boards`, which every row states as `all`: there is no board restriction
    left to lift, and calling that "widened" would be a rewrite that changed nothing.
    """
    motion, key = dotted.split(".", 1)
    if any(isinstance(row.blocks[motion][key], FromProfile) for row in rows):
        raise PlanError(
            f"references/replan-moves.md names {dotted}, which categories.md fills from the "
            "profile. Widening it would replace what the candidate said with what the table "
            "permits — the elicited-not-inferred rule, broken from the other end."
        )
    current = _at(plan, dotted)
    widened = _broader([current, *(row.blocks[motion][key] for row in rows)])
    if widened == current:
        return widened, (f"{dotted}: unchanged \N{EM DASH} already holds {current!r}; "
                         "nothing wider to take")
    return widened, f"{dotted}: {current!r} -> {widened!r}"


def replan(
    plan: dict, profile: dict, readings: list[dict], table: dict, *, today: dt.date
) -> tuple[dict, list[str]]:
    """Apply every reading's widening to a copy of `plan`. Returns the new plan and what it did."""
    del profile  # the candidate's categories decided the plan; widening reads the whole table
    moves, notes = read_replan_moves(), []
    rows = sorted(table.values(), key=lambda row: row.order)
    new = json.loads(json.dumps(plan))
    changed = False
    for one in readings:
        where = f"{one['grouped_by']} {one['name']}"
        paths = moves.get(one["reading"], [])
        notes.append(f"{where}: {one['reading']} \N{EM DASH} {one['move']}")
        if not paths:
            notes.append(f"  no block is widened for {one['reading']} (references/replan-moves.md)")
            continue
        for dotted in paths:
            value, note = widen(new, dotted, rows)
            motion, key = dotted.split(".", 1)
            changed |= value != new[motion][key]
            new[motion][key] = value
            # One widening, reported once. Several slices of the same candidate carry the same
            # reading and therefore the same move; repeating the identical line per slice reads as
            # four decisions where one was taken.
            if (line := f"  {note}") not in notes:
                notes.append(line)
    if changed:
        new["written"] = today.isoformat()
    return new, notes

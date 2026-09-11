"""categories.py — the reader for `categories.md`'s table, and nothing else.

`search-init`'s whole derivation is a table lookup: four category rows x three properties x five
motion blocks, plus a word-to-count map. A model doing that lookup by hand produces a *plausible
wrong plan* rather than an error — the owner's own rule for when a script earns its place — so
it is done here, by reading the table at run time. **No cell of that table is retyped into this
file** (convention C1): edit `categories.md` and you have edited the plan.

This is the third reader of that table's column order, after `tools/check_targets.py` and
`mcp/server.py`'s `_source_map_check()`, and the first one that does not hard-code a column index.
Both column sets are joined to a declaration instead:

- the columns to read come from `contract.json`'s `query_fields.search_plan.shape` keys (minus
  `written`, a date, and `lanes`, `derive.py`'s own algebra over `titles` — neither is a column any
  category row states), normalised `-`/space -> `_` against the table's own header row. A header
  that no longer carries one of them refuses by name rather than reading the wrong column (C7:
  cross-file coupling stated in prose needs a mechanical detector);
- whether a cell's value is a list, a scalar, an object or an int is decided by that same key's
  rule in the contract, not by a list kept here.

Two facts the table states twice are cross-checked rather than silently preferred: every row's
`coverage.expected_thickness` must equal what the word-to-count table maps that row's
`market thickness` to. They agree today. If an edit moves one, this refuses and names both.

Read by `plan.py`, and by nothing else (C2).
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
CATEGORIES_DOC = ROOT / "skills" / "recruiting-support" / "references" / "categories.md"
CONTRACT = ROOT / "contract.json"
CANDIDATE_PROFILE_CONTRACT = (
    ROOT / "skills" / "recruiting-support" / "references" / "candidate-profile-contract.md"
)

# The names the two declarations use for a profile's own fields and for the plan's blocks. They
# are `candidate-profile-contract.md`'s and `contract.json`'s words, so they live with the reader
# of those files rather than in the algebra that happens to branch on them.
PLAN_KEY = "search_plan"
CATEGORY_KEY = "category"
ELICITED_KEY = "elicited"
STATUS_KEY = "elicitation_status"
ELICITED_VALUE = "elicited"
COVERAGE_KEY = "coverage"  # contract.json's own key for the reading column; the four before it run

CATEGORY_COLUMN = "category"  # the table's first column; the only header not named by the contract
DATE_KEY = "written"  # the one plan key no column states; `plan.py` stamps it from the run's date
LANE_KEY = "lanes"  # `derive.py`'s own algebra computes this from `titles`; no column states it (#153)

_SEGMENT_RE = re.compile(r"`(\w+)`\s*:\s*(.*)")
_TOKEN_RE = re.compile(r"`([^`]+)`")
_NAME_RE = re.compile(r"`([a-z0-9_]+)`")
# A level vocabulary stated inside a prose cell: `VP/Head/Director`, `SVP/EVP`. Read as a check on
# what the elicitation produced, never as a way to compose a title the candidate never said.
_LEVELS_RE = re.compile(r"\b([A-Z][A-Za-z]*(?:/[A-Z][A-Za-z]*)+)\b")


class CategoryTableError(ValueError):
    """`categories.md` or `contract.json` is not a shape a plan can be derived from."""


@dataclass(frozen=True)
class FromProfile:
    """A cell that names the profile instead of stating a value ("from the profile").

    Carries the cell's own words so a gap can be reported in them, and the level vocabulary the
    cell states, if any, so `plan.py` can say when what the candidate elicited carries none of it.
    """

    text: str

    @property
    def levels(self) -> tuple[str, ...]:
        """The `VP/Head/Director`-shaped level run this cell states, split; empty if none."""
        return tuple(
            level for run in _LEVELS_RE.findall(self.text) for level in run.split("/")
        )

    @property
    def required(self) -> bool:
        """Whether the cell marks itself required (`**required**`, the `ic` row's `stack`)."""
        return "**required**" in self.text


@dataclass(frozen=True)
class CategoryRow:
    """One category's row: its three properties, its five motion blocks, and its table position."""

    name: str
    order: int
    properties: dict[str, Any]
    blocks: dict[str, dict[str, Any]]


def _table_rows(text: str, *, pipes: int) -> list[list[str]]:
    """Every `| a | b | ... |` row with exactly `pipes` pipes, split by position; separators gone.

    Same shape as `tools/check_targets.py:_table_rows` and `mcp/server.py`'s `_source_map_check()`.
    Exact rather than minimum, so the nine-column category table and the two-column thickness table
    cannot read each other's rows.
    """
    return [
        [cell.strip() for cell in line.split("|")]
        for line in text.splitlines()
        if line.startswith("| ") and line.count("|") == pipes and "---" not in line
    ]


def _declaration(path: Path) -> Any:
    """One JSON declaration, or a refusal by name (C3: parse errors are inputs like any other)."""
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise CategoryTableError(f"cannot read the declaration at {path}: {exc}") from exc


def _prose(path: Path) -> str:
    """One prose declaration's text, or a refusal by name — an absent file is an input too."""
    try:
        return path.read_text(encoding="utf-8")
    except OSError as exc:
        raise CategoryTableError(f"cannot read the declaration at {path}: {exc}") from exc


def plan_shape(contract: Path = CONTRACT) -> dict[str, Any]:
    """`contract.json`'s `query_fields.search_plan.shape`: the plan's schema, read not copied."""
    raw = _declaration(contract)
    shape = raw.get("query_fields", {}).get("search_plan", {}).get("shape")
    if not isinstance(shape, dict) or not shape:
        raise CategoryTableError(
            f"{contract} declares no query_fields.search_plan.shape; nothing states what a plan is"
        )
    return shape


def profile_field_declared(field: str, doc: Path = CANDIDATE_PROFILE_CONTRACT) -> bool:
    """Whether `candidate-profile-contract.md` names `field` in backticks (#94).

    A missing-required-field refusal has two true remedies and they read differently: the contract
    already declares the field and this profile's elicitation just has not answered it (run the
    playbook), or the contract declares no such field at all (declare it there first). This is the
    mechanical half of telling them apart, read at run time rather than asserted in `derive.py`'s
    refusal text, which is exactly what went stale when #93 declared `titles`.
    """
    return f"`{field}`" in _prose(doc)


def category_vocabulary(contract: Path = CONTRACT) -> tuple[str, ...]:
    """The four category values from `contract.json` — the enum `categories.md` says it checks."""
    raw = _declaration(contract)
    values = raw.get("query_fields", {}).get("category", {}).get("vocabulary")
    if not isinstance(values, list) or not values:
        raise CategoryTableError(f"{contract} declares no query_fields.category.vocabulary")
    return tuple(values)


def _column_index(header: list[str], wanted: str, doc: Path) -> int:
    """Where `wanted` sits in the table's header row, matched on the header's own words."""
    for index, cell in enumerate(header):
        if cell.replace("-", "_").replace(" ", "_") == wanted:
            return index
    raise CategoryTableError(
        f"{doc}'s table header carries no {wanted!r} column (contract.json declares it under "
        f"query_fields.search_plan.shape); its columns are {[c for c in header if c]}"
    )


def _cell_value(text: str, rule: dict[str, Any]) -> Any:
    """One `key: value` cell segment, read against that key's own rule in the contract.

    The rule decides the shape: a nested `shape` makes an object of stated flags, a `vocabulary`
    makes a list even of one member, and a bare rule keeps a lone token scalar (`boards`: `all`).
    A segment with no backticked token and no integer is prose naming the profile.
    """
    stated = text.strip()
    if stated.lower().startswith("null"):
        return None
    if stated.isdigit():
        return int(stated)
    tokens = _TOKEN_RE.findall(stated)
    if "shape" in rule:
        return dict.fromkeys(tokens, True) or None
    if not tokens:
        return FromProfile(stated)
    if rule.get("vocabulary") or len(tokens) > 1:
        return list(tokens)
    return tokens[0]


def _block(cell: str, shape: dict[str, Any]) -> dict[str, Any]:
    """One motion column's cell -> that motion's parameter block, keyed as the contract keys it."""
    values: dict[str, Any] = {}
    for segment in cell.split("\N{MIDDLE DOT}"):
        match = _SEGMENT_RE.match(segment.strip())
        if match and match.group(1) in shape:
            values[match.group(1)] = _cell_value(match.group(2), shape[match.group(1)])
    return values


def _property(cell: str, rule: dict[str, Any]) -> Any:
    """One property column's cell: a bare run of backticked values, list or scalar per the doc.

    `categories.md`'s own properties table states which is which — `demand_visibility (list)`,
    `market_thickness (one value)` — and that is read below rather than assumed here.
    """
    tokens = _TOKEN_RE.findall(cell)
    if rule.get("$list"):
        return list(tokens)
    if len(tokens) != 1:
        raise CategoryTableError(f"{cell!r} states {len(tokens)} values where the doc declares one")
    return tokens[0]


def _list_valued_properties(text: str) -> set[str]:
    """The properties `categories.md`'s properties table marks `(list)` rather than one value."""
    return {
        match.group(1)
        for row in _table_rows(text, pipes=4)
        if (match := _NAME_RE.search(row[1])) and "(list)" in row[1]
    }


def thickness_map(text: str, vocabulary: tuple[str, ...], doc: Path) -> dict[str, int]:
    """`market_thickness` word -> `expected_thickness` count, from the doc's own two-column table.

    The generator refuses to map the one to the other (`categories.md`: "the map is here, and it is
    the only place it lives"), so this is the only reader of it. Every word the contract declares
    must appear, or a plan for that word would be derived against a count nobody stated.
    """
    found = {
        match.group(1): int(row[2])
        for row in _table_rows(text, pipes=3)
        if (match := _NAME_RE.search(row[1])) and row[2].isdigit()
    }
    mapped = {word: found[word] for word in vocabulary if word in found}
    if missing := [word for word in vocabulary if word not in found]:
        raise CategoryTableError(
            f"{doc}'s thickness table maps no count for {missing} — contract.json declares those "
            "market_thickness values and a plan for one would state a count nobody wrote"
        )
    return mapped


def read_table(
    doc: Path = CATEGORIES_DOC, contract: Path = CONTRACT
) -> tuple[dict[str, CategoryRow], dict[str, int]]:
    """`categories.md`'s four rows and its word-to-count map, checked against `contract.json`.

    Refuses rather than reads the wrong column when the header has moved, when a category the
    contract declares has no row, or when a row's own `expected_thickness` disagrees with what the
    word-to-count table maps its thickness to.
    """
    text = _prose(doc)
    shape, vocabulary = plan_shape(contract), category_vocabulary(contract)
    counts = thickness_map(text, tuple(shape["market_thickness"]["vocabulary"]), doc)
    columns = [key for key in shape if key not in (DATE_KEY, LANE_KEY)]
    rows = _table_rows(text, pipes=len(columns) + 2)  # + the category column, + both outer pipes
    header = next((row for row in rows if row[1] == CATEGORY_COLUMN), None)
    if header is None:
        raise CategoryTableError(f"{doc} has no table whose first column is {CATEGORY_COLUMN!r}")
    layout = _Layout(
        index={key: _column_index(header, key, doc) for key in columns},
        shape=shape,
        list_valued=frozenset(_list_valued_properties(text)),
    )
    table = {
        name: _row(row, name, order, layout)
        for order, row in enumerate(rows)
        if (match := _NAME_RE.search(row[1])) and (name := match.group(1)) in vocabulary
    }
    if missing := [name for name in vocabulary if name not in table]:
        raise CategoryTableError(f"{doc} states no row for {missing}, which contract.json declares")
    _check_thickness_agrees(table, counts, doc)
    return table, counts


@dataclass(frozen=True)
class _Layout:
    """What is the same for every row of the table: where each column sits, and its own rule."""

    index: dict[str, int]
    shape: dict[str, Any]
    list_valued: frozenset[str]


def _row(row: list[str], name: str, order: int, layout: _Layout) -> CategoryRow:
    """One table row, split into the three properties and the five motion blocks."""
    index, shape, lists = layout.index, layout.shape, layout.list_valued
    properties, blocks = {}, {}
    # Column order, not contract order: the table's motion columns ARE the lifecycle order the
    # spec's §8 fixes (posted-demand -> hiring-triggers -> company-discovery ->
    # candidate-marketing, then the coverage reading), so `blocks` iterates in a sweep's own order.
    for key, column in sorted(index.items(), key=lambda pair: pair[1]):
        rule = shape[key]
        if "shape" in rule:
            blocks[key] = _block(row[column], rule["shape"])
        else:
            properties[key] = _property(row[column], {"$list": key in lists})
    return CategoryRow(name=name, order=order, properties=properties, blocks=blocks)


def _check_thickness_agrees(
    table: dict[str, CategoryRow], counts: dict[str, int], doc: Path
) -> None:
    """Every row states its thickness twice; they must agree, or an edit moved one of them."""
    for name, row in table.items():
        word = row.properties["market_thickness"]
        stated = row.blocks["coverage"]["expected_thickness"]
        if counts[word] != stated:
            raise CategoryTableError(
                f"{doc}: the {name!r} row is {word!r} and its coverage cell states "
                f"expected_thickness {stated}, but the word-to-count table maps {word!r} to "
                f"{counts[word]} — one of the two was edited and the other was not"
            )


# --- replan-moves.md: this skill's own declaration, read the same way ---------------------------

REPLAN_MOVES = Path(__file__).resolve().parent.parent / "references" / "replan-moves.md"
MOVES_PIPES = 4  # its table is three columns; SKILL.md's tables are not, so they cannot collide
_READING_RE = re.compile(r"`([A-Z_]+)`")
_PROPERTY_RE = re.compile(r"`([a-z_]+)`")
_DOTTED_RE = re.compile(r"`([a-z0-9_]+\.[a-z0-9_]+)`")


@dataclass(frozen=True)
class ReplanRules:
    """`replan-moves.md`'s two tables: what a reading widens, and what a widening may not outrun."""

    moves: dict[str, tuple[str, ...]]
    constraints: dict[str, str]


def read_replan_rules(
    columns: set[str], properties: set[str], path: Path = REPLAN_MOVES
) -> ReplanRules:
    """Both of `replan-moves.md`'s tables, name-joined against `categories.md` (C8)."""
    return ReplanRules(
        moves=read_replan_moves(columns, path),
        constraints=read_widen_constraints(columns, properties, path),
    )


def read_replan_moves(
    columns: set[str], path: Path = REPLAN_MOVES
) -> dict[str, tuple[str, ...]]:
    """`replan-moves.md`'s table: reading -> the dotted plan paths that reading widens.

    `columns` is what `read_table` found in `categories.md`, and the join between the two files is
    checked here rather than left to fail at a `KeyError` deep in the widening (C8: a registry may
    name things that do not exist yet, but the *name join* must be checked). A reading whose cell
    is empty maps to an empty tuple — a declared no-op, which is a different fact from a reading
    this file does not name at all, and `derive.py` reports them differently.
    """
    rows = _table_rows(_prose(path), pipes=MOVES_PIPES)
    moves = {
        match.group(1): tuple(_DOTTED_RE.findall(row[2]))
        for row in rows
        if (match := _READING_RE.search(row[1]))
    }
    if not moves:
        raise CategoryTableError(f"{path} states no reading -> blocks table; nothing can re-plan")
    unknown = {
        dotted for paths in moves.values() for dotted in paths
        if dotted.split(".", 1)[0] not in columns
    }
    if unknown:
        raise CategoryTableError(
            f"{path} widens {sorted(unknown)}, and categories.md has no column for that motion "
            f"(its motion columns are {sorted(columns)}) — the two declarations disagree"
        )
    return moves


def read_widen_constraints(
    columns: set[str], properties: set[str], path: Path = REPLAN_MOVES
) -> dict[str, str]:
    """`replan-moves.md`'s second table: block -> the property a widening of it may not outrun.

    `categories.md` states that `buyer` and `candidate_marketing.buyers` "agree by construction";
    since no reading widens `buyer`, an unconstrained `buyers` widening breaks that agreement. The
    pairing is domain judgment, so it is declared in `replan-moves.md` and read here — never a list
    of class names in code. Both halves of each row are name-joined against `categories.md` (C8).
    """
    rows = _table_rows(_prose(path), pipes=MOVES_PIPES)
    found = {
        dotted.group(1): prop.group(1)
        for row in rows
        if (dotted := _DOTTED_RE.search(row[1])) and (prop := _PROPERTY_RE.search(row[2]))
    }
    for dotted, prop in found.items():
        if dotted.split(".", 1)[0] not in columns or prop not in properties:
            raise CategoryTableError(
                f"{path} constrains {dotted!r} by {prop!r}, and categories.md declares "
                f"motions {sorted(columns)} and properties {sorted(properties)} \N{EM DASH} "
                "the two declarations disagree"
            )
    return found

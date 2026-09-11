"""derive.py — the plan algebra: profile in, plan out. Reads no file and writes none.

`plan.py` is the verbs — it opens profiles, stamps dates, prints and writes. Everything here is a
function of its arguments, which is why the derivation, the contract check and the widening can be
reasoned about (and refuted) without a bench on disk. Every declaration — `categories.md`'s table,
`contract.json`'s shape, `replan-moves.md`'s table — is read by `categories.py`, and this module is
handed what that reader returned. The claim in the first line is load-bearing: the only `Path` below
is the sibling-import line, and if anything here opens a file the seam has moved and this is lying.

The refusals live here, because a refusal is a *decision about a profile* rather than an outcome of
reading one: `not_elicited`, `category_missing`, `category_unknown` (spec section 4.1), and
`plan_invalid`, which is `contract.json`'s own requirement rather than this skill's.

**The one join neither declaration states.** `categories.md`'s cells say `titles`, `sectors` and
`stack` come "from the profile", and `candidate-profile-contract.md` names a flat `sector` field
but no `titles` and no `stack`. `PROFILE_SOURCE` is that join. It is keyed on the whole dotted path
rather than the trailing name, so `posted_demand.titles` and a future `<motion>.titles` cannot
collide, and a cell it does not name **refuses** rather than writing `null` — a plan quietly
missing a parameter the table asked for is precisely the plausible-wrong-plan this script exists
to prevent.
"""

from __future__ import annotations

import datetime as dt
import json
import re
import sys
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from categories import (  # noqa: E402 -- sibling module, path set immediately above
    CATEGORY_KEY,
    COVERAGE_KEY,
    ELICITED_KEY,
    ELICITED_VALUE,
    LANE_KEY,
    PLAN_KEY,
    STATUS_KEY,
    FromProfile,
)

# The profile field each "from the profile" cell reads, keyed on the whole dotted path. Neither
# declaration states this join — see the module docstring, and the finding filed with it.
PROFILE_SOURCE = {
    "posted_demand.titles": "titles",
    "hiring_triggers.sectors": "sector",
    "company_discovery.stack": "stack",
}

NOT_ELICITED = "not_elicited"
CATEGORY_MISSING = "category_missing"
CATEGORY_UNKNOWN = "category_unknown"
PLAN_INVALID = "plan_invalid"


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
    source = PROFILE_SOURCE.get(dotted)
    if source is None:
        raise PlanError(
            f"{PLAN_KEY}.{dotted} says it comes from the profile "
            f"(\N{LEFT DOUBLE QUOTATION MARK}{cell.text}\N{RIGHT DOUBLE QUOTATION MARK}), and "
            "nothing states which profile field that is. Name the field in categories.md's own "
            "cell, or add it to PROFILE_SOURCE — a plan written with this block null would be "
            "missing a parameter the table asked for, and nothing downstream would say so."
        )
    value = profile.get(source)
    if value in (None, "", [], {}) and cell.required:
        raise PlanError(
            f"{PLAN_INVALID}: {PLAN_KEY}.{dotted} is marked **required** by this candidate's own "
            f"row in categories.md (\N{LEFT DOUBLE QUOTATION MARK}{cell.text}"
            f"\N{RIGHT DOUBLE QUOTATION MARK}) and {label} carries no {source!r}. Elicit it "
            "(the playbook's per-category probes) rather than planning around it."
        )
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


@dataclass(frozen=True)
class Derivation:
    """One profile's derivation: the plan, the gaps it named, and how its thickness was decided."""

    plan: dict
    gaps: list[str]
    thickness_from: str


def _thickness_from(names: list[str], words: list[str]) -> str:
    """How the thickness was decided — AC-1's "and say so", stated where the decision is made.

    One category reads its row. Two read both and take the thinner, which is a different fact from
    a single row that happens to state the same word: a reader comparing two `thin` plans should be
    able to tell them apart without opening `categories.md`.
    """
    if len(words) == 1:
        return f"the {names[0]!r} row states {words[0]!r}"
    pairs = ", ".join(f"{name}={word}" for name, word in zip(names, words, strict=True))
    return f"the thinner of {pairs} (categories.md's multi-category rule)"


NOTES_KEY = "elicitation_notes"


def _resolve_flags(
    dotted: str, flags: dict, profile: dict, label: str
) -> tuple[dict, list[str]]:
    """A flag block against the elicitation record — never asserted from the row's default.

    The row names *which* facts this category's brief must state; whether the candidate actually
    stated one is the profile's to say. The playbook records the answers under
    `elicitation_notes.<block>`, in their words, so that is where this reads. A flag the profile
    does not record is written **false** and named as a gap, which is what makes
    `candidate-marketing`'s "or explicitly reports as not asked" branch reachable at all — a `true`
    taken from the table would assert an elicitation that never happened.
    """
    key = dotted.rsplit(".", 1)[1]
    recorded = profile.get(NOTES_KEY, {}).get(key)
    recorded = recorded if isinstance(recorded, dict) else {}
    resolved = {flag: flag in recorded for flag in flags}
    gaps = [
        f"{PLAN_KEY}.{dotted}.{flag} is false: this candidate's row asks the brief to state it, "
        f"and {label} records no answer at {NOTES_KEY}.{key}.{flag}. The brief must say it was "
        "not asked; it is never estimated."
        for flag, stated in resolved.items() if not stated
    ]
    return resolved, gaps


def derive_plan(
    profile: dict, table: dict, counts: dict[str, int], *, today: dt.date, label: str
) -> Derivation:
    """One profile's `search_plan`, from its categories' rows. Returns the plan and its stated gaps.

    `market_thickness` takes the **thinner** of several categories (`categories.md`: "the sweep that
    will disappoint is the one to set expectations against"), read as the smaller count rather than
    through an ordering stated nowhere. `coverage.expected_thickness` is then that word through the
    word-to-count table, which is why it is not merged from the rows: two rows state 8 and 1 and
    neither is the answer for a candidate who carries both.
    """
    names = profile_categories(profile, tuple(table), label)
    rows = sorted((table[name] for name in names), key=lambda row: row.order)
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
            elif isinstance(value, dict):
                value, found = _resolve_flags(f"{motion}.{key}", value, profile, label)
                gaps += found
            block[key] = value
        plan[motion] = block
    plan[COVERAGE_KEY]["expected_thickness"] = counts[plan["market_thickness"]]
    plan[LANE_KEY] = derive_lanes(profile, plan, plan[COVERAGE_KEY]["expected_thickness"])
    thickness_from = _thickness_from(
        names, [table[name].properties["market_thickness"] for name in names]
    )
    return Derivation(plan=plan, gaps=gaps, thickness_from=thickness_from)


# --- lanes: one per function cluster in the plan's own titles, agent-judged before any sweep ----
# Ruled by the owner 2026-09-11 (#153): a generalist's plan carries lanes so a sweep, a coverage
# reading and a ranking can each say which of a candidate's markets they are about, instead of one
# window that narrows to whichever market the first sweep happened to fill.

LANE_STATUSES = ("proposed", "kept", "merged", "dropped")
JUDGED_STATUSES = LANE_STATUSES[1:]  # a lane in one of these has already been judged once
_LANE_STOPWORDS = frozenset({"vp", "svp", "evp", "chief", "head", "of", "the", "and", "officer", "director", "for", "a"})
_WORD_RE = re.compile(r"[a-z0-9]+")


def _significant_words(text: str) -> list[str]:
    """`text`'s own content words, lowercased and in order — seniority/connective words dropped.

    The same tokenization both a lane's clustering and its `id`/`label` read: a title's *function*
    is what is left once the words that describe seniority rather than function (`VP`, `Chief`,
    `Head`, `Officer`) or that merely connect words (`of`, `and`) are stripped. Nothing here is a
    table of function names — a title with no word in common with any other title is its own lane,
    whatever it says.
    """
    return [word for word in _WORD_RE.findall(text.lower()) if word not in _LANE_STOPWORDS]


def _title_clusters(titles: list[str]) -> list[list[str]]:
    """`titles` grouped by shared content words — a union-find over what each title states.

    No table names the clusters: `categories.md`'s own row states one generic description per
    category ("the function at VP/Head/Director"), never a list of functions a title could belong
    to. Two titles land in one lane exactly when they share a content word, which is the mechanical
    form of "the same function" a title string can state without this script composing anything the
    candidate did not write. Cluster order is titles' own first-appearance order, so deriving twice
    from the same profile always proposes the same lanes in the same order.
    """
    words_by_title = [_significant_words(title) for title in titles]
    parent = list(range(len(titles)))

    def find(index: int) -> int:
        while parent[index] != index:
            parent[index] = parent[parent[index]]
            index = parent[index]
        return index

    first_seen: dict[str, int] = {}
    for index, words in enumerate(words_by_title):
        for word in words:
            if word in first_seen:
                root_a, root_b = find(index), find(first_seen[word])
                if root_a != root_b:
                    parent[root_a] = root_b
            else:
                first_seen[word] = index
    clusters: dict[int, list[str]] = {}
    for index, title in enumerate(titles):
        clusters.setdefault(find(index), []).append(title)
    return list(clusters.values())


def _lane_words(titles: list[str]) -> list[str]:
    """The content words `titles` share, in first-appearance order — or, for a lone title, its own.

    A lane of more than one title takes only the words that connect two or more of them (the ones
    `_title_clusters` actually matched on); a lone title's lane takes all of its own, since nothing
    connected it to anything else.
    """
    counts: dict[str, int] = {}
    order: list[str] = []
    for title in titles:
        for word in dict.fromkeys(_significant_words(title)):  # once per title, not per occurrence
            if word not in counts:
                order.append(word)
            counts[word] = counts.get(word, 0) + 1
    threshold = 2 if len(titles) > 1 else 1
    return [word for word in order if counts[word] >= threshold] or order


def _lane_id(words: list[str]) -> str:
    """A lane's slug: its own words, hyphenated — `general` for a title with none of its own."""
    return "-".join(words) if words else "general"


def _lane_label(words: list[str]) -> str:
    """A lane's human label: its own words, title-cased — `General` for a title with none."""
    return " & ".join(word.capitalize() for word in words) if words else "General"


def _lane_quotes(profile: dict) -> list[tuple[str, str]]:
    """Every operator statement a lane's `derived_from`/`narrative` may quote — never composed.

    The two places a candidate's own titles come from: the `functional_focus` preference's own
    `answer_literal`, and `elicitation_notes.titles.answer_literal` when the playbook recorded one.
    A profile that predates either states nothing here, and a lane derived from it says so rather
    than inventing a sentence.
    """
    quotes: list[tuple[str, str]] = []
    for pref in profile.get("preferences") or []:
        if not isinstance(pref, dict) or pref.get("dimension") != "functional_focus":
            continue
        literal = pref.get("answer_literal")
        if isinstance(literal, str) and literal.strip():
            quotes.append(("functional_focus", literal.strip()))
    notes = profile.get(NOTES_KEY)
    titles_note = notes.get("titles") if isinstance(notes, dict) else None
    if isinstance(titles_note, dict):
        literal = titles_note.get("answer_literal")
        if isinstance(literal, str) and literal.strip():
            quotes.append(("titles", literal.strip()))
    return quotes


def derive_lanes(profile: dict, plan: dict, expected_thickness: int) -> list[dict]:
    """This plan's `posted_demand.titles`, clustered into function lanes — the ruling's own shape.

    Every freshly-proposed lane starts `status: "proposed"`: an agent judges each one against its
    own `derived_from` before any sweep, ranking or coverage reading reads it
    (`skills/search-init/SKILL.md`'s judge step) — this function proposes, it never keeps. A lane
    already judged (`kept`/`merged`/`dropped`) on the profile's OWN prior plan is carried forward
    unchanged when this run computes the identical cluster for it (same `id`, same `titles`): a
    re-derive triggered by some OTHER motion's changed answer must not silently reset a judgment
    nobody asked to redo. A cluster this run computes differently — new titles, a merged or split
    cluster — starts `proposed` again, because the statements it would be judged against just
    changed.
    """
    titles = plan.get("posted_demand", {}).get("titles")
    if not isinstance(titles, list) or not titles:
        return []
    quotes = _lane_quotes(profile)
    prior = {
        lane["id"]: lane
        for lane in (profile.get(PLAN_KEY) or {}).get(LANE_KEY) or []
        if isinstance(lane, dict) and isinstance(lane.get("id"), str)
    }
    clusters = _title_clusters(titles)
    base, extra = divmod(expected_thickness, len(clusters))
    lanes = []
    for index, cluster in enumerate(clusters):
        words = _lane_words(cluster)
        label = _lane_label(words)
        lane_id = _lane_id(words)
        existing = prior.get(lane_id)
        carried = (
            existing is not None
            and existing.get("status") in JUDGED_STATUSES
            and sorted(existing.get("titles") or []) == sorted(cluster)
        )
        lanes.append({
            "id": lane_id,
            "label": label,
            "narrative": (
                f"{label} \N{EM DASH} " + " ".join(text for _, text in quotes) if quotes else
                f"{label} \N{EM DASH} no operator statement this derivation can quote; run the "
                "elicitation playbook's category step so this lane has something to judge against."
            ),
            "titles": cluster,
            "boards": plan.get("posted_demand", {}).get("boards"),
            "expected_thickness": max(1, base + (1 if index < extra else 0)),
            "derived_from": [f"{field}: {text!r}" for field, text in quotes],
            "status": existing["status"] if carried else "proposed",
            "judged": existing.get("judged") if carried else None,
            "judged_note": existing.get("judged_note") if carried else None,
        })
    return lanes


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


def checked(plan: dict, shape: dict, label: str, field_declared: Callable[[str], bool]) -> dict:
    """`plan`, or a refusal naming every violation at once: a reader wants one list, not one.

    `field_declared` is the caller's answer to "does `candidate-profile-contract.md` name this
    profile field" (`categories.profile_field_declared`, bound by `plan.py`) — this module opens no
    file itself, per its own docstring, so the one declaration `_remedies` needs is handed in.
    """
    if not (violations := shape_violations(plan, shape)):
        return plan
    raise PlanError(
        f"{PLAN_INVALID}: the plan derived for {label} does not satisfy contract.json's "
        f"query_fields.search_plan.shape:\n  "
        + "\n  ".join(violations + _remedies(violations, field_declared))
    )


def _remedies(violations: list[str], field_declared: Callable[[str], bool]) -> list[str]:
    """Name the field to add, for a violation this skill knows the profile-side cause of.

    A missing required block that `PROFILE_SOURCE` joins to means the profile carries no such
    field — and that is two different true sentences depending on whether the contract already
    declares it (#94): declared means the profile's own elicitation is missing an answer (run the
    playbook); undeclared means the contract has to gain the field before any elicited profile can
    be planned. Say whichever is true, rather than leaving a reader to discover it: the whole point
    of a named refusal is that it hands back the next move.
    """
    wanted = {
        dotted: source for dotted, source in PROFILE_SOURCE.items()
        if any(f"{PLAN_KEY}.{dotted}" in one for one in violations)
    }
    remedies = []
    for dotted, source in wanted.items():
        if field_declared(source):
            remedies.append(
                f"-> {dotted} is derived from the profile's {source!r} field; this profile carries "
                f"none. skills/recruiting-support/references/candidate-profile-contract.md already "
                f"declares {source!r} — run the elicitation playbook's "
                "\N{LEFT DOUBLE QUOTATION MARK}Recording it\N{RIGHT DOUBLE QUOTATION MARK} step for "
                "this profile."
            )
        else:
            remedies.append(
                f"-> {dotted} is derived from the profile's {source!r} field; this profile carries "
                f"none. skills/recruiting-support/references/candidate-profile-contract.md is the "
                f"authority on the profile shape and does not declare {source!r} either, so it has "
                "to be declared there (and in the template and the playbook's "
                "\N{LEFT DOUBLE QUOTATION MARK}Recording it\N{RIGHT DOUBLE QUOTATION MARK} list) "
                "before any elicited profile can be planned."
            )
    return remedies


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
    unjudged = [
        lane["id"] for lane in plan.get(LANE_KEY) or []
        if isinstance(lane, dict) and lane.get("status") == "proposed"
    ]
    if unjudged:
        return (
            f"lanes_proposed: {label}'s search_plan carries {len(unjudged)} unjudged lane(s) "
            f"({', '.join(unjudged)}) — judge each against its own derived_from with search-init "
            "(SKILL.md's judge step) before a sweep, a ranking or a coverage reading reads this plan"
        )
    return None


# --- re-planning from a coverage reading --------------------------------------------------------


def _at(plan: dict, dotted: str) -> Any:
    motion, key = dotted.split(".", 1)
    return plan.get(motion, {}).get(key)


def _admitted(plan: dict, rows: list, prop: str | None) -> list:
    """The rows a widening may take, once the property `replan-moves.md` names has had its say.

    With no constraint declared, every row: the table is the whole declared vocabulary. With one,
    only the rows whose own value for that property this plan's list already contains — so widening
    `candidate_marketing.buyers` for an `ic` reaches the `functional_leader` row and stops there,
    instead of handing her the sponsor-side classes her `buyer` list never admitted.
    """
    if prop is None:
        return rows
    admitted = set(plan.get(prop) or [])
    return [row for row in rows if set(_as_list(row.properties[prop])) <= admitted]


def _as_list(value: Any) -> list:
    """One property's value as a list, whether the doc declares it a list or a single word."""
    return list(value) if isinstance(value, list) else [value]


def widen(plan: dict, dotted: str, rows: list, prop: str | None = None) -> tuple[Any, str]:
    """One block widened to what `categories.md`'s table allows: the value, and what happened.

    Widening takes the union across **every** row, not one step down some ladder: the table's rows
    are ordered by seniority, not by breadth (an `ic`'s `company_discovery` is already wider than a
    `functional_leader`'s), so "the next row" would silently widen nothing for exactly the candidate
    whose sources have run dry. The table is the whole declared vocabulary; widening past your own
    row means taking in what the other rows allow, and there is nothing beyond it.

    A block already holding that union is reported unchanged rather than as a rewrite. The standing
    case is `posted_demand.boards`, which every row states as `all`: there is no board restriction
    left to lift, and calling that "widened" would be a rewrite that changed nothing.

    `prop` is the property `replan-moves.md` declares this block may not outrun — see `_admitted`.
    """
    motion, key = dotted.split(".", 1)
    rows = _admitted(plan, rows, prop)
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
    plan: dict, readings: list[dict], table: dict, rules: Any, *, today: dt.date
) -> tuple[dict, list[str]]:
    """Apply every reading's widening to a copy of `plan`. Returns the new plan and what it did.

    A reading `moves` does not name **refuses**. Reporting it the way a declared no-op is reported
    would make a renamed reading — `SOURCE_EXHAUSTED` becoming `SOURCE_DRIED_UP` in the coverage
    skill, whose 30-day window turns over three times inside this skill's 90 — read as a deliberate
    decision to change nothing. That is the C12 failure this skill's own reference argues against,
    landing on the join key rather than on the prose.
    """
    moves, notes = rules.moves, []
    rows = sorted(table.values(), key=lambda row: row.order)
    new = json.loads(json.dumps(plan))
    changed = False
    for one in readings:
        reading = one["reading"]
        if reading not in moves:
            raise PlanError(
                f"the coverage report states a reading {reading!r} that "
                f"references/replan-moves.md does not name (it names {sorted(moves)}). Nothing is "
                "re-planned: a reading this skill has no move for is a disagreement between two "
                "skills, not a decision to leave the plan alone."
            )
        paths = moves[reading]
        notes.append(f"{one['grouped_by']} {one['name']}: {reading} \N{EM DASH} {one['move']}")
        if not paths:
            notes.append(f"  no block is widened for {reading} (references/replan-moves.md)")
            continue
        for dotted in paths:
            value, note = widen(new, dotted, rows, rules.constraints.get(dotted))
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

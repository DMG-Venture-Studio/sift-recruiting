# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Which (candidate, target-or-pool-record) pairs `so-what` may render a card for, and off which
role branch.

The fence the canon review asked for by name. `confirmed_by: null` means "written, kept, and never
shown by `so-what`" (`target-contract.md`), and until this script that rule was prose in two files
that every caller had to restate — watch-item **W1** on `docs/canon/review-log.md`: "when it lands,
the fence should be one reader that filters `targets/`, not a rule each caller restates." A model
that forgets the fence does not error; it renders a *plausible* card for an unconfirmed company,
which is the first line of the spec's own does-NOT-count list. That is the owner's rule for when a
script earns its place, so this is one.

It answers three questions and no others:

1. **May this target be shown at all** — every event unconfirmed, or a decay date already passed,
   is an exclusion stated by name, never a quiet drop.
2. **Which events may a card cite** — the confirmed ones. An unconfirmed event on an otherwise
   eligible target is returned separately so it can be *named as research* and never quoted as fact.
3. **Which role branch serves this pair, per category** — a live board (`posting`), a seat in
   `implied_seats[category]` (`implied_seat`), or an empty cell handing off to `buyers`
   (`buyer_led`). A reader that built a card from `implied_seats[category]` alone would silently
   drop the buyer-led pair; this returns every branch that applies rather than picking one.

Plus a fourth, for the spec's other input: a `pool/` JD record served directly, off `--pool`
(`pool_record`, #74). It needs no fence the way a target does — `poster: agency` never reaches
`pool/` at all — and the role cell is the record's own `mandate` and `context`, not a seat this
reader hypothesises.

Plus `warmth`, read from `relationships.jsonl` **at render time and never stored** — the
`target-contract.md` "Read, never stored" row, which is where a reader inherits that line.

What it never does: draft, rank, judge, spend, or write. It calls no vendor tool and touches no
file. Whether a seat is really this candidate's seat, whether the *why now* sentence is honest, and
what to say to whom stay judgment — this is machinery.

Usage:
    pairs.py pairs --profile profiles/matt-fili.json --targets targets/ \\
        --relationships relationships.jsonl --contract contract.json [--pool pool/] [--json]
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from pathlib import Path

# The four role branches, in the order §4.7 renders them. `POOL_RECORD` is #74: a (candidate, pool
# record) pair, the spec's other input alongside a target.
POSTING, IMPLIED_SEAT, BUYER_LED, POOL_RECORD = "posting", "implied_seat", "buyer_led", "pool_record"

CATEGORY_NOT_ASKED = (
    "not asked — a category is elicited, never inferred (categories.md), and `search-init` is what "
    "writes it. Every category's branch is reported below; picking one here would be the guess the "
    "elicited-never-inferred rule exists to stop."
)

# `tools/check_targets.py`, a sibling script this file crosses in-process for its reference-table
# reader (`load_reference_tables`, the confirmation-move column, #101) and its `slugify` (the
# entity ↔ company join, #77) — the same cross `mcp/server.py`'s checker adapter and
# `tools/relock.py` make, never a second parse of `source-rules.md` kept here.
TOOLS_DIR = Path(__file__).resolve().parents[3] / "tools"


@dataclass(frozen=True)
class Warmth:
    """One warmth reading, taken at render time from `relationships.jsonl` and never stored.

    `reading` is `warm`, `cold`, or `cannot_check`. `cannot_check` is not `cold`: "we have no
    relationship here" and "nobody has said" are different claims and only a person may make the
    first. `basis` is why, in the words of whoever wrote the line — required by the record's own
    contract precisely so a `warm` reading can never be a bare assertion, and enforced on the way
    out of `read_warmth` rather than left to a reader to notice.
    """

    reading: str
    basis: str | None = None
    recorded: str | None = None


class WarmthRecordUnreadable(ValueError):
    """`relationships.jsonl` itself, or one of its lines, is not something this may act on.

    Refused by name — a path, or a line by its 1-based line number — rather than skipped or
    degraded to `cannot_check`, the posture `../../recruiting-support/scripts/float.py`'s own
    `read_warmth` holds over the same file, for the same reason: a relationship record silently
    dropped is exactly the case where the next step claims a relationship nobody can find, and
    `cannot_check` is itself a claim ("nobody has said") this would be asserting on someone's
    behalf (#77). `relationships.jsonl` is a declared, committed input
    (`mcp/state_contract.json`) — an EMPTY file at the path is the ordinary state and reads
    `cannot_check`; a path that does not exist at all is a mistyped `--relationships`, not that.
    """


class MalformedDate(ValueError):
    """A date-shaped field on a target does not parse as ISO — named by file and field (#80).

    `date.fromisoformat`'s own bare `ValueError` ("month must be in 1..12, not 13") names neither:
    this module's whole discipline is refuse-by-name, and a malformed date is exactly the input an
    operator most needs pointed at.
    """


class SourceRulesUnreadable(ValueError):
    """`tools/check_targets.py` could not be imported in-process.

    The same refusal `mcp/server.py`'s own `_checker()` adapter raises for the same import — named
    once here so this module's two callers of it (the `none_needed` exemption, the entity-join
    slug) see one refusal rather than a bare traceback three frames from the actual cause.
    """


def _load_check_targets():
    """`tools/check_targets.py`, imported in-process — the seam its own docstring names (#104).

    Not re-implemented here: `load_reference_tables`'s confirmation-move column and `slugify`'s
    company-slug rule are this module's, and a second copy of either is the exact drift the
    ticket that made them public exists to prevent.
    """
    if str(TOOLS_DIR) not in sys.path:
        sys.path.insert(0, str(TOOLS_DIR))
    try:
        import check_targets
    except ImportError as exc:
        raise SourceRulesUnreadable(
            f"tools/check_targets.py could not be imported ({exc}); it is expected at "
            f"{TOOLS_DIR / 'check_targets.py'} and holds the confirmation-move reader and the "
            "company-slug rule this reader crosses into rather than re-implements"
        ) from exc
    return check_targets


def _none_needed_kinds(check_targets_module) -> frozenset[str]:
    """Every event kind whose `source-rules.md` row states no confirmation move is needed (#101)."""
    tables = check_targets_module.load_reference_tables()
    return frozenset(
        kind for kind, move in tables.confirmation_moves.items() if move == check_targets_module.NONE_NEEDED
    )


# The target's global `posting` branch (independent of category), three states now that a
# `board: null` company's postings are shown too, labelled unverifiable rather than hidden (#102).
POSTING_API_VERIFIABLE = "api_verifiable"  # board names a slug — `check_posting_still_open` re-reads it
POSTING_UNVERIFIABLE_URL = "unverifiable_url"  # board is null — postings carry a URL locator instead
POSTING_NONE = "none"  # no posting seen at all, whichever board state


@dataclass(frozen=True)
class Event:
    """One event off a target, carrying whether a card may cite it.

    `confirmed` is the whole point: an unconfirmed event is kept and returned, so it can be named
    as the research task it is, and never quoted as though the thing happened. `none_needed` marks
    the other way an event earns `confirmed=True`: its kind's row in `source-rules.md` states no
    confirmation move at all (`agency_posting`'s case, #101) — the event itself is the evidence, so
    the card cites it and says why rather than treating it as a research task.
    """

    kind: str
    date: str
    source: str
    url: str
    confirmed: bool
    confirmed_by_url: str | None
    none_needed: bool = False


@dataclass(frozen=True)
class BuyerWarmth:
    """One `buyers[]` row with its own warmth reading, joined by `firm` (#73, #125's field).

    A pre-#125 row with no structured `firm` (the backfill target-contract.md describes has not
    reached it yet) carries `firm=None` and `warmth=cannot_check` — this reader will not guess a
    firm out of `title`, the exact guess the structured field exists to replace.
    """

    name: str
    title: str
    firm: str | None
    why: str
    warmth: Warmth


@dataclass(frozen=True)
class CategoryRead:
    """Which role branches serve one (target, category), and what backs each.

    Only the branches decided PER CATEGORY live here. `posting` is a property of the target — its
    board and its `postings_seen` — so it is reported once on the target rather than repeated in
    every category's row, which said the same true thing four times and read as four facts.
    """

    category: str
    branches: tuple[str, ...]
    seats: tuple[str, ...]
    buyers: int
    suppressed_by_decay: bool = False


@dataclass
class TargetRead:
    """One target as `so-what` may (or may not) use it for one candidate."""

    id: str
    company: str
    eligible: bool
    excluded_because: str | None
    origin: str
    confirmed_events: tuple[Event, ...]
    unconfirmed_events: tuple[Event, ...]
    decays: str | None
    days_to_decay: int | None
    decayed: bool
    retrieved: str | None
    days_since_retrieved: int | None
    warmth: Warmth
    board_slug: str | None
    postings_seen: int
    posting_branch: str
    buyer_warmths: tuple[BuyerWarmth, ...] = field(default_factory=tuple)
    by_category: tuple[CategoryRead, ...] = field(default_factory=tuple)


@dataclass(frozen=True)
class PoolRecordRead:
    """One `pool/` JD record as `so-what` may render a card from, for one candidate (#74).

    The `pool_record` branch: no `confirmed_by` fence applies here — `poster: agency` never reaches
    `pool/` at all (`jd-input-contract.md`), so a record on file already cleared that gate, and
    `eligible` is only ever `False` for a file that cannot be read as a conforming record
    (`PoolRecordUnreadable`, raised before a `PoolRecordRead` exists). The role cell is `mandate`
    and `context`, verbatim, in place of an `implied_seats` cell; the company cell is this record's
    own structured fields — a cache as of `retrieved`, the same posture a target's company cell
    holds. `id` is the pool id `the-ledger.md`'s role side reads for this pair (#74's AC-1).
    """

    id: str
    title: str
    company: str
    mandate: str
    context: str
    source_url: str
    retrieved: str | None
    closes: str | None
    company_type: str | None
    company_stage: str | None
    sector: str | None
    requirements: tuple[dict, ...]
    evidence: tuple[dict, ...]
    warmth: Warmth


class TargetUnreadable(ValueError):
    """A file under `targets/` could not be read as a target record.

    Its own refusal rather than a skipped file: a target that vanishes from this reader is a company
    that silently stops being offered to the whole bench, which is exactly the "no silent skips"
    failure the working agreement names.
    """


class NoTargetsToRead(ValueError):
    """The targets directory does not exist, or holds no target files.

    The maximal case of the failure `TargetUnreadable` refuses one file for: without this, a
    mistyped `--targets` prints "0 of 0 target(s) may be shown" and exits 0, which reads as "this
    candidate has no pairs" — the most confident possible wrong answer, from the module whose whole
    reason to exist is that a wrong answer here is plausible rather than loud.
    """

    def __init__(self, directory: Path) -> None:
        """Name the directory, what was there, and that this is not the same as no pairs."""
        super().__init__(
            f"no target files under {directory} \N{EM DASH} that is not the same fact as this "
            "candidate having no pairs, so nothing is reported; check the path"
        )


class PoolRecordUnreadable(ValueError):
    """A file under `pool/` could not be read as a JD input contract record (#74).

    `TargetUnreadable`'s own posture, applied to the other half of the spec's `(candidate,
    target-or-pool-record)` input: a pool record that vanishes from this reader is a role that
    silently stops being offered, and `id`/`title`/`company`/`mandate`/`context` are the contract's
    own required narrative fields (`jd-input-contract.md`) — a record missing one is not a role this
    can render a card from.
    """


class NoPoolRecordsToRead(ValueError):
    """`--pool` was given but the directory does not exist, or holds no pool records (#74).

    Only raised when `--pool` is passed at all — omitting it means the caller is not asking for the
    pool-record branch, which is the ordinary case while `pool/` holds nothing on `main` (#74's own
    filing). Passed and empty is `NoTargetsToRead`'s same failure: a mistyped `--pool` should not
    read as "this candidate has no pool-record pairs".
    """

    def __init__(self, directory: Path) -> None:
        """Name the directory, what was there, and that this is not the same as no pairs."""
        super().__init__(
            f"no pool record files under {directory} \N{EM DASH} that is not the same fact as this "
            "candidate having no pool-record pairs, so nothing is reported; check the path"
        )


def read_warmth(relationships: Path, entity: str, slugify) -> Warmth:
    """`entity`'s warmth off `relationships.jsonl` now — `cannot_check` when nobody has said.

    **Later lines win.** The whole file is read and the last matching line is the answer, because a
    re-stated relationship is the current one — the same rule
    `../../recruiting-support/scripts/float.py`'s generated reader applies to this same file. Two
    readers of one file disagreeing about which line is current is a false claim to the operator
    about a live relationship, not a style difference.

    **Matched on `slugify(entity)`, not the raw string (#77).** `"BetterHelp, Inc."` on a target
    and `"BetterHelp"` in `relationships.jsonl` are the same company under `target-contract.md`'s
    own company-slug rule, and a person who wrote the relationship under the shorter name should
    not have it silently read `cannot_check` because a target file happens to carry the long one.
    `slugify` is `tools/check_targets.py`'s — the one implementation the target's own filename
    already has to agree with, never a second rule invented for this file.

    **An unreadable path refuses by name** (`skills/recruiting-support/references/
    relationships-contract.md`) — a missing `relationships.jsonl` is a mistyped `--relationships`,
    not the ordinary "nobody has recorded anything yet" state, which is an EMPTY file at that path
    and reads `cannot_check` exactly as before.
    """
    if not relationships.exists():
        raise WarmthRecordUnreadable(
            f"{relationships} does not exist — relationships.jsonl is a committed input "
            "(mcp/state_contract.json); an empty file at the path reads `cannot_check`, a missing "
            "path does not"
        )
    found = Warmth("cannot_check")
    for lineno, line in enumerate(relationships.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        found = _warmth_line(relationships, lineno, line, entity, slugify) or found
    return found


def _warmth_line(path: Path, lineno: int, line: str, entity: str, slugify) -> Warmth | None:
    """One line as `entity`'s reading, `None` when it is about somebody else.

    Both refusals are by line number rather than by skip: a relationship record silently dropped is
    the case where the next step claims a relationship nobody can find, and a `warm` with no
    `basis` is the bare assertion the record's own contract exists to make impossible.
    """
    try:
        row = json.loads(line)
    except ValueError as exc:
        raise WarmthRecordUnreadable(f"{path}, line {lineno}: not a warmth record ({exc})") from exc
    if slugify(row.get("entity") or "") != slugify(entity):
        return None
    reading = row.get("warmth", "cannot_check")
    if reading in ("warm", "cold") and not row.get("basis"):
        raise WarmthRecordUnreadable(
            f"{path}, line {lineno}: {entity!r} reads {reading!r} with no `basis` — that field is "
            "required so a warmth reading can never be a bare assertion "
            "(../../recruiting-support/SKILL.md, the warmth record)"
        )
    return Warmth(reading, row.get("basis"), row.get("recorded"))


def read_events(raw: list[dict], none_needed_kinds: frozenset[str] = frozenset()) -> tuple[tuple[Event, ...], tuple[Event, ...]]:
    """`raw` split into (confirmed, unconfirmed) — the fence, applied once, per event.

    Per-event and not per-target on purpose: a target carrying one confirmed and one unconfirmed
    event may be shown, and the card cites only the first. Collapsing that to a single verdict
    would either hide a real company or licence quoting an unconfirmed one.

    An event whose kind is in `none_needed_kinds` earns `confirmed=True` even with
    `confirmed_by: null` (#101) — its row in `source-rules.md` states the event itself is the
    whole confirmation, so citing it is not the guess the `confirmed_by` fence otherwise guards
    against.
    """
    confirmed, unconfirmed = [], []
    for item in raw:
        by = item.get("confirmed_by")
        kind = item.get("kind", "unruled")
        none_needed = kind in none_needed_kinds
        event = Event(
            kind=kind,
            date=item.get("date", ""),
            source=item.get("source", ""),
            url=item.get("url", ""),
            confirmed=bool(by) or none_needed,
            confirmed_by_url=(by or {}).get("url"),
            none_needed=none_needed,
        )
        (confirmed if event.confirmed else unconfirmed).append(event)
    return tuple(confirmed), tuple(unconfirmed)


def _days_between(iso: str | None, today: date, *, path: Path, field_name: str) -> int | None:
    """Days from `today` to `iso` (negative once past), or `None` when `iso` is absent.

    A malformed `iso` refuses naming `path` and `field` (#80) — `date.fromisoformat`'s own bare
    `ValueError` ("month must be in 1..12, not 13") names neither, and this module's whole
    discipline is refuse-by-name.
    """
    if not iso:
        return None
    try:
        return (date.fromisoformat(iso) - today).days
    except ValueError as exc:
        raise MalformedDate(f"{path}: {field_name} is not an ISO date: {iso!r} ({exc})") from exc


def exclusion(record: dict, confirmed: tuple[Event, ...]) -> str | None:
    """Why this target may not be shown at all, in one sentence — or `None` when it may.

    **`decays` is deliberately not here.** It suppresses the two branches whose claim is the event
    (see `read_category`'s `decayed` handling), never the whole target: `target-contract.md`
    states exactly one hard fence, `confirmed_by: null`, and its `decays` section states value
    rules and a reader rule (#72), not a suppression of the record itself. A decayed target with a
    live board still has postings whose freshness `check_posting_still_open` answers, and
    excluding it would hide them.
    """
    origin, events = record.get("origin"), record.get("events") or []
    if origin == "trigger" and not events:
        return "origin is `trigger` and it carries no event — its whole claim is missing (the target contract's own required row; `tools/check_targets.py` reds on it)"
    if events and not confirmed:
        return f"every one of its {len(events)} event(s) is `confirmed_by: null` — written and kept, never shown (target-contract.md), and confirming it is the research task"
    return None


def read_category(record: dict, category: str, decayed: bool) -> CategoryRead:
    """The branches that serve `category` at this target, from the record's own cell.

    `buyer_led` fires on an empty cell with buyers on file — which is the hand-off
    `target-contract.md` describes, but this reader **cannot tell it from a cell the source rule
    simply left empty**, because it does not read `source-rules.md`. The branch is reported and the
    caller is told to confirm it against `buyers[].why`, rather than the pair being dropped (worse)
    or the confirmation being implied (a claim this cannot make).
    """
    seats = tuple((record.get("implied_seats") or {}).get(category) or ())
    buyers = record.get("buyers") or []
    branches = []
    if seats:
        branches.append(IMPLIED_SEAT)
    elif buyers:
        branches.append(BUYER_LED)
    return CategoryRead(category, tuple(branches) if not decayed else (), seats, len(buyers), decayed and bool(branches))


def category_cells(record: dict) -> tuple[str, ...]:
    """The category keys this record carries, sorted — read off the record, never a list here.

    `implied_seats` is contracted to hold exactly the four categories and `tools/check_targets.py`
    reds when it does not, so the record is the true vocabulary. A hand-kept copy here would go on
    reporting four categories, exit 0, and silently omit a fifth for every candidate on the bench.
    """
    return tuple(sorted(record.get("implied_seats") or {}))


def _buyer_warmth(buyer: dict, relationships: Path, slugify) -> BuyerWarmth:
    """One `buyers[]` row with its own warmth reading, joined by `firm` (#73, #125's field).

    A row with no `firm` (a pre-#125 buyer target-contract.md's backfill note has not reached yet)
    reads `cannot_check` rather than guessing a firm out of `title` — the exact guess the
    structured field exists to replace.
    """
    firm = buyer.get("firm")
    return BuyerWarmth(
        name=buyer.get("name", ""),
        title=buyer.get("title", ""),
        firm=firm,
        why=buyer.get("why", ""),
        warmth=read_warmth(relationships, firm, slugify) if firm else Warmth("cannot_check"),
    )


def read_target(
    path: Path, relationships: Path, today: date, none_needed_kinds: frozenset[str], slugify
) -> TargetRead:
    """One target file into a `TargetRead` — the fence, the readings, and the branch table."""
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise TargetUnreadable(f"{path.name} could not be read as a target: {exc}") from exc
    confirmed, unconfirmed = read_events(record.get("events") or [], none_needed_kinds)
    days_to_decay = _days_between(record.get("decays"), today, path=path, field_name="decays")
    decayed = days_to_decay is not None and days_to_decay < 0
    excluded = exclusion(record, confirmed)
    since = _days_between(record.get("retrieved"), today, path=path, field_name="retrieved")
    board = record.get("board")
    board_slug = board.get("slug") if isinstance(board, dict) else None
    postings = record.get("postings_seen") or []
    if not postings:
        posting_branch = POSTING_NONE
    elif board_slug:
        posting_branch = POSTING_API_VERIFIABLE
    else:
        posting_branch = POSTING_UNVERIFIABLE_URL
    return TargetRead(
        id=record.get("id", path.stem),
        company=record.get("company", path.stem),
        eligible=excluded is None,
        excluded_because=excluded,
        origin=record.get("origin", ""),
        confirmed_events=confirmed,
        unconfirmed_events=unconfirmed,
        decays=record.get("decays"),
        days_to_decay=days_to_decay,
        decayed=decayed,
        retrieved=record.get("retrieved"),
        days_since_retrieved=None if since is None else -since,
        warmth=read_warmth(relationships, record.get("company", ""), slugify),
        board_slug=board_slug,
        postings_seen=len(postings),
        posting_branch=posting_branch,
        buyer_warmths=tuple(_buyer_warmth(b, relationships, slugify) for b in (record.get("buyers") or [])),
        by_category=tuple(read_category(record, c, decayed) for c in category_cells(record)),
    )


def read_targets(
    directory: Path, relationships: Path, today: date, none_needed_kinds: frozenset[str], slugify
) -> list[TargetRead]:
    """Every target on file, in id order. An unreadable file, or none at all, refuses by name."""
    paths = [p for p in sorted(directory.glob("*.json")) if not p.name.startswith(".")]
    if not paths:
        raise NoTargetsToRead(directory)
    return [read_target(p, relationships, today, none_needed_kinds, slugify) for p in paths]


_POOL_REQUIRED = ("id", "title", "company", "mandate", "context")


def read_pool_record(path: Path, relationships: Path, slugify) -> PoolRecordRead:
    """One `pool/` record into a `PoolRecordRead` — the `pool_record` branch's cells (#74).

    The narrative fields (`id`, `title`, `company`, `mandate`, `context`) are the JD input
    contract's own required set (`jd-input-contract.md`) and refuse by name when absent — a card
    built from a role with no mission or no context is the guess the contract exists to stop.
    Structured fields are read, never invented: absent is `None`, exactly the contract's own "null
    what the source does not support" rule.
    """
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise PoolRecordUnreadable(f"{path.name} could not be read as a pool record: {exc}") from exc
    missing = [key for key in _POOL_REQUIRED if not record.get(key)]
    if missing:
        raise PoolRecordUnreadable(
            f"{path.name} has no {missing} \N{EM DASH} the JD input contract's required narrative "
            "fields (jd-input-contract.md); a pool record missing one is not a role this can render "
            "a card from"
        )
    return PoolRecordRead(
        id=record["id"],
        title=record["title"],
        company=record["company"],
        mandate=record["mandate"],
        context=record["context"],
        source_url=record.get("source_url", ""),
        retrieved=record.get("retrieved"),
        closes=record.get("closes"),
        company_type=record.get("company_type"),
        company_stage=record.get("company_stage"),
        sector=record.get("sector"),
        requirements=tuple(record.get("requirements") or ()),
        evidence=tuple(record.get("evidence") or ()),
        warmth=read_warmth(relationships, record["company"], slugify),
    )


def read_pool_records(directory: Path, relationships: Path, slugify) -> list[PoolRecordRead]:
    """Every pool record on file, in id order. An unreadable file, or none at all, refuses by name."""
    paths = [p for p in sorted(directory.glob("*.json")) if not p.name.startswith(".")]
    if not paths:
        raise NoPoolRecordsToRead(directory)
    return [read_pool_record(p, relationships, slugify) for p in paths]


def profile_categories(profile: dict, vocabulary: tuple[str, ...]) -> tuple[str, ...] | None:
    """The profile's elicited categories, or `None` when it has none — never a guess.

    `category` is multi-valued by contract, so a bare string is read as a one-element list. A value
    outside `vocabulary` refuses by name rather than being dropped: `categories.md` says an outside
    value is "a refusal by name", and a silently ignored category is a candidate quietly configured
    as if they had never been asked.
    """
    value = profile.get("category")
    if not value:
        return None
    found = (value,) if isinstance(value, str) else tuple(value)
    unknown = [c for c in found if c not in vocabulary]
    if unknown:
        raise ValueError(
            f"profile category {unknown} is not one of {list(vocabulary)} — the vocabulary is "
            "declared in contract.json (query_fields.category) and argued in "
            "skills/recruiting-support/references/categories.md; no plan is written from a fifth value"
        )
    return found


def as_dict(read: TargetRead) -> dict:
    """One `TargetRead` as the JSON object `--json` prints."""
    return {
        "id": read.id,
        "company": read.company,
        "eligible": read.eligible,
        "excluded_because": read.excluded_because,
        "origin": read.origin,
        "confirmed_events": [vars(e) for e in read.confirmed_events],
        "unconfirmed_events": [vars(e) for e in read.unconfirmed_events],
        "decays": read.decays,
        "days_to_decay": read.days_to_decay,
        "decayed": read.decayed,
        "retrieved": read.retrieved,
        "days_since_retrieved": read.days_since_retrieved,
        "warmth": vars(read.warmth),
        "board_slug": read.board_slug,
        "postings_seen": read.postings_seen,
        "posting_branch": read.posting_branch,
        "buyer_warmths": [vars(b) | {"warmth": vars(b.warmth)} for b in read.buyer_warmths],
        "by_category": [
            vars(c) | {"branches": list(c.branches), "seats": list(c.seats)} for c in read.by_category
        ],
    }


def as_pool_record_dict(read: PoolRecordRead) -> dict:
    """One `PoolRecordRead` as the JSON object `--json` prints (#74)."""
    return {
        "id": read.id,
        "title": read.title,
        "company": read.company,
        "branch": POOL_RECORD,
        "mandate": read.mandate,
        "context": read.context,
        "source_url": read.source_url,
        "retrieved": read.retrieved,
        "closes": read.closes,
        "company_type": read.company_type,
        "company_stage": read.company_stage,
        "sector": read.sector,
        "requirements": list(read.requirements),
        "evidence": list(read.evidence),
        "warmth": vars(read.warmth),
    }


def _print_branches(cat: CategoryRead) -> None:
    """One category's row in the branch table, and what backs each branch it names."""
    if cat.suppressed_by_decay:
        print(f"    {cat.category:<22} suppressed — this target is past its `decays` date")
        return
    print(f"    {cat.category:<22} {', '.join(cat.branches) or 'no branch in this cell'}")
    for seat in cat.seats if IMPLIED_SEAT in cat.branches else ():
        print(f"      seat: {seat}")
    if BUYER_LED in cat.branches:
        print(f"      buyer-led candidate: the cell is empty and {cat.buyers} buyer(s) are on file.")
        print("      CONFIRM against `buyers[].why` that the source rule stated a BUYER in this")
        print("      cell — this reader does not read source-rules.md and cannot tell that from")
        print("      a cell the row simply left empty.")


def _print_readings(read: TargetRead) -> None:
    """One shown target's readings: warmth, what it may and may not cite, decay, and staleness."""
    basis = f" ({read.warmth.basis})" if read.warmth.basis else ""
    print(f"  shown. warmth of {read.company}: {read.warmth.reading}{basis}")
    for event in read.confirmed_events:
        if event.none_needed:
            print(f"  may cite: {event.kind} {event.date} via {event.source} — no confirmation needed: source-rules.md's `{event.kind}` row states none")
        else:
            print(f"  may cite: {event.kind} {event.date} via {event.source} — confirmed at {event.confirmed_by_url}")
    for event in read.unconfirmed_events:
        print(f"  MAY NOT CITE (research task): {event.kind} {event.date} via {event.source} — confirmed_by is null")
    if read.days_to_decay is None:
        print("  decays null — nothing expires this target and a human has to look")
    elif read.decayed:
        print(f"  DECAYED {read.decays} ({-read.days_to_decay}d ago) — the event-backed branches are suppressed; the board is not")
    else:
        print(f"  decays {read.decays} ({read.days_to_decay}d away)")
    print(f"  cached as of retrieved {read.retrieved} ({read.days_since_retrieved}d old) — never presented as current")
    if read.posting_branch == POSTING_API_VERIFIABLE:
        print(f"  branch `posting`: board {read.board_slug}, {read.postings_seen} posting(s) seen — RE-READ the board; the titles on file are a cache")
    elif read.posting_branch == POSTING_UNVERIFIABLE_URL:
        print(f"  branch `posting`: {read.postings_seen} posting(s) seen, NOT API-verifiable — board is null, so `posting_id` is a URL locator, never handed to `check_posting_still_open` (#102)")
    elif read.board_slug:
        print("  branch `posting`: none — board names a slug, but no posting has been seen on it")
    else:
        print("  branch `posting`: none — no board slug, and no posting seen")


def _print_target(read: TargetRead, categories: tuple[str, ...] | None) -> None:
    """One target: the fence verdict first, then — only if it may be shown — the rest."""
    print(f"\n{read.id}  ({read.company}, origin {read.origin})")
    if not read.eligible:
        print(f"  NOT SHOWN — {read.excluded_because}")
        return
    _print_readings(read)
    if not read.by_category:
        print("    (this record states no `implied_seats` cells at all — an `unruled` event; read it by hand)")
    for cat in read.by_category:
        _print_branches(cat)
        if categories and cat.category in categories:
            print("      ^ this candidate's elicited category")
    if any(BUYER_LED in c.branches for c in read.by_category):
        print("  NOTE: on a buyer-led branch the AUDIENCE is the buyer's firm, not this company, and")
        print("  outreach floor 5 is about the audience — so the warmth above is NOT the reading that")
        print("  governs. Per buyer, joined on the structured `firm` field (#73/#125), never guessed")
        print("  out of `title`:")
        for buyer in read.buyer_warmths:
            if buyer.firm:
                basis = f" ({buyer.warmth.basis})" if buyer.warmth.basis else ""
                print(f"    {buyer.name} — {buyer.title} at {buyer.firm}: warmth {buyer.warmth.reading}{basis} — why: {buyer.why}")
            else:
                print(f"    {buyer.name} — {buyer.title}: no structured `firm` on this row (a pre-#125 buyer) — read that firm's warmth yourself, by name, from relationships.jsonl")


def _print_pool_record(read: PoolRecordRead) -> None:
    """One pool record: the `pool_record` branch, role cell from `mandate`/`context` (#74)."""
    print(f"\n{read.id}  ({read.company}, branch {POOL_RECORD})")
    basis = f" ({read.warmth.basis})" if read.warmth.basis else ""
    print(f"  shown. warmth of {read.company}: {read.warmth.reading}{basis}")
    print(f"  company: {read.company} ({read.company_type}, {read.company_stage}, {read.sector}) — cached as of retrieved {read.retrieved}, never presented as current")
    print(f"  role ({read.title}): {read.mandate}")
    print(f"        {read.context}")
    print(f"  evidence: {read.source_url}" + (f" — closes {read.closes}" if read.closes else " — closes not stated"))
    for req in read.requirements:
        print(f"  requirement: {req.get('name')} ({req.get('field')}) requires one of {req.get('requires')} — read against the profile yourself; nothing marks this gate")
    print(f"  ledger role side for this pair: {read.id}")


def cmd_pairs(args: argparse.Namespace) -> int:
    """Print every target's fence verdict and branch table for one candidate, plus pool records."""
    try:
        profile = json.loads(Path(args.profile).read_text(encoding="utf-8"))
        vocabulary = tuple(
            json.loads(Path(args.contract).read_text(encoding="utf-8"))["query_fields"]["category"]["vocabulary"]
        )
    except (OSError, ValueError, KeyError) as exc:
        print(f"refused: cannot read the profile or the contract's category vocabulary: {exc}", file=sys.stderr)
        return 2
    try:
        check_targets_module = _load_check_targets()
        none_needed_kinds = _none_needed_kinds(check_targets_module)
        categories = profile_categories(profile, vocabulary)
        reads = read_targets(
            Path(args.targets),
            Path(args.relationships),
            datetime.now(timezone.utc).date(),
            none_needed_kinds,
            check_targets_module.slugify,
        )
        pool_reads = (
            read_pool_records(Path(args.pool), Path(args.relationships), check_targets_module.slugify)
            if args.pool
            else []
        )
    except (
        TargetUnreadable,
        NoTargetsToRead,
        PoolRecordUnreadable,
        NoPoolRecordsToRead,
        WarmthRecordUnreadable,
        MalformedDate,
        SourceRulesUnreadable,
        ValueError,
    ) as exc:
        print(f"refused: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps({
            "profile": profile.get("id"),
            "category": list(categories) if categories else None,
            "category_note": None if categories else CATEGORY_NOT_ASKED,
            "targets": [as_dict(r) for r in reads],
            "pool_records": [as_pool_record_dict(r) for r in pool_reads],
        }, indent=2))
        return 0
    print(f"candidate {profile.get('id')} — category: {', '.join(categories) if categories else CATEGORY_NOT_ASKED}")
    print(f"{sum(1 for r in reads if r.eligible)} of {len(reads)} target(s) may be shown.")
    for read in reads:
        _print_target(read, categories)
    if pool_reads:
        print(f"\n{len(pool_reads)} pool record(s) (branch {POOL_RECORD}):")
        for pool_read in pool_reads:
            _print_pool_record(pool_read)
    return 0


def main() -> int:
    """Parse arguments and run `pairs`."""
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("pairs", help="which targets may be shown for one candidate, and off which branch")
    p.add_argument("--profile", required=True, help="the candidate profile JSON this reads for")
    p.add_argument("--targets", required=True, help="the directory of targets to walk")
    p.add_argument(
        "--relationships",
        required=True,
        help="the warmth record, read at render time and never written",
    )
    p.add_argument("--contract", required=True, help="contract.json — declares the category vocabulary")
    p.add_argument(
        "--pool",
        default=None,
        help="the directory of pool records to walk for the pool_record branch (#74); omit for a "
        "target-only run",
    )
    p.add_argument("--json", action="store_true")
    p.set_defaults(fn=cmd_pairs)
    args = parser.parse_args()
    return args.fn(args)


if __name__ == "__main__":
    raise SystemExit(main())

# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Which (candidate, target) pairs `so-what` may render a card for, and off which role branch.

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

Plus `warmth`, read from `relationships.jsonl` **at render time and never stored** — the
`target-contract.md` "Read, never stored" row, which is where a reader inherits that line.

What it never does: draft, rank, judge, spend, or write. It calls no vendor tool and touches no
file. Whether a seat is really this candidate's seat, whether the *why now* sentence is honest, and
what to say to whom stay judgment — this is machinery.

Usage:
    pairs.py pairs --profile profiles/matt-fili.json --targets targets/ [--json]
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from pathlib import Path

# The three role branches, in the order §4.7 renders them.
POSTING, IMPLIED_SEAT, BUYER_LED = "posting", "implied_seat", "buyer_led"

CATEGORY_NOT_ASKED = (
    "not asked — a category is elicited, never inferred (categories.md), and `search-init` is what "
    "writes it. Every category's branch is reported below; picking one here would be the guess the "
    "elicited-never-inferred rule exists to stop."
)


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
    """A line in `relationships.jsonl` is not a warmth record this may act on.

    Refused by its 1-based line number rather than skipped — the posture
    `../../recruiting-support/scripts/float.py`'s own `read_warmth` holds over the same file, for
    the same reason: a relationship record silently dropped is exactly the case where the next
    step claims a relationship nobody can find. Degrading a broken line to `cannot_check` would
    be worse still, because `cannot_check` is a claim ("nobody has said") and this would be
    asserting it on someone's behalf.
    """


@dataclass(frozen=True)
class Event:
    """One event off a target, carrying whether a card may cite it.

    `confirmed` is the whole point: an unconfirmed event is kept and returned, so it can be named
    as the research task it is, and never quoted as though the thing happened.
    """

    kind: str
    date: str
    source: str
    url: str
    confirmed: bool
    confirmed_by_url: str | None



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
    posting_branch: bool
    by_category: tuple[CategoryRead, ...] = field(default_factory=tuple)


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


def read_warmth(relationships: Path, entity: str) -> Warmth:
    """`entity`'s warmth off `relationships.jsonl` now — `cannot_check` when nobody has said.

    **Later lines win.** The whole file is read and the last matching line is the answer, because a
    re-stated relationship is the current one — the same rule
    `../../recruiting-support/scripts/float.py`'s generated reader applies to this same file. Two
    readers of one file disagreeing about which line is current is a false claim to the operator
    about a live relationship, not a style difference.

    Matched on the `entity` field as written: only a person's own statement may put a line in that
    file, so the name they wrote is the name they meant. A missing or empty file is the ordinary
    state and reads `cannot_check`, which is not `cold`.
    """
    if not relationships.exists():
        return Warmth("cannot_check")
    found = Warmth("cannot_check")
    for lineno, line in enumerate(relationships.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        found = _warmth_line(relationships, lineno, line, entity) or found
    return found


def _warmth_line(path: Path, lineno: int, line: str, entity: str) -> Warmth | None:
    """One line as `entity`'s reading, `None` when it is about somebody else.

    Both refusals are by line number rather than by skip: a relationship record silently dropped is
    the case where the next step claims a relationship nobody can find, and a `warm` with no
    `basis` is the bare assertion the record's own contract exists to make impossible.
    """
    try:
        row = json.loads(line)
    except ValueError as exc:
        raise WarmthRecordUnreadable(f"{path}, line {lineno}: not a warmth record ({exc})") from exc
    if row.get("entity") != entity:
        return None
    reading = row.get("warmth", "cannot_check")
    if reading in ("warm", "cold") and not row.get("basis"):
        raise WarmthRecordUnreadable(
            f"{path}, line {lineno}: {entity!r} reads {reading!r} with no `basis` — that field is "
            "required so a warmth reading can never be a bare assertion "
            "(../../recruiting-support/SKILL.md, the warmth record)"
        )
    return Warmth(reading, row.get("basis"), row.get("recorded"))


def read_events(raw: list[dict]) -> tuple[tuple[Event, ...], tuple[Event, ...]]:
    """`raw` split into (confirmed, unconfirmed) — the fence, applied once, per event.

    Per-event and not per-target on purpose: a target carrying one confirmed and one unconfirmed
    event may be shown, and the card cites only the first. Collapsing that to a single verdict
    would either hide a real company or licence quoting an unconfirmed one.
    """
    confirmed, unconfirmed = [], []
    for item in raw:
        by = item.get("confirmed_by")
        event = Event(
            kind=item.get("kind", "unruled"),
            date=item.get("date", ""),
            source=item.get("source", ""),
            url=item.get("url", ""),
            confirmed=bool(by),
            confirmed_by_url=(by or {}).get("url"),
        )
        (confirmed if event.confirmed else unconfirmed).append(event)
    return tuple(confirmed), tuple(unconfirmed)


def _days_between(iso: str | None, today: date) -> int | None:
    """Days from `today` to `iso` (negative once past), or `None` when `iso` is absent."""
    return None if not iso else (date.fromisoformat(iso) - today).days


def exclusion(record: dict, confirmed: tuple[Event, ...]) -> str | None:
    """Why this target may not be shown at all, in one sentence — or `None` when it may.

    **`decays` is deliberately not here.** It suppresses the two branches whose claim is the event
    (see `decay_suppresses`), never the whole target: `target-contract.md` states exactly one hard
    fence, `confirmed_by: null`, and its `decays` section states value rules and a `verify.py`
    report, not a suppression. A decayed target with a live board still has postings whose freshness
    `check_posting_still_open` answers, and excluding it would hide them.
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


def read_target(path: Path, relationships: Path, today: date) -> TargetRead:
    """One target file into a `TargetRead` — the fence, the readings, and the branch table."""
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise TargetUnreadable(f"{path.name} could not be read as a target: {exc}") from exc
    confirmed, unconfirmed = read_events(record.get("events") or [])
    days_to_decay = _days_between(record.get("decays"), today)
    decayed = days_to_decay is not None and days_to_decay < 0
    excluded = exclusion(record, confirmed)
    since = _days_between(record.get("retrieved"), today)
    board = record.get("board") or {}
    postings = record.get("postings_seen") or []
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
        warmth=read_warmth(relationships, record.get("company", "")),
        board_slug=board.get("slug"),
        postings_seen=len(postings),
        posting_branch=bool(board.get("slug") and postings),
        by_category=tuple(read_category(record, c, decayed) for c in category_cells(record)),
    )


def read_targets(directory: Path, relationships: Path, today: date) -> list[TargetRead]:
    """Every target on file, in id order. An unreadable file, or none at all, refuses by name."""
    paths = [p for p in sorted(directory.glob("*.json")) if not p.name.startswith(".")]
    if not paths:
        raise NoTargetsToRead(directory)
    return [read_target(p, relationships, today) for p in paths]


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
        "by_category": [
            vars(c) | {"branches": list(c.branches), "seats": list(c.seats)} for c in read.by_category
        ],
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
    if read.posting_branch:
        print(f"  branch `posting`: board {read.board_slug}, {read.postings_seen} posting(s) seen — RE-READ the board; the titles on file are a cache")
    else:
        print("  branch `posting`: none — no board slug, or no posting seen on it")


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
        print("  governs. The target contract carries no structured firm field on a `buyers` row (the")
        print("  firm sits inside `title`), so this reader will not guess one: read that firm's warmth")
        print("  yourself, by name, from relationships.jsonl.")


def cmd_pairs(args: argparse.Namespace) -> int:
    """Print every target's fence verdict and branch table for one candidate."""
    try:
        profile = json.loads(Path(args.profile).read_text(encoding="utf-8"))
        vocabulary = tuple(
            json.loads(Path(args.contract).read_text(encoding="utf-8"))["query_fields"]["category"]["vocabulary"]
        )
    except (OSError, ValueError, KeyError) as exc:
        print(f"refused: cannot read the profile or the contract's category vocabulary: {exc}", file=sys.stderr)
        return 2
    try:
        categories = profile_categories(profile, vocabulary)
        reads = read_targets(Path(args.targets), Path(args.relationships), datetime.now(timezone.utc).date())
    except (TargetUnreadable, NoTargetsToRead, WarmthRecordUnreadable, ValueError) as exc:
        print(f"refused: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps({
            "profile": profile.get("id"),
            "category": list(categories) if categories else None,
            "category_note": None if categories else CATEGORY_NOT_ASKED,
            "targets": [as_dict(r) for r in reads],
        }, indent=2))
        return 0
    print(f"candidate {profile.get('id')} — category: {', '.join(categories) if categories else CATEGORY_NOT_ASKED}")
    print(f"{sum(1 for r in reads if r.eligible)} of {len(reads)} target(s) may be shown.")
    for read in reads:
        _print_target(read, categories)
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
    p.add_argument("--json", action="store_true")
    p.set_defaults(fn=cmd_pairs)
    args = parser.parse_args()
    return args.fn(args)


if __name__ == "__main__":
    raise SystemExit(main())

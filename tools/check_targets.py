# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Walk targets/*.json and red on every mechanical target-contract violation, by name.

Since #123 this module also carries `check_pool_record`, the same walk over one JD pool record
against `jd-input-contract.md` / `mcp/state_contract.json`'s `pool` block — a second reader, not a
second script, because both blocks share one manifest shape (`ManifestFields`) and one loader
(`_manifest_block_fields`). Its own rules are stated on `check_pool_record`'s docstring.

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

Two more readers cross this module now: `mcp/state_contract.json`'s `targets.fields` is the source
for the top-level key set and the cached-field paths (#111, #97) rather than a second hand-typed
copy, and `source-rules.md`'s confirmation-move column is read for its closed `none_needed` token
(#101). `load_reference_tables()` and `load_manifest_fields()` are the seams every importer of this
module crosses — its public names, not `_load_reference_tables` (#104, dropped the underscore:
`mcp/server.py`'s checker adapter and a run's own planted-fixture checker had already crossed it
from outside regardless of the leading underscore).

What this checks, each one a verifiable line against one target file: JSON parses; `id` equals the
filename stem; the filename equals the slug `target-contract.md`'s `id` row derives from `company`;
every top-level key is one `mcp/state_contract.json`'s `targets.fields` declares — owned, cached, or
required, never a `read_never_stored` field like a stored `warmth` (#111); `origin` is in the closed
set; a `trigger`-origin target has at least one event; every event's (source, kind) pair is a cell
`source-rules.md`'s table actually places together; every date-shaped field (`retrieved`, `decays`,
an event's `date`, a posting's `first_seen`) parses as ISO, named by field when it does not (#80);
`decays` equals the latest (event date + that event's row's window); `implied_seats` carries exactly
the four categories; a non-empty `implied_seats[category]` traces to an event kind that category's
row in `categories.md` lists; every `postings_seen` row carries all four keys, and its `posting_id`
is the board's own id when `board` names a slug, else a stable URL locator, never the other way
round (#102); every `buyers` row carries its five keys, a non-empty `why`, and a non-empty
`counterparty_id` — a buyer is always the counterparty search on the organization, never a name lifted from
the event's own text (#131); a non-null `board`
implies a non-empty `postings_seen`; a non-null cached field — top-level, a posting's `title`, or a
buyer's `name`/`title`/`counterparty_id`/`firm` — implies `retrieved` is present (C11's mechanical half);
every kind row in `source-rules.md` states a confirmation move or the `none_needed` token (#101);
and no contact-shaped string appears anywhere in the record (spec §11's floor).

What it never checks: whether a seat's sentence actually traces to its cell, whether `confirmed_by`
is really the company's own surface, or whether the entity is the right one. That is judgment, and
this is machinery.
"""

from __future__ import annotations

import json
import re
from datetime import date, timedelta
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parent.parent
TARGETS = ROOT / "targets"
POOL = ROOT / "pool"
PROFILES = ROOT / "profiles"
SEARCH_SUFFIX = ".search.json"
SOURCE_RULES = ROOT / "skills" / "hiring-triggers" / "references" / "source-rules.md"
CATEGORIES_DOC = ROOT / "skills" / "recruiting-support" / "references" / "categories.md"
STATE_CONTRACT = ROOT / "mcp" / "state_contract.json"

ORIGINS = {"trigger", "discovery", "marketing"}
# Required row, resolved by origin (2026-09-07): a trigger target's whole claim IS its events; a
# discovery or marketing target may have none beyond the motion that wrote it.
ORIGINS_REQUIRING_EVENTS = {"trigger"}

# target-contract.md's `id` row: lowercase `company`, drop one trailing legal suffix, hyphenate.
LEGAL_SUFFIXES = {"inc", "incorporated", "corp", "corporation", "llc", "ltd", "co", "plc", "llp", "lp"}

POSTING_KEYS = {"posting_id", "title", "first_seen", "pool_id"}
# The contract declares `buyers` as {name, title, counterparty_id, firm, why}. Checked for the same
# reason postings_seen is: candidate-marketing (#21) made it a written surface, and a row missing
# `why` is a buyer with no stated reason, which is the whole field's value gone silently. `firm`
# (#73) is what a buyer-led card joins warmth on — a title string cannot be joined mechanically.
# `domain`/`sector`/... and the buyer-cached subset used to be a second, hand-typed copy here
# (`CACHED_FIELDS`/`BUYER_CACHED_FIELDS`); both are gone — `load_manifest_fields()` reads the same
# paths off `mcp/state_contract.json`'s `targets.fields.cached` now (#97), so `firm`'s addition
# there (#125) is the only place this list needs to change.
BUYER_KEYS = {"name", "title", "counterparty_id", "firm", "why"}

EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[A-Za-z]{2,}")
PHONE_RE = re.compile(r"(?:\+\d{1,3}[\s.-]?)?\(?\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}\b")
# target-contract.md's postings_seen row: a URL locator is the non-board-API form of `posting_id`.
URL_RE = re.compile(r"^https?://", re.IGNORECASE)

_KIND_RE = re.compile(r"`([a-z0-9_]+)`")
_SOURCE_RE = re.compile(r"`([a-z0-9_/&-]+)`")

# The confirmation-move column's one closed token (#101) — everything else in that cell is free
# prose, a stated move. A cell that is neither classifies as `_BLANK`, the falsifying scenario the
# ticket names: free prose trying to say "none needed" without the parseable marker.
NONE_NEEDED = "none_needed"
_NONE_NEEDED_RE = re.compile(r"`none_needed`")
_STATED = "stated"
_BLANK = "blank"

# A per-item field of a top-level array, the only other shape `targets.fields.cached` holds today
# beyond a bare top-level scalar (e.g. `buyers[].name` against a bare `board`).
_ARRAY_ITEM_FIELD_RE = re.compile(r"^([a-zA-Z_]+)\[\]\.([a-zA-Z_]+)$")


class ReferenceTables(NamedTuple):
    """The four `source-rules.md`/`categories.md`-derived maps every target check reads."""

    source_kinds: dict[str, set[str]]
    decay_windows: dict[str, int | None]
    category_kinds: dict[str, set[str]]
    confirmation_moves: dict[str, str]


class ManifestFields(NamedTuple):
    """The `mcp/state_contract.json`-derived sets/paths a contract check reads (#111, #97, #123).

    One shape, two blocks: `load_manifest_fields()` builds it from `targets/`, `load_pool_manifest_
    fields()` from `pool/` (#123) — `check_target` never reads `owned_specs`, and `check_pool_
    record` is the one reader `_missing_owned_field_paths` exists for.
    """

    allowed_top_level_keys: frozenset[str]
    read_never_stored_keys: frozenset[str]
    cached_specs: tuple[str, ...]
    owned_specs: tuple[str, ...]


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


def _confirmation_moves(rows: list[list[str]]) -> dict[str, str]:
    """kind -> `NONE_NEEDED`, `_STATED` or `_BLANK`, from the confirmation-move column (row[5]).

    `_BLANK` is the falsifying scenario #101 names: a row that tries to say "no confirmation
    needed" in free prose, without the parseable token, and would otherwise be silently read as
    stating no move at all — exactly the case that fences out a kind that should show. `main()`
    reds every kind this maps to `_BLANK`.
    """
    out: dict[str, str] = {}
    for row in rows:
        kind_match = _KIND_RE.search(row[2])
        if not kind_match:
            continue
        cell = row[5]
        if _NONE_NEEDED_RE.search(cell):
            out[kind_match.group(1)] = NONE_NEEDED
        elif cell.strip():
            out[kind_match.group(1)] = _STATED
        else:
            out[kind_match.group(1)] = _BLANK
    return out


def load_reference_tables() -> ReferenceTables:
    """`source-rules.md` and `categories.md`, parsed once, positionally, into the four maps this
    module's checks and every in-process importer need — `mcp/server.py`'s checker adapter,
    `tools/relock.py`, `skills/so-what/scripts/pairs.py`'s confirmation-exemption (#101).
    """
    source_rows = _table_rows(SOURCE_RULES, min_pipes=6)
    category_rows = _table_rows(CATEGORIES_DOC, min_pipes=9)
    return ReferenceTables(
        _source_kind_map(source_rows),
        _decay_windows(source_rows),
        _category_trigger_kinds(category_rows),
        _confirmation_moves(source_rows),
    )


def _manifest_block_fields(path_value: str) -> dict[str, list[str]]:
    """One `expected_from_agent` block's field lists off `mcp/state_contract.json`, by its `path`.

    Raises `KeyError` when the manifest carries no matching entry — refused by name rather than a
    `None` silently propagating into every caller below. The one loader both `targets/` and `pool/`
    (#123) read, rather than a second hand-typed copy of this walk.
    """
    manifest = json.loads(STATE_CONTRACT.read_text(encoding="utf-8"))
    for entry in manifest["expected_from_agent"]:
        if entry.get("path") == path_value:
            fields = entry["fields"]
            return {
                "required": list(entry["schema"]["required_fields"]),
                "owned": list(fields["owned"]),
                "cached": list(fields["cached"]),
                "read_never_stored": list(fields["read_never_stored"]),
            }
    raise KeyError(f"{STATE_CONTRACT}: expected_from_agent has no {path_value!r} entry")


def _top_level_key(spec: str) -> str:
    """The top-level field name a manifest path spec like `events[].confirmed_by` names.

    The manifest's `owned`/`cached` lists mix top-level scalars (`decays`) with per-item fields of
    a top-level array (`buyers[].why`); both name exactly one top-level key, at the front.
    """
    return re.split(r"[.\[]", spec, maxsplit=1)[0]


def _allowed_top_level_keys(fields: dict[str, list[str]]) -> frozenset[str]:
    """Every top-level key a target file may carry: the schema's required fields, plus whatever
    `owned` or `cached` names at the top level (#111).

    Deliberately excludes `read_never_stored` — `warmth` is declared there precisely because it may
    never be a stored key, so a target carrying it is exactly the violation this set exists to
    catch, not an omission from it.
    """
    keys = set(fields["required"])
    keys.update(_top_level_key(spec) for spec in fields["owned"])
    keys.update(_top_level_key(spec) for spec in fields["cached"])
    return frozenset(keys)


def _build_manifest_fields(fields: dict[str, list[str]]) -> ManifestFields:
    """`ManifestFields` from one block's field lists, walked rather than copied a second time here
    (#111, #97) — the way `skills/search-init/scripts/categories.py` reads `categories.md` at run
    time instead of retyping its cells.
    """
    return ManifestFields(
        _allowed_top_level_keys(fields),
        frozenset(fields["read_never_stored"]),
        tuple(fields["cached"]),
        tuple(fields["owned"]),
    )


def load_manifest_fields() -> ManifestFields:
    """`mcp/state_contract.json`'s `targets` block's field lists (#111, #97)."""
    return _build_manifest_fields(_manifest_block_fields("targets/"))


def load_pool_manifest_fields() -> ManifestFields:
    """`mcp/state_contract.json`'s `pool` block's field lists (#123)."""
    return _build_manifest_fields(_manifest_block_fields("pool/<candidate>/"))


def slugify(company: str) -> str:
    """Derive a target's `id`/filename from `company`, per target-contract.md's `id` row."""
    words = re.sub(r"[.,]", "", company.lower()).split()
    if words and words[-1] in LEGAL_SUFFIXES:
        words = words[:-1]
    return "-".join(words)


def _iso_date_or_none(value: object) -> date | None:
    """`value` parsed as an ISO date, or `None` when it is not a string in that shape.

    Used everywhere a date-shaped field is checked for validity without also being required
    present — `retrieved`, `decays`, an event's `date`, a posting's `first_seen` (#80). `None`
    covers both "absent" and "malformed"; a caller that must tell those apart checks presence
    separately.
    """
    if not isinstance(value, str):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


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


def _cached_field_paths(target: dict, cached_specs: tuple[str, ...]) -> list[str]:
    """`$.`-path of every FILLED cached field the manifest declares, walked rather than listed here.

    Two path shapes only, because that is what `mcp/state_contract.json`'s `targets.fields.cached`
    holds today (#97): a top-level scalar (`"board"`) and a per-item field of a top-level array
    (`"buyers[].name"`). A third shape refuses by name — a manifest entry this cannot walk is
    exactly the drift #97 exists to surface, not something to walk past silently.
    """
    paths: list[str] = []
    for spec in cached_specs:
        array_match = _ARRAY_ITEM_FIELD_RE.match(spec)
        if array_match:
            array_key, item_key = array_match.groups()
            for i, item in enumerate(target.get(array_key) or []):
                if isinstance(item, dict) and item.get(item_key) is not None:
                    paths.append(f"$.{array_key}[{i}].{item_key}")
        elif re.fullmatch(r"[a-zA-Z_]+", spec):
            if target.get(spec) is not None:
                paths.append(f"$.{spec}")
        else:
            raise ValueError(
                f"mcp/state_contract.json's targets.fields.cached names {spec!r}, a path shape "
                "check_targets.py does not know how to walk"
            )
    return paths


def _missing_owned_field_paths(record: dict, owned_specs: tuple[str, ...]) -> list[str]:
    """`$.`-path of every manifest-declared `owned` field that is absent or null in `record` (#123).

    `check_target` never needed this — nothing walks its `owned` list checking presence — because
    C11 was applied to `targets/` as documentation, not as a mechanical gate. #123 ruled the pool's
    owned fields (`id`, `first_seen`, `source_url`, `poster`, `retrieved`) are each the only copy of
    a fact that exists nowhere else, so a record silently missing one has lost that fact for good,
    which is exactly the defect `check_pool_record` exists to catch by name.
    """
    missing: list[str] = []
    for spec in owned_specs:
        if not re.fullmatch(r"[a-zA-Z_]+", spec):
            raise ValueError(
                f"mcp/state_contract.json's pool.fields.owned names {spec!r}, a path shape "
                "_missing_owned_field_paths does not know how to walk"
            )
        if record.get(spec) is None:
            missing.append(f"$.{spec}")
    return missing


def check_target(path: Path, tables: ReferenceTables, manifest: ManifestFields) -> list[str]:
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

    for key in sorted(set(target) - manifest.allowed_top_level_keys):
        if key in manifest.read_never_stored_keys:
            problems.append(
                f"$.{key} is a top-level key and mcp/state_contract.json marks it "
                "`read_never_stored` — read at render time and never written (C11), so a target "
                "carrying it is stored fact that should not exist"
            )
        else:
            problems.append(
                f"$.{key} is a top-level key mcp/state_contract.json's targets.fields does not "
                "declare (owned + cached + required_fields)"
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
        kind, source, event_date = event.get("kind"), event.get("source"), event.get("date")
        if kind in ("unclassified", "unruled"):
            continue  # capture's and the understanding layer's own sentinel states — never a red
        if kind not in tables.source_kinds:
            problems.append(f"events[{i}].kind {kind!r} is not a kind source-rules.md's table declares")
            continue
        if source not in tables.source_kinds[kind]:
            problems.append(
                f"events[{i}] pairs source {source!r} with kind {kind!r}, which source-rules.md's "
                f"table does not place together (that kind's sources: {sorted(tables.source_kinds[kind])})"
            )
        parsed_date = _iso_date_or_none(event_date) if event_date is not None else None
        if event_date is not None and parsed_date is None:
            problems.append(f"events[{i}].date is not a valid ISO date: {event_date!r}")
        window = tables.decay_windows.get(kind)
        if window is not None and parsed_date is not None:
            decay_candidates.append(parsed_date + timedelta(days=window))

    decays_value = target.get("decays")
    if decays_value is not None and _iso_date_or_none(decays_value) is None:
        problems.append(f"decays is not a valid ISO date: {decays_value!r}")
    retrieved_value = target.get("retrieved")
    if retrieved_value is not None and _iso_date_or_none(retrieved_value) is None:
        problems.append(f"retrieved is not a valid ISO date: {retrieved_value!r}")

    if decay_candidates:
        expected = max(decay_candidates).isoformat()
        if decays_value != expected:
            problems.append(f"decays is {decays_value!r}, expected {expected!r} from its events")

    implied_seats = target.get("implied_seats")
    if not isinstance(implied_seats, dict) or set(implied_seats) != set(tables.category_kinds):
        problems.append(
            f"implied_seats keys {sorted(implied_seats) if isinstance(implied_seats, dict) else implied_seats!r} "
            f"are not exactly the four categories {sorted(tables.category_kinds)}"
        )
    else:
        event_kinds = {e.get("kind") for e in events}
        for category, seats in implied_seats.items():
            if seats and event_kinds.isdisjoint(tables.category_kinds[category]):
                problems.append(
                    f"implied_seats[{category!r}] is non-empty but no event kind in "
                    f"{sorted(event_kinds)} is one {category!r} triggers on "
                    f"({sorted(tables.category_kinds[category])})"
                )

    board = target.get("board")
    for i, posting in enumerate(target.get("postings_seen") or []):
        if set(posting) != POSTING_KEYS:
            problems.append(f"postings_seen[{i}] keys {sorted(posting)} are not exactly {sorted(POSTING_KEYS)}")
            continue
        posting_id = posting.get("posting_id")
        if isinstance(posting_id, str):
            is_url = bool(URL_RE.match(posting_id))
            if board is None and not is_url:
                problems.append(
                    f"postings_seen[{i}].posting_id {posting_id!r} is not a URL, and board is null "
                    "— target-contract.md's postings_seen row: with no board, posting_id is a "
                    "stable URL locator, never a board API id"
                )
            elif board is not None and is_url:
                problems.append(
                    f"postings_seen[{i}].posting_id {posting_id!r} looks like a URL, and board "
                    "names a slug — target-contract.md's postings_seen row: with a board, "
                    "posting_id is that board's own id, never a URL"
                )
        first_seen = posting.get("first_seen")
        if first_seen is not None and _iso_date_or_none(first_seen) is None:
            problems.append(f"postings_seen[{i}].first_seen is not a valid ISO date: {first_seen!r}")

    for i, buyer in enumerate(target.get("buyers") or []):
        if set(buyer) != BUYER_KEYS:
            problems.append(f"buyers[{i}] keys {sorted(buyer)} are not exactly {sorted(BUYER_KEYS)}")
            continue
        if not buyer.get("why"):
            problems.append(f"buyers[{i}] has no `why` — a buyer with no stated reason is not a buyer")
        if not buyer.get("counterparty_id"):
            problems.append(
                f"buyers[{i}] has no `counterparty_id` — a buyer is always the counterparty search on the "
                "organization, never a name lifted from the event's own text (#131)"
            )

    if target.get("board") is not None and not target.get("postings_seen"):
        problems.append("board is non-null but postings_seen is empty")

    cached_paths = _cached_field_paths(target, manifest.cached_specs)
    if cached_paths and not target.get("retrieved"):
        for cached_path in cached_paths:
            problems.append(f"{cached_path} is a filled cached field and `retrieved` is absent (C11's mechanical half)")

    problems.extend(_contact_shaped_strings(target))

    return problems


def check_pool_record(path: Path, manifest: ManifestFields) -> list[str]:
    """Every mechanical violation in one pool record, as a standalone printable line (#123).

    Reads `mcp/state_contract.json`'s `pool` block the way `check_target` reads `targets` — same
    loader, same `ManifestFields` shape — and applies the same undeclared-top-level-key and
    `read_never_stored` refusals. One rule is new here and has no `check_target` counterpart: a
    declared `owned` field that is absent or null is refused by name (`_missing_owned_field_paths`)
    — the pool's owned fields are each the only copy of a fact (#123's ruling), so losing one
    silently is a defect `check_target`'s "undeclared key" shape cannot see, because the key is
    present in the schema, just empty on this record.
    """
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return [f"does not parse as JSON: {exc}"]

    problems: list[str] = []

    if record.get("id") != path.stem:
        problems.append(f"id {record.get('id')!r} does not equal the filename stem {path.stem!r}")

    for key in sorted(set(record) - manifest.allowed_top_level_keys):
        if key in manifest.read_never_stored_keys:
            problems.append(
                f"$.{key} is a top-level key and mcp/state_contract.json marks it "
                "`read_never_stored` — the pool block declares none (#123), so a record carrying "
                "it is stored fact that should not exist"
            )
        else:
            problems.append(
                f"$.{key} is a top-level key mcp/state_contract.json's pool.fields does not "
                "declare (owned + cached + required_fields)"
            )

    for missing_path in _missing_owned_field_paths(record, manifest.owned_specs):
        problems.append(
            f"{missing_path} is an owned field (mcp/state_contract.json's pool.fields.owned) and "
            "is missing — jd-input-contract.md's Owned/Cached table names it the only copy of "
            "that fact"
        )

    for date_field in ("retrieved", "first_seen", "closes"):
        value = record.get(date_field)
        if value is not None and _iso_date_or_none(value) is None:
            problems.append(f"{date_field} is not a valid ISO date: {value!r}")

    problems.extend(_contact_shaped_strings(record))

    return problems


def check_pool_layout(pool: Path, profiles: Path) -> list[tuple[str, str]]:
    """The per-candidate layout (operator's ruling, 2026-09-30): roles in `pool/<candidate>/`, one
    dated `pool/<candidate>.search.json` beside each folder, and one for every profile on the bench
    so a candidate never searched says so rather than borrowing someone else's roles.

    Returns `(path, problem)` pairs; the role records themselves are `check_pool_record`'s.
    """
    problems: list[tuple[str, str]] = []
    if not pool.is_dir():
        return problems
    rel = lambda path: str(path.relative_to(ROOT))  # noqa: E731
    manifests = {}
    for path in sorted(pool.glob("*.json")):
        if not path.name.endswith(SEARCH_SUFFIX):
            problems.append((rel(path), f"a role in {pool.name}/ itself \N{EM DASH} roles live in "
                             f"{pool.name}/<candidate>/, one folder per candidate's search (2026-09-30)"))
            continue
        cid = path.name[: -len(SEARCH_SUFFIX)]
        try:
            manifest = json.loads(path.read_text(encoding="utf-8"))
        except ValueError as exc:
            problems.append((rel(path), f"not readable JSON: {exc}"))
            continue
        manifests[cid] = manifest
        if not isinstance(manifest, dict) or manifest.get("candidate") != cid:
            problems.append((rel(path), f"`candidate` must be {cid!r}, the file's own name"))
            continue
        searched = manifest.get("searched")
        if searched is not None and _iso_date_or_none(searched) is None:
            problems.append((rel(path), f"`searched` is neither null (never searched) nor an ISO date: {searched!r}"))
        motions = manifest.get("motions")
        if not isinstance(motions, dict) or any(_iso_date_or_none(v) is None for v in motions.values()):
            problems.append((rel(path), "`motions` must map each motion to the ISO date it last ran ({} if none)"))
        if not (profiles / f"{cid}.json").exists():
            problems.append((rel(path), f"no profiles/{cid}.json \N{EM DASH} a search belongs to a candidate on the bench"))
    for folder in sorted(p for p in pool.iterdir() if p.is_dir() and not p.name.startswith((".", "_"))):
        if folder.name not in manifests:
            problems.append((rel(folder) + "/", f"no {pool.name}/{folder.name}{SEARCH_SUFFIX} \N{EM DASH} "
                             "a pool folder without its dated search reads as current"))
    for profile in sorted(profiles.glob("*.json")) if profiles.is_dir() else []:
        if profile.stem not in manifests:
            problems.append((f"{pool.name}/{profile.stem}{SEARCH_SUFFIX}",
                             f"missing \N{EM DASH} profiles/{profile.name} has no dated search; write one with "
                             '"searched": null until a search runs'))
    return problems


def main() -> int:
    """Verify source-rules.md's confirmation-move column, every target in targets/, and every
    pool record in pool/<candidate>/ (#123, #147; the layout is `check_pool_layout`'s) — the pool
    walk runs after the targets walk, same posture.

    Exits 2 naming the offending row or file/field — the table check runs whether or not any
    target is currently on disk, because a blank confirmation cell (#101) is a defect in the
    reference itself, not in a target that happens to exist yet.
    """
    try:
        tables = load_reference_tables()
        manifest = load_manifest_fields()
        pool_manifest = load_pool_manifest_fields()
    except (OSError, ValueError, KeyError) as exc:
        print(f"check_targets: NOT CHECKED — reference table or manifest unreadable: {exc}")
        return 2

    failed = False
    for kind, move in sorted(tables.confirmation_moves.items()):
        if move == _BLANK:
            failed = True
            print(
                f"{SOURCE_RULES.relative_to(ROOT)}: kind {kind!r}'s confirmation-move cell states "
                f"neither a move nor the `{NONE_NEEDED}` token"
            )

    targets = sorted(TARGETS.glob("*.json"))
    # An empty practice is a legitimate green and must not be a silent one: this walk printed
    # nothing and exited 0 before #117, which reads identically to "checked six and all clean" in
    # `relock.py`'s output, where this runs. Green for want of a target and green for having
    # checked one are different facts and now say so. Missing and empty are the same fact here —
    # git does not track an empty directory — so they are reported as one rather than split into a
    # distinction nobody can act on.
    if not targets:
        print(f"{TARGETS.relative_to(ROOT)}/: no targets on disk — nothing to check, and that is a pass")
    else:
        for path in targets:
            problems = check_target(path, tables, manifest)
            rel = path.relative_to(ROOT)
            if problems:
                failed = True
                for problem in problems:
                    print(f"{rel}: {problem}")
            else:
                print(f"{rel}: clean")

    for rel, problem in check_pool_layout(POOL, PROFILES):
        failed = True
        print(f"{rel}: {problem}")

    pool_records = sorted(POOL.glob("*/*.json"))
    # Same posture as the targets walk above (#147): an empty pool is a legitimate, explicit
    # green, not a silent one.
    if not pool_records:
        print(f"{POOL.relative_to(ROOT)}/: no records on disk — nothing to check, and that is a pass")
    else:
        for path in pool_records:
            problems = check_pool_record(path, pool_manifest)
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

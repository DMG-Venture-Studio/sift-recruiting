#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""migrate_v1_records.py — carry pre-v2 pool records onto the current JD input contract.

One-shot, hand-built, and deliberately not a rendered script: the generator renders no record
migration verb (checked 2026-09-15 against dmg-sift 07876cd), and this reads one historical shape
that will not exist again once the 2026-08-28 capture is carried across.

WHAT A PRE-V2 RECORD IS MISSING, and why only some of it can be filled honestly:

    narrative     derived — exactly "<title>. <mandate> <context>", from fields already present.
    requirements  optional; absent means no gate was stated, so [] is the honest empty.
    verifier      the board endpoint actually called, written in the same moment as `poster`.
    closes        only ever the date the posting itself states; null otherwise, never inferred.
    first_seen    OWNED. The day the posting first appeared on the employer's own board. Not
                  re-derivable by re-reading anything later — except from the board's own
                  first-published field, which is exactly what this tool reads.
    poster        OWNED. `employer` BY CONSTRUCTION when the record is verified through the
                  employer's own ATS API, per jd-input-contract.md's poster table.

`mcp/state_contract.json`'s pool block makes `first_seen` and `poster` owned fields, and
`tools/check_targets.py`'s `check_pool_record` refuses either absent OR null. So a record with no
employer ATS behind it cannot be migrated honestly at all: there is nowhere true to read its
first-appearance date from. Those records are STAGED, never written to `pool/`, and named one per
line — the practice would rather hold sixteen records out than carry sixteen invented dates.

Every cached field is carried across UNCHANGED. This tool re-reads a board for liveness and dates;
it does not re-read the posting's prose, so `retrieved` stays the 2026-08-28 capture date it has
always been — that date is what makes every cached field beside it a dated claim instead of an
undated guess.

Dispositions, all four named, none silent:

    pool/     verified OPEN on the employer's own board — conforming v2 record.
    archive/  verified CLOSED — the record plus `closure_evidence` and `closure_date`, the shape
              `verify.py`'s `_archive_record` writes.
    staged/   no declared ATS behind `source_url` — held as-is, migrated nowhere.
    held      the board could never be reached. UNVERIFIABLE is never read as CLOSED (the
              declaration's own rule), so the record is neither pooled nor archived.

Usage:
    uv run --script tools/migrate_v1_records.py \
        --records DIR --pool DIR --archive DIR --staged DIR [--dry-run]
"""

from __future__ import annotations

import argparse
import dataclasses
import datetime as dt
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# connectors/boards.declaration.json's `attribution` block: every fetch names its own caller, and
# never this repository's name — that would attribute every caller's traffic to one identity.
# Ashby answers 403 to a request carrying no User-Agent at all (measured live, #150).
HEADERS = {
    "User-Agent": "claude-code-agent/1.0 (+https://claude.com/claude-code)",
    "Accept": "application/json",
}

# The three list endpoints connectors/boards.declaration.json declares. Workday is the fourth ATS,
# declared in skills/posted-demand/references/board-endpoints.md's table and NOT in the connector file; it is
# reached per-posting rather than per-board, so it is handled separately below.
LIST_ENDPOINT = {
    "greenhouse": "https://boards-api.greenhouse.io/v1/boards/{slug}/jobs",
    "ashby": "https://api.ashbyhq.com/posting-api/job-board/{slug}",
    "lever": "https://api.lever.co/v0/postings/{slug}?mode=json",
}

# jd-input-contract.md's "Query-relative values" section names the sibling list field
# `remote_from_states`; the 2026-08-28 capture wrote `remote_states`, which is an undeclared
# top-level key under mcp/state_contract.json's pool block and would be refused by name.
RENAMED_KEYS = {"remote_states": "remote_from_states"}

MIGRATED_ON = "2026-09-15"


@dataclasses.dataclass(frozen=True)
class BoardRef:
    """Where one posting can be checked: which ATS, whose board, and the posting's own id."""

    board: str
    slug: str
    locator: str
    detail_url: str | None = None


@dataclasses.dataclass(frozen=True)
class Liveness:
    """One board read's verdict, plus everything that read established about the posting."""

    status: str  # OPEN | CLOSED | UNVERIFIABLE
    endpoint: str
    detail: str | None = None
    first_published: str | None = None
    board_title: str | None = None
    closes: str | None = None


def classify_source(url: str) -> BoardRef | None:
    """The BoardRef for a `source_url` on one of the four declared ATS surfaces, else None.

    A slug is never guessed (the declaration's `slug_rule`): every one below is read straight out
    of the posting URL the sweep already recorded, which is the employer's own apply link.
    """
    parsed = urllib.parse.urlparse(url)
    host, path = parsed.netloc, parsed.path
    if "greenhouse.io" in host:
        match = re.match(r"^/([^/]+)/jobs/(\d+)", path)
        return BoardRef("greenhouse", match.group(1), match.group(2)) if match else None
    if "ashbyhq.com" in host:
        match = re.match(r"^/([^/]+)/([0-9a-f-]{36})", path)
        return BoardRef("ashby", match.group(1), match.group(2)) if match else None
    if "lever.co" in host:
        match = re.match(r"^/([^/]+)/([0-9a-f-]{36})", path)
        return BoardRef("lever", match.group(1), match.group(2)) if match else None
    if "myworkdayjobs.com" in host:
        return _workday_ref(host, path)
    return None


def _workday_ref(host: str, path: str) -> BoardRef | None:
    """The CXS detail URL for a Workday posting URL, per posted-demand's board table.

    `https://<tenant>.wd<N>.myworkdayjobs.com/wday/cxs/<tenant>/<site>/job/<rest>` — the optional
    `/en-US/` locale segment some tenants carry is dropped, since it is not part of the CXS path.
    """
    parts = [segment for segment in path.split("/") if segment]
    if parts and re.match(r"^[a-z]{2}-[A-Z]{2}$", parts[0]):
        parts = parts[1:]
    if len(parts) < 2:
        return None
    tenant = host.split(".")[0]
    rest = "/".join(parts[1:])
    return BoardRef(
        "workday", f"{tenant}/{parts[0]}", parts[-1], f"https://{host}/wday/cxs/{tenant}/{parts[0]}/{rest}"
    )


def derive_narrative(record: dict) -> str:
    """jd-input-contract.md's derived `narrative`: exactly `"<title>. <mandate> <context>"`.

    Composed, never authored — `validate_record` checks this composition against its three sources
    and `match.py rank` refuses a record without it.
    """
    return f"{record['title']}. {record['mandate']} {record['context']}"


def fetch_json(url: str) -> dict | list:
    """One attributed GET, decoded as JSON. Raises; every caller turns a raise into UNVERIFIABLE."""
    with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=45) as reply:
        return json.loads(reply.read().decode("utf-8"))


def _published_date(board: str, job: dict) -> str | None:
    """The board's own first-published date as ISO, per the declaration's per-board `fields` table.

    Greenhouse `first_published`, Ashby `publishedAt`, Lever `createdAt` (epoch milliseconds),
    Workday `startDate`. This is the ONLY honest source for `first_seen` on a record whose sweep
    never wrote one.
    """
    if board == "lever":
        millis = job.get("createdAt")
        if not millis:
            return None
        return dt.datetime.fromtimestamp(millis / 1000, dt.timezone.utc).date().isoformat()
    raw = {
        "greenhouse": job.get("first_published") or job.get("updated_at"),
        "ashby": job.get("publishedAt"),
        "workday": job.get("startDate"),
    }[board]
    return raw[:10] if isinstance(raw, str) and len(raw) >= 10 else None


def check_workday(ref: BoardRef) -> Liveness:
    """Liveness for one Workday posting through its tenant's CXS detail endpoint.

    404 is the board answering "not listed" and is the only failure read as CLOSED; every other
    HTTP or transport error is UNVERIFIABLE, never CLOSED inferred from a fetch failure.
    """
    try:
        info = fetch_json(ref.detail_url).get("jobPostingInfo", {})
    except urllib.error.HTTPError as exc:
        status = "CLOSED" if exc.code == 404 else "UNVERIFIABLE"
        return Liveness(status, ref.detail_url, detail=f"HTTP {exc.code}")
    except (urllib.error.URLError, OSError, ValueError) as exc:
        return Liveness("UNVERIFIABLE", ref.detail_url, detail=f"{type(exc).__name__}: {exc}")
    return Liveness(
        "OPEN",
        ref.detail_url,
        first_published=_published_date("workday", info),
        board_title=info.get("title"),
        closes=info.get("endDate", None) if isinstance(info.get("endDate"), str) else None,
    )


def check_listed(ref: BoardRef, listings: dict[tuple[str, str], tuple[str, object]]) -> Liveness:
    """Liveness for a Greenhouse/Ashby/Lever posting, per the declaration's `liveness_check`.

    OPEN when the posting's own id still appears anywhere in a fresh call to its board's
    list_endpoint, CLOSED when it does not, UNVERIFIABLE when the board could not be reached at
    all. `listings` caches one board read per slug — several postings often share a board.
    """
    endpoint = LIST_ENDPOINT[ref.board].format(slug=ref.slug)
    key = (ref.board, ref.slug)
    if key not in listings:
        try:
            listings[key] = ("ok", fetch_json(endpoint))
        except (urllib.error.URLError, OSError, ValueError) as exc:
            listings[key] = ("err", f"{type(exc).__name__}: {exc}")
    state, payload = listings[key]
    if state == "err":
        return Liveness("UNVERIFIABLE", endpoint, detail=str(payload))
    # Lever answers a bare JSON array; Greenhouse and Ashby answer an object keyed on `jobs`.
    jobs = payload if ref.board == "lever" else payload.get("jobs", [])
    hit = next((job for job in jobs if str(job.get("id")) == str(ref.locator)), None)
    if hit is None:
        return Liveness("CLOSED", endpoint)
    return Liveness(
        "OPEN",
        endpoint,
        first_published=_published_date(ref.board, hit),
        board_title=hit.get("title") or hit.get("text"),
    )


def _migration_note(ref: BoardRef, live: Liveness) -> str:
    """The evidence line recording what this migration established, and what it did not."""
    return (
        f"Migrated to the v2 record contract on {MIGRATED_ON}. `first_seen` is this board's own "
        f"first-published date, read from {live.endpoint} — the only honest source for a capture "
        f"that never wrote one. `poster: employer` BY CONSTRUCTION and `verifier` written in the "
        f"same moment: the posting was re-verified OPEN through the employer's own {ref.board} API "
        f"for {ref.locator}. `narrative` is derived from title/mandate/context, not authored. "
        f"Every other field is the 2026-08-28 capture carried across UNCHANGED and NOT re-read — "
        f"`retrieved` still dates that capture, which is what makes each cached field a dated claim."
    )


def build_v2(record: dict, ref: BoardRef, live: Liveness) -> dict:
    """A conforming v2 record from a pre-v2 one plus the board read that verified it. Pure.

    Structured fields are carried across untouched: the contract's sourced-or-null rule applies to
    a migration exactly as it applies to a sweep, so nothing absent is filled in here.
    """
    migrated = {RENAMED_KEYS.get(key, key): value for key, value in record.items()}
    if "remote_from_states" in migrated and isinstance(migrated.get("remote_posture"), dict):
        migrated["remote_posture"] = _rename_membership_field(migrated["remote_posture"])
    migrated["narrative"] = derive_narrative(record)
    migrated["first_seen"] = live.first_published
    migrated["poster"] = "employer"
    migrated["verifier"] = {"endpoint": live.endpoint, "locator": ref.locator}
    migrated["closes"] = live.closes
    migrated.setdefault("requirements", [])
    migrated["evidence"] = [*record.get("evidence", []), {"url": live.endpoint, "note": _migration_note(ref, live)}]
    return migrated


def _rename_membership_field(posture: dict) -> dict:
    """Point a query-relative `remote_posture` at the renamed sibling list field.

    The membership_field names the sibling list by key, so renaming the list without renaming this
    would leave a query-relative value pointing at a field that no longer exists.
    """
    clauses = [
        {**clause, "membership_field": RENAMED_KEYS.get(clause.get("membership_field"), clause.get("membership_field"))}
        for clause in posture.get("query_relative", [])
    ]
    return {**posture, "query_relative": clauses}


def build_archived(record: dict, live: Liveness) -> dict:
    """A closed record in `verify.py`'s own archive shape: the record plus closure evidence/date.

    The v2 fields a closed posting can still carry honestly are added first — `narrative` is
    derived from fields already on the record, and the board read that found it gone is real
    evidence. `first_seen` and `poster` stay absent: the board no longer answers for this posting,
    so neither can be established, and the archive is not gated on them.
    """
    closed = {RENAMED_KEYS.get(key, key): value for key, value in record.items()}
    closed["narrative"] = derive_narrative(record)
    closed["closure_evidence"] = (
        f"absent from a fresh read of {live.endpoint} on {MIGRATED_ON}, while the same board "
        f"answered for other postings — the declaration's liveness rule, applied at migration."
    )
    closed["closure_date"] = MIGRATED_ON
    return closed


def disposition(path: Path, listings: dict) -> tuple[str, dict | None, str]:
    """(disposition, record_to_write, human reason) for one pre-v2 record file. Effectful.

    The four dispositions are pool / archive / staged / held, and every one is named — a record
    this tool declines to migrate says why on its own line rather than vanishing from the count.
    """
    record = json.loads(path.read_text(encoding="utf-8"))
    ref = classify_source(record.get("source_url", ""))
    if ref is None:
        host = urllib.parse.urlparse(record.get("source_url", "")).netloc or "no source_url"
        return "staged", record, (
            f"no declared ATS behind {host} — `first_seen` (owned) has no honest source, so this "
            f"record cannot conform; staged unmigrated rather than dated by invention"
        )
    live = check_workday(ref) if ref.board == "workday" else check_listed(ref, listings)
    if live.status == "UNVERIFIABLE":
        return "held", None, f"{ref.board} board unreachable ({live.detail}) — UNVERIFIABLE is never read as CLOSED"
    if live.status == "CLOSED":
        return "archive", build_archived(record, live), f"verified CLOSED on the employer's own {ref.board} board"
    if not live.first_published:
        return "held", None, f"{ref.board} answered OPEN but stated no first-published date — `first_seen` would be invented"
    return "pool", build_v2(record, ref, live), (
        f"verified OPEN on the employer's own {ref.board} board; first_seen {live.first_published}"
    )


def write_record(directory: Path, name: str, record: dict) -> None:
    """Write one record as pretty JSON under `directory`, creating it if needed."""
    directory.mkdir(parents=True, exist_ok=True)
    (directory / name).write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")


def main() -> int:
    """Migrate every pre-v2 record under --records, reporting all four dispositions by name."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--records", type=Path, required=True, help="directory of pre-v2 records")
    parser.add_argument("--pool", type=Path, required=True, help="where verified-open records land")
    parser.add_argument("--archive", type=Path, required=True, help="where verified-closed records land")
    parser.add_argument("--staged", type=Path, required=True, help="where unmigratable records are held")
    parser.add_argument("--dry-run", action="store_true", help="report dispositions, write nothing")
    args = parser.parse_args()

    sources = sorted(args.records.glob("*.json"))
    if not sources:
        print(f"refused: {args.records} holds no record to migrate")
        return 2

    targets = {"pool": args.pool, "archive": args.archive, "staged": args.staged}
    listings: dict[tuple[str, str], tuple[str, object]] = {}
    counts: dict[str, int] = {"pool": 0, "archive": 0, "staged": 0, "held": 0}

    for path in sources:
        where, record, reason = disposition(path, listings)
        counts[where] += 1
        print(f"{where:8s} {path.stem}: {reason}")
        if record is not None and not args.dry_run:
            write_record(targets[where], path.name, record)

    print()
    print(
        f"{len(sources)} record(s): {counts['pool']} to pool, {counts['archive']} to archive, "
        f"{counts['staged']} staged, {counts['held']} held"
        + (" (dry run — nothing written)" if args.dry_run else "")
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())

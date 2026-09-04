# /// script
# requires-python = ">=3.11"
# dependencies = ["fastmcp>=3,<4", "fastembed>=0.4,<1", "numpy>=1.26,<3", "starlette>=0.40,<2"]
# ///
"""The recruiting pool and bench as MCP tools, for an agent that speaks protocol.

Every tool here drives one of the nine rendered scripts beside it, as a subprocess, with the same
arguments the skill tells a person to type. That is the whole design: the two surfaces cannot
disagree about ranking, marks, tiers or the ledger, because there is only one implementation and
neither surface is it. A judgment reaches judgments.jsonl through `record.py` and nowhere else —
including from here, including through `board.py sync`, which writes through that same path.

Directories come from $RECRUITING_POOL_DIR / $RECRUITING_BENCH_DIR / $RECRUITING_JUDGMENTS and the
matching contract from $RECRUITING_CONTRACT (the plugin manifest sets the pool to the plugin's own
pool/). The dependency ranges above carry upper bounds on purpose: the generator's own 2026-08-31
incident was an unbounded dependency publishing a new major that broke every fresh install while
the lockfile kept the tests green. `starlette` is declared because the HTTP transport below imports
it directly, and its range spans 0.x and 1.x on purpose: a tighter `<1` was measured, on 2026-09-01,
to drag fastmcp itself from 3.4.7 down to 3.4.0 — the same failure mode from the other end.

This is the tiny-corpus shape of the sift served protocol: the scoping verdict (no-infra.md) said
no service and no store, and this server honors it — everything runs in-process on request.

**What this server no longer does, said out loud.** The retired hand-built `match.py` carried a
`validate` verb that checked a JD against this practice's field vocabulary (the enums, the required
narrative fields, the query-relative object form, the requirements shape) and a `stats` verb that
reported staleness. Neither has a rendered counterpart. `validate_record` below now checks only
what the rendered scripts themselves require, `pool_stats` no longer reports staleness (that moved
to `verify.py`, which is where the rendered surface puts it), and both say so in their own output
rather than letting a caller read a narrower check as the old one. See
`field-reports/2026-09-01-round5-promotion.md`: the record-contract check is finding 3 (dmg-sift
#465) and `stats` is already owned by dmg-sift #389.
"""

from __future__ import annotations

import hmac
import json
import os
import subprocess
import sys
import tempfile
from collections.abc import Sequence
from pathlib import Path

from fastmcp import FastMCP
from fastmcp.server.providers.skills import SkillsDirectoryProvider
from starlette.middleware import Middleware

ROOT = Path(__file__).resolve().parent.parent

INSTRUCTIONS = (
    "Ranks a pool of job descriptions against candidate profiles, and records human judgments "
    "about pairs.\n\n"
    "Start with pool_stats(). It tells you how many records exist, which is the denominator on "
    "every claim you are about to make: a ranking is 'closest of the N on file', never 'best in "
    "the market'.\n\n"
    "This server does NOT source roles. There is no crawler and no search. The pool is a directory "
    "someone filled; list_board_openings reads ONE employer's board that you name and discovers "
    "nothing. An empty pool refuses by name rather than returning an empty ranking.\n\n"
    "YOU MUST SUPPLY RECORD TEXT YOURSELF. match_roles takes a whole candidate profile as JSON and "
    "match_bench takes a whole JD. There is no getter \u2014 nothing here returns a stored record "
    "\u2014 so if you cannot read the file, say so rather than ranking on a placeholder. A ranking "
    "over invented text is noise with a score attached.\n\n"
    "Every ranking carries a `warnings` list. Read it and pass it on: it is where 'these are "
    "fixtures, not live openings' and 'this profile has no resume on file' get said. A refused call "
    "returns {'refused': <reason>} as a value, not an exception \u2014 check for that key.\n\n"
    "record_judgment is the only write path. Both ids must name records that exist; unlisted=True "
    "lifts the machine-snapshot requirement, never that check.\n\n"
    "The full contract is served beside this server as skills \u2014 read "
    "skill://recruiting-service/SKILL.md first."
)
"""What a cold client is told before it calls anything (dmg-sift legibility audit, 2026-09-04).

The audit's finding was that this server sent a name and nothing else, so an agent's entire
onboarding was nine tool descriptions in registration order. A trial agent with no context then
ranked a candidate against three fixtures on placeholder text and called the result a match.

Every paragraph here is one thing that trial got wrong, in the order it went wrong. The
supply-your-own-text paragraph is shouted because it is a MISSING CAPABILITY, not a missing
explanation: until a record getter exists, an honest caller cannot rank a record it cannot read,
and this block is the only place that is said before the mistake."""

mcp = FastMCP(
    "recruiting-match",
    instructions=INSTRUCTIONS,
    # The 32 files of guidance in skills/ were unreachable by every remote caller: files do not
    # cross an MCP wire, so the skill written FOR headless agents was readable by everyone except
    # headless agents. `supporting_files` defaults to "template", which is progressive disclosure —
    # a client sees SKILL.md and a _manifest, then reads the manifest to decide what else to fetch.
    providers=[SkillsDirectoryProvider(roots=ROOT / "skills")],
)
SCRIPTS = ROOT / "skills" / "recruiting-support" / "scripts"
# Long enough for a first run to download the embedding model (~100 MB, once) and still bounded:
# a hung subprocess must surface as a refusal, never as a tool that never answers.
TIMEOUT = 600


def _pool_dir() -> Path:
    """The JD pool every tool reads — one source of truth with the CLI scripts."""
    return Path(os.environ.get("RECRUITING_POOL_DIR", ROOT / "pool"))


def _bench_dir() -> Path:
    """The candidate bench every tool reads."""
    return Path(os.environ.get("RECRUITING_BENCH_DIR", ROOT / "profiles"))


def _ledger() -> Path:
    """The judgments ledger. Every write to it goes through record.py, from every surface."""
    return Path(os.environ.get("RECRUITING_JUDGMENTS", "judgments.jsonl"))


def _contract() -> Path:
    """The matching contract whose dimensions become the marks on every ranked row."""
    return Path(os.environ.get("RECRUITING_CONTRACT", ROOT / "contract.json"))


# MCP tool annotations — the service stating its own read/write contract in the protocol's own
# field, so a client can enforce a read-only binding in code instead of in prose. Four hints, spec
# names: readOnlyHint, destructiveHint, idempotentHint, openWorldHint.
#
# HONESTY NOTE on readOnlyHint for the ranking tools. match_roles, match_bench and calibrate write
# a derived embedding cache beside the pool so a settled corpus is not re-embedded every call.
# They are marked read-only anyway, deliberately: the hint's job is to say whether a tool changes
# state the CALLER cares about — the corpus, the bench, the ledger — and a regenerable cache is
# none of those. Marking them false would exclude every ranking tool from a read-only binding and
# make the binding useless, which is plainly not what the field is for. Said out loud here rather
# than left for someone to discover.
READ_ONLY = {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True}
READ_ONLY_EXTERNAL = READ_ONLY | {"openWorldHint": True}  # reaches a third-party board API
# record_judgment is the only write. It APPENDS to the ledger and never overwrites, so it is not
# destructive; it is not idempotent, because recording the same judgment twice is two rows.
APPEND_ONLY = {
    "readOnlyHint": False, "destructiveHint": False,
    "idempotentHint": False, "openWorldHint": False,
}

class Refused(Exception):
    """A script refused by name. Carried as a value to the caller, never as a traceback."""


def _run(script: str, *args: str, stdin: str | None = None) -> str:
    """One rendered script, run the way the skill documents it. Its refusal becomes ours."""
    run = subprocess.run(  # noqa: S603 -- our own rendered sibling scripts, fixed argv
        ["uv", "run", "--script", str(SCRIPTS / script), *args],
        capture_output=True,
        text=True,
        input=stdin,
        timeout=TIMEOUT,
        check=False,
    )
    if run.returncode != 0:
        raise Refused((run.stderr or run.stdout).strip()[:2000] or f"{script} exited {run.returncode}")
    return run.stdout


def _query_file(record_json: str, tmp: Path) -> Path:
    """One record handed over as a JSON string, on disk where a script can read it."""
    path = tmp / "query.json"
    path.write_text(record_json, encoding="utf-8")
    return path


FIXTURE_KEY = "fixture"
FIXTURE_COMPANY_MARK = "(example)"


def _is_fixture(raw: object) -> bool:
    """Whether a record says it is a fixture rather than a live opening.

    Two tells, because the explicit one is new and the fixtures already on disk predate it: the
    record declares `fixture: true`, or its `company` carries this repository's own "(example)"
    mark. Either is enough; neither is inferred from anything else.
    """
    if not isinstance(raw, dict):
        return False
    return bool(raw.get(FIXTURE_KEY)) or FIXTURE_COMPANY_MARK in str(raw.get("company", ""))


def _profile_warnings(raw: object) -> list[str]:
    """What a caller must say out loud about the profile it just ranked with.

    Not refusals — every one of these is a ranking worth running. They are the facts that change
    what the result MEANS, and that no reader of the rows can recover afterwards. Absent, a caller
    presents a ranking built on a narrative nobody sourced as though it were built on a resume.
    """
    if not isinstance(raw, dict):
        return []
    warnings = []
    if str(raw.get("elicitation_status", "")) != "elicited":
        warnings.append(
            "this profile is not marked elicited, so its preferences were not gathered through the "
            "playbook and float.py would refuse to float this candidate without --unelicited; the "
            "ranking still ran, and every preference on it is one nobody confirmed"
        )
    if not str(raw.get("resume_source", "")).strip():
        warnings.append(
            "no resume_source on this profile: the narrative this ranking embedded came from "
            "somewhere else — a conversation, an email body, a description. Say so when you "
            "present these results; the ranking cannot tell you how good its own input was"
        )
    if not raw.get("preferences"):
        warnings.append(
            "this profile states no preferences, so no row carries a mark; absence of marks means "
            "'never asked', not 'checked and fine', and the whole ordering is narrative similarity"
        )
    return warnings


def _fixture_warnings(directory: Path, ranked_ids: Sequence[str]) -> list[str]:
    """Which of the ranked records are fixtures, named, so a caller cannot report them as openings.

    The 2026-09-04 audit's first finding: three seeded example JDs were ranked and reported to an
    operator as live targets, and nothing in the payload said otherwise.
    """
    fixtures = []
    for record_id in ranked_ids:
        path = _record_path(directory, record_id)
        if path is None:
            continue
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if _is_fixture(raw):
            fixtures.append(record_id)
    if not fixtures:
        return []
    named = ", ".join(sorted(fixtures))
    warning = (
        f"{len(fixtures)} of the {len(ranked_ids)} ranked records are FIXTURES, not live "
        f"openings: {named}. Do not present these as real roles."
    )
    return [warning]


def _record_path(directory: Path, record_id: str) -> Path | None:
    """The file in `directory` whose record carries `record_id` — id first, filename as fallback."""
    for path in sorted(directory.glob("*.json")):
        if path.name.startswith("."):
            continue
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if isinstance(raw, dict) and str(raw.get("id", path.stem)) == record_id:
            return path
    return None


def _rank(query_json: str, pool: Path, k: int) -> dict:
    """`match.py rank`, verbatim, with the rows cut to `k` and the denominator left alone."""
    with tempfile.TemporaryDirectory() as tmpdir:
        query = _query_file(query_json, Path(tmpdir))
        args = ["rank", "--query", str(query), "--pool", str(pool), "--json"]
        if _contract().exists():
            args += ["--contract", str(_contract())]
        report = json.loads(_run("match.py", *args))
    shown = report["rows"][:k]
    report["rows"] = shown
    report["rows_shown"] = len(shown)
    report["warnings"] = []
    report["provenance_note"] = (
        f"rank 1 of {report['ranked_from']} means closest of the {report['ranked_from']} on file, "
        f"not best in the market; scores and tiers compare only within the {report['model']} "
        "configuration that produced them, and tier 2 is 'not the top tied group', not 'second'"
    )
    return report


@mcp.tool(annotations=READ_ONLY)
def match_roles(profile_json: str, k: int = 10) -> dict:
    """Candidate → roles: rank the JD pool against a candidate profile (full JSON as a string).

    The payload is `match.py rank --json` verbatim — every row's score, tier, marks and gated_out
    flag, plus the model that produced them. Marks cover the dimensions `contract.json` declares;
    a dimension neither side states reads `cannot_check`, and absence means "never asked". A role's
    own `requirements` are NOT marked here — read them off the record yourself and say so
    (promotion field report, finding 2; dmg-sift #464).
    """
    try:
        report = _rank(profile_json, _pool_dir(), k)
    except Refused as exc:
        return {"refused": str(exc)}
    try:
        profile = json.loads(profile_json)
    except ValueError:
        profile = None
    report["warnings"] = _profile_warnings(profile) + _fixture_warnings(
        _pool_dir(), [str(row.get("id", "")) for row in report["rows"]]
    )
    return report


@mcp.tool(annotations=READ_ONLY)
def match_bench(jd_json: str, k: int = 10) -> dict:
    """Role → bench: rank the candidate profiles against one JD (full JSON as a string).

    The recruiter's primary motion: a role opens, who is worth floating. Same script, same payload,
    same funnel. One caveat this direction now carries: marks are computed record-against-query, so
    a dimension whose `query_relative` override reads a field on the *candidate* (this repository's
    remote-from-states override) cannot fire here — it fires in `match_roles`, where the candidate
    is the query. A remote-posture mark in this direction is the role's posted default
    (promotion field report, finding 4; dmg-sift #466).
    """
    try:
        return _rank(jd_json, _bench_dir(), k)
    except Refused as exc:
        return {"refused": str(exc)}


def _dangling_reference(candidate_id: str, role_id: str) -> str | None:
    """Which of the two ids names no record, as a refusal naming the side and the directory.

    `unlisted=True` lifts the requirement for a machine snapshot. It never lifts this check. A
    ledger row whose ids resolve to nothing is a dangling reference no later reader can join, and
    it is written silently: the 2026-09-04 audit found three such rows naming a candidate who had
    no profile, each one the return value of a call that looked like it had worked.
    """
    for side, record_id, directory in (
        ("candidate", candidate_id, _bench_dir()),
        ("role", role_id, _pool_dir()),
    ):
        if _record_path(directory, record_id) is not None:
            continue
        held = len([p for p in directory.glob("*.json") if not p.name.startswith(".")]) if directory.is_dir() else 0
        return (
            f"{side} {record_id!r} names no record in {directory} ({held} on file). Admit it "
            f"first — candidate to the bench, role to the pool — then record against real ids; "
            f"that row is one a later reader can join and this one would not be. unlisted=True "
            f"lifts the machine-snapshot requirement, never this check. A deliberate off-corpus "
            f"note is a human decision at record.py, where it is attributable to a person."
        )
    return None


@mcp.tool(annotations=APPEND_ONLY)
def record_judgment(
    candidate_id: str, role_id: str, judgment: str, note: str = "", unlisted: bool = False
) -> dict:
    """Append one human judgment through `record.py` — the one validated write path (#400).

    Both ids are checked against the bench and the pool before anything is written — on every
    path, `unlisted` included; a typo refuses by name, naming the side, the id, the directory
    searched and how many records were in it. `unlisted=True` records that the MACHINE has no
    opinion on this pair; it is not an escape from reference integrity, and a dangling id refuses
    whether or not it is set.

    **This surface is deliberately stricter than `record.py`, and that is not a contradiction.**
    That module takes ids as data and never reads a corpus, so "a pair in neither corpus" is a row
    it genuinely can write, and its own contract stays exactly that. This door is narrower because
    of who knocks on it: a network caller holding a shared bearer with no identity must not write
    unjoinable rows into a live shared corpus. An off-corpus pair worth recording is worth
    admitting first — candidate to the bench, role to the pool — and then recorded against real
    ids, which is the row anyone can join later. The deliberate off-corpus note stays available to
    a human at the CLI, where it is attributable to a person.

    On a listed pair the machine's side is a fresh
    `match.py rank --snapshot` for exactly this pair, so the row carries the score, rank, tier,
    pool size, model and marks as of the day the human decided.
    """
    args = [
        "record", "--ledger", str(_ledger()),
        "--candidate", candidate_id, "--role", role_id, "--judgment", judgment, "--json",
    ]
    if note:
        args += ["--note", note]
    if (refusal := _dangling_reference(candidate_id, role_id)) is not None:
        return {"refused": refusal}
    if unlisted:
        try:
            return json.loads(_run("record.py", *args, "--unlisted"))
        except Refused as exc:
            return {"refused": str(exc)}

    candidate = _record_path(_bench_dir(), candidate_id)  # resolved above; never None here
    try:
        snapshot = _run(
            "match.py", "rank", "--query", str(candidate), "--pool", str(_pool_dir()),
            "--contract", str(_contract()), "--snapshot", role_id,
        )
        return json.loads(_run(
            "record.py", *args,
            "--candidates", str(_bench_dir()), "--roles", str(_pool_dir()), "--machine", "-",
            stdin=snapshot,
        ))
    except Refused as exc:
        return {"refused": str(exc)}


@mcp.tool(annotations=READ_ONLY)
def pool_stats() -> dict:
    """What is on file: pool and bench counts, the sector vocabulary in use, ledger tallies.

    Staleness is deliberately absent and was not dropped quietly: it lives in `verify.py`, which
    reads this corpus's own `retrieved` key and reports both stale records and a suggested
    re-check cadence. Run that for it. Files that do not parse are named, never skipped.
    """
    def _side(directory: Path) -> dict:
        records, unreadable = [], []
        if directory.exists():
            for path in sorted(directory.glob("*.json")):
                if path.name.startswith("."):
                    continue
                try:
                    raw = json.loads(path.read_text(encoding="utf-8"))
                except (OSError, ValueError) as exc:
                    unreadable.append({"file": path.name, "error": str(exc)})
                    continue
                records.append(raw if isinstance(raw, dict) else {})
        return {"dir": str(directory), "records": records, "unreadable": unreadable}

    pool, bench = _side(_pool_dir()), _side(_bench_dir())
    counts: dict[str, int] = {}
    two_sided = 0
    ledger = _ledger()
    if ledger.exists():
        for line in ledger.read_text(encoding="utf-8").splitlines():
            if line.strip():
                entry = json.loads(line)
                counts[entry["judgment"]] = counts.get(entry["judgment"], 0) + 1
                two_sided += 1 if entry.get("machine") else 0
    return {
        "pool": {
            "dir": pool["dir"],
            "readable": len(pool["records"]),
            "unreadable": pool["unreadable"],
            "sectors_in_use": sorted(
                {r["sector"] for r in pool["records"] if isinstance(r.get("sector"), str)}
            ),
        },
        "bench": {
            "dir": bench["dir"],
            "readable": len(bench["records"]),
            "unreadable": bench["unreadable"],
            "unelicited": sorted(
                str(r.get("id"))
                for r in bench["records"]
                if r.get("elicitation_status") != "elicited"
            ),
        },
        "judgments": {"file": str(ledger), "counts": counts, "two_sided": two_sided},
        "staleness": "not reported here — run verify.py, which reads this corpus's `retrieved` key",
    }


@mcp.tool(annotations=READ_ONLY)
def calibrate(profile_json: str, ablate_terms: str = "") -> dict:
    """Measure whether the pool ranking means anything for this profile — `calibrate.py`.

    `ablate_terms` is a comma-separated domain vocabulary chosen by the caller: supplying it is
    judgment, measuring it is not. Returns spread, tie structure, the off-domain floor, the
    query-free pool self-similarity block with its named verdict, and (with terms) the ablation.

    The rendered calibrate reads plain text, not records, so this projects both sides onto the
    exact prose the ranking embeds — each record's `narrative` — and measures that. Same text,
    same model, same null probe as `match_roles`: one floor, three verbs.
    """
    try:
        profile = json.loads(profile_json)
    except ValueError as exc:
        return {"refused": f"the profile is not readable JSON: {exc}"}
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        texts = tmp / "pool"
        texts.mkdir()
        for path in sorted(_pool_dir().glob("*.json")):
            if path.name.startswith("."):
                continue
            raw = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(raw, dict) and isinstance(raw.get("narrative"), str):
                (texts / f"{path.stem}.txt").write_text(raw["narrative"], encoding="utf-8")
        query = tmp / "query.txt"
        if not isinstance(profile.get("narrative"), str) or not profile["narrative"].strip():
            return {"refused": "the profile carries no `narrative` to rank on"}
        query.write_text(profile["narrative"], encoding="utf-8")
        args = ["--query", str(query), "--pool", str(texts), "--json"]
        if ablate_terms:
            args += ["--ablate", ablate_terms]
        try:
            return json.loads(_run("calibrate.py", *args))
        except Refused as exc:
            return {"refused": str(exc)}


@mcp.tool(annotations=READ_ONLY)
def gaps_report() -> dict:
    """Judgments that disagree with the marks, routed to proposed edits — the rendered gaps verb.

    Run it before overriding either side of a disagreement; the report proposes, the human
    disposes. A disagreement about a role that has since left the pool is flagged stale rather than
    presented as live.
    """
    try:
        args = ["gaps", "--ledger", str(_ledger()), "--json"]
        if _bench_dir().exists():
            args += ["--current-candidates", str(_bench_dir())]
        if _pool_dir().exists():
            args += ["--current-roles", str(_pool_dir())]
        return json.loads(_run("gaps.py", *args))
    except Refused as exc:
        return {"refused": str(exc)}


@mcp.tool(annotations=READ_ONLY)
def validate_record(record_json: str) -> dict:
    """Check one document against what the rendered scripts require of it — and say what is left.

    Two contracts are machine-checked: the ranking's (an id, and prose under `narrative`) and the
    living-pool one (`id`, `source_url`, an ISO `retrieved`, and a well-formed `verifier`/`closes`
    when present). Both are checked by importing the rendered scripts' own readers, so this cannot
    drift from what they will accept.

    What is NOT checked any more, and must be read by eye against
    `references/jd-input-contract.md`: the structured field vocabulary (`company_type`,
    `company_stage`, `seniority`, `remote_posture` enums), the required narrative fields, the
    query-relative object form, and the `requirements` shape. That check retired with the
    hand-built script and has no rendered counterpart — finding 3.
    """
    try:
        record = json.loads(record_json)
    except ValueError as exc:
        return {"refused": f"not readable JSON: {exc}"}
    if not isinstance(record, dict):
        return {"refused": f"a record is a JSON object, not a {type(record).__name__}"}

    sys.path.insert(0, str(SCRIPTS))
    import verify as living  # noqa: PLC0415 -- a rendered sibling, imported where it is used

    errors: list[str] = []
    text = record.get("narrative")
    if not isinstance(text, str) or not text.strip():
        errors.append("carries no `narrative` text to rank on")
    if "narrative" in record and "mandate" in record:
        composed = f"{record.get('title')}. {record.get('mandate')} {record.get('context')}"
        if record["narrative"] != composed:
            errors.append(
                "`narrative` is not '<title>. <mandate> <context>' — it is derived from those "
                "three and must be rewritten whenever they change"
            )
    if "source_url" in record:
        try:
            living.validate_record(record)
        except living.RecordContractError as exc:
            errors.append(str(exc))
    return {
        "conforms": not errors,
        "errors": errors,
        "unchecked": (
            "the JD field vocabulary (enums, required narrative fields, query-relative object "
            "form, requirements shape) — read references/jd-input-contract.md by eye"
        ),
    }


# --- board tools: hand-wired per the #406 owner ruling, tagged for slot resolution -------------
# The sourcing-sweep skill's step (c) finds these by tag, never by name. Field-proven endpoints
# (the 2026-08-28 runs: board APIs beat stale HTML — Ashby's HTML said open, its API said closed).

_BOARD_ENDPOINTS = {
    "greenhouse": "https://boards-api.greenhouse.io/v1/boards/{slug}/jobs?content=true",
    "ashby": "https://api.ashbyhq.com/posting-api/job-board/{slug}",
    "lever": "https://api.lever.co/v0/postings/{slug}?mode=json",
}


def _board_get(url: str) -> dict:
    """One JSON GET against a board API, refusing by name on any non-200 — never a guessed body."""
    import urllib.error
    import urllib.request

    try:
        with urllib.request.urlopen(url, timeout=30) as resp:  # noqa: S310 -- https endpoints only
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"board API answered {exc.code} for {url}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"board API unreachable: {url} ({exc.reason})") from exc


@mcp.tool(tags={"capability:record-source"}, annotations=READ_ONLY_EXTERNAL)
def list_board_openings(board: str, slug: str) -> dict:
    """List a company board's open postings from the board's own API (greenhouse|ashby|lever).

    The record-source floor for sourcing sweeps: only postings the API itself returned, so a
    short honest list — never a padded one. Provenance is the caller's duty: whatever enters the
    pool carries this API's URL in source_url.
    """
    if board not in _BOARD_ENDPOINTS:
        return {"refused": f"board must be one of {sorted(_BOARD_ENDPOINTS)}"}
    url = _BOARD_ENDPOINTS[board].format(slug=slug)
    try:
        return {"board": board, "slug": slug, "source_url": url, "payload": _board_get(url)}
    except RuntimeError as exc:
        return {"refused": str(exc)}


@mcp.tool(tags={"capability:record-verifier"}, annotations=READ_ONLY_EXTERNAL)
def check_posting_still_open(board: str, slug: str, posting_id: str) -> dict:
    """Confirm one posting is still live against the board's own API — the 21%-one-day-mortality
    lesson mechanized. OPEN / CLOSED / UNVERIFIABLE with evidence, never a guess from a fetch
    failure. The `verifier` block it returns is the one to write onto the record, so verify.py
    settles it through this endpoint instead of falling back to fetching the page (#425)."""
    if board not in _BOARD_ENDPOINTS:
        return {"refused": f"board must be one of {sorted(_BOARD_ENDPOINTS)}"}
    url = _BOARD_ENDPOINTS[board].format(slug=slug)
    try:
        payload = _board_get(url)
    except RuntimeError as exc:
        return {"status": "UNVERIFIABLE", "evidence": str(exc), "checked_url": url}
    text = json.dumps(payload)
    status = "OPEN" if posting_id in text else "CLOSED"
    return {
        "status": status,
        "evidence": (
            f"board API listing at {url} "
            f"{'contains' if status == 'OPEN' else 'no longer contains'} id {posting_id}"
        ),
        "checked_url": url,
        "verifier": {"endpoint": url, "locator": posting_id},
    }


# --- transport: stdio unless asked otherwise (the Fly deployment, 2026-09-01) ------------------
# Unset $MCP_TRANSPORT is the plugin manifest's path and every local use: `mcp.run()`, stdio, the
# same bytes on the wire as before this block existed. $MCP_TRANSPORT=http is the served shape —
# streamable HTTP rather than SSE, because plain request/response survives Fly's proxy — bound to
# $MCP_HOST:$MCP_PORT and gated on a shared bearer token. Nothing else in this file knows which
# one is running, which is the point: the tools are the same tools either way.

HTTP_PATH = "/mcp"  # FastMCP's own streamable-HTTP default, written down here so it cannot drift
TOKEN_VAR = "SIFT_RECRUITING_MCP_TOKEN"  # the key name the fleet is handed; a secret, never baked


@mcp.custom_route("/health", methods=["GET"])
async def _health(request):  # noqa: ARG001 -- Starlette's route shape
    """A GET a credentialed prober can 200 on — the MCP path itself only speaks POST.

    Exists for the sprites gateway's connector form, whose tester sends one authenticated GET
    and refuses to save the connector on anything but 2xx. Sits behind BearerGate like every
    other route (the gate wraps the whole app), so this is not an open surface and fly.toml's
    no-platform-healthcheck ruling still holds: an unauthenticated probe still gets a 401.
    Content-free on purpose — it must never say anything about the corpus.
    """
    from starlette.responses import JSONResponse

    return JSONResponse({"status": "ok"})


class BearerGate:
    """Every HTTP request carries the shared bearer token, or is refused before it reaches a tool.

    Pure ASGI, mounted outside the MCP app, so an unauthenticated caller never reaches a session,
    a tool, or the volume — the refusal happens before any of this server's own code runs. The
    401 body says only that a bearer token is required: it names no tool, no path, no corpus and
    no count, because that body is the one thing an unauthenticated caller is guaranteed to see.

    This is a shared-secret gate and nothing more — no scopes, no expiry, no issuer, no OAuth
    discovery. It is exactly the "a URL and a key name" contract the fleet is built against. A
    caller who holds the token is fully trusted by everything downstream of here.
    """

    def __init__(self, app, token: str) -> None:
        """Wrap `app`, admitting only requests bearing `token`."""
        self.app = app
        self.token = token

    async def __call__(self, scope, receive, send) -> None:
        """Admit or refuse one ASGI event stream; non-HTTP scopes pass straight through."""
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        headers = {name: value for name, value in scope.get("headers") or ()}
        offered = headers.get(b"authorization", b"").decode("latin-1")
        prefix, _, presented = offered.partition(" ")
        # compare_digest, not ==, so a wrong token cannot be recovered a character at a time.
        if prefix.lower() == "bearer" and hmac.compare_digest(presented, self.token):
            await self.app(scope, receive, send)
            return
        body = b'{"error": "a bearer token is required"}'
        await send({
            "type": "http.response.start",
            "status": 401,
            "headers": [
                (b"content-type", b"application/json"),
                (b"content-length", str(len(body)).encode()),
                (b"www-authenticate", b"Bearer"),
            ],
        })
        await send({"type": "http.response.body", "body": body})


def _serve_http() -> None:
    """Serve the same tools over streamable HTTP, behind the shared bearer token."""
    token = os.environ.get(TOKEN_VAR, "")
    if not token:
        # Fail closed and say why. This process serves a résumé corpus and the gate below is the
        # only thing in front of it; starting without a token would be a silent open door.
        sys.exit(
            f"MCP_TRANSPORT=http refuses to start without ${TOKEN_VAR}. That token is the only "
            "gate in front of this corpus; set it as a deployment secret, never in the image."
        )
    mcp.run(
        transport="http",
        host=os.environ.get("MCP_HOST", "0.0.0.0"),  # noqa: S104 -- the platform proxy is the only route in
        port=int(os.environ.get("MCP_PORT", "8080")),
        path=HTTP_PATH,
        middleware=[Middleware(BearerGate, token=token)],
        # Stateless because the deployment stops the machine when idle. A stateful session lives
        # in this process's memory, so the stop destroys it and the caller's next request gets
        # `404 Session not found` — measured on 2026-09-01, not assumed. Every tool here is pure
        # request/response (no sampling, no subscriptions, no progress stream), so there is no
        # session worth keeping, and a woken machine answers the first request it is handed.
        stateless_http=True,
    )


if __name__ == "__main__":
    transport = os.environ.get("MCP_TRANSPORT", "stdio")
    if transport == "http":
        _serve_http()
    elif transport == "stdio":
        mcp.run()
    else:
        # Never fall back to stdio on a typo: a misspelled transport that quietly served stdio
        # would look like a working deployment right up until the first HTTP request.
        sys.exit(
            f"MCP_TRANSPORT={transport!r} is not a transport this server serves — "
            "use 'http', or leave it unset for stdio"
        )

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
import re
import subprocess
import sys
import threading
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
    "This server does NOT source roles. There is no crawler. The pool is a directory someone "
    "filled; list_board_openings reads ONE employer's board that you name and discovers nothing. "
    "An empty pool refuses by name rather than returning an empty ranking.\n\n"
    "CAPTURE IS SEPARATE FROM THE POOL. edgar_search and newswire_fetch read SEC filings and nine "
    "press-wire feeds and return events \u2014 {source, kind, text, url, date} \u2014 which are "
    "signals about companies, not roles, and nothing admits them to the pool. They CLASSIFY "
    "NOTHING: every kind is read off a table in skill://hiring-triggers, and a source that table "
    "gives several rows comes back kind 'unclassified' with its candidates and the reason. Both "
    "need $SIFT_RECRUITING_CONTACT set (the SEC requires a contact) and refuse by name without "
    "it. A vendor connector (people search, enrichment, sequences) may also be mounted under the "
    "'vendor_' prefix; it is absent unless this host is opted in, so list the tools rather than "
    "assuming either way.\n\n"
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

# --- wave-5 declarations: what this hand-wired server states about the shape dmg-sift's
# composition module (sift.mcp.composition.compose) would otherwise decide (#25) ----------------
#
# This server is the ADR-0004 promotion-time exception: no runtime dependency on `sift`, no
# `build_server`, every tool below is a plain @mcp.tool function that either shells to a fresh
# subprocess or reads a file fresh on every call. Nothing here is composed, so "declares the
# wave-5 shape" means stating it in this file's own terms rather than calling `compose()`:
#
# - LIFESPANS: none. The generator's `embeddings`/`records` steps exist to hold a model or a
#   connection open across calls; this server holds nothing across calls by design (`_run` forks a
#   subprocess per tool, `_pool_dir`/`_bench_dir`/`_contract` re-read a path fresh every time), so
#   there is nothing to compose. Said explicitly rather than left to look unimplemented.
# - SCOPE RULE: the argument named `candidate_id` (the generator's own `McpScope.argument`
#   default), `SCOPE_DEFAULT` when a call carries none. Mirrored below as a caller-facing
#   `scope`/`binding` stamp on the tools that take or imply one — never as a change to
#   `record.py`'s own ledger row schema, which is the generator's file, not this repository's.
# - SKILLS ROOT: already `ROOT / "skills"` (`SkillsDirectoryProvider`, above) — the wave-5 name for
#   what this file already does.
# - THE FOUR TARGET/COVERAGE/PLAN TOOLS -> TWO: `surfaces.sourcing` (-> `coverage_report`) and
#   `surfaces.bench` (-> `search_plan`) are declared below. `surfaces.targets` is deliberately NOT
#   declared, so `list_targets`/`upsert_target` stay unserved: `targets/` stays written by skills
#   through the filesystem, never by a served tool (chair's ruling 2026-09-07,
#   `skills/hiring-triggers/references/target-contract.md:212-218`; this practice's application of
#   convention C11, `docs/architecture/conventions.md`) — the server does not become a state owner.

LOCAL_BINDING = "local"  # every tool in this file is hand-defined on `mcp`; none is mounted/composed
SCOPE_DEFAULT = "bench"  # the session default a scope-less call (coverage_report with no candidate) stamps


def _candidate_scope(candidate_id: str) -> str:
    """The generator's own scope shape for the argument it names by default: `candidate:<id>`."""
    return f"candidate:{candidate_id}"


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


def _held(directory: Path) -> int:
    """How many records `directory` holds — the count a dangling-id refusal names."""
    return len([p for p in directory.glob("*.json") if not p.name.startswith(".")]) if directory.is_dir() else 0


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
        held = _held(directory)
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

    A successful response carries `scope` (`candidate:<candidate_id>`) and `binding` (`"local"`) —
    the wave-5 scope-and-provenance stamp (#25), mirrored here on the served response rather than
    on the ledger row itself, which stays exactly the schema `record.py` writes.
    """
    args = [
        "record", "--ledger", str(_ledger()),
        "--candidate", candidate_id, "--role", role_id, "--judgment", judgment, "--json",
    ]
    if note:
        args += ["--note", note]
    if (refusal := _dangling_reference(candidate_id, role_id)) is not None:
        return {"refused": refusal}
    stamp = {"scope": _candidate_scope(candidate_id), "binding": LOCAL_BINDING}
    if unlisted:
        try:
            return {**json.loads(_run("record.py", *args, "--unlisted")), **stamp}
        except Refused as exc:
            return {"refused": str(exc)}

    candidate = _record_path(_bench_dir(), candidate_id)  # resolved above; never None here
    try:
        snapshot = _run(
            "match.py", "rank", "--query", str(candidate), "--pool", str(_pool_dir()),
            "--contract", str(_contract()), "--snapshot", role_id,
        )
        return {**json.loads(_run(
            "record.py", *args,
            "--candidates", str(_bench_dir()), "--roles", str(_pool_dir()), "--machine", "-",
            stdin=snapshot,
        )), **stamp}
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


@mcp.tool(tags={"capability:record-source", "cost:free"}, annotations=READ_ONLY_EXTERNAL)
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


@mcp.tool(tags={"capability:record-verifier", "cost:free"}, annotations=READ_ONLY_EXTERNAL)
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


# --- capture: EDGAR, the press wires, and Apollo become events (#14 #15 #16) -------------------
# Three outside sources, one event vocabulary: {source, kind, text, url, date}. EDGAR and the
# wires are fetch tools over declarations in connectors/; Apollo is a proxied connector whose
# declaration is a `sift.config.models.Connector` verbatim.
#
# Why fetch tools rather than three composed OpenAPI connectors: a transform can rename,
# re-describe, tag, hide and disable a tool, and it CANNOT reshape a response
# (`ToolTransformConfig` carries name/description/tags/enabled/arguments and nothing else). A
# composed OpenAPI connector over EDGAR therefore returns EDGAR's Elasticsearch JSON, and over a
# wire returns RSS XML — neither is an event, and the kind test has nowhere to run. So the shape
# of the DECLARATION stays the generator's (connectors/edgar.openapi.json is the document
# `FastMCP.from_openapi` takes; connectors/apollo.connector.json is a Connector) and this
# repository reads it, because this repository has no config.yaml and no runtime dependency on
# the generator — tools/render_scripts.py's standing rule.
#
# NOTHING HERE CLASSIFIES. Every kind, and every refusal to name one, is read off
# skills/hiring-triggers/references/source-rules.md. A source the table gives more than one row
# is `unclassified` with its candidate kinds and the reason named — never a guess, and never
# dropped. `unclassified` is the capture layer's word for "this table has several rows and only
# the item's own text can choose"; `unruled`, in that file, is the understanding layer's word for
# a source × kind the table has NO row for. Different layers, different words, on purpose.

CONNECTORS = ROOT / "connectors"
CONTACT_VAR = "SIFT_RECRUITING_CONTACT"  # e.g. "sift-recruiting (you@example.com)" — never a secret
APOLLO_VAR = "SIFT_RECRUITING_APOLLO"  # set on a host holding an authorized Apollo session
MOUNT_TIMEOUT_SECONDS = 20  # a stalled connector never delays a transport by more than this

# Every capture surface is gated on the variable it declares, and the deployed image sets none of
# them. That is not incidental: deploy.md and fly.toml both promise that the machine holding the
# résumés talks to three board hosts and that "Apollo is not on it at all". Gating the mount on a
# variable keeps that promise by construction, the same way the baked model and UV_OFFLINE=1
# already remove the model host and PyPI, rather than by a note nobody enforces.


def _contact() -> str:
    """The SEC-required contact string, from $SIFT_RECRUITING_CONTACT — never written in this repo.

    Raises RuntimeError naming the variable when it is unset: an anonymous request is one the SEC
    is entitled to block, and a hardcoded contact is on #14's does-NOT-count list.
    """
    value = os.environ.get(CONTACT_VAR, "").strip()
    if not value:
        raise RuntimeError(
            f"${CONTACT_VAR} is not set. The SEC requires a User-Agent naming a real contact, and "
            f"the press wires are read with the same one. Export it (e.g. "
            f'{CONTACT_VAR}="sift-recruiting (you@example.com)") and retry. The deployed image '
            "sets no value, so these three destinations stay unreached there — but note that "
            "deploy.md and fly.toml still describe intended egress as three board hosts and name "
            "neither this variable nor efts.sec.gov, globenewswire.com and prnewswire.com."
        )
    return value


def _wire_get(url: str, *, timeout: int = 30) -> bytes:
    """One GET carrying this repository's declared User-Agent, refusing by name on anything but 200."""
    import urllib.error
    import urllib.request

    request = urllib.request.Request(url, headers={"User-Agent": _contact()})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:  # noqa: S310 -- https only
            return response.read()
    except urllib.error.HTTPError as exc:
        hint = " (the SEC blocks an absent or rejected User-Agent, and throttles above ~10 req/s)" if exc.code in (403, 429) else ""
        raise RuntimeError(f"{url} answered HTTP {exc.code}{hint}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"{url} unreachable ({exc.reason})") from exc


def _declaration(filename: str) -> dict:
    """One connectors/ declaration, parsed — refusing by name rather than inventing an empty one."""
    path = CONNECTORS / filename
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        # ValueError covers json.JSONDecodeError: a trailing comma in a declaration is exactly as
        # much "this file cannot be read" as a missing file is, and both owe a caller the same
        # refusal. Catching only OSError let a syntax error past every `except RuntimeError` and
        # out of tools whose docstrings promise {"refused": ...} as a value, never an exception.
        raise RuntimeError(f"cannot read the connector declaration at {path}: {exc}") from exc


# --- EDGAR (#14) -------------------------------------------------------------------------------

# The pace is READ from the declaration, never restated here: the document says
# `"enforced_by": "mcp/server.py's _edgar_get"`, and a constant repeating its number would let the
# two drift while each cited the other. The lock is because FastMCP runs a sync tool on whichever
# worker thread it likes, and an unguarded clock is a pace that two concurrent calls both skip.
_edgar_clock = threading.Lock()
_edgar_last_call = 0.0


def _edgar_operation(spec: dict) -> tuple[str, dict]:
    """The declared search operation, found by `operationId` — never by whichever path is first."""
    for path, methods in spec["paths"].items():
        for operation in methods.values():
            if operation.get("operationId") == "edgar_full_text_search":
                return path, operation
    raise RuntimeError(
        "connectors/edgar.openapi.json declares no operation with operationId "
        "'edgar_full_text_search'"
    )


def _edgar_get(params: dict[str, str]) -> dict:
    """One paced full-text-search request. Paces to the SEC's stated ceiling rather than trusting it."""
    import time
    import urllib.parse

    global _edgar_last_call
    spec = _declaration("edgar.openapi.json")
    path, operation = _edgar_operation(spec)
    if unknown := [k for k in params if k not in {p["name"] for p in operation["parameters"]}]:
        # A parameter the document does not declare is a claim nobody can check — the inert half
        # of an OpenAPI file drifting away from the half that runs. Refuse rather than send it.
        raise RuntimeError(
            f"edgar_search would send {sorted(unknown)}, which connectors/edgar.openapi.json does "
            f"not declare; add them to the operation's parameters or stop sending them"
        )
    base = spec["servers"][0]["url"] + path
    query = urllib.parse.urlencode({k: v for k, v in params.items() if v})
    with _edgar_clock:
        wait = 1.0 / spec["x-sift-rate-limit"]["requests_per_second"] - (
            time.monotonic() - _edgar_last_call
        )
        if wait > 0:
            time.sleep(wait)
        body = _wire_get(f"{base}?{query}")
        _edgar_last_call = time.monotonic()
    payload = json.loads(body.decode("utf-8"))
    if "hits" not in payload:
        raise RuntimeError(f"EDGAR answered without hits: {str(payload)[:200]}")
    return payload


def _edgar_event(hit: dict, source: str, kind: str | None, **extra) -> dict:
    """One EDGAR hit as an event. `text` is EDGAR's own metadata — full-text search returns no body."""
    src = hit["_source"]
    cik = (src.get("ciks") or ["0"])[0]
    adsh = src["adsh"]
    items = src.get("items") or []
    filed = src.get("file_date", "")
    return {
        "source": source,
        "kind": kind or "unclassified",
        "text": (
            f"{(src.get('display_names') or ['(unnamed filer)'])[0]} filed a {src.get('form', '?')}"
            + (f" (items {', '.join(items)})" if items else "")
            + f" on {filed}"
        ),
        "url": f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{adsh.replace('-', '')}/{adsh}-index.htm",
        "date": filed,
        "accession": adsh,
        **extra,
    }


@mcp.tool(tags={"capability:record-source", "cost:free"}, annotations=READ_ONLY_EXTERNAL)
def edgar_search(query: str, since: str = "", until: str = "", limit: int = 50) -> dict:
    """Turn SEC EDGAR full-text search into events, for the two queries the source rules name.

    `query` is `form_d` (Form D raises) or `officer_change` (8-K Item 5.02, officer departures and
    appointments) — the two declared in connectors/edgar.openapi.json's `x-sift-queries`, with
    their kind mapping read off skills/hiring-triggers/references/source-rules.md. `since`/`until`
    are a YYYY-MM-DD filing-date window; both or neither.

    `form_d` yields `growth_round`. `officer_change` runs the declared text test AS the query —
    EDGAR's own index matches each declared phrase against the filing's body, which is the only
    place the words live, since full-text search returns no snippet — and then keeps only hits
    whose own declared `items` contain 5.02. The phrases are narrow on purpose: a wrong `new_ceo`
    builds a plausible target for a company that is not hiring, so this errs into `unclassified`. A filing returned by both the departure and the appointment
    phrase said both things and comes back `unclassified` with that reason; so does one whose
    items omit 5.02. Nothing is dropped and nothing is guessed.

    Refuses by name (`{"refused": ...}` as a value, never an exception) when $SIFT_RECRUITING_CONTACT
    is unset, when the SEC blocks or throttles the request, or when `query` is not one of the two.
    """
    try:
        queries = _declaration("edgar.openapi.json")["x-sift-queries"]
    except RuntimeError as exc:
        return {"refused": str(exc)}
    declared = {k: v for k, v in queries.items() if not k.startswith("$")}
    if query not in declared:
        return {"refused": f"query must be one of {sorted(declared)}"}
    if bool(since) != bool(until):
        return {"refused": "since and until are a window: supply both YYYY-MM-DD dates, or neither"}

    rule = declared[query]
    window = {"startdt": since, "enddt": until, "dateRange": "custom" if since else ""}
    try:
        if not rule.get("text_test"):
            hits = _edgar_get({"forms": rule["forms"], **window})["hits"]["hits"][:limit]
            events = [_edgar_event(h, rule["source"], rule["kind"]) for h in hits]
        else:
            by_kind: dict[str, dict[str, dict]] = {}
            for kind, phrases in rule["text_test"].items():
                if kind.startswith("$"):
                    continue
                # One request per declared phrase, unioned: EDGAR's `q` ANDs quoted phrases and
                # has no OR, so a kind whose test is several alternative phrasings is several
                # queries. Paced by _edgar_get, not fired in parallel.
                hits: dict[str, dict] = {}
                for phrase in phrases:
                    page = _edgar_get({"q": phrase, "forms": rule["forms"], **window})
                    hits.update({h["_source"]["adsh"]: h for h in page["hits"]["hits"]})
                by_kind[kind] = hits
            events = _phrase_union_events(by_kind, rule)[:limit]
    except RuntimeError as exc:
        return {"refused": str(exc)}
    return {
        "query": query,
        "source": rule["source"],
        "window": {"since": since or None, "until": until or None},
        "rule": rule["rule"],
        "events": events,
        "counts": _kind_counts(events),
    }


def _phrase_union_events(by_kind: dict[str, dict[str, dict]], rule: dict) -> list[dict]:
    """Merge a rule's per-kind phrase hits into one event per filing, per its declared tests.

    General over any `x-sift-queries` rule carrying a `text_test` and a `structural_test`; it reads
    nothing specific to the 8-K query it happens to be the only caller of today.

    One phrase matched -> that kind. Both matched -> `unclassified`, because the filing said both
    and only its own text can settle which seat this event is about. `items` without 5.02 ->
    `unclassified` too: the phrase matched somewhere else in the document, which is a real fact
    about the hit and not a reason to drop it silently.
    """
    required = rule["structural_test"]["requires"]
    events = []
    for adsh in sorted({a for hits in by_kind.values() for a in hits}):
        matched = [k for k, hits in by_kind.items() if adsh in hits]
        hit = by_kind[matched[0]][adsh]
        if required not in (hit["_source"].get("items") or []):
            events.append(_edgar_event(
                hit, rule["source"], None,
                candidate_kinds=rule["candidate_kinds"],
                reason=(
                    f"the filing's own declared items do not include Item {required}, so the "
                    f"phrase matched elsewhere in the document; the source rules' 8-K row covers "
                    f"Item {required} only"
                ),
            ))
        elif len(matched) == 1:
            events.append(_edgar_event(hit, rule["source"], matched[0], matched_test=matched[0]))
        else:
            events.append(_edgar_event(
                hit, rule["source"], None,
                candidate_kinds=sorted(matched),
                reason=(
                    "the filing's own text matched both declared tests "
                    f"({' and '.join(sorted(matched))}); Item {required} covers a departure and an "
                    "appointment alike, so read the filing and settle which seat this is about"
                ),
            ))
    return events


# --- the press wires (#15) ---------------------------------------------------------------------


def _rss_items(body: bytes) -> list[dict]:
    """One feed's items as {title, link, date} — RFC-822 pubDate normalised to a YYYY-MM-DD date."""
    import email.utils
    import xml.etree.ElementTree as ET

    items = []
    for node in ET.fromstring(body).iter("item"):
        title = (node.findtext("title") or "").strip()
        published = (node.findtext("pubDate") or "").strip()
        try:
            date = email.utils.parsedate_to_datetime(published).date().isoformat()
        except (TypeError, ValueError):
            date = ""
        items.append({"title": title, "link": (node.findtext("link") or "").strip(), "date": date})
    return items


def _merge_key(title: str) -> str:
    """The identity of a release across feeds: its headline, case- and punctuation-insensitive.

    Keyed on the headline rather than the link because the same release carries a different URL in
    every feed that syndicates it, which is exactly the case #15's AC-3 is about.
    """
    return " ".join("".join(c if c.isalnum() or c.isspace() else " " for c in title).lower().split())


def _merge_kind(feeds: list[dict]) -> tuple[str | None, list[str] | None, str | None]:
    """The kind for an item carried by `feeds` — or None with its candidates and the reason why.

    One distinct declared kind across every feed that carried it wins. Several distinct kinds, or
    a feed the source rules give more than one row, leaves it unclassified and says which.
    """
    named = sorted({f["kind"] for f in feeds if f.get("kind")})
    if len(named) == 1 and all(f.get("kind") for f in feeds):
        return named[0], None, None
    candidates = sorted({k for f in feeds for k in (f.get("candidate_kinds") or ([f["kind"]] if f.get("kind") else []))})
    if len(named) > 1:
        reason = (
            f"the feeds that carried this item map to different kinds ({', '.join(named)}); the "
            "release's own text settles which, and the entity rule differs between them"
        )
    else:
        reason = next(
            (f["reason"] for f in feeds if f.get("reason")),
            f"{feeds[0]['id']} declares neither a kind nor a reason in "
            "connectors/newswire.feeds.json — one of the two is owed here",
        )
    return None, candidates, reason


@mcp.tool(tags={"capability:record-source", "cost:free"}, annotations=READ_ONLY_EXTERNAL)
def newswire_fetch(feeds: list[str] | None = None, limit: int = 200) -> dict:
    """Read the declared press-wire feeds and return their items as events.

    `limit` caps the EVENTS RETURNED, after merging — the same meaning it carries on
    `edgar_search`, and after rather than before so deduplication sees every item a feed carried.
    It defaults to 200 because nine feeds of twenty items is the whole surface; anything it does
    withhold is counted in `withheld`, because a truncated read that looks like a complete one is
    the same lie as a feed that was never fetched.

    `feeds` names feed ids from connectors/newswire.feeds.json (all nine when omitted): the five
    GlobeNewswire subject feeds (17 Financing Agreements, 27 M&A, 86 Management Changes, 11
    Directors & Officers, 29 Partnerships) and PR Newswire's VC, Financing, M&A and Personnel
    categories. The list is that file's, never this function's.

    One release carried by two feeds is ONE event listing both sources. A feed the source rules
    give more than one row leaves the event `unclassified` with its candidate kinds and the reason
    — `prn/personnel` covers both an arrival and a departure, and those are opposite implied
    seats. AN UNREACHABLE FEED IS REFUSED BY NAME IN `refused_feeds` AND THE REST STILL READ: a
    wire being down is not a reason to report a quiet market. A feed that answers but carries no
    items is named in `empty_feeds` for the same reason — a wire with nothing on it and a wire
    that was never really read are different facts, and only one of them is a quiet market.
    """
    try:
        _contact()  # once, up front: an unset contact is one refusal, not nine "the wire is down"
        declared = {f["id"]: f for f in _declaration("newswire.feeds.json")["feeds"]}
    except RuntimeError as exc:
        return {"refused": str(exc)}
    wanted = list(declared) if not feeds else feeds
    if unknown := [f for f in wanted if f not in declared]:
        return {"refused": f"unknown feed ids {unknown} — declared ids are {sorted(declared)}"}

    merged: dict[str, dict] = {}
    read, refused, empty = [], [], []
    for feed_id in wanted:
        feed = declared[feed_id]
        try:
            items = _rss_items(_wire_get(feed["url"]))
        except (RuntimeError, Exception) as exc:  # noqa: BLE001 -- a malformed feed refuses like an unreachable one
            refused.append({"feed": feed_id, "reason": f"{feed['label']}: {exc}"})
            continue
        read.append(feed_id)
        if not items:
            # A wire that answers 200 with no items is not the same fact as a quiet market, and
            # the two are indistinguishable downstream. Measured 2026-09-07: GlobeNewswire serves
            # a well-formed, EMPTY feed for an unknown subject code (`.../subjectcode/9999-x`) —
            # so a typo in the declaration would otherwise read as "nothing happened there".
            empty.append({"feed": feed_id, "reason": f"{feed['label']}: answered 200 with no items"})
        for item in items:
            entry = merged.setdefault(
                _merge_key(item["title"]) or item["link"],
                {"item": item, "feeds": []},
            )
            if feed not in entry["feeds"]:
                entry["feeds"].append(feed)

    events = []
    for entry in merged.values():
        item, carried = entry["item"], entry["feeds"]
        kind, candidates, reason = _merge_kind(carried)
        event = {
            "source": carried[0]["id"],
            "sources": [f["id"] for f in carried],
            "kind": kind or "unclassified",
            "text": item["title"],
            "url": item["link"],
            "date": item["date"],
        }
        if kind is None:
            event["candidate_kinds"], event["reason"] = candidates, reason
        events.append(event)

    # Counted over everything merged, then truncated — so `deduplicated` describes the read and
    # `withheld` says plainly what the caller is not being shown.
    deduplicated = sum(1 for e in events if len(e["sources"]) > 1)
    return {
        "feeds_read": read,
        "refused_feeds": refused,
        "empty_feeds": empty,
        "events": events[:limit],
        "counts": _kind_counts(events[:limit]),
        "deduplicated": deduplicated,
        "withheld": max(0, len(events) - limit),
    }


def _kind_counts(events: list[dict]) -> dict[str, int]:
    """How many events of each kind — so a caller reads the unclassified share, not just the rows."""
    counts: dict[str, int] = {}
    for event in events:
        counts[event["kind"]] = counts.get(event["kind"], 0) + 1
    return dict(sorted(counts.items()))


# --- Apollo, as a proxied connector (#16) ------------------------------------------------------


def _source_map_check() -> list[str]:
    """Every kind the connector declarations emit must be a row the source rules give that source.

    `source-rules.md` says "if you change a row's `source` column, change them with it" across
    three files, and prose is not a detector. This is: it parses the table's own source column and
    refuses to let a declaration claim a kind for a source the table does not place there. Written
    because canon-conformance found exactly that — `edgar/8-k` emitting `new_ceo`, which lived in
    that row's confirmation column and not its source column, and `interim_in_seat` dropped even
    though the table names it. Reported, never raised: a stale map is a thing to fix, not a reason
    to stop serving.
    """
    rules = ROOT / "skills" / "hiring-triggers" / "references" / "source-rules.md"
    try:
        rows = [
            (line.split("|")[1], line.split("|")[2].strip().strip("`"))
            for line in rules.read_text(encoding="utf-8").splitlines()
            if line.startswith("| ") and line.count("|") >= 6 and "---" not in line
        ]
        edgar = _declaration("edgar.openapi.json")["x-sift-queries"]
        feeds = _declaration("newswire.feeds.json")["feeds"]
    except (OSError, ValueError, RuntimeError, KeyError, IndexError) as exc:
        return [f"source map: NOT CHECKED against source-rules.md — {exc}"]

    def declared_for(source: str) -> set[str]:
        """Every kind the table's source column places on `source`."""
        return {kind for sources, kind in rows if f"`{source}`" in sources}

    claimed: list[tuple[str, str, str]] = []  # (where, source, kind)
    for name, rule in edgar.items():
        if name.startswith("$"):
            continue
        for kind in [rule.get("kind"), *(rule.get("candidate_kinds") or [])]:
            if kind:
                claimed.append((f"edgar.openapi.json:{name}", rule["source"], kind))
    for feed in feeds:
        for kind in [feed.get("kind"), *(feed.get("candidate_kinds") or [])]:
            if kind:
                claimed.append((f"newswire.feeds.json:{feed['id']}", feed["id"], kind))

    if bad := [(w, s, k) for w, s, k in claimed if k not in declared_for(s)]:
        return [
            "source map: "
            + "; ".join(
                f"{where} claims kind '{kind}' for source '{src}', which source-rules.md's table "
                f"does not place there (it gives that source {sorted(declared_for(src)) or 'no rows'})"
                for where, src, kind in bad
            )
        ]
    return []


def _bindings_name_check() -> list[str]:
    """Every bound tool name — in `bindings.json`'s structured rows and in prose everywhere else —
    must be one this declaration actually serves.

    `bindings.json` is rung (a) of the slot-resolution ladder — an operator's stated intent — so it
    rightly names tools that only exist once the connector is mounted. What it must not do is name
    one that will never exist: the served name is `connector.id` + `_` + the transform's `name`,
    joined by a convention that lives inside fastmcp's `mount()`, so renaming a transform silently
    points four registry rows at nothing. This repository already refuses a ledger row whose ids
    resolve to nothing (`_dangling_reference`); the registry is owed the same courtesy. Reported,
    never raised: a stale registry row is a thing to fix, not a reason to refuse to serve.

    Extended (#33) past `bindings.json`'s own `tools` lists to the prose a reader resolves a name
    from before ever opening the registry: `bindings.json`'s own `notes`/`basis` strings,
    `skills/hiring-triggers/references/source-rules.md`, and `docs/architecture/conventions.md`.
    `apollo_` was this connector's id before the #16 rename to `vendor`, so `apollo_<transform>` is
    a name that has never been servable under any mount — a leftover, not a reveal-tool mention
    (those are the raw upstream ids, e.g. `apollo_people_match`, a different shape entirely).
    """
    try:
        declared = _declaration("apollo.connector.json")["connector"]
        registry = json.loads((ROOT / "bindings.json").read_text(encoding="utf-8"))
    except (RuntimeError, OSError, ValueError, KeyError) as exc:
        return [f"bindings: NOT CHECKED against the Apollo declaration — {exc}"]
    prefix = f"{declared['id']}_"
    servable = {
        f"{prefix}{t['name']}" for t in declared["transforms"].values() if t.get("enabled", True)
    }
    named = {t for slot in registry.values() for t in slot["tools"] if t.startswith(prefix)}
    lines = []
    if dangling := sorted(named - servable):
        lines.append(
            f"bindings: {dangling} are named in bindings.json and are NOT served by "
            f"connectors/apollo.connector.json — a renamed or disabled transform leaves the "
            f"registry pointing at nothing. Servable today: {sorted(servable)}"
        )

    stale_prefix = "apollo_"
    stale = {f"{stale_prefix}{t['name']}" for t in declared["transforms"].values()}
    for rel in (
        "bindings.json",
        "skills/hiring-triggers/references/source-rules.md",
        "docs/architecture/conventions.md",
    ):
        text = (ROOT / rel).read_text(encoding="utf-8")
        if hit := sorted(name for name in stale if re.search(rf"\b{re.escape(name)}\b", text)):
            lines.append(
                f"bindings: {hit} in {rel} name a tool under the pre-rename `{stale_prefix}` "
                f"prefix, which this connector no longer mounts under — the served name is "
                f"`{prefix}<transform>`."
            )
    return lines


def mount_apollo() -> list[str]:
    """Mount the Apollo connector if this host is opted in and authorized; return one line saying so.

    Named for the one connector it mounts, not for the loop it is not. EDGAR and the wires are
    fetch tools rather than mounted connectors, so there is exactly one declaration to mount, and
    a plural name would leave the next reader choosing between this docstring and the body. When a
    second `*.connector.json` arrives, this becomes a glob and the gate variable moves into each
    declaration — not before.

    The three fastmcp calls `sift.mcp.connectors.compose_connectors` makes, applied to the same
    declaration it would read: `create_proxy`, `Visibility(False, components={"tool"})` to hide
    every raw tool, then one `ToolTransform` re-exposing exactly what the declaration names,
    mounted under `namespace=connector.id`. No undeclared TOOL survives — which is how the reveal
    (`apollo_people_match`) is unreachable rather than merely discouraged. Tools are the whole of
    it: `Visibility(..., components={"tool"})` leaves a connector's resources and prompts untouched
    (the generator says so at `sift/mcp/connectors.py`), so if Apollo ever advertises either, they
    mount unfenced and unreviewed. Not checked here — this host holds no authorized session.

    Opt-in on $SIFT_RECRUITING_APOLLO because Apollo's MCP is OAuth-only, so the host that mounts
    it must already hold an authorized session — and because the deployed machine must not reach
    Apollo at all (deploy.md's egress section). A failed mount is a named line, never a silent
    empty tool list: the generator learned on 2026-08-31 that a mounted proxy whose backend is
    down answers `list_tools()` with an empty list rather than raising, which reads exactly like a
    connector that legitimately has no tools.
    """
    lines = _source_map_check() + _bindings_name_check()
    if not os.environ.get(APOLLO_VAR, "").strip():
        return [*lines,
            f"apollo: not mounted (${APOLLO_VAR} unset). Its declaration is "
            "connectors/apollo.connector.json; set the variable on a host that already holds an "
            "authorized Apollo session. Unset is correct on the deployed machine — see deploy.md."
        ]
    outcome: list[str] = []
    gave_up = threading.Event()

    def _attempt() -> None:
        """Probe, then the three fastmcp calls — off the main thread so a stall cannot hold it.

        The probe is not optional and it is not a nicety. `create_proxy` is LAZY: it connects to
        nothing, so it returns in a third of a second against a backend this process cannot
        authenticate to, and the block moves to whenever a client first lists tools. That is the
        generator's own recorded lesson at `sift/mcp/connectors.py`'s `_default_proxy_probe` —
        connect eagerly, because a mounted proxy whose backend is unreachable answers `list_tools`
        with an empty list rather than raising, which reads exactly like a connector that has no
        tools. Measured here 2026-09-07: without this, startup printed "apollo: mounted" in 0.3s
        and was a false green.
        """
        import asyncio

        from fastmcp.client import Client
        from fastmcp.server import create_proxy
        from fastmcp.server.transforms import ToolTransform, Visibility
        from fastmcp.tools.tool_transform import ToolTransformConfig

        async def _ping() -> None:
            async with Client(dict(declared["config"]), timeout=MOUNT_TIMEOUT_SECONDS) as client:
                await client.ping()

        try:
            declared = _declaration("apollo.connector.json")["connector"]
            asyncio.run(_ping())
            sub = create_proxy(declared["config"], name=declared["id"])
            sub.add_transform(Visibility(False, components={"tool"}))
            sub.add_transform(ToolTransform({
                original: ToolTransformConfig(**config)
                for original, config in declared["transforms"].items()
            }))
            # The deadline below abandons this thread rather than cancelling it — a blocking OAuth
            # handshake cannot be cancelled. So check, immediately before the one line with an
            # effect, whether the caller has already reported that we gave up: a token that
            # resolves at t=25s must not add tools to a session that was told NOT MOUNTED.
            if gave_up.is_set():
                return
            mcp.mount(sub, namespace=declared["id"])
        except (RuntimeError, KeyError) as exc:
            outcome.append(f"apollo: NOT MOUNTED — its declaration is unusable: {exc}")
            return
        except Exception as exc:  # noqa: BLE001 -- reported by name, never swallowed
            outcome.append(f"apollo: NOT MOUNTED — {type(exc).__name__}: {exc}")
            return
        served = sorted(t["name"] for t in declared["transforms"].values() if t.get("enabled", True))
        outcome.append(f"apollo: mounted under '{declared['id']}' — {', '.join(served)}")

    # Apollo's MCP is OAuth-only, and an unauthorized handshake does not fail — it BLOCKS, waiting
    # on a browser redirect to a localhost callback. Measured 2026-09-07: this hung indefinitely
    # and had to be killed, which is strictly worse than refusing, because a server that never
    # finishes starting looks like a slow one. So the attempt is bounded and abandoned, and the
    # browser is pointed at a no-op first: a server process must never open one.
    os.environ.setdefault("BROWSER", "true")
    thread = threading.Thread(target=_attempt, name="apollo-mount", daemon=True)
    thread.start()
    thread.join(MOUNT_TIMEOUT_SECONDS)
    if thread.is_alive():
        gave_up.set()
        return [*lines,
            f"apollo: NOT MOUNTED — no authorized session on this host, and Apollo's MCP is "
            f"OAuth-only (no API key), so the handshake stalled waiting on an interactive "
            f"authorization this process will not perform. Gave up after {MOUNT_TIMEOUT_SECONDS}s "
            "and carried on serving everything else. This is the expected outcome anywhere but a "
            "host with a cached Apollo token: the four surfaces in "
            "connectors/apollo.connector.json are then consumed from the declaration by the "
            "client that does hold the session — which is where the spec's §6 and deploy.md both "
            "say Apollo lives, 'with whatever agent drives the practice'."
        ]
    return [*lines, *outcome]


# --- coverage_report, search_plan: surfaces.sourcing and surfaces.bench, the two wave-5 tools
# this practice declares (#25) --------------------------------------------------------------
# surfaces.targets is deliberately not declared — see the wave-5 declarations banner above.

SOURCING_LEDGER_VAR = "RECRUITING_SOURCING_LEDGER"
NOT_ELICITED = "not_elicited"
PLAN_MISSING = "plan_missing"
PLAN_STALE = "plan_stale"


def _sourcing_ledger() -> Path:
    """The sweep ledger every capture motion appends to — coverage_report's own surfaces.sourcing."""
    return Path(os.environ.get(SOURCING_LEDGER_VAR, ROOT / "sourcing.jsonl"))


def _coverage_module():
    """Import the rendered coverage.py sibling once, the way validate_record imports verify.py."""
    sys.path.insert(0, str(SCRIPTS))
    import coverage as rendered_coverage  # noqa: PLC0415 -- a rendered sibling, imported where used
    return rendered_coverage


@mcp.tool(annotations=READ_ONLY)
def coverage_report(
    candidate_id: str = "", window_days: int = 0, expected_thickness: int = 0
) -> dict:
    """Are we finding what exists — the factory's reading over `sourcing.jsonl`. Declares `surfaces.sourcing`.

    Two ways to call it. `candidate_id` alone reads that candidate's own
    `search_plan.coverage.{window_days,expected_thickness}` off their bench profile — never
    invented here — and scopes the reading to rows whose `scope` names them. Without
    `candidate_id`, supply both `window_days` and `expected_thickness` for a whole-practice
    reading, ungrouped by candidate.

    Returns one thickness verdict and a named reading (HEALTHY, SOURCE_EXHAUSTED, THIN_MARKET,
    NOTHING_POSTED) per source and per motion — the factory's arithmetic (`coverage.py`),
    unchanged and re-imported, never re-derived. What to do about a reading is the `coverage`
    skill's domain judgment (spec §4.6's reading-to-move table), never this tool's — this tool
    only carries the `scope`/`binding` stamp (`candidate:<id>` or the `SCOPE_DEFAULT` session
    default; `binding` is always `"local"`).
    """
    ledger = _sourcing_ledger()
    if not ledger.exists():
        return {"refused": f"no sweep ledger at {ledger} — record a sweep before reading coverage"}
    rendered = _coverage_module()
    if candidate_id:
        profile_path = _record_path(_bench_dir(), candidate_id)
        if profile_path is None:
            return {"refused": (
                f"candidate {candidate_id!r} names no record in {_bench_dir()} "
                f"({_held(_bench_dir())} on file)"
            )}
        try:
            profile = json.loads(profile_path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            return {"refused": f"cannot read {profile_path}: {exc}"}
        plan = profile.get("search_plan") if isinstance(profile, dict) else None
        coverage_block = plan.get("coverage") if isinstance(plan, dict) else None
        if not isinstance(coverage_block, dict):
            return {"refused": (
                f"{profile_path} has no search_plan.coverage block \N{EM DASH} run search-init "
                "(#24) to derive one before asking for a coverage reading; this tool never "
                "invents window_days or expected_thickness"
            )}
        window_days = coverage_block.get("window_days")
        expected_thickness = coverage_block.get("expected_thickness")
        if not isinstance(window_days, int) or not isinstance(expected_thickness, int):
            return {"refused": (
                f"{profile_path}'s search_plan.coverage must state window_days and "
                f"expected_thickness as whole numbers, got {coverage_block!r}"
            )}
    elif not window_days or not expected_thickness:
        return {"refused": (
            "coverage_report needs a candidate_id (reads its own search_plan.coverage), or both "
            "window_days and expected_thickness for a whole-practice reading"
        )}
    try:
        rows = rendered.parse_sweep_jsonl(ledger.read_text(encoding="utf-8"))
        scoped = [row for row in rows if candidate_id in row.scope] if candidate_id else rows
        report = rendered.coverage_report(
            scoped, window_days=window_days, expected_thickness=expected_thickness
        )
    except (OSError, rendered.CoverageContractError) as exc:
        return {"refused": f"{ledger}: {exc}"}
    payload = rendered.coverage_report_dict(report)
    payload["candidate"] = candidate_id or None
    payload["scope"] = _candidate_scope(candidate_id) if candidate_id else SCOPE_DEFAULT
    payload["binding"] = LOCAL_BINDING
    if not payload["by_source"] and not payload["by_motion"]:
        label = candidate_id or "(whole practice)"
        payload["no_reading"] = True
        if payload["rows_outside_window"]:
            payload["note"] = (
                f"{payload['rows_outside_window']} sourcing.jsonl row(s) scoped to {label} exist, "
                f"but none within the last {payload['window_days']}d \N{EM DASH} no reading; sweep "
                "again or widen the window. Not the same thing as NOTHING_POSTED, which the "
                "factory reserves for rows that exist and yielded zero."
            )
        else:
            payload["note"] = (
                f"no sourcing.jsonl rows are scoped to {label} \N{EM DASH} nothing has swept for "
                "them yet. Not the same thing as NOTHING_POSTED, which the factory reserves for "
                "rows that exist and yielded zero."
            )
    return payload


@mcp.tool(annotations=READ_ONLY)
def search_plan(candidate_id: str) -> dict:
    """One bench profile's own `search_plan` block — declares `surfaces.bench`.

    Three refusals, each opening with its own word: `not_elicited` (the playbook has not been run
    for this candidate yet), `plan_missing` (elicited, but nothing has planned from the answers —
    run search-init, #24), `plan_stale` (the plan's own `written` date predates `elicited` — the
    answers changed since it was derived). `contract.json`'s `query_fields.search_plan` is the
    schema this reads against; nothing here re-derives it, only reads what search-init already
    wrote. A successful response carries the `scope`/`binding` stamp, same as `coverage_report`.
    """
    profile_path = _record_path(_bench_dir(), candidate_id)
    if profile_path is None:
        return {"refused": (
            f"candidate {candidate_id!r} names no record in {_bench_dir()} "
            f"({_held(_bench_dir())} on file)"
        )}
    try:
        profile = json.loads(profile_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return {"refused": f"cannot read {profile_path}: {exc}"}
    if not isinstance(profile, dict):
        return {"refused": f"{profile_path} is not a JSON object"}
    if profile.get("elicitation_status") != "elicited":
        return {"refused": (
            f"{NOT_ELICITED}: {profile_path} carries no recorded elicitation at "
            "'elicitation_status', so nothing has been asked to plan from"
        )}
    plan = profile.get("search_plan")
    if not isinstance(plan, dict) or not plan:
        return {"refused": (
            f"{PLAN_MISSING}: {profile_path} is elicited but carries no 'search_plan' \N{EM DASH} "
            "run search-init (#24) to derive one"
        )}
    written, elicited = plan.get("written"), profile.get("elicited")
    if isinstance(written, str) and isinstance(elicited, str) and written < elicited:
        return {"refused": (
            f"{PLAN_STALE}: {profile_path} was elicited on {elicited} and its search_plan was "
            f"written on {written} \N{EM DASH} the plan predates the answers it claims to come "
            "from; re-derive it"
        )}
    return {
        "candidate_id": candidate_id, "search_plan": plan, "written": written, "elicited": elicited,
        "scope": _candidate_scope(candidate_id), "binding": LOCAL_BINDING,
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
    Also reports `sha` and `branch` (from `$GIT_SHA` / `$GIT_BRANCH`, baked in by the Dockerfile's
    build args — "unknown" off a plain `docker build` with neither supplied), so "is the served
    image origin/main's head?" is answerable; otherwise content-free on purpose — it must never
    say anything about the corpus.
    """
    from starlette.responses import JSONResponse

    return JSONResponse({
        "status": "ok",
        "sha": os.environ.get("GIT_SHA", "unknown"),
        "branch": os.environ.get("GIT_BRANCH", "unknown"),
    })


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
    # Said out loud on stderr before a transport starts, whichever one it is: stdout is the
    # protocol on stdio, and a mount that did not happen is exactly the fact a caller needs
    # before it decides this practice cannot reach Apollo.
    for line in mount_apollo():
        print(line, file=sys.stderr)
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

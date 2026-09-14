# /// script
# requires-python = ">=3.11"
# dependencies = ["fastmcp>=3,<4", "fastembed>=0.4,<1", "numpy>=1.26,<3", "starlette>=0.40,<2"]
# ///
"""The recruiting pool and bench as MCP tools, for an agent that speaks protocol.

Every tool here drives one of the rendered scripts under the recruiting-support skill, as a subprocess, with the same
arguments the skill tells a person to type. That is the whole design: the two surfaces cannot
disagree about ranking, marks, tiers or the ledger, because there is only one implementation and
neither surface is it. A judgment is still SHAPED by `record.py` and nowhere else — including from
here, where `make_judgment` runs that script against a scratch file inside a temporary directory
and hands back the row it wrote.

**Nothing served from this file writes anything a caller owns, and that is the design, not an
omission.** The owner ruled it on 2026-09-07: *the served surface owns no durable state; every
served tool is read-only or pure compute.* The consuming agent owns its own working files — the
judgments ledger included — and appends the row this server hands it wherever it keeps them.
This machine reads no repository and reaches no host (#157: the clone is gone). What it may hold
is the corpus `load_corpus` was handed, cached under the digest it returns
($RECRUITING_CORPUS_CACHE_DIR, keyed per digest, a stated time to live and free to scrap at any
time — see `_corpus_cache_root`), the derived caches beside it (embeddings, index, rankings), and
nothing else. All of it is rebuildable by pushing the same corpus again; none of it is owned
state.

The matching contract comes from $RECRUITING_CONTRACT, which ships with the code and needs no
override for local, stdio use. $RECRUITING_RANKINGS_DIR is where a ranking trace is cached;
$RECRUITING_CORPUS_CACHE_DIR is where a pushed corpus is cached. Every other working file — the
pool, the bench, the sourcing and judgments ledgers, practice.json — arrives BY VALUE, as an
argument, on every call that needs it, local or deployed alike: there is no directory this server
resolves for any of them any more.

The dependency ranges above carry upper bounds on purpose: the generator's own 2026-08-31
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

import base64
import hashlib
import hmac
import importlib
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Sequence
from datetime import datetime, timedelta, timezone
from pathlib import Path

from fastmcp import FastMCP
from fastmcp.exceptions import NotFoundError
from fastmcp.server.providers.skills import SkillsDirectoryProvider
from starlette.middleware import Middleware

ROOT = Path(__file__).resolve().parent.parent

# No served call may write anything under /app, and Python's own import machinery is the one place
# that would do it behind everyone's back: the first in-process import of a rendered sibling
# (`match`, `verify`, `coverage`) drops a `__pycache__` beside it — a write into a skill directory,
# and one that changes that directory's hash in `skills-lock.json`, so a served call could make the
# lock check red on a tree nobody edited. Off, process-wide, because the guarantee is process-wide.
sys.dont_write_bytecode = True

SKILLS_LOCK = ROOT / "skills-lock.json"


def _contract_version() -> str:
    """This practice's own `contract.json` version, read fresh — the one source every reader of it
    shares (the skill index, `state://skill-versions`), rather than each re-reading the file and
    drifting on how a missing or unreadable one is handled.
    """
    try:
        return json.loads((ROOT / "contract.json").read_text(encoding="utf-8"))["version"]
    except (OSError, ValueError, KeyError):
        return "0"


def _deployed_commit() -> str:
    """The commit this server was built from — `$GIT_SHA`, baked in by the Dockerfile's build args
    the same way `/health` reports it (`unknown` off a plain `docker build` with neither supplied)
    — so the instructions' own first line and the health endpoint tell the same story rather than
    a reader cross-checking two routes for one fact.
    """
    return os.environ.get("GIT_SHA", "unknown")


def _frontmatter_field(text: str, field: str) -> str:
    """One field's raw value from a SKILL.md's YAML frontmatter, single-line only.

    Every `description:` in this repository's skills is one long line, so this reads exactly that
    shape rather than pulling in a YAML dependency `mcp/server.py`'s own PEP 723 header does not
    declare. A multi-line value would come back empty, not wrong — the caller below skips it.
    """
    header = re.match(r"---\n(.*?)\n---\n", text, re.DOTALL)
    if not header:
        return ""
    match = re.search(rf"^{field}:\s*(.+)$", header.group(1), re.MULTILINE)
    return match.group(1).strip() if match else ""


def _first_sentence(text: str) -> str:
    """`text` up to and including its first sentence-ending period.

    Split on the first `". "` rather than every `.`, so an index line is one sentence and not the
    first clause before some other abbreviation — none of today's descriptions carry one, and a
    text with no `". "` at all comes back whole rather than truncated to nothing.
    """
    end = text.find(". ")
    return text[: end + 1] if end != -1 else text


def _skill_index_entries() -> list[dict]:
    """Every resource this server serves — its own URI, name and first sentence of guidance — the
    one walk `_skill_index_tail` (INSTRUCTIONS' own text) and `list_guidance` (the tool-only
    caller's mirror of it, #155) both build from, so the two cannot drift apart into two counts.

    Walks `ROOT / "skills"` — the same directory `SkillsDirectoryProvider` below is constructed
    against — rather than carrying a second, hand-kept list beside it: `.claude-plugin/plugin.json`
    went stale that way once already (#68, `tools/relock.py`'s `check_plugin_manifest`), and an
    instructions string is exactly as easy to forget on the next new skill. One entry per skill —
    its own URI, its name, the first sentence of its own frontmatter `description`, and the version
    a pinned copy can be compared against (this contract's own version plus the skill's own
    `skills-lock.json` sha256, #159's version half) — plus the two resources this file registers
    directly, `state://contract` and `state://skill-versions`.
    """
    try:
        lock = json.loads(SKILLS_LOCK.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        lock = {}
    contract_version = _contract_version()
    entries = []
    for skill_dir in sorted(p for p in (ROOT / "skills").iterdir() if p.is_dir()):
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.exists():
            continue
        sentence = _first_sentence(
            _frontmatter_field(skill_md.read_text(encoding="utf-8"), "description")
        )
        if not sentence:
            continue
        entry = lock.get(f"skills/{skill_dir.name}")
        version = f"contract {contract_version}, sha256 {entry['sha256'][:12]}" if entry else None
        entries.append({
            "uri": f"skill://{skill_dir.name}/SKILL.md",
            "name": skill_dir.name,
            "first_sentence": sentence,
            "version": version,
        })
    entries.append({
        "uri": "state://contract",
        "name": "contract",
        "first_sentence": "what this server owns (nothing), expects you to bring, and derives",
        "version": None,
    })
    entries.append({
        "uri": "state://skill-versions",
        "name": "skill-versions",
        "first_sentence": "every served skill's own version, in full (#159's version half)",
        "version": None,
    })
    return entries


def _skill_index_tail() -> str:
    """`_skill_index_entries()`, rendered as the one line per resource INSTRUCTIONS carries — so a
    client that reads only `INSTRUCTIONS` and the tool list already knows each one exists and how
    to fetch it (#142).
    """
    lines = []
    for entry in _skill_index_entries():
        suffix = f" [{entry['version']}]" if entry["version"] else ""
        lines.append(f"{entry['uri']} \N{EM DASH} {entry['first_sentence']}{suffix}")
    return "\n".join(lines)


INSTRUCTIONS = (
    "Ranks a pool of job descriptions against candidate profiles, and records human judgments "
    f"about pairs. This is recruiting-match {_contract_version()}, built from commit "
    f"{_deployed_commit()} — the same two numbers /health and contract.json report.\n\n"
    "STARTING FROM EMPTY \u2014 read this first, because it is the case this server used to leave "
    "an agent to work out for itself. Your working files are YOURS, wherever you keep them "
    "\u2014 profiles, roles, targets, sourcing rows, judgments \u2014 and this server holds none "
    "of it on its own: it reads no repository and reaches no host (#157). On an "
    "empty practice the first act is one candidate (run the elicitation playbook, keep the "
    "answers as a candidate record) or one role (a job description, checked with "
    "validate_record), then call load_corpus(records) with the records you are holding \u2014 "
    "that is what brings a corpus to this machine, BY VALUE, and it hands back the "
    "`corpus_digest` match_roles, match_bench and calibrate rank against. pool_stats() returns "
    "the same first-acts list as `next`, so call it first (with whatever you already hold, or "
    "nothing) and read what it says. If "
    "you hold no way to keep a candidate or role record between calls you cannot start a run "
    "from here at all \u2014 say so and "
    "ask whoever is driving you for that, rather "
    "than hunting this server for a file tool it does not have.\n\n"
    "Start with pool_stats(). Hand it the records you are about to load_corpus(), your own "
    "judgments and sourcing rows, and your own practice.json — it tells you how many records "
    "exist, which is the denominator on "
    "every claim you are about to make: a ranking is 'closest of the N on file', never 'best in "
    "the market' — and it lists the ids you handed it, so you have a handle to call search_plan, "
    "match_roles or match_bench by name rather than guessing one.\n\n"
    "This server does NOT source roles. There is no crawler and, since #156, no served fetch tool "
    "at all. A ranking runs against whatever corpus you pushed with load_corpus(); an unloaded "
    "or expired `corpus_digest` refuses by name rather than "
    "returning an empty ranking.\n\n"
    "THIS MACHINE REACHES NO HOST. Egress is empty (#156, #157). Every capture surface that used "
    "to be a tool here \u2014 the three "
    "job-board APIs, SEC EDGAR, the nine press-wire feeds, the same move already made for Apollo "
    "\u2014 is now a declaration YOU build your own call from: "
    "connectors/boards.declaration.json, connectors/edgar.openapi.json, "
    "connectors/newswire.feeds.json, connectors/apollo.connector.json. Each names the endpoint "
    "shape, the rate limit, and the attribution rule \u2014 your own contact, your own rate budget, "
    "never a shared one this machine held \u2014 and the skill that explains how to use it: "
    "skill://posted-demand for the boards, skill://hiring-triggers for EDGAR and the wires, "
    "skill://recruiting-service/references/apollo-toolset.md for Apollo. THEY CLASSIFY NOTHING: "
    "every event kind is read off a table in skill://hiring-triggers, and a source that table "
    "gives several rows is 'unclassified' with its candidates and the reason \u2014 read the "
    "reason before you decide.\n\n"
    "YOU MUST SUPPLY RECORD TEXT YOURSELF. load_corpus takes the records you are ranking against "
    "as JSON, and match_roles/match_bench each take the whole query record as JSON too. There is "
    "no getter \u2014 nothing here returns a stored record "
    "\u2014 so if you cannot read the file, say so rather than ranking on a placeholder. A ranking "
    "over invented text is noise with a score attached.\n\n"
    "Every ranking carries a `warnings` list. Read it and pass it on: it is where 'these are "
    "fixtures, not live openings' and 'this profile has no resume on file' get said. A refused call "
    "returns {'refused': <reason>} as a value, not an exception \u2014 check for that key.\n\n"
    "WHAT YOU MUST BRING IS PUBLISHED. Read the state://contract resource: `owned` is empty "
    "(this surface owns no durable state), `expected_from_agent` names every working file YOU own "
    "\u2014 pool/, profiles/, targets/, sourcing.jsonl, judgments.jsonl, relationships.jsonl, "
    "scoping/session.json \u2014 with the document that states each shape and which of its fields "
    "are the only copy of something, and which are a dated snapshot of somewhere else; and "
    "`derived` names what this "
    "machine rebuilds and you should never carry. It is DESCRIPTIVE: nothing here pushes a file to "
    "you and nothing here writes one for you. load_corpus(records) is the only direction there "
    "is \u2014 you push your corpus by value, this server hands back a digest, and that digest is "
    "what you rank against until it expires or you push again.\n\n"
    "NOTHING HERE WRITES ANYTHING YOU OWN, and that is deliberate: the served surface owns no "
    "durable state, so every tool is read-only or pure compute (owner's ruling, 2026-09-07). "
    "Ranking takes an optional `exclude` list of ids and returns a `trace_id`; make_judgment "
    "validates a pair against that trace, stamps it, and RETURNS the finished judgments.jsonl row "
    "for YOU to append wherever you keep judgments.jsonl. Two consequences to "
    "plan for: carry the ids you have already judged into the next ranking through `exclude`, "
    "because this server does not remember them; and a row you do not append is a row nobody "
    "recorded.\n\n"
    "The full contract is served beside this server as skills \u2014 read "
    "skill://recruiting-service/SKILL.md first.\n\n"
    "EVERY RESOURCE THIS SERVER SERVES, so a client that reads only this text and the tool list "
    "already knows each one exists and how to fetch it \u2014 read off this server's own skills "
    "directory at connect time, never a hand-kept count. A caller that cannot open one of these "
    "addresses at all (#155 \u2014 resources do not cross every MCP wire) can call list_guidance() "
    "and read_guidance(uri) instead:\n"
) + _skill_index_tail()
"""What a cold client is told before it calls anything (dmg-sift legibility audit, 2026-09-04).

The audit's finding was that this server sent a name and nothing else, so an agent's entire
onboarding was nine tool descriptions in registration order. A trial agent with no context then
ranked a candidate against three fixtures on placeholder text and called the result a match.

Every paragraph here is one thing that trial got wrong, in the order it went wrong. The
supply-your-own-text paragraph is shouted because it is a MISSING CAPABILITY, not a missing
explanation: until a record getter exists, an honest caller cannot rank a record it cannot read,
and this block is the only place that is said before the mistake.

The empty-start paragraph is the second trial's finding (2026-09-08, #116) and it comes first
because it is the earliest thing to get wrong: that agent read all of the below, on a practice
with nothing in it, and still spent half its turns hunting for a file tool because nothing had
told it its files were its own and lived somewhere else. The same list is returned by
`pool_stats` as `next`, which is the version an agent meets at the moment it matters; this is the
version it meets before it calls anything."""

mcp = FastMCP(
    "recruiting-match",
    instructions=INSTRUCTIONS,
    # #141: unset, this defaulted to the fastmcp library's own version (3.4.7 as of this writing)
    # rather than anything about this practice — a client's `initialize` reply named a number that
    # matched neither `/health` nor `contract.json`. The contract version is what a client can pin
    # to (it is served, versioned, and bumped in the same commits this file changes in), so it is
    # the one FastMCP itself has a field for; the commit is the other half and lives in the
    # instructions' first line instead, next to it.
    version=_contract_version(),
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


CORPUS_CACHE_VAR = "RECRUITING_CORPUS_CACHE_DIR"
CORPUS_TTL_HOURS = 24  # stated, not just implied — see `_prune_stale_corpora`


def _corpus_cache_root() -> Path:
    """Where a pushed corpus is materialized and cached, keyed by its own digest.

    **The clone's replacement (#157).** Nothing under this directory arrived any way but
    `load_corpus(records)`: there is no repository behind it, and nothing here reaches a host to
    fill it. `$RECRUITING_CORPUS_CACHE_DIR` is the volume on the deployed machine, so a cached
    corpus and the embeddings computed against it survive a redeploy; the default is a temp
    directory, so a local stdio session caches nothing inside this repository. Same shelf as
    `_rankings_dir` below — derived, rebuildable by pushing the corpus again, free to scrap.
    """
    default = Path(tempfile.gettempdir()) / "sift-recruiting-corpus"
    return Path(os.environ.get(CORPUS_CACHE_VAR, default))


def _corpus_digest(records: Sequence[dict]) -> str:
    """The digest `load_corpus` hands back: over every record's own id and canonical content.

    Order-independent — each record's `id\\0sha256(canonical JSON)` is computed first and the
    parts are sorted before the outer digest, so the same records pushed in a different order are
    the same corpus. A changed record — same id, different content, or the reverse — is a
    different digest; two callers pushing different corpora land at different digests and cannot
    collide by construction, which is the whole of "scoped to the caller" here: the scope IS the
    content, and there is no bearer identity this server could scope by instead (`BearerGate`
    below is one shared secret with no per-caller identity at all).
    """
    parts = [
        f"{record.get('id', '')}\0{_digest(json.dumps(record, sort_keys=True).encode())}"
        for record in records
    ]
    return _digest("\n".join(sorted(parts)).encode())


def _corpus_dir(digest: str) -> Path:
    """Where one digest's records live on disk, once `load_corpus` has materialized them."""
    return _corpus_cache_root() / digest


def _materialize_records(records: Sequence[dict], directory: Path) -> None:
    """Write `records` into `directory` as `<id>.json`, one file per record.

    The one write both `load_corpus` (into a persistent, digest-named directory) and every other
    tool below that needs a scratch directory for a rendered CLI's `--pool`/`--candidates`/`--roles`
    (into a `TemporaryDirectory`, gone when the call returns) share — records arrive by value now,
    and this is the one place that turns a list of them back into the files-on-disk shape the
    generator's own rendered scripts still expect. A record with no `id` gets a positional
    filename, the same fallback `_id_of` reads back on the far side.
    """
    directory.mkdir(parents=True, exist_ok=True)
    for index, record in enumerate(records):
        if not isinstance(record, dict):
            continue
        name = str(record.get("id") or f"record-{index}")
        (directory / f"{name}.json").write_text(json.dumps(record), encoding="utf-8")


def _prune_stale_corpora(keep: Path) -> None:
    """Best-effort scrap of every cached corpus older than `CORPUS_TTL_HOURS`, `keep` excepted.

    Never raises: a cache this sweep cannot clean is a disk-space matter for an operator, not a
    reason to fail the `load_corpus` call that is busy caching a fresh one. The TTL is stated, not
    guarded by a lock — a caller mid-ranking against a digest this sweep removes gets exactly the
    refusal a miss already gives (`_loaded_corpus`, below): push the corpus again.
    """
    root = _corpus_cache_root()
    if not root.is_dir():
        return
    cutoff = datetime.now(timezone.utc).timestamp() - CORPUS_TTL_HOURS * 3600
    for child in root.iterdir():
        if child == keep or not child.is_dir():
            continue
        try:
            if child.stat().st_mtime < cutoff:
                shutil.rmtree(child, ignore_errors=True)
        except OSError:
            continue


def _loaded_corpus(corpus_digest: str) -> Path:
    """The materialized directory `corpus_digest` names — refusing by name when nothing is cached.

    The one refusal every ranking tool below shares: a miss and an expired entry look identical
    from here (a directory that is not there), and they share a remedy, so they share a message.
    """
    directory = _corpus_dir(corpus_digest)
    if not directory.is_dir():
        raise Refused(
            f"corpus {corpus_digest!r} not loaded on this machine — call load_corpus(records) "
            "again with the corpus you are ranking against and use the digest it returns. A "
            f"cached corpus is scrapped after {CORPUS_TTL_HOURS}h and this server keeps no record "
            "of one it no longer holds; there is no coordination with anything else that may have "
            "called load_corpus, by design."
        )
    return directory


def _rankings_dir() -> Path:
    """Where one ranking is cached so a later judgment can be validated against it.

    **This is the store's contract; there is one writer (`_write_trace`) and one reader
    (`_load_trace`), both in this file.** The ruling's third category, verbatim: the volume holds
    the corpus and derived caches (embeddings, index, rankings), all rebuildable, and none of it is
    owned state — delete a trace and the ranking that made it can simply be run again, under a new
    id. `$RECRUITING_RANKINGS_DIR` is `/data/rankings` on the deployed machine (Dockerfile and
    fly.toml, which point here rather than restating this); the default is the system temporary
    directory, deliberately, so a local stdio session caches nothing inside this repository.

    Two properties of this store an operator has to know, because nothing enforces either:

    - **A trace lives as long as this directory does.** On the machine that is the volume, so it
      survives a redeploy and lands in the volume's daily snapshots; locally it is a temp
      directory. Nothing prunes it, and a retention window is a decision nobody has made — the
      same posture this practice's generator takes on `store.retention_days`, where refusing to
      assume is the correct state rather than a gap.
    - **A trace no longer holds the whole record it ranked (#82).** `_write_trace` keeps only the
      query's `id` and a `_digest` of its canonical JSON, so this directory is not the résumé-bearing
      one `deploy.md`'s egress paragraph used to mean — that copy lives only in the corpus the
      caller pushed (`_corpus_cache_root`, above), under its own TTL. Nothing prunes this directory
      regardless; deleting it is always safe.
    """
    default = Path(tempfile.gettempdir()) / "sift-recruiting-rankings"
    return Path(os.environ.get("RECRUITING_RANKINGS_DIR", default))


def _contract() -> Path:
    """The matching contract whose dimensions become the marks on every ranked row."""
    return Path(os.environ.get("RECRUITING_CONTRACT", ROOT / "contract.json"))


# MCP tool annotations — the service stating its own read/write contract in the protocol's own
# field, so a client can enforce a read-only binding in code instead of in prose. Four hints, spec
# names: readOnlyHint, destructiveHint, idempotentHint, openWorldHint.
#
# HONESTY NOTE on readOnlyHint for the ranking tools. load_corpus writes the corpus cache itself;
# match_roles, match_bench and calibrate write a derived embedding cache beside it so a settled
# corpus is not re-embedded every call, and the two ranking tools additionally write one ranking
# trace under $RECRUITING_RANKINGS_DIR so a judgment can be validated later without ranking the
# pair again. All of it is marked read-only anyway, deliberately: the hint's job is to say whether
# a tool changes state the CALLER cares about — a corpus the caller already pushed once, the
# bench, the ledger — and a rebuildable cache the caller can recreate by pushing again is none of
# those (C11: push again and the same digest comes back, from the same records). Marking them
# false would exclude every one of these tools from a read-only binding and make the binding
# useless, which is plainly not what the field is for. Said out loud here rather than left for
# someone to discover.
#
# `idempotentHint` is the one the trace actually strains: two identical rankings mint two trace
# ids, so "repeated calls have no additional effect" is true of everything a caller can observe in
# the answer and false of the cache behind it. Kept true-to-the-answer, and the strain written
# down here rather than left for a reader to find in `_write_trace`. `load_corpus` itself does not
# strain it at all: the same records twice are the same digest, materialized over the same files.
READ_ONLY = {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True}
#
# There is no append-only annotation any more, and its absence is the point. `record_judgment` was
# this surface's one write until 2026-09-07, when the owner ruled: "The served surface owns no
# durable state. Every served tool is read-only or pure compute." `make_judgment` replaced it as a
# pure function — it validates a judgment against the ranking that produced it and returns the row
# for the caller to append wherever it keeps judgments.jsonl — so every annotation in this file is
# now READ_ONLY, and a client can hold this whole server on a read-only binding without losing a
# tool. There is no READ_ONLY_EXTERNAL any more either (#157): `reload_inputs` was the one tool
# whose `openWorldHint` was true, because it reached github.com to pull the clone. This machine
# reaches no host at all now, so nothing here needs the hint that says otherwise.


def served(**registration):
    """Mark a function as a served tool, carrying the annotations and tags it registers with.

    Registration itself is deferred to `REGISTRATION_ORDER` at the foot of this file, and the
    split is the whole of #112. FastMCP lists tools in the order they were registered and a cold
    client reads that list top-down and calls the first thing it sees; before this, that order was
    wherever a function happened to sit in a 2,200-line file, so the entry point the instructions
    name (`pool_stats`) was fourth and `match_roles` — the one tool an empty practice cannot
    answer at all — was first.

    The order a client meets this practice is a decision about the front door, so it belongs in
    one place that states it rather than in the accident of file layout, where inserting a
    function silently rewrites it. The annotations stay here, on the function, because those are
    facts about the tool rather than about the door.
    """
    def mark(fn):
        fn.__served__ = registration
        return fn
    return mark

# --- wave-5 declarations: what this hand-wired server states about the shape dmg-sift's
# composition module (sift.mcp.composition.compose) would otherwise decide (#25) ----------------
#
# This server is the ADR-0004 promotion-time exception: no runtime dependency on `sift`, no
# `build_server`, every tool below is a plain function marked `@served` and registered by name in
# `REGISTRATION_ORDER` at the foot of this file (#112 — it read "a plain @mcp.tool function" until
# then), and each either shells to a fresh subprocess or reads a file fresh on every call. Nothing
# here is composed, so "declares the
# wave-5 shape" means stating it in this file's own terms rather than calling `compose()`:
#
# - LIFESPANS: none. The generator's `embeddings`/`records` steps exist to hold a model or a
#   connection open across calls; this server holds nothing across calls by design (`_run` forks a
#   subprocess per tool, `_corpus_dir`/`_contract` re-read a path fresh every time), so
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
#   `skills/hiring-triggers/references/target-contract.md:214-232`; this practice's application of
#   convention C11, `docs/architecture/conventions.md`) — the server does not become a state owner.
# - THE MANIFEST DECLARES SIX BLOCKS AND PUBLISHES NONE OF THEM (#62). `state://contract` names
#   `targets`, `bench`, `sourcing`, `judgments`, `relationships` and `scoping_session` under
#   `expected_from_agent`. That is a DIFFERENT SENSE of "declare" from the line above and the two
#   are easy to read as one: in the generator, declaring `surfaces.targets` in a config PUBLISHES
#   `list_targets`/`upsert_target`; the hand-written manifest here publishes nothing, because it
#   describes what the AGENT brings rather than configuring a composer. `surfaces.targets` is still
#   not declared in the sense above, `upsert_target` is still unserved, and the manifest naming
#   `targets` is this practice saying "that directory is yours and here is its shape" — the
#   opposite claim, not a softening of the one above it.
# - AND SINCE #61, NO SERVED WRITE AT ALL. That last clause stopped being about `targets/` alone
#   when the owner ruled on state ownership (2026-09-07, verbatim on #13): every served tool is
#   read-only or pure compute, `record_judgment` became `make_judgment` — which returns the row
#   instead of appending it — and the two ranking tools grew an `exclude` list so an agent can
#   carry its own judged set into a call. What the machine may hold is the corpus and derived
#   caches (`_rankings_dir`, the embedding cache); the practice's judgments are the practice's own
#   file, read here when one is declared and written here never.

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


def _rendered(name: str):
    """One rendered sibling, imported in-process — the second contract this file has with them.

    Every script under SCRIPTS is reached two ways: as a CLI (`_run`, the contract the skill
    documents) and, for three of them, as an imported module — `verify` for the record contract,
    `coverage` for the factory's arithmetic, `match` for where a pool's embedding cache lives and
    how a ranked row becomes the machine's side of a judgment. That second contract is unversioned,
    undocumented and not this repository's to edit, so it gets exactly one adapter: this one. It is
    the single place a reader learns the second contract exists, the path is inserted once rather
    than per call, and an import that fails leaves as `Refused` — the same shape `_run` gives a
    subprocess failure, because a tool whose contract says a refusal is a value must not answer a
    missing sibling with a traceback.
    """
    if str(SCRIPTS) not in sys.path:
        sys.path.insert(0, str(SCRIPTS))
    try:
        return importlib.import_module(name)
    except ImportError as exc:
        raise Refused(
            f"the rendered {name}.py beside this server could not be imported ({exc}); it is "
            f"expected at {SCRIPTS / f'{name}.py'} and is re-rendered by tools/render_scripts.py"
        ) from exc


def _id_of(path: Path) -> str:
    """The id one record file carries: its own `id`, else its filename stem.

    `record.py`'s `corpus_ids` in the path-to-id direction, and one clause further on the one case
    the two differ: a file that will not parse is *skipped* there (named in `skipped`, contributing
    no id) and gets its filename stem here. The clause is deliberate and it is the safer direction
    for this caller — an unreadable file keeps an id, so it stays in the pool where `match.py`
    reports it nonconforming, and a caller who names that stem in `exclude` gets what they asked
    for rather than a silent no-op.
    """
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return path.stem
    return str(raw.get("id", path.stem)) if isinstance(raw, dict) else path.stem


def _pool_without(
    directory: Path, exclude: Sequence[str], tmp: Path
) -> tuple[Path, list[str], list[str]]:
    """A stand-in for `directory` holding every record except `exclude`, for one ranking.

    The rendered scripts rank a DIRECTORY, so "do not rank these ids" has to mean handing them a
    directory that does not contain them — symlinks, so no résumé is ever copied, plus the
    embedding cache copied in beside them so the records that remain are not embedded a second
    time (`match.py` caches vectors by model-and-text in a file beside the pool, and a fresh
    directory would start cold). Ranking what is left is what makes `k` and `ranked_from` honest:
    both count the records still in play, not the ones the caller has already judged.

    Returns the directory to rank, the ids actually removed, and the ids nothing matched. The last
    is never dropped quietly — it becomes a warning on the ranking, because an exclusion that
    matched nothing looks exactly like one that worked.

    One cost, priced rather than hidden: the cache copy is one-way. Vectors computed during an
    excluded ranking die with the temporary directory, so a query embedded here is embedded again
    next time. Copying the stand-in's cache back would be worse — `match.py` prunes the keys its
    run did not use, so writing it back would evict the excluded records' own vectors from the real
    cache. A merge is the fix if this ever bites; the corpus is three records today.
    """
    rendered = _rendered("match")
    wanted, removed = set(exclude), []
    kept = tmp / directory.name
    kept.mkdir(parents=True)
    for path in sorted(directory.glob("*.json")):
        if path.name.startswith("."):
            continue
        record_id = _id_of(path)
        if record_id in wanted:
            removed.append(record_id)
            continue
        (kept / path.name).symlink_to(path.resolve())
    cache = rendered.embedding_cache_path(directory)
    if cache.exists():
        shutil.copyfile(cache, rendered.embedding_cache_path(kept))
    return kept, sorted(removed), sorted(wanted - set(removed))


def _rank_full(
    query_json: str, directory: Path, exclude: Sequence[str]
) -> tuple[dict, list[str], list[str]]:
    """`match.py rank --json` verbatim over `directory` minus `exclude`, and what was removed.

    Three things, kept apart on purpose: the script's report **exactly as it produced it** (every
    row, uncut, because the trace holds the whole ranking and a judgment made on rank 40 is as real
    as one made on rank 1), the ids this server removed before the script ever saw the directory,
    and the ids nothing matched. The last two are the server's own facts, not the script's — folding
    them into the report would make "the report" mean two different things depending on which side
    of this line a reader stands.
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        query = _query_file(query_json, tmp)
        pool, excluded, unmatched = directory, [], []
        if exclude:
            pool, excluded, unmatched = _pool_without(directory, exclude, tmp)
        args = ["rank", "--query", str(query), "--pool", str(pool), "--json"]
        if _contract().exists():
            args += ["--contract", str(_contract())]
        report = json.loads(_run("match.py", *args))
    return report, excluded, unmatched


# --- lanes: a laned profile's own ranking, per kept lane (#153) --------------------------------
# `search_plan.lanes` is search-init's own algebra over a candidate's titles
# (`skills/search-init/scripts/derive.py`); this server never derives or judges one, it only reads
# the ones already `kept`. The word-overlap match below is duplicated rather than imported from
# that skill's own `categories.py`, whose docstring reserves it "read by plan.py, and by nothing
# else" (C2) — this is the mechanical form of `skills/posted-demand/SKILL.md`'s matching-by-function
# paragraph, applied to a pool record instead of a live posting.
_LANE_MATCH_STOPWORDS = frozenset(
    {"vp", "svp", "evp", "chief", "head", "of", "the", "and", "officer", "director", "for", "a"}
)
# Occupational suffixes common enough across unrelated functions that sharing only one of them is
# not evidence of "the same function" — "Head of Engineering, Data Platform" and "VP Sales
# Engineering" share `engineering` and mean nothing alike. Distinct from `_LANE_MATCH_STOPWORDS`
# (seniority words, dropped everywhere): these words carry real content within a candidate's own
# narrow title list, which is why `derive.py`'s clustering (over that list alone) does not need
# this list at all — it only matters once a lane is matched against the open vocabulary of a pool.
_LANE_MATCH_GENERIC_WORDS = frozenset(
    {"engineering", "leadership", "management", "technology", "development", "operations", "product"}
)
_LANE_MATCH_WORD_RE = re.compile(r"[a-z0-9]+")


def _lane_match_words(text: object) -> set[str]:
    """`text`'s own content words — seniority/connective words dropped, same as `derive.py`'s."""
    return {
        word for word in _LANE_MATCH_WORD_RE.findall(str(text).lower())
        if word not in _LANE_MATCH_STOPWORDS
    }


def _kept_lanes(profile: object) -> list[dict]:
    """This profile's own `search_plan.lanes` whose `status` is `kept` — a laned ranking's set.

    A `proposed`, `merged` or `dropped` lane never reaches a ranking or a coverage reading:
    search-init's judgment step is what turns a proposal into something downstream may read
    (skill://search-init/SKILL.md).
    """
    if not isinstance(profile, dict):
        return []
    plan = profile.get("search_plan")
    lanes = plan.get("lanes") if isinstance(plan, dict) else None
    return [lane for lane in lanes if isinstance(lane, dict) and lane.get("status") == "kept"] \
        if isinstance(lanes, list) else []


def _lane_word_match(record_words: set[str], lane_words: set[str]) -> bool:
    """Whether an overlap between a record's words and a lane's own words is real evidence.

    One shared word counts only when it is not purely generic (`_LANE_MATCH_GENERIC_WORDS`); two or
    more shared words count regardless, on the theory that two weak signals together are stronger
    than either alone. A precision-biased proxy for what `skills/posted-demand/SKILL.md`'s
    matching-by-function paragraph asks a human to judge — see that file for the actual rule; this
    is only what a mechanical filter can safely stand in for it.
    """
    overlap = record_words & lane_words
    return bool(overlap - _LANE_MATCH_GENERIC_WORDS) or len(overlap) >= 2


def _record_matches_lane(record: dict, lane_words: set[str]) -> bool:
    """Whether a pool record's own title or functional focus falls in a lane's own words."""
    if not lane_words:
        return False
    if _lane_word_match(_lane_match_words(record.get("title", "")), lane_words):
        return True
    focus = record.get("functional_focus")
    return isinstance(focus, str) and _lane_word_match(_lane_match_words(focus), lane_words)


def _pool_for_lane(
    directory: Path, lane: dict, exclude: Sequence[str], tmp: Path
) -> tuple[Path, list[str]]:
    """A stand-in for `directory` holding only the records this lane's own titles match.

    Built the way `_pool_without` builds its own stand-in — symlinks plus the embedding cache
    copied alongside, since `match.py` ranks a DIRECTORY — narrowed twice: first to what
    `skills/posted-demand/SKILL.md`'s matching-by-function paragraph calls this lane, then by the
    caller's own `exclude`. Returns the directory to rank and the `exclude` ids actually found (and
    removed) inside it; an `exclude` id this lane never matched is not this function's to warn
    about — `match_roles`' own top-level ranking already does, over the whole pool.
    """
    rendered = _rendered("match")
    lane_words: set[str] = set()
    for title in lane.get("titles") or []:
        lane_words |= _lane_match_words(title)
    wanted, removed = set(exclude), []
    kept = tmp / f"{directory.name}--{lane.get('id', 'lane')}"
    kept.mkdir(parents=True)
    for path in sorted(directory.glob("*.json")):
        if path.name.startswith("."):
            continue
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if not isinstance(raw, dict) or not _record_matches_lane(raw, lane_words):
            continue
        record_id = _id_of(path)
        if record_id in wanted:
            removed.append(record_id)
            continue
        (kept / path.name).symlink_to(path.resolve())
    cache = rendered.embedding_cache_path(directory)
    if cache.exists():
        shutil.copyfile(cache, rendered.embedding_cache_path(kept))
    return kept, sorted(removed)


def _rank_lane(query_json: str, directory: Path, lane: dict, exclude: Sequence[str]) -> tuple[dict, list[str]]:
    """One lane's own `match.py rank --json`, over the pool narrowed to that lane. See `_rank_full`."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        query = _query_file(query_json, tmp)
        pool, removed = _pool_for_lane(directory, lane, exclude, tmp)
        args = ["rank", "--query", str(query), "--pool", str(pool), "--json"]
        if _contract().exists():
            args += ["--contract", str(_contract())]
        report = json.loads(_run("match.py", *args))
    return report, removed


def _lane_rankings(
    profile: dict, directory: Path, corpus_digest: str, lanes: list[dict], k: int,
    exclude: Sequence[str],
) -> list[dict]:
    """Every kept lane's own ranking — its own pool subset, its own trace, its own provenance note.

    `directory` is the same materialized corpus `match_roles` itself ranked against
    (`_loaded_corpus(corpus_digest)`), narrowed further per lane by `_pool_for_lane` — never a
    second directory this server resolves on its own (#157). The top-level ranking this sits
    beside is never touched: `does not count` names exactly this (`skills/search-init/SKILL.md`) —
    a per-lane ranking that silently re-sorts the window ranking.
    """
    results = []
    for lane in lanes:
        lane_id, label = lane.get("id"), lane.get("label")
        try:
            report, removed = _rank_lane(json.dumps(profile), directory, lane, exclude)
        except Refused as exc:
            results.append({"lane_id": lane_id, "label": label, "refused": str(exc)})
            continue
        payload = _cut(report, k, removed, [])
        payload["lane_id"] = lane_id
        payload["label"] = label
        payload["provenance_note"] = (
            f"rank 1 of {payload['ranked_from']} means closest of the {payload['ranked_from']} in "
            f"the {label!r} lane, not best in the market"
        )
        payload["trace_id"], cache_warnings = _write_trace(
            "match_roles", profile, k, removed, report, corpus_digest, lane=lane_id
        )
        payload["warnings"] += cache_warnings
        results.append(payload)
    return results


def _exclusion_warnings(unmatched: Sequence[str]) -> list[str]:
    """What a caller must be told about its own exclude list: the ids that matched no record."""
    if not unmatched:
        return []
    return [(
        f"{len(unmatched)} excluded id(s) matched no record and changed this ranking not at all: "
        f"{', '.join(unmatched)}. An exclusion that matched nothing looks exactly like one that "
        "worked — check the id against the ranking you took it from."
    )]


def _cut(report: dict, k: int, excluded: list[str], unmatched: list[str]) -> dict:
    """The payload a ranking tool answers with: `k` rows shown, the denominator left alone.

    Pure, and separate from the trace on purpose — the trace keeps every row, this keeps the ones
    the caller asked to see. This is also where the script's report and the server's own facts
    about the exclusion meet, in the response and nowhere earlier.
    """
    payload = dict(report)
    shown = payload["rows"][:k]
    payload["rows"] = shown
    payload["rows_shown"] = len(shown)
    payload["excluded"] = excluded
    payload["exclude_unmatched"] = unmatched
    payload["warnings"] = _exclusion_warnings(unmatched)
    still = (
        f"still in play after your {len(excluded)} exclusion(s)" if excluded else "on file"
    )
    payload["provenance_note"] = (
        f"rank 1 of {payload['ranked_from']} means closest of the {payload['ranked_from']} "
        f"{still}, not best in the market; scores and tiers compare only within the "
        f"{payload['model']} configuration that produced them, and tier 2 is 'not the top tied "
        "group', not 'second'"
    )
    return payload


TRACE_ID_SHAPE = re.compile(r"[0-9a-f]{16}")
DIRECTIONS = ("match_roles", "match_bench")


def _write_trace(
    direction: str,
    query: object,
    k: int,
    excluded: list[str],
    report: dict,
    corpus_digest: str = "",
    lane: str | None = None,
) -> tuple[str, list[str]]:
    """Cache one ranking's shape under a fresh id; return the id, and any warning about writing it.

    Two readers, and they want different fields — said here because the store's contract is this
    function and a field whose reason names the wrong reader is a field nobody maintains:

    - `make_judgment` reads `direction`, `query_id`, `corpus_digest`, `excluded`, `lane` and
      `report` — which side of the pair was the query, which materialized corpus the other side
      ranked in (#157 — `_shaped_row` resolves it with `_corpus_dir`, never a directory of this
      server's own), whether this pair is in the ranking, which lane (if any) produced it, and the
      row to build the machine's side from, all without ranking again.
    - **an audit** reads `query_id`, `query_hash`, `k` and `created` — WHICH record was ranked
      (`query_id`, confirmed against the record on file by recomputing `query_hash` the same way,
      below), how much of it the caller was shown, and when. `skills/deployment-audit/SKILL.md` is
      that reader; a trace is evidence of what a ranking saw, and evidence with no date and no cut
      reads as live.

    `report` is `match.py`'s own report, stored exactly as the script produced it; `excluded` is
    this server's fact about what it removed first, kept beside it rather than folded in.

    **The query's whole body never lands in the trace (#82).** `match_roles`' query is a whole
    candidate profile — a résumé, in the field this server otherwise never stores — and a trace
    lives on `_rankings_dir()`'s own posture: derived, rebuildable, and nothing prunes it. `id` and
    a `_digest` of the canonical (sorted-key) JSON are everything either reader above needs: an
    audit that wants to confirm what was ranked re-reads the record `query_id` names and compares
    its own `query_hash`, rather than trusting a copy that would sit on disk exactly as long as
    nothing prunes it.

    A trace that cannot be written is a warning, never an exception: the ranking already succeeded
    and the answer belongs to the caller. A cache whose failure takes the answer with it is not a
    cache.
    """
    trace_id = secrets.token_hex(8)
    path = _rankings_dir() / f"{trace_id}.json"
    trace = {
        "trace_id": trace_id,
        "direction": direction,
        "created": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "query_id": str(query.get("id", "")) if isinstance(query, dict) else "",
        "query_hash": _digest(json.dumps(query, sort_keys=True).encode()) if isinstance(query, dict) else "",
        "k": k,
        "excluded": excluded,
        "lane": lane,
        "corpus_digest": corpus_digest,
        "report": report,
    }
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(trace, indent=2), encoding="utf-8")
    except OSError as exc:
        return "", [(
            f"this ranking was not cached ({exc}), so `trace_id` is empty and make_judgment has "
            f"nothing to validate a judgment against. The ranking above stands; judging from it "
            f"needs {_rankings_dir()} to be writable, then one more call."
        )]
    return trace_id, []


def _load_trace(trace_id: str) -> dict:
    """One cached ranking by id — refusing by name when this server did not write it.

    The id shape is checked before it is ever joined to a path: a trace id is sixteen hex
    characters this server minted, and anything else is refused as a bad id rather than opened as
    a file name a caller chose. Beyond that, a missing trace and an invented one get the same
    answer, because they need the same remedy: rank again and judge against the id that ranking
    returns. A trace lives exactly as long as `_rankings_dir()` does — on the deployed machine that
    is the volume, so it survives a redeploy; locally it is a temporary directory, so it does not
    survive a reboot. Either way it is a derived cache, and the ruling says nothing here is durable
    state.
    """
    if not TRACE_ID_SHAPE.fullmatch(trace_id):
        raise Refused(
            f"{trace_id!r} is not the shape of a trace id this server mints (sixteen hex "
            "characters) — call match_roles or match_bench and use the trace_id it returns"
        )
    try:
        return json.loads((_rankings_dir() / f"{trace_id}.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        raise Refused(
            f"no ranking was recorded under {trace_id!r} on this server — call match_roles again "
            "(or match_bench, whichever direction you judged in) and make the judgment against "
            "the trace_id that call returns. Traces are a derived cache on whatever storage this "
            "server was given, and this server keeps no judgment of its own to fall back on."
        ) from None


# `records` defaults to a shared empty list for the same reason `exclude` does below: a cold
# client reads `{"type": "array", "default": []}` off the served schema, where a nullable
# parameter would say "or null", which means nothing to a caller — and an empty corpus (zero
# records) is itself a legitimate thing to push, not an error.
@served(annotations=READ_ONLY)
def load_corpus(records: list[dict] = []) -> dict:  # noqa: B006
    """Cache a corpus by content and hand back the `corpus_digest` match_roles, match_bench and
    calibrate rank against — the only way a corpus reaches this machine (#157): by value, never by
    a repository this server clones.

    The digest is over every record's own canonical content: the same corpus twice is the same
    digest, and two different corpora cannot collide. Cached for `CORPUS_TTL_HOURS`h, then free to
    be scrapped — a stale or unknown digest refuses by name; call this again. Full contract:
    skill://recruiting-service/references/tool-contract.md.
    """
    digest = _corpus_digest(records)
    directory = _corpus_dir(digest)
    _materialize_records(records, directory)
    os.utime(directory, None)  # refresh mtime so a repeat push of the same digest is not pruned
    _prune_stale_corpora(keep=directory)
    expires = datetime.now(timezone.utc) + timedelta(hours=CORPUS_TTL_HOURS)
    return {
        "corpus_digest": digest,
        "count": len(records),
        "expires": expires.isoformat(timespec="seconds"),
    }


# `exclude` defaults to a shared empty list and is never mutated here or in match_bench. It is
# written that way on purpose: a cold client then reads `{"type": "array", "default": []}` off the
# served schema, which says "name the ids to leave out", where a nullable parameter would say
# "or null", which means nothing to a caller.
@served(annotations=READ_ONLY)
def match_roles(corpus_digest: str, profile_json: str, k: int = 10, exclude: list[str] = []) -> dict:  # noqa: B006
    """Candidate → roles: rank the pool `load_corpus` cached under `corpus_digest` against a
    candidate profile (full JSON as a string).

    `exclude` removes pool ids before ranking runs, so `k` and `ranked_from` count what is left. A
    laned profile's reply also carries `lanes`: one ranking per kept lane, beside this unchanged
    top-level one. Refuses by name when `corpus_digest` names no corpus this server holds, or the
    profile carries no `narrative`. Full contract, including `trace_id`, `warnings` and what marks
    a role's own `requirements`: skill://recruiting-service/references/tool-contract.md.
    """
    try:
        directory = _loaded_corpus(corpus_digest)
        report, excluded, unmatched = _rank_full(profile_json, directory, exclude)
    except Refused as exc:
        return {"refused": str(exc)}
    payload = _cut(report, k, excluded, unmatched)
    try:
        profile = json.loads(profile_json)
    except ValueError:
        profile = None
    payload["warnings"] += _profile_warnings(profile) + _fixture_warnings(
        directory, [str(row.get("id", "")) for row in payload["rows"]]
    )
    payload["trace_id"], cache_warnings = _write_trace(
        "match_roles", profile, k, excluded, report, corpus_digest
    )
    payload["warnings"] += cache_warnings
    lanes = _kept_lanes(profile)
    if lanes:
        payload["lanes"] = _lane_rankings(profile, directory, corpus_digest, lanes, k, exclude)
    return payload


@served(annotations=READ_ONLY)
def match_bench(corpus_digest: str, jd_json: str, k: int = 10, exclude: list[str] = []) -> dict:  # noqa: B006
    """Role → bench: rank the bench `load_corpus` cached under `corpus_digest` against one JD
    (full JSON as a string).

    `exclude` names bench ids to leave out; `trace_id` and refusals work exactly as in
    `match_roles`, one side over — including a `corpus_digest` this server does not hold. Marks
    here are computed record-against-query, so a candidate-side `query_relative` override cannot
    fire — full contract: skill://recruiting-service/references/tool-contract.md.
    """
    try:
        directory = _loaded_corpus(corpus_digest)
        report, excluded, unmatched = _rank_full(jd_json, directory, exclude)
    except Refused as exc:
        return {"refused": str(exc)}
    payload = _cut(report, k, excluded, unmatched)
    try:
        role = json.loads(jd_json)
    except ValueError:
        role = None
    payload["trace_id"], cache_warnings = _write_trace(
        "match_bench", role, k, excluded, report, corpus_digest
    )
    payload["warnings"] += cache_warnings
    return payload


def _trace_row(trace: dict, candidate_id: str, role_id: str) -> dict:
    """The trace's own ranked row for this pair — or a refusal naming the trace and the pair.

    Which side of the pair was the query is the TRACE's fact, never the caller's: a `match_roles`
    trace ranked roles for one candidate, a `match_bench` trace ranked candidates for one role. So
    the query side must be the id that ranking already holds, and the other side must be a row it
    actually produced. A pair the ranking never saw is refused rather than recorded, and `unlisted`
    never appears on this path at all — a row in a trace always has a machine side, so the escape
    that writes a judgment without one is not something a network caller can reach from here. That
    remains a human decision at `record.py`, where it is attributable to a person.
    """
    trace_id = trace.get("trace_id")
    direction = str(trace.get("direction", ""))
    if direction == "match_roles":
        query_side, query_id, row_side, row_id = "candidate", candidate_id, "role", role_id
    elif direction == "match_bench":
        query_side, query_id, row_side, row_id = "role", role_id, "candidate", candidate_id
    else:
        raise Refused(
            f"trace {trace_id} names the direction {direction!r}, which is not one this server "
            f"ranks in ({', '.join(DIRECTIONS)}) — rank again and judge against the new trace"
        )
    ranked_for = str(trace.get("query_id") or "")
    if not ranked_for:
        raise Refused(
            f"the {query_side} record ranked under trace {trace_id} carries no `id`, so no row in "
            f"it can be attributed to {query_id!r}. Rank again with a record whose `id` is the one "
            "on file — a judgment naming an id the ranking never knew is a row nobody can join."
        )
    if ranked_for != query_id:
        raise Refused(
            f"trace {trace_id} ranked for {query_side} {ranked_for!r}, not {query_id!r}. A "
            f"judgment belongs to the ranking that produced it; call {direction} for this pair "
            "and judge against that trace."
        )
    for row in trace["report"]["rows"]:
        if str(row.get("id", "")) == row_id:
            return row
    ranked = [str(row.get("id", "")) for row in trace["report"]["rows"]]
    named = ", ".join(ranked[:20]) + (f", and {len(ranked) - 20} more" if len(ranked) > 20 else "")
    excluded = (
        " You excluded it from that ranking, so it was never ranked."
        if row_id in trace.get("excluded", [])
        else ""
    )
    raise Refused(
        f"{row_side} {row_id!r} is not in trace {trace_id}: it ranked {named or 'nothing'}."
        f"{excluded} The machine's side of a judgment comes out of the ranking the human was "
        "looking at, so a pair that ranking never produced cannot be recorded from here."
    )


def _shaped_row(
    candidate_id: str, role_id: str, judgment: str, note: str, snapshot: dict, trace: dict
) -> dict:
    """The exact ledger line `record.py` would append — built by `record.py`, and read back.

    The one honest way to answer "what would land" is to let the rendered script land it: it runs
    against a scratch ledger inside a TemporaryDirectory, this reads the single line it wrote, and
    the directory takes the file with it on the way out. Every check the CLI applies runs here
    because this IS the CLI — the judgment vocabulary, the recorded date, the ledger contract, the
    two-sided guard, and both ids resolved against `--candidates`/`--roles` (record.py's own check
    is existence-by-id in each directory, `record.py`'s `corpus_ids`).

    Neither directory is this server's own bench or pool any more (#157: there is none). The
    corpus side is the SAME materialized directory `match_roles`/`match_bench` ranked against
    (`trace["corpus_digest"]`, still cached under its own TTL); the query side — the one this
    server never keeps a copy of, #82 — is a one-file stand-in for the id `_trace_row` has already
    confirmed this trace ranked for, so record.py re-derives existence from a fact this call
    already holds rather than a directory it would otherwise have to re-read. Nothing this server
    serves writes anywhere else: the returned row is the caller's to append wherever it keeps
    judgments.jsonl.
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        query_id = candidate_id if trace.get("direction") == "match_roles" else role_id
        query_side = tmp / "query_side"
        _materialize_records([{"id": query_id}], query_side)
        digest = str(trace.get("corpus_digest") or "")
        corpus_side = _corpus_dir(digest) if digest else query_side
        candidates_dir, roles_dir = (
            (query_side, corpus_side) if trace.get("direction") == "match_roles"
            else (corpus_side, query_side)
        )
        scratch = tmp / "judgments.jsonl"
        args = [
            "record", "--ledger", str(scratch),
            "--candidate", candidate_id, "--role", role_id, "--judgment", judgment,
            "--candidates", str(candidates_dir), "--roles", str(roles_dir), "--machine", "-",
        ]
        if note:
            args += ["--note", note]
        _run("record.py", *args, stdin=json.dumps(snapshot))
        line = scratch.read_text(encoding="utf-8").strip() if scratch.exists() else ""
    if not line:
        raise Refused(
            "record.py accepted this judgment and wrote no row, which should be impossible — "
            "nothing was recorded anywhere, and there is nothing to hand back"
        )
    return json.loads(line)


def _machine_side(row: dict, report: dict) -> dict:
    """One trace row as the machine's side of a judgment — `match.py`'s constructor, not ours.

    `machine_snapshot` builds it through the ledger's own `parse_mark`, so a mark the ledger would
    refuse is refused here rather than at the moment somebody tries to record it. That refusal
    arrives as the rendered module's own exception class and leaves as ours: a tool whose contract
    says a refusal is a value must not answer with a traceback.
    """
    rendered = _rendered("match")
    try:
        return rendered.snapshot_dict(
            rendered.machine_snapshot(row, report["ranked_from"], report["model"])
        )
    except rendered.MatchContractError as exc:
        raise Refused(
            f"the trace's own row for this pair cannot be read as a machine snapshot ({exc}) — "
            f"the ranking that produced it is the thing to look at, not this judgment"
        ) from exc


def _judgment_scope(candidate_id: str, lane_id: str | None) -> str:
    """The generator's own scope shape, extended with the lane a laned ranking was made in (#153).

    `candidate:<id>` unchanged when no lane produced this trace; `candidate:<id>/lane:<lane id>`
    when it did. `record.py`'s own row schema has no field for this (it is generated, not this
    repository's to extend), so the ledger's own carrier is `note` — see `make_judgment` and
    `judgment-ledger.md`.
    """
    base = _candidate_scope(candidate_id)
    return f"{base}/lane:{lane_id}" if lane_id else base


@served(annotations=READ_ONLY)
def make_judgment(
    trace_id: str, candidate_id: str, role_id: str, judgment: str, note: str = ""
) -> dict:
    """Validate one judgment against the ranking that produced it and hand back the finished row —
    this writes nothing; you append `record` wherever you keep your own `judgments.jsonl`.

    Refuses when `trace_id` names no trace on this machine, or the pair is not one that trace
    ranked. Full contract: skill://recruiting-service/references/tool-contract.md.
    """
    try:
        trace = _load_trace(trace_id)
        row = _trace_row(trace, candidate_id, role_id)
        snapshot = _machine_side(row, trace["report"])
        lane_id = trace.get("lane") or None
        # `record.py`'s row has no lane field of its own (#153) — `note` is the only one it carries
        # through unedited, so a laned judgment's row says which lane it was made in there.
        noted = f"[lane:{lane_id}] {note}".strip() if lane_id else note
        record = _shaped_row(candidate_id, role_id, judgment, noted, snapshot, trace)
    except Refused as exc:
        return {"refused": str(exc)}
    return {
        "record": record,
        "append_to": "judgments.jsonl",
        "scope": _judgment_scope(candidate_id, lane_id),
        "binding": LOCAL_BINDING,
        "ranked_at": trace.get("created", ""),
    }


def _judgment_tallies(judgments_jsonl: str, counts: dict[str, int], two_sided: int) -> dict:
    """The judgments block of `pool_stats`: tallies over the ledger TEXT you handed it (#157).

    Empty `judgments_jsonl` and a ledger that truly holds no rows both count zero, and they mean
    opposite things — one is "you did not pass your ledger" and the other is "nobody has judged
    anything" — but this server keeps no ledger of its own to tell them apart any more, so it names
    the ambiguity rather than picking one silently. That is the "no silent skips" rule applied to a
    reader rather than to a writer.
    """
    block = {"counts": counts, "two_sided": two_sided}
    if not judgments_jsonl.strip():
        block["note"] = (
            "no judgments_jsonl was handed to pool_stats, so these tallies are zero for want of "
            "input, not necessarily for want of judgments. This server keeps no ledger of its own "
            "(#157): make_judgment hands each row back and you append it wherever you keep "
            "judgments.jsonl; pass that file's content here to see real tallies."
        )
    return block


# --- what an empty practice must say first (#116) ----------------------------------------------
# The 2026-09-08 fresh-start trial: a cold agent holding only this server, on an empty pool and
# bench, called `pool_stats`, got two zeros and `sectors_in_use: []`, read `state://contract` and
# two skills, then spent six of its twelve turns asking for Bash, Read, Write and Glob — each
# refused by its own harness — and hit the turn cap having named no first act. Everything it
# needed was in prose it had already read. On an empty practice a tool is what an agent reaches
# first, so the answer has to be a tool's to give.

REPO_SENTENCE = (
    "Your working files are yours, wherever you keep them. This server reads no repository of "
    "its own (#157): you push your corpus by value with load_corpus() and hand this server the "
    "rest directly."
)
ELICIT_ACT = (
    "One candidate: run the elicitation playbook "
    "(skill://recruiting-support/references/elicitation-playbook.md) and keep the answers as a "
    "candidate record, wherever you keep your working files. Nothing here elicits, and a category "
    "is never inferred from a title or a resume."
)
LOAD_ACT = (
    "One role: take a posting from a board you swept yourself (per "
    "connectors/boards.declaration.json and skill://posted-demand), a job description someone "
    "hands you, or one you read on the web; check it with validate_record(); keep it as a role "
    "record, against "
    "skill://recruiting-support/references/jd-input-contract.md."
)
PUBLISH_ACT = (
    "Call load_corpus(records) with the records you are holding \N{EM DASH} that is what brings "
    "a corpus to this machine, by value; there is no clone and no commit. The `corpus_digest` it "
    "returns is what match_roles, match_bench and calibrate rank against."
)
THEN_RANK = (
    "match_roles(corpus_digest, profile_json) ranks the pool you loaded for one candidate; "
    "match_bench(corpus_digest, jd_json) ranks the bench you loaded for one role. Both take "
    "`corpus_digest` from load_corpus() and the whole query record as JSON; neither fetches "
    "either for you."
)
NO_FILE_TOOLS = (
    "If you hold no way to keep a candidate or role record between calls you cannot do any of "
    "the above from here \N{EM DASH} say so, and ask whoever is driving you for that. Do not go "
    "hunting for a file tool on this server: it has none, by design, and never will."
)


def _thin_pool_hint(pool_count: int, bench_records: Sequence[dict]) -> str | None:
    """The posted-demand pointer for `next`, when a bench profile on file carries a search plan
    whose `coverage.expected_thickness` the pool does not reach (#148 AC-2) — named before an agent
    starts guessing board slugs, not after seven 404s (#148's own motivating example).

    Reads every bench record for the first one carrying a plan, rather than assuming the first id
    on file has one: elicitation and planning land per-candidate and out of order.
    """
    for record in bench_records:
        plan = record.get("search_plan") if isinstance(record, dict) else None
        coverage = plan.get("coverage") if isinstance(plan, dict) else None
        expected = coverage.get("expected_thickness") if isinstance(coverage, dict) else None
        if isinstance(expected, int) and pool_count < expected:
            return (
                f"{record.get('id')!r}'s search plan expects {expected} role(s) on file; the pool "
                f"holds {pool_count} \N{EM DASH} skill://posted-demand/references/what-to-sweep.md "
                "says how a board is found, before a slug is guessed."
            )
    return None


def _lanes_proposed_hint(bench_records: Sequence[dict]) -> str | None:
    """The search-init pointer for `next`, when a bench profile carries an unjudged lane (#153).

    Named before an agent sweeps, ranks or reads coverage on a plan whose lanes were only ever
    proposed — the same "named before guessing" posture `_thin_pool_hint` already holds for a thin
    pool. Reads every bench record for the first one carrying a proposed lane, for the same reason
    `_thin_pool_hint` does: planning and judging land per-candidate and out of order.
    """
    for record in bench_records:
        plan = record.get("search_plan") if isinstance(record, dict) else None
        lanes = plan.get("lanes") if isinstance(plan, dict) else None
        proposed = [
            lane["id"] for lane in lanes or []
            if isinstance(lane, dict) and lane.get("status") == "proposed"
        ]
        if proposed:
            return (
                f"{record.get('id')!r}'s search plan carries {len(proposed)} unjudged lane(s) "
                f"({', '.join(proposed)}) \N{EM DASH} judge the proposed lanes with search-init "
                "(skill://search-init/SKILL.md) before sweeping, ranking or reading coverage for it."
            )
    return None


def _thin_lane_hint(pool_count: int, bench_records: Sequence[dict]) -> str | None:
    """The posted-demand pointer for `next`, per kept lane whose own expected thickness the whole
    shared pool does not reach — the per-lane form of `_thin_pool_hint` (#153).
    """
    for record in bench_records:
        plan = record.get("search_plan") if isinstance(record, dict) else None
        lanes = plan.get("lanes") if isinstance(plan, dict) else None
        for lane in lanes or []:
            if not isinstance(lane, dict) or lane.get("status") != "kept":
                continue
            expected = lane.get("expected_thickness")
            if isinstance(expected, int) and pool_count < expected:
                return (
                    f"{record.get('id')!r}'s {lane.get('label')!r} lane expects {expected} role(s); "
                    f"the pool holds {pool_count} across the whole practice \N{EM DASH} sweep that "
                    "lane's own titles and boards, not the whole plan's."
                )
    return None


def _next_acts(
    pool_count: int, bench_count: int, pool_bad: int, bench_bad: int,
    pool_ids: Sequence[str] = (), bench_ids: Sequence[str] = (),
    bench_records: Sequence[dict] = (),
) -> list[str]:
    """The first acts this practice's state allows, in order — `pool_stats`' `next` block.

    **The unreadable counts are arguments because they change the answer, not the wording.** This
    took two counts until the architecture review on this change: three unparseable files in the
    pool read as `0 role(s) in the pool` and got `LOAD_ACT`, which is the wrong first act — the
    roles are there and they do not parse. `pool_stats` says two lines up that a file it cannot
    read is "named, never skipped"; `next` was skipping them.

    Empty and filled are different answers, not the same answer with different numbers. On empty
    this is a to-do list: what to write, where to write it, and what makes this machine read it.
    On a filled practice it is the denominator every claim rests on ("the closest of the N on
    file") plus the loop those counts allow. Short lines, because it is read as a checklist.

    **A count is not a handle (#135).** A cold agent that hears "1 profile, 1 role" still cannot
    call `search_plan` — every served tool that takes a record takes it BY ID, and nothing before
    this named one. `bench_ids`/`pool_ids` are `pool_stats`' own `bench.ids`/`pool.ids`, already
    sorted; whenever a bench profile is on file this names `search_plan(candidate_id=<the first
    id>)` as one of the first acts, so a served-only agent can act on the first record it hears
    about rather than guessing a filename.

    `NO_FILE_TOOLS` repeats what the instructions say before any call, deliberately: the
    instructions are read once at connect, and this is returned at the moment an agent has just
    learned there is nothing on file and is about to go looking for a way to fix that.
    """
    acts: list[str] = []
    if pool_bad or bench_bad:
        acts.append(
            f"{pool_bad} record(s) handed to pool_stats as pool_records and {bench_bad} as "
            "bench_records ARE NOT JSON OBJECTS. They are "
            "not in the counts below and nothing ranks them \N{EM DASH} `malformed` above names "
            "the count. Fix those first: a record that is not an object is a "
            "record that is silently not there."
        )
    thin_hint = _thin_pool_hint(pool_count, bench_records)
    lanes_hint = _lanes_proposed_hint(bench_records)
    thin_lane_hint = None if lanes_hint else _thin_lane_hint(pool_count, bench_records)
    if pool_count and bench_count:
        return acts + [
            f"{pool_count} role(s) in the pool and {bench_count} profile(s) on the bench "
            "\N{EM DASH} enough to rank.",
            f"The pair to start from: search_plan(candidate_id={bench_ids[0]!r}, bench_profile=<the "
            f"record you hold for it>) reads that profile's own plan; the pool names "
            f"{pool_ids[0]!r} among its {pool_count} role(s) \N{EM DASH} load_corpus(records) both "
            "before you rank them.",
            THEN_RANK,
            f"Say the denominator out loud: a ranking is the closest of the {pool_count} role(s) "
            "on file, never the best in the market.",
            "make_judgment() shapes a judgment row against the trace_id a ranking returned and "
            "hands it back; you append it wherever you keep judgments.jsonl.",
            *([thin_hint] if thin_hint else []),
            *([lanes_hint] if lanes_hint else []),
            *([thin_lane_hint] if thin_lane_hint else []),
            REPO_SENTENCE,
        ]
    acts.append(
        f"{pool_count} role(s) in the pool, {bench_count} profile(s) on the bench \N{EM DASH} a "
        "first match needs at least one of each. In order:"
    )
    if not bench_count:
        acts.append(ELICIT_ACT)
    else:
        acts.append(
            f"search_plan(candidate_id={bench_ids[0]!r}, bench_profile=<the record you hold for "
            f"it>) reads the plan search-init derived for {bench_ids[0]!r}, the first of "
            f"{bench_count} profile(s) already on the bench."
        )
    if not pool_count:
        acts.append(LOAD_ACT)
    if thin_hint:
        acts.append(thin_hint)
    if lanes_hint:
        acts.append(lanes_hint)
    elif thin_lane_hint:
        acts.append(thin_lane_hint)
    acts += [PUBLISH_ACT, THEN_RANK, REPO_SENTENCE, NO_FILE_TOOLS]
    return acts


def _practice_block(practice: dict) -> dict:
    """`pool_stats`' `practice` block: the `tiers`/`reveal` you handed it, or why there are none yet.

    Takes `practice.json`'s own parsed content by value now (#157) — the four act-on-it tiers'
    switches and the reveal's cap, the agent's own file (#129, #130, ruled 2026-09-09) — rather
    than a path this server reads. An empty `practice` is the ordinary state before an agent has
    written the file at all — named plainly, the same "no silent skips" posture `_judgment_tallies`
    takes for an empty ledger, so a cold agent sees "no practice.json yet" rather than four tiers
    silently reading as off.
    """
    if not practice:
        return {
            "present": False, "tiers": None, "reveal": None,
            "note": (
                "no practice.json content was handed to pool_stats, so tiers and reveal read null "
                "rather than off — pass its parsed content with this shape "
                '(`{"tiers": {...}, "reveal": {"per_session_cap": n}}`). so-what refuses to act '
                "above the draft tier by name until this exists."
            ),
        }
    return {"present": True, "tiers": practice.get("tiers"), "reveal": practice.get("reveal")}


@served(annotations=READ_ONLY)
def pool_stats(
    pool_records: list[dict] = [],  # noqa: B006
    bench_records: list[dict] = [],  # noqa: B006
    judgments_jsonl: str = "",
    practice: dict = {},  # noqa: B006
) -> dict:
    """What you are holding and what to do about it: counts, ledger tallies, `practice`, and
    `next` — the first call on an empty practice, the ranking denominator on a filled one.

    Takes every input by value now (#157): hand it the records you are about to load_corpus(),
    your judgments.jsonl content, and your practice.json. A left-out argument reads as "none of
    this yet". Never refuses. Full field list: skill://recruiting-service/references/tool-contract.md.
    """
    def _side(records: Sequence[dict]) -> dict:
        valid = [r for r in records if isinstance(r, dict)]
        return {
            "records": valid,
            "malformed": len(records) - len(valid),
            # The same id `_record_path` resolves a file by: the record's own `id`, positional
            # fallback — never a name lifted from inside the record (#135).
            "ids": sorted(str(r.get("id", "")) for r in valid),
        }

    pool, bench = _side(pool_records), _side(bench_records)
    counts: dict[str, int] = {}
    two_sided = 0
    for line in judgments_jsonl.splitlines():
        if line.strip():
            entry = json.loads(line)
            counts[entry["judgment"]] = counts.get(entry["judgment"], 0) + 1
            two_sided += 1 if entry.get("machine") else 0
    return {
        "pool": {
            "readable": len(pool["records"]),
            "malformed": pool["malformed"],
            # First 50, sorted, when there are more than 50 handed in — `readable` above is the
            # count; never a record's body, never a name lifted from inside a record (#135).
            "ids": pool["ids"][:50],
            "sectors_in_use": sorted(
                {r["sector"] for r in pool["records"] if isinstance(r.get("sector"), str)}
            ),
        },
        "bench": {
            "readable": len(bench["records"]),
            "malformed": bench["malformed"],
            "ids": bench["ids"][:50],
            "unelicited": sorted(
                str(r.get("id"))
                for r in bench["records"]
                if r.get("elicitation_status") != "elicited"
            ),
        },
        "judgments": _judgment_tallies(judgments_jsonl, counts, two_sided),
        "practice": _practice_block(practice),
        "staleness": "not reported here — run verify.py, which reads this corpus's `retrieved` key",
        "next": _next_acts(
            len(pool["records"]), len(bench["records"]),
            pool["malformed"], bench["malformed"],
            pool["ids"], bench["ids"], bench["records"],
        ),
    }


@served(annotations=READ_ONLY)
def calibrate(corpus_digest: str, profile_json: str, ablate_terms: str = "") -> dict:
    """Measure whether the pool `load_corpus` cached under `corpus_digest` means anything for this
    profile: spread, tie structure, the off-domain floor, and (with `ablate_terms`) an ablation
    over a comma-separated vocabulary.

    Refuses by name when `corpus_digest` names no corpus this server holds, or the profile carries
    no `narrative` — the only field this reads, on both sides. Full contract:
    skill://recruiting-service/references/tool-contract.md.
    """
    try:
        profile = json.loads(profile_json)
    except ValueError as exc:
        return {"refused": f"the profile is not readable JSON: {exc}"}
    try:
        directory = _loaded_corpus(corpus_digest)
    except Refused as exc:
        return {"refused": str(exc)}
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        texts = tmp / "pool"
        texts.mkdir()
        for path in sorted(directory.glob("*.json")):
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


def _ledger_scoped_to_lane(judgments_jsonl: str, lane: str) -> str:
    """`judgments_jsonl`, narrowed to rows made against `lane` — for `gaps_report` (#153).

    `record.py`'s row has no field for a lane (it is generated, not this repository's to extend);
    `note` is where `make_judgment` writes it (`[lane:<id>] ...`), so that is what this greps for.
    A row this narrows out is not this function's concern — `gaps_report()` with no `lane` reads
    the whole text handed to it exactly as before.
    """
    if not lane:
        return judgments_jsonl
    tag = f"[lane:{lane}]"
    lines = [
        line for line in judgments_jsonl.splitlines()
        if line.strip() and tag in json.loads(line).get("note", "")
    ]
    return "".join(f"{line}\n" for line in lines)


@served(annotations=READ_ONLY)
def gaps_report(
    lane: str = "",
    judgments_jsonl: str = "",
    bench_records: list[dict] = [],  # noqa: B006
    pool_records: list[dict] = [],  # noqa: B006
) -> dict:
    """Judgments that disagree with the marks, routed to proposed edits — run it before overriding
    either side of a disagreement; the report proposes, the human disposes.

    This server reads no ledger of its own (#157): pass your judgments.jsonl content as
    `judgments_jsonl`, and optionally today's bench/pool records. `lane` narrows to that lane id
    (#153). Refuses by name when `judgments_jsonl` is empty. Full contract:
    skill://recruiting-service/references/tool-contract.md.
    """
    if not judgments_jsonl.strip():
        return {"refused": (
            "gaps_report needs `judgments_jsonl` — pass the content of the ledger you are "
            "holding; record a judgment first if it is genuinely empty"
        )}
    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            ledger_path = tmp / "judgments.jsonl"
            ledger_path.write_text(_ledger_scoped_to_lane(judgments_jsonl, lane), encoding="utf-8")
            args = ["gaps", "--ledger", str(ledger_path), "--json"]
            if bench_records:
                candidates_dir = tmp / "bench"
                _materialize_records(bench_records, candidates_dir)
                args += ["--current-candidates", str(candidates_dir)]
            if pool_records:
                roles_dir = tmp / "pool"
                _materialize_records(pool_records, roles_dir)
                args += ["--current-roles", str(roles_dir)]
            payload = json.loads(_run("gaps.py", *args))
    except Refused as exc:
        return {"refused": str(exc)}
    if lane:
        payload["lane"] = lane
    return payload


@served(annotations=READ_ONLY)
def validate_record(record_json: str) -> dict:
    """Check one role record against what the rendered scripts require of it, and say what is left
    unchecked — the JD field vocabulary is not among them; read `references/jd-input-contract.md`.

    Refuses on unreadable JSON or a non-object. Full contract: does not check profiles, and what
    the two machine-checked contracts cover: skill://recruiting-service/references/tool-contract.md.
    """
    try:
        record = json.loads(record_json)
    except ValueError as exc:
        return {"refused": f"not readable JSON: {exc}"}
    if not isinstance(record, dict):
        return {"refused": f"a record is a JSON object, not a {type(record).__name__}"}

    try:
        living = _rendered("verify")
    except Refused as exc:
        return {"refused": str(exc)}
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


# --- list_guidance / read_guidance: the tool-only caller's mirror of the resources (#155) -------
# Files do not cross an MCP wire any more legibly than the wire itself allows: a widely used agent
# framework calls `resources/list`/`resources/read` as client-side methods the model never sees, so
# a caller in that shape was told to read `skill://recruiting-service/SKILL.md` and thirteen other
# addresses (INSTRUCTIONS' own tail, above) with no tool that could open any of them. dmg-sift #730
# hit the same gap and fixed it generically, bridging every resource via fastmcp's own
# `ResourcesAsTools` transform. That shape was measured against this file and not reused: it lists
# resources in the protocol's own terms (uri/name/description/mime_type, full docstrings and all —
# `state_contract`'s alone is nine sentences), where `list_guidance` below wants the same
# name-address-first-sentence shape INSTRUCTIONS already carries, built from the one walk
# `_skill_index_entries()` also builds INSTRUCTIONS' own tail from, so the two cannot drift apart.
# `read_guidance` does take the generic shape: it opens any address this server serves, including
# one a document points to that `list_guidance` never named (INSTRUCTIONS itself does this — see
# the Apollo paragraph's `skill://recruiting-service/references/apollo-toolset.md`), by calling
# `mcp.read_resource` itself rather than a second file read, so a tool-only caller reads the exact
# bytes a resource read would have.

DOCUMENT_CHAR_CAP = 20_000  # the retired board reader's own cap for one posting's full text (#145)


def _resource_text(result) -> str:
    """One `read_resource` result's contents, flattened to text.

    Every document this server serves is text (markdown, JSON) end to end, so the multi-part and
    binary branches below are the untaken path — kept rather than assumed away, the same honesty
    `_format_result` in dmg-sift #730 keeps for the same reason.
    """
    parts = [
        c.content if isinstance(c.content, str) else base64.b64encode(c.content).decode()
        for c in result.contents
    ]
    return parts[0] if len(parts) == 1 else json.dumps(parts)


@served(annotations=READ_ONLY)
def list_guidance() -> dict:
    """Every document this server's instructions name, for a caller with no way to reach a
    resource at all (#155) — one entry per address: its `uri`, `name`, and first sentence of what
    it holds. Read one with `read_guidance(uri)`.
    """
    return {"guidance": _skill_index_entries()}


@served(annotations=READ_ONLY)
async def read_guidance(uri: str) -> dict:
    """Read one document by address, the same bytes a resource read of it would return — a
    tool-only caller's only path to any of it (#155), not just `list_guidance()`'s own entries: a
    document may point deeper into itself, and any address this server serves resolves here too.

    Refuses by name on an address nothing serves. Past `DOCUMENT_CHAR_CAP` characters, comes back
    `truncated: true` with the real `total_chars`, never relayed whole.
    """
    try:
        result = await mcp.read_resource(uri)
    except NotFoundError as exc:
        return {"refused": str(exc)}
    text = _resource_text(result)
    truncated = len(text) > DOCUMENT_CHAR_CAP
    reply = {"uri": uri, "text": text[:DOCUMENT_CHAR_CAP], "truncated": truncated}
    if truncated:
        reply["total_chars"] = len(text)
    return reply


# --- capture: deleted, kept as declarations (#156) --------------------------------------------
# `list_board_openings`, `check_posting_still_open`, `edgar_search` and `newswire_fetch` are gone
# the way `mount_apollo()` went in #95: the owner ruled 2026-09-14 (#156) that this server owns no
# egress at all — the consuming agent owns every outbound request, every key and every identity,
# boards, EDGAR and the press wires included, not just Apollo. `connectors/edgar.openapi.json`,
# `connectors/newswire.feeds.json` and `connectors/boards.declaration.json` stay as declarations
# the consuming agent's own toolset builds its part from — the endpoint shapes, the rate limits,
# the attribution rule (a caller's own contact and its own rate budget, never a shared one this
# machine held), and which skill explains how to use each. NOTHING HERE CLASSIFIES, and that
# survives the move unchanged: every kind, and every refusal to name one, is read off
# skills/hiring-triggers/references/source-rules.md, which `_source_map_check` below still
# checks the three declarations against on every startup.

CONNECTORS = ROOT / "connectors"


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


# --- source-map validation: EDGAR and newswire kinds against source-rules.md -------------------
# Apollo mounts nothing here (#95, deleted with mount_apollo()) — see the capture banner above —
# so there is no local mount left to validate bindings.json's Apollo row against; the check that
# did that, `_bindings_name_check`, is deleted with it. Bindings are `sift-recruiting`'s to keep
# honest against the connector's own transforms directly, by eye, until dmg-sift's `provided_by`
# field lands and a reader can check it mechanically again.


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


# --- coverage_report, search_plan: surfaces.sourcing and surfaces.bench, the two wave-5 tools
# this practice declares (#25) --------------------------------------------------------------
# surfaces.targets is deliberately not declared — see the wave-5 declarations banner above.

NOT_ELICITED = "not_elicited"
PLAN_MISSING = "plan_missing"
PLAN_STALE = "plan_stale"


def _scope_names_candidate(scope: Sequence[str], candidate_id: str) -> bool:
    """Whether a sourcing row's `scope` names this whole candidate — laned or not (#153).

    A laned sweep writes `<candidate>/<lane id>` (`skills/posted-demand/references/sourcing-jsonl.
    md`); an unlaned one writes the candidate id alone. Both count toward this candidate's own
    whole-window reading, which is why this replaces the old exact `candidate_id in row.scope`.
    """
    prefix = f"{candidate_id}/"
    return any(one == candidate_id or one.startswith(prefix) for one in scope)


def _scope_names_lane(scope: Sequence[str], candidate_id: str, lane_id: str) -> bool:
    """Whether a sourcing row's `scope` names this one lane, exactly (#153)."""
    return f"{candidate_id}/{lane_id}" in scope


def _lane_coverage(rendered, rows: Sequence, candidate_id: str, lane: dict, window_days: int) -> dict:
    """One kept lane's own coverage reading: the plan's shared window, this lane's own thickness.

    Never the whole-window reading re-labelled (`does not count`, `skills/search-init/SKILL.md`) —
    `rows` is filtered to this lane's own scoped rows before `coverage_report` ever sees them.
    """
    lane_id, label = lane.get("id"), lane.get("label")
    expected = lane.get("expected_thickness")
    if not isinstance(expected, int) or expected < 1:
        return {"lane_id": lane_id, "label": label, "refused": (
            f"lane {lane_id!r} carries no valid expected_thickness \N{EM DASH} re-derive this "
            "plan with search-init"
        )}
    scoped = [row for row in rows if _scope_names_lane(row.scope, candidate_id, lane_id)]
    report = rendered.coverage_report(scoped, window_days=window_days, expected_thickness=expected)
    payload = rendered.coverage_report_dict(report)
    payload["lane_id"], payload["label"] = lane_id, label
    if not payload["by_source"] and not payload["by_motion"]:
        payload["no_reading"] = True
        label_bit = f"{candidate_id}/{lane_id}"
        payload["note"] = (
            f"{payload['rows_outside_window']} sourcing.jsonl row(s) scoped to {label_bit} exist, "
            f"but none within the last {window_days}d" if payload["rows_outside_window"] else
            f"no sourcing.jsonl rows are scoped to {label_bit} \N{EM DASH} nothing has swept for "
            "this lane yet"
        )
    return payload


@served(annotations=READ_ONLY)
def coverage_report(
    candidate_id: str = "",
    bench_profile: dict = {},  # noqa: B006
    sourcing_jsonl: str = "",
    window_days: int = 0,
    expected_thickness: int = 0,
) -> dict:
    """Are we finding what exists — the thickness/yield reading over the sourcing rows you hand
    it, by `candidate_id`+`bench_profile` or by `window_days`+`expected_thickness` for the whole
    practice.

    This server reads no sourcing ledger and no bench of its own (#157) — pass `sourcing_jsonl`
    and, by `candidate_id`, the profile you hold as `bench_profile`. A laned reply also carries
    `lanes`. Refuses by name on a missing input. Full contract:
    skill://recruiting-service/references/tool-contract.md.
    """
    if not sourcing_jsonl.strip():
        return {"refused": "coverage_report needs `sourcing_jsonl` — pass the sweep rows you are holding before reading coverage"}
    try:
        rendered = _rendered("coverage")
    except Refused as exc:
        return {"refused": str(exc)}
    profile = None
    if candidate_id:
        if not bench_profile:
            return {"refused": (
                f"coverage_report needs the profile you hold for {candidate_id!r} as "
                "`bench_profile` — this server reads no bench of its own"
            )}
        profile = bench_profile
        profile_id = str(profile.get("id", ""))
        if profile_id != candidate_id:
            return {"refused": (
                f"bench_profile's own id is {profile_id!r}, not {candidate_id!r} — pass the "
                "record you hold for the candidate you are asking about"
            )}
        plan = profile.get("search_plan") if isinstance(profile, dict) else None
        coverage_block = plan.get("coverage") if isinstance(plan, dict) else None
        if not isinstance(coverage_block, dict):
            return {"refused": (
                f"{candidate_id!r}'s profile has no search_plan.coverage block \N{EM DASH} derive "
                "the search plan from the profile's category with the search-init skill "
                "(skill://search-init/SKILL.md) before asking for a coverage reading; this tool "
                "never invents window_days or expected_thickness"
            )}
        window_days = coverage_block.get("window_days")
        expected_thickness = coverage_block.get("expected_thickness")
        if not isinstance(window_days, int) or not isinstance(expected_thickness, int):
            return {"refused": (
                f"{candidate_id!r}'s search_plan.coverage must state window_days and "
                f"expected_thickness as whole numbers, got {coverage_block!r}"
            )}
    elif not window_days or not expected_thickness:
        return {"refused": (
            "coverage_report needs a candidate_id with its bench_profile (reads its own "
            "search_plan.coverage), or both window_days and expected_thickness for a "
            "whole-practice reading"
        )}
    try:
        rows = rendered.parse_sweep_jsonl(sourcing_jsonl)
        scoped = (
            [row for row in rows if _scope_names_candidate(row.scope, candidate_id)]
            if candidate_id else rows
        )
        report = rendered.coverage_report(
            scoped, window_days=window_days, expected_thickness=expected_thickness
        )
    except rendered.CoverageContractError as exc:
        return {"refused": f"sourcing_jsonl: {exc}"}
    payload = rendered.coverage_report_dict(report)
    payload["candidate"] = candidate_id or None
    payload["scope"] = _candidate_scope(candidate_id) if candidate_id else SCOPE_DEFAULT
    payload["binding"] = LOCAL_BINDING
    if candidate_id:
        lanes = _kept_lanes(profile)
        if lanes:
            payload["lanes"] = [
                _lane_coverage(rendered, rows, candidate_id, lane, window_days) for lane in lanes
            ]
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


@served(annotations=READ_ONLY)
def search_plan(candidate_id: str, bench_profile: dict = {}) -> dict:  # noqa: B006
    """One bench profile's own `search_plan` block, derived by the search-init skill — pass the
    profile you hold for `candidate_id` as `bench_profile`; this server reads no bench of its own
    (#157).

    Refuses `not_elicited`, `plan_missing`, `plan_stale`, a missing `bench_profile`, or one whose
    own `id` does not match `candidate_id`, by name. Full contract:
    skill://recruiting-service/references/tool-contract.md.
    """
    if not bench_profile:
        return {"refused": (
            f"search_plan needs the profile you hold for {candidate_id!r} as `bench_profile` — "
            "this server reads no bench of its own"
        )}
    profile_id = str(bench_profile.get("id", ""))
    if profile_id != candidate_id:
        return {"refused": (
            f"bench_profile's own id is {profile_id!r}, not {candidate_id!r} — pass the record "
            "you hold for the candidate you are asking about"
        )}
    if bench_profile.get("elicitation_status") != "elicited":
        return {"refused": (
            f"{NOT_ELICITED}: {candidate_id!r}'s profile carries no recorded elicitation at "
            "'elicitation_status', so nothing has been asked to plan from"
        )}
    plan = bench_profile.get("search_plan")
    if not isinstance(plan, dict) or not plan:
        return {"refused": (
            f"{PLAN_MISSING}: {candidate_id!r} is elicited but carries no 'search_plan' "
            "\N{EM DASH} derive the search plan from the profile's category with the search-init "
            "skill (skill://search-init/SKILL.md)"
        )}
    written, elicited = plan.get("written"), bench_profile.get("elicited")
    if isinstance(written, str) and isinstance(elicited, str) and written < elicited:
        return {"refused": (
            f"{PLAN_STALE}: {candidate_id!r} was elicited on {elicited} and its search_plan was "
            f"written on {written} \N{EM DASH} the plan predates the answers it claims to come "
            "from; re-derive it"
        )}
    return {
        "candidate_id": candidate_id, "search_plan": plan, "written": written, "elicited": elicited,
        "scope": _candidate_scope(candidate_id), "binding": LOCAL_BINDING,
    }


# --- state://contract: the manifest, descriptive only (#62) -------------------------------------
# The owner's ruling of 2026-09-07 (verbatim on #13) named this. The manifest is DESCRIPTIVE — "no
# sync protocol, no push tool" — and it stays that way. `reload_inputs` — the mid-session re-read
# that used to sit here — is gone (#157): there is no clone for it to pull and no directory for it
# to re-snapshot. `load_corpus(records)` is the only direction there is now: a caller pushes a
# corpus by value and gets a digest back, and that is not a re-read of anything, it is the arrival
# of something new. How the manifest's OWN prose is refreshed is `deploy.md`'s line (a redeploy),
# and it stays there.

STATE_CONTRACT = ROOT / "mcp" / "state_contract.json"
TOOLS_DIR = ROOT / "tools"


def _checker():
    """`tools/check_targets.py`, imported in-process for the two patterns this file borrows.

    A second adapter beside `_rendered`, and a different contract on purpose. `_rendered` reaches
    the GENERATOR's rendered scripts, whose second (imported) contract is unversioned and not this
    repository's to edit. `check_targets.py` is this repository's own, changes in the same commits
    this file does, and declares no dependencies — so the reason to route it through one adapter is
    not fragility, it is that `EMAIL_RE` and `PHONE_RE` must have exactly one home. A pattern that
    is loosened for the target checker and not for the served manifest is the shape of a leak.
    """
    if str(TOOLS_DIR) not in sys.path:
        sys.path.insert(0, str(TOOLS_DIR))
    try:
        return importlib.import_module("check_targets")
    except ImportError as exc:
        raise Refused(
            f"tools/check_targets.py could not be imported ({exc}); it is expected at "
            f"{TOOLS_DIR / 'check_targets.py'} and holds the contact-shape patterns this "
            "resource is scanned with. Nothing is served unscanned."
        ) from exc


def _contact_shaped_paths(value: object, path: str = "$") -> list[str]:
    """Every JSON path in `value` whose string leaf looks like an email or a phone number.

    `check_targets._contact_shaped_strings` is the same walk with a different output, and the
    difference is the whole reason this one exists: that function reports the offending VALUE
    beside its path, which is right for an operator reading their own targets at a terminal and
    wrong for a refusal that goes out over the wire to whoever asked. This one names the path and
    never the value, so a manifest that somehow acquired a contact is refused without the refusal
    itself publishing the contact. The patterns come from that module and are not restated here.
    """
    return _walk_for_contacts(value, _checker(), path)


def _walk_for_contacts(value: object, checker, path: str) -> list[str]:
    """The recursive half of `_contact_shaped_paths`, with the import already resolved.

    Split so the adapter is crossed once at the boundary rather than re-entered at every node of
    the walk. `_checker()` is cheap after the first call (`sys.modules` answers it), but a seam
    inside a recursion is a seam in the wrong place, and the next reader should not have to prove
    it is cheap before trusting the walk.
    """
    hits: list[str] = []
    if isinstance(value, dict):
        for key, sub in value.items():
            hits.extend(_walk_for_contacts(sub, checker, f"{path}.{key}"))
    elif isinstance(value, list):
        for i, sub in enumerate(value):
            hits.extend(_walk_for_contacts(sub, checker, f"{path}[{i}]"))
    elif isinstance(value, str) and (checker.EMAIL_RE.search(value) or checker.PHONE_RE.search(value)):
        hits.append(path)
    return hits


def _load_manifest() -> dict:
    """`mcp/state_contract.json` read fresh and SCANNED, refusing by name rather than half-serving it.

    **The scan is a separate function from its one reader on purpose.** `state_contract` is the
    only caller today — `_declared_inputs` and `reload_inputs`, the two other readers the scan used
    to have to cover, are gone (#157) — but the scan still lives here rather than inline in that
    resource, so any future reader of the manifest inherits it by construction rather than by
    remembering to call it. A gate at the resource alone would have been a gate with a hole the
    moment a second reader was added; it was, once, and it moved here.

    Last of the checks on purpose: a caller gets the most specific structural complaint it has
    earned (unreadable, not JSON, not an object, missing a section, a forbidden non-empty `owned`, a
    wrongly-typed section) before this one, and every `return` from here has passed all of them.
    """
    try:
        manifest = json.loads(STATE_CONTRACT.read_text(encoding="utf-8"))
    except OSError as exc:
        raise Refused(f"cannot read the state contract at {STATE_CONTRACT}: {exc}") from None
    except ValueError as exc:
        raise Refused(f"{STATE_CONTRACT} is not valid JSON: {exc}") from None
    if not isinstance(manifest, dict):
        raise Refused(f"{STATE_CONTRACT} is not a JSON object")
    missing = [key for key in ("owned", "expected_from_agent", "derived") if key not in manifest]
    if missing:
        raise Refused(f"{STATE_CONTRACT} is missing the section(s) {missing} a manifest must carry")
    # Shape-checked here rather than trusted, because this file is hand-written: a `fields` block
    # typed as an object instead of a list would otherwise surface as an AttributeError from a walk
    # three frames down, and this server's whole refusal posture is that a bad input is named where
    # it is read. `owned` is checked for emptiness because a non-empty one is not a malformed
    # manifest, it is a manifest making a claim the ruling forbids.
    if manifest["owned"]:
        raise Refused(
            f"{STATE_CONTRACT} declares {manifest['owned']} as owned by this server. The served "
            "surface owns no durable state (owner's ruling, 2026-09-07) — `owned` is empty or this "
            "manifest is wrong about which of the two it is describing."
        )
    for key in ("expected_from_agent", "derived"):
        if not isinstance(manifest[key], list) or not all(isinstance(e, dict) for e in manifest[key]):
            raise Refused(f"{STATE_CONTRACT}'s `{key}` must be a list of objects")
    hits = _contact_shaped_paths(manifest)
    if hits:
        raise Refused(
            f"{STATE_CONTRACT} holds contact-shaped string(s) at {hits} and nothing from it is "
            "served. This manifest names field shapes, never field values; a contact in it is a "
            "value that leaked into a document. The paths are named and the values deliberately "
            "are not."
        )
    return manifest


def _digest(data: bytes) -> str:
    """One sha256, hex — the same digest shape `tools/relock.py` stamps a skill directory with."""
    return hashlib.sha256(data).hexdigest()


@mcp.resource("state://contract", mime_type="application/json")
def state_contract() -> dict:
    """What this practice's served surface owns (nothing), expects you to bring, and rebuilds.

    Read this before you decide what to carry. Three sections, and the first is the shape of the
    other two: `owned` is an empty list because the served surface owns no durable state (owner's
    ruling, 2026-09-07); `expected_from_agent` is every working file YOU own in YOUR repository,
    each with the document that states its shape, which of its fields are the only copy of something
    (`owned`), and which are a dated snapshot of somewhere else (`cached`); `derived`
    is what this machine rebuilds and you should never carry, each with the call that rebuilds it.

    **Descriptive only.** There is no sync protocol here and no tool that pushes a file to this
    server, by the same ruling. `load_corpus(records)` is the one path there is (#157: the clone
    and `reload_inputs` are both gone) — you push a corpus by value and get a digest back, which is
    an arrival, not a re-read. Nothing here reaches back to you, and a change to `skills/` or
    `mcp/` is still a redeploy.

    The manifest is scanned for contact-shaped strings before anything from it is served — the
    same scan `tools/check_targets.py` runs over a target — and a hit refuses by JSON path without
    repeating the value. Nothing in a hand-written manifest of field NAMES should ever trip it;
    the scan is what makes that a checked fact rather than a confident sentence.
    """
    try:
        return _load_manifest()
    except Refused as exc:
        return {"refused": str(exc)}


@mcp.resource("state://skill-versions", mime_type="application/json")
def skill_versions() -> dict:
    """Each served skill's own pinnable version: this practice's `contract.json` version plus the
    skill's own `skills-lock.json` entry (`sha256`, `verified`, `stale_after_days`) — what a
    consumer that pinned a copy of a skill compares against to tell a moved skill from its own
    copy (#159's version half). The contract version is one value shared across every skill,
    because a served reply's shape is this whole server's contract, not one skill's own; the
    sha256 is per skill, because that is `skills-lock.json`'s own unit.

    Refuses by name when `skills-lock.json` cannot be read, or carries no entry for a directory
    under `skills/` — the same drift `tools/relock.py` reds on, read here rather than re-checked.
    """
    try:
        lock = json.loads(SKILLS_LOCK.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return {"refused": f"cannot read {SKILLS_LOCK}: {exc}"}
    skills, missing = {}, []
    for skill_dir in sorted(p for p in (ROOT / "skills").iterdir() if p.is_dir()):
        entry = lock.get(f"skills/{skill_dir.name}")
        if entry is None:
            missing.append(skill_dir.name)
            continue
        skills[skill_dir.name] = entry
    if missing:
        return {"refused": f"{SKILLS_LOCK} carries no entry for {missing} — run tools/relock.py"}
    return {"contract_version": _contract_version(), "skills": skills}


# --- the order a cold client meets this practice (#112) ----------------------------------------
# A client lists tools in registration order and the first one it reads is the first thing it
# learns about this system. This tuple IS that order, and it is the fresh run's own shape: what
# you already hold, how a corpus reaches this machine (#157: load_corpus, in place of
# reload_inputs), then the rank / judge / validate loop, then the two readings over what a sweep
# already wrote, then the two measurement verbs a settled practice reaches for last, then the
# tool-only caller's own path to everything above (#155) — last because a caller that can see
# resources never needs it, and a caller that cannot has already met every other door first. The
# four capture surfaces that used to sit here — the board tools, EDGAR, the press wires — are gone
# (#156): every one of them is now a declaration the consuming agent's own toolset builds from,
# not a tool this server serves. `@served` above carries each remaining tool's annotations; this
# carries the door.

REGISTRATION_ORDER = (
    pool_stats,  # the entry point the instructions name, and the only honest answer when empty
    load_corpus,  # the only way a corpus reaches this machine, now that reload_inputs is gone
    match_roles,
    match_bench,
    make_judgment,
    validate_record,
    coverage_report,
    search_plan,
    calibrate,
    gaps_report,
    list_guidance,  # #155: what a tool-only caller cannot see the resource list to discover itself
    read_guidance,  # #155: what a tool-only caller cannot open any of those addresses to read
)


def _register(order: Sequence) -> None:
    """Register `order` on `mcp`, refusing at import when it and the marked tools disagree.

    A function carrying `@served` and missing from the tuple would be a tool no client can call,
    and nothing would say so — the silent skip this practice forbids of a dropped record, one
    layer up. A name in the tuple that carries no `@served` would register without its
    annotations, so a read-only binding would quietly lose it. Both are compared rather than
    trusted, and the comparison walks this module rather than a second hand-kept list, the same
    shape `tools/relock.py` took when it stopped iterating a list it could not see past.

    **The walk is bounded by the CALL SITE, not by the tuple**, which is why the one call sits at
    the very foot of this file rather than beside `REGISTRATION_ORDER`. `globals()` holds what has
    been defined so far; called from just under the tuple, a `@served` function added anywhere
    below would be in neither `marked` nor `listed` and *both halves of this guard would stay
    silent* — a guard that goes quiet exactly when a tool is added is worse than none. Caught by
    the architecture review on this change, and the reason C15 says the walk must cover the whole
    module.
    """
    marked = {name for name, obj in globals().items() if hasattr(obj, "__served__")}
    listed = [fn.__name__ for fn in order]
    problems = []
    if missing := sorted(marked - set(listed)):
        problems.append(f"marked @served and never registered, so nothing can call them: {missing}")
    if unmarked := sorted(set(listed) - marked):
        problems.append(f"registered but not @served, so they carry no annotations: {unmarked}")
    if twice := sorted({name for name in listed if listed.count(name) > 1}):
        problems.append(f"registered more than once: {twice}")
    if problems:
        raise RuntimeError(
            "REGISTRATION_ORDER does not match this file's served tools — " + "; ".join(problems)
        )
    for fn in order:
        mcp.tool(**fn.__served__)(fn)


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


# Last statement in the module, deliberately: `_register` walks `globals()`, so everything it must
# see has to be defined above it. See its docstring — placing this beside the tuple is what makes
# the guard silent for the next tool anyone adds.
_register(REGISTRATION_ORDER)


if __name__ == "__main__":
    transport = os.environ.get("MCP_TRANSPORT", "stdio")
    # Said out loud on stderr before a transport starts, whichever one it is: stdout is the
    # protocol on stdio, and a source map that has drifted from source-rules.md is exactly the
    # fact a caller needs before trusting a capture kind. Apollo mounts nothing here to check (#95).
    for line in _source_map_check():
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

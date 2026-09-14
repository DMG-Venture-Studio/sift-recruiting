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
judgments ledger included — appends the row this server hands it, and commits it in its own
repository. What this machine may hold is a CLONE of that repository at $RECRUITING_REPO_DIR
(#118 — `reload_inputs` pulls it `--ff-only` and never pushes; the origin is the record and the
clone is re-fetchable by cloning again), the derived caches beside it (embeddings, index,
rankings), and on the deployed machine the read-only deploy key the pull authenticates with
(/data/.ssh, put there by the operator, named in deploy.md). All of it is rebuildable; none of it
is owned state.

Directories come from $RECRUITING_REPO_DIR, or per-input $RECRUITING_POOL_DIR /
$RECRUITING_BENCH_DIR where those are set, and the matching contract from $RECRUITING_CONTRACT
(the plugin manifest sets the pool to the plugin's own pool/).
$RECRUITING_JUDGMENTS names a ledger to READ as a declared input, never a file to write, and
$RECRUITING_RANKINGS_DIR is where a ranking trace is cached.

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

import hashlib
import hmac
import html
import importlib
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import threading
import tempfile
from collections.abc import Sequence
from datetime import datetime, timezone
from pathlib import Path

from fastmcp import FastMCP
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
    shares (`_board_headers`'s User-Agent, the skill index, `state://skill-versions`), rather than
    each re-reading the file and drifting on how a missing or unreadable one is handled.
    """
    try:
        return json.loads((ROOT / "contract.json").read_text(encoding="utf-8"))["version"]
    except (OSError, ValueError, KeyError):
        return "0"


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


def _skill_index_tail() -> str:
    """Every resource this server serves, so a client that reads only `INSTRUCTIONS` and the tool
    list already knows each one exists and how to fetch it (#142).

    Walks `ROOT / "skills"` — the same directory `SkillsDirectoryProvider` below is constructed
    against — rather than carrying a second, hand-kept list beside it: `.claude-plugin/plugin.json`
    went stale that way once already (#68, `tools/relock.py`'s `check_plugin_manifest`), and an
    instructions string is exactly as easy to forget on the next new skill. One line per skill —
    its own URI, the first sentence of its own frontmatter `description`, and the version a pinned
    copy can be compared against (this contract's own version plus the skill's own
    `skills-lock.json` sha256, #159's version half) — plus the two resources this file registers
    directly, `state://contract` and `state://skill-versions`.
    """
    try:
        lock = json.loads(SKILLS_LOCK.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        lock = {}
    contract_version = _contract_version()
    lines = []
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
        version = f" [contract {contract_version}, sha256 {entry['sha256'][:12]}]" if entry else ""
        lines.append(f"skill://{skill_dir.name}/SKILL.md \N{EM DASH} {sentence}{version}")
    lines.append(
        "state://contract \N{EM DASH} what this server owns (nothing), expects you to bring, and "
        "derives"
    )
    lines.append(
        "state://skill-versions \N{EM DASH} every served skill's own version, in full (#159's "
        "version half)"
    )
    return "\n".join(lines)


INSTRUCTIONS = (
    "Ranks a pool of job descriptions against candidate profiles, and records human judgments "
    "about pairs.\n\n"
    "STARTING FROM EMPTY \u2014 read this first, because it is the case this server used to leave "
    "an agent to work out for itself. Your working files are YOURS and they live in YOUR OWN "
    "CLONE of this practice's repository \u2014 profiles/, pool/, targets/, sourcing.jsonl, "
    "judgments.jsonl \u2014 and this server reads a copy of them and writes nothing you own. On an "
    "empty practice the first act is one candidate (run the elicitation playbook, write "
    "profiles/<id>.json in your clone) or one role (a job description, checked with "
    "validate_record, written as pool/<id>.json), then commit, push and call reload_inputs(); "
    "pool_stats() returns that same list as `next`, so call it first and read what it says. If "
    "you hold no file tools of your own you cannot start a run from here at all \u2014 say so and "
    "ask whoever is driving you for a clone of this repository and a way to write in it, rather "
    "than hunting this server for a file tool it does not have.\n\n"
    "Start with pool_stats(). It tells you how many records exist, which is the denominator on "
    "every claim you are about to make: a ranking is 'closest of the N on file', never 'best in "
    "the market' — and it lists the ids on file, so you have a handle to call search_plan, "
    "match_roles or match_bench by name rather than guessing one.\n\n"
    "This server does NOT source roles. There is no crawler. The pool is a directory someone "
    "filled; list_board_openings reads ONE employer's board that you name and discovers nothing. "
    "An empty pool refuses by name rather than returning an empty ranking.\n\n"
    "CAPTURE IS SEPARATE FROM THE POOL. edgar_search and newswire_fetch read SEC filings and nine "
    "press-wire feeds and return events \u2014 {source, kind, text, url, date} \u2014 which are "
    "signals about companies, not roles, and nothing admits them to the pool. They CLASSIFY "
    "NOTHING: every kind is read off a table in skill://hiring-triggers, and a source that table "
    "gives several rows comes back kind 'unclassified' with its candidates and the reason. Both "
    "need $SIFT_RECRUITING_CONTACT set (the SEC requires a contact) and refuse by name without "
    "it. The Apollo tools are never served here; they are the consuming agent's own, declared in "
    "connectors/apollo.connector.json by the vendor's tool name with a description, the five that "
    "act on the world gated on the consumer's side; read "
    "skill://recruiting-service/references/apollo-toolset.md before calling any of them.\n\n"
    "YOU MUST SUPPLY RECORD TEXT YOURSELF. match_roles takes a whole candidate profile as JSON and "
    "match_bench takes a whole JD. There is no getter \u2014 nothing here returns a stored record "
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
    "you and nothing here writes one for you. reload_inputs() is the other direction: it pulls "
    "this machine's clone of your repository, re-reads every declared input, and reports path, "
    "count and sha256 with `changed` \u2014 so commit, push, call it, and your file is here.\n\n"
    "NOTHING HERE WRITES ANYTHING YOU OWN, and that is deliberate: the served surface owns no "
    "durable state, so every tool is read-only or pure compute (owner's ruling, 2026-09-07). "
    "Ranking takes an optional `exclude` list of ids and returns a `trace_id`; make_judgment "
    "validates a pair against that trace, stamps it, and RETURNS the finished judgments.jsonl row "
    "for YOU to append to your own repository's judgments.jsonl and commit. Two consequences to "
    "plan for: carry the ids you have already judged into the next ranking through `exclude`, "
    "because this server does not remember them; and a row you do not append is a row nobody "
    "recorded.\n\n"
    "The full contract is served beside this server as skills \u2014 read "
    "skill://recruiting-service/SKILL.md first.\n\n"
    "EVERY RESOURCE THIS SERVER SERVES, so a client that reads only this text and the tool list "
    "already knows each one exists and how to fetch it \u2014 read off this server's own skills "
    "directory at connect time, never a hand-kept count:\n"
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


REPO_DIR_VAR = "RECRUITING_REPO_DIR"


def _clone_root() -> Path | None:
    """The working-files clone on this machine, or None when no clone is configured.

    **The single reader of `$RECRUITING_REPO_DIR`.** `_repo_root` below collapses "no clone" into
    `ROOT`, because every path resolver wants a path and not a maybe; `_pull` needs precisely the
    bit that collapse throws away, and read the variable itself until the architecture review on
    this change observed that a resolver with two readers is not a resolver. One reader, two
    callers, and the collapse happens in exactly one of them.
    """
    root = os.environ.get(REPO_DIR_VAR)
    return Path(root) if root else None


def _repo_root() -> Path:
    """Where this machine reads the practice's working files: the volume's clone, or this tree.

    **The path a declared input has from its owner to its reader (#118).** Until this, every
    working file resolved under `ROOT` — the deployed image at `/app` — or under a per-input
    variable pointing at the volume, and a volume path could only be changed by an operator's
    `fly ssh sftp put`. An agent that elicited a candidate, committed the profile and called
    `reload_inputs` was told bench count 0, unchanged, forever: a declared input whose owner had
    no way to reach its reader. `$RECRUITING_REPO_DIR` is that way — the machine holds a CLONE of
    the practice's repository and `reload_inputs` pulls it (`_pull`, below).

    Unset, nothing moves: this returns `ROOT`, which is what the plugin manifest's local stdio
    session and every test has always read. Set, it is the root the whole working set resolves
    under, so there is one variable to change rather than seven to keep in agreement.

    This is NOT a change to who owns what. The clone is a copy of files the agent owns in its own
    repository, re-fetchable by cloning again — the third category of the owner's 2026-09-07
    ruling, the same shelf as the embedding cache and `/data/rankings`, not owned state that
    appeared on the machine.
    """
    return _clone_root() or ROOT


def _root_for(relative: str, env_var: str = "") -> Path:
    """One declared input's path: its own variable when set, else `relative` under the working root.

    The one resolver every reader in this file goes through, so "where does this machine read the
    bench?" has one answer and not seven near-identical `os.environ.get` calls that drift apart
    one at a time. The per-input variables still win when they are set, and that ordering is
    load-bearing rather than defensive: they are what the plugin manifest points at a local
    checkout with today, and what `fly.toml` states the deployed shape with.
    """
    override = os.environ.get(env_var) if env_var else None
    return Path(override) if override else _repo_root() / relative


def _pool_dir() -> Path:
    """The JD pool every tool reads — one source of truth with the CLI scripts."""
    return _root_for("pool", "RECRUITING_POOL_DIR")


def _bench_dir() -> Path:
    """The candidate bench every tool reads."""
    return _root_for("profiles", "RECRUITING_BENCH_DIR")


def _ledger() -> Path:
    """The judgments ledger this server READS — the practice's own committed file, never an output.

    Since the owner's 2026-09-07 ruling nothing served writes here: `pool_stats` and `gaps_report`
    read this path as a declared input, and `make_judgment` hands its row to the caller to append
    in the caller's own repository. `$RECRUITING_JUDGMENTS` names a different declared input; with
    neither it nor `$RECRUITING_REPO_DIR` set this is the repository's own file beside this
    server, and on the deployed machine it is the one inside the volume's clone, which the
    practice fills by committing and pushing rows `make_judgment` handed it. When there is none,
    both readers say so rather than reporting a quiet zero.
    """
    return _root_for("judgments.jsonl", "RECRUITING_JUDGMENTS")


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
      one `deploy.md`'s egress paragraph used to mean — that copy lives only in the working-files
      clone the agent owns. Nothing prunes this directory regardless; deleting it is always safe.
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
# HONESTY NOTE on readOnlyHint for the ranking tools. match_roles, match_bench and calibrate write
# a derived embedding cache beside the pool so a settled corpus is not re-embedded every call, and
# the two ranking tools additionally write one ranking trace under $RECRUITING_RANKINGS_DIR so a
# judgment can be validated later without ranking the pair again. They are marked read-only
# anyway, deliberately: the hint's job is to say whether a tool changes state the CALLER cares
# about — the corpus, the bench, the ledger — and a rebuildable cache is none of those (C11: rank
# again and the trace comes back, under a new id, from the same inputs). Marking them false would
# exclude every ranking tool from a read-only binding and make the binding useless, which is
# plainly not what the field is for. Said out loud here rather than left for someone to discover.
#
# `idempotentHint` is the one the trace actually strains: two identical rankings mint two trace
# ids, so "repeated calls have no additional effect" is true of everything a caller can observe in
# the answer and false of the cache behind it. Kept true-to-the-answer, and the strain written
# down here rather than left for a reader to find in `_write_trace`.
READ_ONLY = {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True}
READ_ONLY_EXTERNAL = READ_ONLY | {"openWorldHint": True}  # reaches a host outside this machine
#
# HONESTY NOTE on readOnlyHint for `reload_inputs`, which since #118 runs `git pull --ff-only` in
# the working-files clone before it reads. That is a write to this machine's disk, and it is
# marked read-only anyway, by the same standard as the paragraph above: the hint says whether a
# tool changes state the CALLER cares about, and the clone is a copy of files the caller already
# owns and has already changed by pushing — pulling makes the copy agree with the original. What
# the caller owns is untouched by construction (`--ff-only`, no push, no write back). Marking it
# false would drop the second tool of a fresh run out of every read-only binding, which is not
# what the field is for. `openWorldHint` IS newly true and is not a formality: this tool now
# reaches github.com, which is a host `fly.toml`'s and `deploy.md`'s egress paragraphs both name.
#
# `idempotentHint` strains here the way it strains on a ranking trace: the first call of two
# identical ones may move the clone and the second will not, so `commit_after` can differ between
# them. Kept true-to-the-answer — the inputs a caller asked about are re-read either way — and the
# strain written down here rather than left for a reader to find in `_pull`.
# There is no append-only annotation any more, and its absence is the point. `record_judgment` was
# this surface's one write until 2026-09-07, when the owner ruled: "The served surface owns no
# durable state. Every served tool is read-only or pure compute." `make_judgment` replaced it as a
# pure function — it validates a judgment against the ranking that produced it and returns the row
# for the caller to append in the caller's own repository — so every annotation in this file is
# now READ_ONLY or READ_ONLY_EXTERNAL, and a client can hold this whole server on a read-only
# binding without losing a tool.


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


def _held(directory: Path) -> int:
    """How many records `directory` holds — the count a dangling-id refusal names."""
    return len([p for p in directory.glob("*.json") if not p.name.startswith(".")]) if directory.is_dir() else 0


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


def _lane_rankings(profile: dict, lanes: list[dict], k: int, exclude: Sequence[str]) -> list[dict]:
    """Every kept lane's own ranking — its own pool subset, its own trace, its own provenance note.

    The top-level ranking this sits beside is never touched: `does not count` names exactly this
    (`skills/search-init/SKILL.md`) — a per-lane ranking that silently re-sorts the window ranking.
    """
    results = []
    for lane in lanes:
        lane_id, label = lane.get("id"), lane.get("label")
        try:
            report, removed = _rank_lane(json.dumps(profile), _pool_dir(), lane, exclude)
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
            "match_roles", profile, k, removed, report, lane=lane_id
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
    lane: str | None = None,
) -> tuple[str, list[str]]:
    """Cache one ranking's shape under a fresh id; return the id, and any warning about writing it.

    Two readers, and they want different fields — said here because the store's contract is this
    function and a field whose reason names the wrong reader is a field nobody maintains:

    - `make_judgment` reads `direction`, `query_id`, `excluded`, `lane` and `report` — which side of
      the pair was the query, whether this pair is in the ranking, which lane (if any) produced it,
      and the row to build the machine's side from, all without ranking again.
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


# `exclude` defaults to a shared empty list and is never mutated here or in match_bench. It is
# written that way on purpose: a cold client then reads `{"type": "array", "default": []}` off the
# served schema, which says "name the ids to leave out", where a nullable parameter would say
# "or null", which means nothing to a caller.
@served(annotations=READ_ONLY)
def match_roles(profile_json: str, k: int = 10, exclude: list[str] = []) -> dict:  # noqa: B006
    """Candidate → roles: rank the JD pool against a candidate profile (full JSON as a string).

    `exclude` removes pool ids before ranking runs, so `k` and `ranked_from` count what is left. A
    laned profile's reply also carries `lanes`: one ranking per kept lane, beside this unchanged
    top-level one. Refuses when the pool is empty or the profile carries no `narrative`. Full
    contract, including `trace_id`, `warnings` and what marks a role's own `requirements`:
    skill://recruiting-service/references/tool-contract.md.
    """
    try:
        report, excluded, unmatched = _rank_full(profile_json, _pool_dir(), exclude)
    except Refused as exc:
        return {"refused": str(exc)}
    payload = _cut(report, k, excluded, unmatched)
    try:
        profile = json.loads(profile_json)
    except ValueError:
        profile = None
    payload["warnings"] += _profile_warnings(profile) + _fixture_warnings(
        _pool_dir(), [str(row.get("id", "")) for row in payload["rows"]]
    )
    payload["trace_id"], cache_warnings = _write_trace("match_roles", profile, k, excluded, report)
    payload["warnings"] += cache_warnings
    lanes = _kept_lanes(profile)
    if lanes:
        payload["lanes"] = _lane_rankings(profile, lanes, k, exclude)
    return payload


@served(annotations=READ_ONLY)
def match_bench(jd_json: str, k: int = 10, exclude: list[str] = []) -> dict:  # noqa: B006
    """Role → bench: rank the candidate profiles against one JD (full JSON as a string).

    `exclude` names bench ids to leave out; `trace_id` and refusals work exactly as in
    `match_roles`, one side over. Marks here are computed record-against-query, so a
    candidate-side `query_relative` override cannot fire — full contract:
    skill://recruiting-service/references/tool-contract.md.
    """
    try:
        report, excluded, unmatched = _rank_full(jd_json, _bench_dir(), exclude)
    except Refused as exc:
        return {"refused": str(exc)}
    payload = _cut(report, k, excluded, unmatched)
    try:
        role = json.loads(jd_json)
    except ValueError:
        role = None
    payload["trace_id"], cache_warnings = _write_trace("match_bench", role, k, excluded, report)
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
    candidate_id: str, role_id: str, judgment: str, note: str, snapshot: dict
) -> dict:
    """The exact ledger line `record.py` would append — built by `record.py`, and read back.

    The one honest way to answer "what would land" is to let the rendered script land it: it runs
    against a scratch ledger inside a TemporaryDirectory, this reads the single line it wrote, and
    the directory takes the file with it on the way out. Every check the CLI applies runs here
    because this IS the CLI — the judgment vocabulary, the recorded date, the ledger contract, the
    two-sided guard, and both ids resolved against the bench and the pool (`--candidates` and
    `--roles` are passed on every call, so a dangling id is refused by name with the side, the id,
    the directory and how many records were in it). Nothing this server serves writes anywhere
    else: the returned row is the caller's to append, in the caller's own repository.
    """
    with tempfile.TemporaryDirectory() as tmpdir:
        scratch = Path(tmpdir) / "judgments.jsonl"
        args = [
            "record", "--ledger", str(scratch),
            "--candidate", candidate_id, "--role", role_id, "--judgment", judgment,
            "--candidates", str(_bench_dir()), "--roles", str(_pool_dir()), "--machine", "-",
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
    this writes nothing; you append `record` to your own `judgments.jsonl` and commit it.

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
        record = _shaped_row(candidate_id, role_id, judgment, noted, snapshot)
    except Refused as exc:
        return {"refused": str(exc)}
    return {
        "record": record,
        "append_to": "judgments.jsonl",
        "scope": _judgment_scope(candidate_id, lane_id),
        "binding": LOCAL_BINDING,
        "ranked_at": trace.get("created", ""),
    }


def _judgment_tallies(ledger: Path, counts: dict[str, int], two_sided: int) -> dict:
    """The judgments block of `pool_stats`, saying which kind of empty an empty tally is.

    A ledger this server cannot find and a ledger holding no rows both count zero, and they mean
    opposite things — one is "nobody has judged anything", the other is "the practice's judgments
    are not on this machine, and by the 2026-09-07 ruling they never will be". Naming the second
    is the "no silent skips" rule applied to a reader rather than to a writer.
    """
    block = {
        "file": str(ledger), "present": ledger.exists(), "counts": counts, "two_sided": two_sided,
    }
    if not block["present"]:
        block["note"] = (
            "no ledger at this path, so these tallies are zero for want of a file, not for want "
            "of judgments. This server never writes one: make_judgment hands the row back and the "
            "practice appends it in its own repository. Point $RECRUITING_JUDGMENTS at a ledger to "
            "have it read here, or accept that a deployed machine reads none."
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
    "Your working files live in YOUR OWN CLONE of this practice's repository. This server reads a "
    "copy of them and writes nothing you own."
)
ELICIT_ACT = (
    "One candidate: run the elicitation playbook "
    "(skill://recruiting-support/references/elicitation-playbook.md) and write the answers as "
    "profiles/<id>.json in your clone. Nothing here elicits, and a category is never inferred "
    "from a title or a resume."
)
LOAD_ACT = (
    "One role: take a posting from list_board_openings(board, slug), a job description someone "
    "hands you, or one you read on the web; check it with validate_record(); write it as "
    "pool/<id>.json in your clone, against "
    "skill://recruiting-support/references/jd-input-contract.md."
)
PUBLISH_ACT = (
    "Commit and push what you wrote, then call reload_inputs() \N{EM DASH} that is what brings it "
    "to this machine. Nothing you can call here moves a byte onto it."
)
THEN_RANK = (
    "match_roles(profile_json) ranks the pool for one candidate; match_bench(jd_json) ranks the "
    "bench for one role. Both take the whole record as JSON; neither fetches one for you."
)
NO_FILE_TOOLS = (
    "If you hold no file tools you cannot do any of the above from here \N{EM DASH} say so, and "
    "ask whoever is driving you for a clone of this repository and a way to write in it. Do not go "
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
            f"{pool_bad} file(s) in the pool and {bench_bad} on the bench DO NOT PARSE. They are "
            "not in the counts below and nothing ranks them \N{EM DASH} `unreadable` above names "
            "each one and the error it raised. Fix those first: a record that does not parse is a "
            "record that is silently not there."
        )
    thin_hint = _thin_pool_hint(pool_count, bench_records)
    lanes_hint = _lanes_proposed_hint(bench_records)
    thin_lane_hint = None if lanes_hint else _thin_lane_hint(pool_count, bench_records)
    if pool_count and bench_count:
        return acts + [
            f"{pool_count} role(s) in the pool and {bench_count} profile(s) on the bench "
            "\N{EM DASH} enough to rank.",
            f"The pair to start from: search_plan(candidate_id={bench_ids[0]!r}) reads that "
            f"profile's own plan; the pool names {pool_ids[0]!r} among its {pool_count} role(s).",
            THEN_RANK,
            f"Say the denominator out loud: a ranking is the closest of the {pool_count} role(s) "
            "on file, never the best in the market.",
            "make_judgment() shapes a judgment row against the trace_id a ranking returned and "
            "hands it back; you append it to judgments.jsonl in your clone and commit it.",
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
            f"search_plan(candidate_id={bench_ids[0]!r}) reads the plan search-init derived for "
            f"{bench_ids[0]!r}, the first of {bench_count} profile(s) already on the bench."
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


def _practice_path() -> Path:
    """`practice.json` — the four act-on-it tiers' switches and the reveal's cap, the agent's own
    file (#129, #130, ruled 2026-09-09). Same shape as `_ledger`: a declared input this server only
    ever reads, never writes, resolved under `_repo_root()` so the deployed machine reads it from
    the volume's clone once `reload_inputs` has pulled it.
    """
    return _root_for("practice.json", "RECRUITING_PRACTICE_PATH")


def _practice_block(path: Path) -> dict:
    """`pool_stats`' `practice` block: `tiers` and `reveal` read fresh, or why there are none yet.

    Absent is the ordinary state before an agent has written the file at all — named plainly, the
    same "no silent skips" posture `_judgment_tallies` takes for a missing ledger, so a cold agent
    sees "no practice.json yet" rather than four tiers silently reading as off. A present file that
    fails to parse is a third fact and is not folded into "absent" either.
    """
    block = {"file": str(path), "present": path.exists(), "tiers": None, "reveal": None}
    if not block["present"]:
        block["note"] = (
            "no practice.json at this path, so tiers and reveal read null rather than off — write "
            "one at the repository root with this shape "
            '(`{"tiers": {...}, "reveal": {"per_session_cap": n}}`) and call reload_inputs. '
            "so-what refuses to act above the draft tier by name until this file exists."
        )
        return block
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        block["error"] = str(exc)
        return block
    if not isinstance(raw, dict):
        block["error"] = f"{path} is not a JSON object"
        return block
    block["tiers"] = raw.get("tiers")
    block["reveal"] = raw.get("reveal")
    return block


@served(annotations=READ_ONLY)
def pool_stats() -> dict:
    """What is on file and what to do about it: counts, ledger tallies, `practice`, and `next` —
    the first acts on an empty practice, the ranking denominator on a filled one.

    Never refuses; an absent ledger or `practice.json` reads as a named absence, not a zero. Full
    field list, including `commit` and why `pool.ids`/`bench.ids` are a handle and not just a
    count: skill://recruiting-service/references/tool-contract.md.
    """
    def _side(directory: Path) -> dict:
        records, unreadable, ids = [], [], []
        if directory.exists():
            for path in sorted(directory.glob("*.json")):
                if path.name.startswith("."):
                    continue
                try:
                    raw = json.loads(path.read_text(encoding="utf-8"))
                except (OSError, ValueError) as exc:
                    unreadable.append({"file": path.name, "error": str(exc)})
                    continue
                record = raw if isinstance(raw, dict) else {}
                records.append(record)
                # The same id `_record_path` resolves by: the record's own `id`, filename as
                # fallback — never a name lifted from inside the record (#135).
                ids.append(str(record.get("id", path.stem)))
        return {
            "dir": str(directory), "records": records, "unreadable": unreadable,
            "ids": sorted(ids),
        }

    pool, bench = _side(_pool_dir()), _side(_bench_dir())
    counts: dict[str, int] = {}
    two_sided = 0
    ledger = _ledger()
    if ledger.exists():  # a declared input, read-only; nothing served has written it since #61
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
            # First 50, sorted, when there are more than 50 on file — `readable` above is the
            # count; never a record's body, never a name lifted from inside a record (#135).
            "ids": pool["ids"][:50],
            "sectors_in_use": sorted(
                {r["sector"] for r in pool["records"] if isinstance(r.get("sector"), str)}
            ),
        },
        "bench": {
            "dir": bench["dir"],
            "readable": len(bench["records"]),
            "unreadable": bench["unreadable"],
            "ids": bench["ids"][:50],
            "unelicited": sorted(
                str(r.get("id"))
                for r in bench["records"]
                if r.get("elicitation_status") != "elicited"
            ),
        },
        "commit": _head(_repo_root()),
        "judgments": _judgment_tallies(ledger, counts, two_sided),
        "practice": _practice_block(_practice_path()),
        "staleness": "not reported here — run verify.py, which reads this corpus's `retrieved` key",
        "next": _next_acts(
            len(pool["records"]), len(bench["records"]),
            len(pool["unreadable"]), len(bench["unreadable"]),
            pool["ids"], bench["ids"], bench["records"],
        ),
    }


@served(annotations=READ_ONLY)
def calibrate(profile_json: str, ablate_terms: str = "") -> dict:
    """Measure whether the pool ranking means anything for this profile: spread, tie structure,
    the off-domain floor, and (with `ablate_terms`) an ablation over a comma-separated vocabulary.

    Refuses when the profile carries no `narrative` — the only field this reads, on both sides.
    Full contract: skill://recruiting-service/references/tool-contract.md.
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


def _ledger_scoped_to_lane(ledger: Path, lane: str, tmp: Path) -> Path:
    """A scratch copy of `ledger` holding only rows made against `lane` — for `gaps_report` (#153).

    `record.py`'s row has no field for a lane (it is generated, not this repository's to extend);
    `note` is where `make_judgment` writes it (`[lane:<id>] ...`), so that is what this greps for.
    A row this narrows out is not this function's concern — `gaps_report()` with no `lane` reads
    the whole ledger exactly as before.
    """
    tag = f"[lane:{lane}]"
    lines = [
        line for line in ledger.read_text(encoding="utf-8").splitlines()
        if line.strip() and tag in json.loads(line).get("note", "")
    ]
    scoped = tmp / "judgments.jsonl"
    scoped.write_text("".join(f"{line}\n" for line in lines), encoding="utf-8")
    return scoped


@served(annotations=READ_ONLY)
def gaps_report(lane: str = "") -> dict:
    """Judgments that disagree with the marks, routed to proposed edits — run it before overriding
    either side of a disagreement; the report proposes, the human disposes.

    `lane` narrows to judgments made against that lane id (#153), read off `note` since a laned
    judgment's row has nowhere else to carry it — see `make_judgment`. Refuses by name when there
    is no `judgments.jsonl` to read. Full contract: skill://recruiting-service/references/tool-contract.md.
    """
    ledger = _ledger()
    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            if lane:
                if not ledger.exists():
                    return {"refused": f"no ledger at {ledger} — record a judgment first"}
                ledger_path = _ledger_scoped_to_lane(ledger, lane, Path(tmpdir))
            else:
                ledger_path = ledger
            args = ["gaps", "--ledger", str(ledger_path), "--json"]
            if _bench_dir().exists():
                args += ["--current-candidates", str(_bench_dir())]
            if _pool_dir().exists():
                args += ["--current-roles", str(_pool_dir())]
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


# --- board tools: hand-wired per the #406 owner ruling, tagged for slot resolution -------------
# The sourcing-sweep skill's step (c) finds these by tag, never by name. Field-proven endpoints
# (the 2026-08-28 runs: board APIs beat stale HTML — Ashby's HTML said open, its API said closed).
#
# #145: measured 2026-09-11, `list_board_openings(greenhouse, strivehealth)` relayed the board's
# raw `?content=true` payload whole — 1,616,020 characters for 55 openings — and a client with no
# return cap of its own reads the lot into its context before it has asked to read one posting.
# Below, the board-wide read never asks Greenhouse for `content` at all (Ashby's and Lever's own
# list payloads always carry a full description regardless of what we ask for, so those two are
# bounded on the way OUT instead: excerpted here, never relayed whole). One posting's full text is
# `check_posting_still_open(..., content=True)`'s job, never the board-wide listing's.

_BOARD_ENDPOINTS = {
    "greenhouse": "https://boards-api.greenhouse.io/v1/boards/{slug}/jobs",
    "ashby": "https://api.ashbyhq.com/posting-api/job-board/{slug}",
    "lever": "https://api.lever.co/v0/postings/{slug}?mode=json",
}

LIST_ROW_CAP = 100
EXCERPT_CHARS = 300
CONTENT_CHAR_CAP = 20_000

# #148: a 404 is far more often a guessed slug than a board outage — say how a real one is found,
# by the same reference the posted-demand sweep itself reads (`what-to-sweep.md`), rather than
# just naming the failure and leaving the next guess to the caller.
SLUG_HINT = (
    " A board slug is never guessed: the employer's careers page names it — its apply link names "
    "the ATS host and the slug — see skill://posted-demand/references/what-to-sweep.md."
)

# #150: Ashby answers 403 to a fetch carrying no `User-Agent` at all — an identical URL answers 200
# to `curl`. Greenhouse and Lever were never observed to require one, but naming this practice costs
# nothing and keeps all three board fetches on one code path.
_BOARD_REPO_URL = "https://github.com/DMG-Venture-Studio/sift-recruiting"


def _board_headers() -> dict[str, str]:
    """The headers every board fetch sends: a `User-Agent` naming this practice by the contract's
    own stated version, and an explicit `Accept` — never a guess at what an upstream defaults to.
    """
    return {
        "User-Agent": f"sift-recruiting/{_contract_version()} (+{_BOARD_REPO_URL})",
        "Accept": "application/json",
    }


class _BoardSlugNotFound(RuntimeError):
    """The board answered 404 — read as a wrong slug, not a board outage, everywhere it is raised."""


def _board_get(url: str) -> dict:
    """One JSON GET against a board API, refusing by name on any non-200 — never a guessed body."""
    import urllib.error
    import urllib.request

    headers = _board_headers()
    request = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=30) as resp:  # noqa: S310 -- https endpoints only
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            raise _BoardSlugNotFound(f"board API answered 404 for {url}") from exc
        sent = ", ".join(f"{k}: {v}" for k, v in headers.items())
        raise RuntimeError(f"board API answered {exc.code} for {url} (sent {sent})") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"board API unreachable: {url} ({exc.reason})") from exc


def _html_to_text(raw: str) -> str:
    """Plain text from a board's HTML content: entity-decoded, tags stripped, whitespace collapsed.

    Greenhouse's `content` field is HTML source that has itself been entity-escaped (`&lt;h2&gt;`
    for a literal `<h2>`), so this unescapes once to reach real tags, strips them, and unescapes
    again for the entities (`&amp;nbsp;`, `&#39;`) those tags were hiding.
    """
    stripped = re.sub(r"<[^>]+>", " ", html.unescape(raw or ""))
    return " ".join(html.unescape(stripped).split())


def _excerpt(text: str | None) -> str | None:
    """The first `EXCERPT_CHARS` of `text`, whitespace-collapsed — `None` for no text at all."""
    return " ".join(text.split())[:EXCERPT_CHARS] if text else None


def _board_jobs(board: str, payload: object) -> list[dict]:
    """The job objects inside one board's own payload shape — Lever's is a bare array, Greenhouse's
    and Ashby's are `{"jobs": [...]}`.
    """
    if board == "lever":
        return payload if isinstance(payload, list) else []
    return payload.get("jobs", []) if isinstance(payload, dict) else []


def _lever_date(created_at: object) -> str | None:
    """Lever's `createdAt` (epoch milliseconds, as a string) as a YYYY-MM-DD date, or `None`."""
    try:
        return datetime.fromtimestamp(int(created_at) / 1000, tz=timezone.utc).date().isoformat()
    except (TypeError, ValueError):
        return None


def _job_row(board: str, job: dict) -> dict:
    """One posting as `list_board_openings` returns it: id, title, location, date, url, and an
    excerpt built from whatever descriptive text the job object actually carries — never the raw
    field itself, however long it is.
    """
    if board == "greenhouse":
        location = job.get("location")
        return {
            "id": str(job.get("id", "")),
            "title": job.get("title"),
            "location": location.get("name") if isinstance(location, dict) else location,
            "date": job.get("updated_at") or job.get("first_published"),
            "url": job.get("absolute_url"),
            "excerpt": _excerpt(_html_to_text(job["content"])) if job.get("content") else None,
        }
    if board == "ashby":
        text = job.get("descriptionPlain") or _html_to_text(job.get("descriptionHtml") or "")
        return {
            "id": str(job.get("id", "")),
            "title": job.get("title"),
            "location": job.get("location"),
            "date": job.get("publishedAt"),
            "url": job.get("jobUrl"),
            "excerpt": _excerpt(text),
        }
    categories = job.get("categories") if isinstance(job.get("categories"), dict) else {}
    text = job.get("descriptionPlain") or _html_to_text(job.get("description") or "")
    return {
        "id": str(job.get("id", "")),
        "title": job.get("text"),
        "location": categories.get("location"),
        "date": _lever_date(job.get("createdAt")),
        "url": job.get("hostedUrl"),
        "excerpt": _excerpt(text),
    }


def _posting_content(board: str, slug: str, posting_id: str, payload: object) -> dict:
    """One posting's own text, plain and capped at `CONTENT_CHAR_CAP` — a fresh per-posting fetch
    for Greenhouse (whose board-wide read above carries no content at all), else lifted straight
    out of `payload` (Ashby and Lever already carry a full description there).
    """
    if board == "greenhouse":
        url = f"{_BOARD_ENDPOINTS['greenhouse'].format(slug=slug)}/{posting_id}"
        try:
            job = _board_get(url)
        except RuntimeError as exc:
            return {"refused": str(exc)}
        text = _html_to_text(job.get("content") or "")
    else:
        job = next((j for j in _board_jobs(board, payload) if str(j.get("id")) == posting_id), None)
        if job is None:
            return {"refused": f"posting {posting_id!r} is not on {board}'s board at {slug!r}"}
        text = job.get("descriptionPlain") or _html_to_text(
            job.get("descriptionHtml") or job.get("description") or ""
        )
    return {"text": text[:CONTENT_CHAR_CAP], "truncated": len(text) > CONTENT_CHAR_CAP}


@served(tags={"capability:record-source", "cost:free"}, annotations=READ_ONLY_EXTERNAL)
def list_board_openings(board: str, slug: str) -> dict:
    """List a company board's open postings from the board's own API (greenhouse|ashby|lever) —
    discovers nothing, reads only the board you name. One compact row per opening (id, title,
    location, date, url, excerpt), at most `LIST_ROW_CAP`; `openings_total` and `truncated_at` say
    when the board held more. Never a `content=true` fetch — read one posting's full text with
    `check_posting_still_open(..., content=True)`.

    Refuses when `board` is not one of the three; a 404 says how a slug is actually found. Full
    contract: skill://recruiting-service/references/tool-contract.md.
    """
    if board not in _BOARD_ENDPOINTS:
        return {"refused": f"board must be one of {sorted(_BOARD_ENDPOINTS)}"}
    url = _BOARD_ENDPOINTS[board].format(slug=slug)
    try:
        payload = _board_get(url)
    except _BoardSlugNotFound as exc:
        return {"refused": f"{exc}.{SLUG_HINT}"}
    except RuntimeError as exc:
        return {"refused": str(exc)}
    jobs = _board_jobs(board, payload)
    result = {
        "board": board, "slug": slug, "source_url": url,
        "openings_total": len(jobs), "openings": [_job_row(board, j) for j in jobs[:LIST_ROW_CAP]],
    }
    if len(jobs) > LIST_ROW_CAP:
        result["truncated_at"] = LIST_ROW_CAP
    return result


@served(tags={"capability:record-verifier", "cost:free"}, annotations=READ_ONLY_EXTERNAL)
def check_posting_still_open(
    board: str, slug: str, posting_id: str, content: bool = False
) -> dict:
    """Confirm one posting is still live against the board's own API: OPEN / CLOSED / UNVERIFIABLE
    with evidence, never a guess from a fetch failure. `content=True` adds that one posting's own
    text, plain, capped at `CONTENT_CHAR_CAP` characters with `truncated: true` when cut.

    Refuses when `board` is not one of greenhouse/ashby/lever; a 404 says how a slug is actually
    found. Full contract, including the `verifier` block to write onto the record:
    skill://recruiting-service/references/tool-contract.md.
    """
    if board not in _BOARD_ENDPOINTS:
        return {"refused": f"board must be one of {sorted(_BOARD_ENDPOINTS)}"}
    url = _BOARD_ENDPOINTS[board].format(slug=slug)
    try:
        payload = _board_get(url)
    except _BoardSlugNotFound as exc:
        return {"status": "UNVERIFIABLE", "evidence": f"{exc}.{SLUG_HINT}", "checked_url": url}
    except RuntimeError as exc:
        return {"status": "UNVERIFIABLE", "evidence": str(exc), "checked_url": url}
    text = json.dumps(payload)
    status = "OPEN" if posting_id in text else "CLOSED"
    result = {
        "status": status,
        "evidence": (
            f"board API listing at {url} "
            f"{'contains' if status == 'OPEN' else 'no longer contains'} id {posting_id}"
        ),
        "checked_url": url,
        "verifier": {"endpoint": url, "locator": posting_id},
    }
    if content:
        result["content"] = _posting_content(board, slug, posting_id, payload)
    return result


# --- capture: EDGAR and the press wires become events; Apollo is declared, never reached
# (#14 #15 #16, #95) -----------------------------------------------------------------------------
# Three outside sources, one event vocabulary: {source, kind, text, url, date}. EDGAR and the
# wires are fetch tools over declarations in connectors/. Apollo is declared the same way
# (connectors/apollo.connector.json is a `sift.config.models.Connector` verbatim) but this server
# reaches it by NO PATH: the owner ruled 2026-09-08 that Apollo I/O lives with the consuming agent,
# as its own toolset part on its own machine holding its own key
# (field-reports/2026-09-07-fly-headless-apollo-session.md, "Recommendation"). This repository
# keeps the declaration for that part to read and for the served Apollo skill
# (skills/recruiting-service/references/apollo-toolset.md) to cite; nothing here mounts it,
# proxies it, or holds a credential for it.
#
# Why fetch tools rather than a composed OpenAPI connector for EDGAR and the wires: a transform can
# rename, re-describe, tag, hide and disable a tool, and it CANNOT reshape a response
# (`ToolTransformConfig` carries name/description/tags/enabled/arguments and nothing else). A
# composed OpenAPI connector over EDGAR therefore returns EDGAR's Elasticsearch JSON, and over a
# wire returns RSS XML — neither is an event, and the kind test has nowhere to run. So the shape
# of the DECLARATION stays the generator's (connectors/edgar.openapi.json is the document
# `FastMCP.from_openapi` takes) and this repository reads it, because this repository has no
# config.yaml and no runtime dependency on the generator — tools/render_scripts.py's standing rule.
#
# NOTHING HERE CLASSIFIES. Every kind, and every refusal to name one, is read off
# skills/hiring-triggers/references/source-rules.md. A source the table gives more than one row
# is `unclassified` with its candidate kinds and the reason named — never a guess, and never
# dropped. `unclassified` is the capture layer's word for "this table has several rows and only
# the item's own text can choose"; `unruled`, in that file, is the understanding layer's word for
# a source × kind the table has NO row for. Different layers, different words, on purpose.

CONNECTORS = ROOT / "connectors"
CONTACT_VAR = "SIFT_RECRUITING_CONTACT"  # e.g. "sift-recruiting (you@example.com)" — never a secret

# EDGAR and the wires are gated on the variable above, and the deployed image sets it to nothing.
# That is not incidental: deploy.md and fly.toml both promise that the machine holding the résumés
# talks to three board hosts and, since #118, github.com — and nothing else. Apollo carries no
# such gate at all (#95): it is off this machine by construction — no mount, no variable, no
# credential — rather than by a note nobody enforces.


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
            "sets no value, so these three destinations stay unreached there. Setting it widens "
            "this machine's egress: deploy.md and fly.toml declare four hosts \N{EM DASH} three "
            "board APIs and github.com \N{EM DASH} and name this variable as what would add "
            "efts.sec.gov, globenewswire.com and prnewswire.com to them."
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


@served(tags={"capability:record-source", "cost:free"}, annotations=READ_ONLY_EXTERNAL)
def edgar_search(query: str, since: str = "", until: str = "", limit: int = 50) -> dict:
    """Turn SEC EDGAR full-text search into events for one of two declared queries (`form_d`,
    `officer_change`) — classifies nothing itself; kinds come from
    skill://hiring-triggers/references/source-rules.md.

    Refuses when $SIFT_RECRUITING_CONTACT is unset, the SEC blocks or throttles, or `query` names
    neither. Full contract: skill://recruiting-service/references/tool-contract.md.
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


@served(tags={"capability:record-source", "cost:free"}, annotations=READ_ONLY_EXTERNAL)
def newswire_fetch(feeds: list[str] | None = None, limit: int = 200) -> dict:
    """Read the declared press-wire feeds (nine by default) and return their items as events,
    merged across feeds and classified from skill://hiring-triggers/references/source-rules.md.

    Refuses when $SIFT_RECRUITING_CONTACT is unset; an unreachable feed is named in
    `refused_feeds` rather than a call-level refusal. Full contract:
    skill://recruiting-service/references/tool-contract.md.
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

SOURCING_LEDGER_VAR = "RECRUITING_SOURCING_LEDGER"
NOT_ELICITED = "not_elicited"
PLAN_MISSING = "plan_missing"
PLAN_STALE = "plan_stale"


def _sourcing_ledger() -> Path:
    """The sweep ledger every capture motion appends to — coverage_report's own surfaces.sourcing."""
    return _root_for("sourcing.jsonl", SOURCING_LEDGER_VAR)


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
    candidate_id: str = "", window_days: int = 0, expected_thickness: int = 0
) -> dict:
    """Are we finding what exists — the factory's thickness/yield reading over `sourcing.jsonl`,
    by `candidate_id` alone or by `window_days`+`expected_thickness` for the whole practice.

    A laned candidate's reply also carries `lanes`, one reading per kept lane. Refuses when there is
    no sweep ledger yet, or a `candidate_id` names no `search_plan.coverage`. Full contract:
    skill://recruiting-service/references/tool-contract.md.
    """
    ledger = _sourcing_ledger()
    if not ledger.exists():
        return {"refused": f"no sweep ledger at {ledger} — record a sweep before reading coverage"}
    try:
        rendered = _rendered("coverage")
    except Refused as exc:
        return {"refused": str(exc)}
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
                f"{profile_path} has no search_plan.coverage block \N{EM DASH} derive the search "
                "plan from the profile's category with the search-init skill "
                "(skill://search-init/SKILL.md) before asking for a coverage reading; this tool "
                "never invents window_days or expected_thickness"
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
        scoped = (
            [row for row in rows if _scope_names_candidate(row.scope, candidate_id)]
            if candidate_id else rows
        )
        report = rendered.coverage_report(
            scoped, window_days=window_days, expected_thickness=expected_thickness
        )
    except (OSError, rendered.CoverageContractError) as exc:
        return {"refused": f"{ledger}: {exc}"}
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
def search_plan(candidate_id: str) -> dict:
    """One bench profile's own `search_plan` block, derived by the search-init skill.

    Refuses `not_elicited`, `plan_missing`, or `plan_stale` by name. Full contract:
    skill://recruiting-service/references/tool-contract.md.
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
            "derive the search plan from the profile's category with the search-init skill "
            "(skill://search-init/SKILL.md)"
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


# --- state://contract and reload_inputs: the manifest, and the mid-session re-read (#62) --------
# The owner's ruling of 2026-09-07 (verbatim on #13) named both of these. The manifest is
# DESCRIPTIVE — "no sync protocol, no push tool" — and `reload_inputs` is PURE COMPUTE over the
# disk and whatever baseline its caller hands it. Neither of them refreshes disk. How disk is
# refreshed is `deploy.md`'s line (a redeploy), and it stays there.
#
# NOTHING BELOW HOLDS STATE ACROSS CALLS, and the first draft of this section did. It kept the
# previous snapshot in a module-level table so `reload_inputs()` could report a `before` with no
# argument. Both gate reviewers blocked it on 2026-09-08 and the same three reasons: one shared
# table behind a bearer token with no per-caller identity means the first caller consumes the
# change and the second is told nothing moved; `fly.toml` stops this machine at zero, so the
# baseline dies on every idle sleep and is re-taken at wake against a disk nobody observed, while
# still reading as "since your last look"; and a tool annotated `idempotentHint: True` whose second
# identical call answers differently BECAUSE the first one ran is the annotation saying something
# false. The caller carries the baseline instead — the seam this file already established for
# `exclude` and `trace_id`, and the one the ruling itself priced as acceptable.

STATE_CONTRACT = ROOT / "mcp" / "state_contract.json"
TOOLS_DIR = ROOT / "tools"

# `pool` used to be carried here, in code, deliberately absent from the manifest: the generator's
# `Surfaces` has six blocks and no `pool`, and a corpus is what a repository INDEXES rather than a
# working file its agent commits. #118 moved it into the manifest, because that reasoning stopped
# being true of this practice on the day the pool became something the agent writes: a job
# description is a public posting, `pool/` is tracked in git, and the agent loads one as the
# second act of a fresh run. The divergence from the shape this manifest mirrors is recorded in
# `state_contract.json`'s own `_readme` rather than worked around in code, and `_declared_inputs`
# below no longer carries a special case.

# The five blocks whose readers already resolve their own path from an environment variable. A
# report about a different file than the reader reads is worse than no report, so `reload_inputs`
# asks the reader's own resolver rather than joining the manifest's declared path to ROOT. Every
# other block has no env var and no in-process reader, so its path IS the manifest's declaration.
_ENV_RESOLVERS = {
    "pool": _pool_dir,
    "bench": _bench_dir,
    "sourcing": _sourcing_ledger,
    "judgments": _ledger,
    "practice": _practice_path,
}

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

    **The scan lives here because this file has two publishers, not one.** `state_contract` puts the
    whole manifest on the wire; `_declared_inputs` lifts `block`, `label`, `path` and `is_dir` off
    every entry and `reload_inputs` returns them on every row. The scan used to sit at the first
    call site only, so a contact planted in a `label` was refused by the resource and handed back by
    the tool — the same bytes, one of them checked. A gate at one of two doors is not a gate, so it
    moved to the one function both doors go through, and any third reader inherits it by
    construction rather than by whoever adds it remembering.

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


def _declared_inputs() -> list[dict]:
    """Every `expected_from_agent` block, each with the path its reader actually reads.

    This is the one list `reload_inputs` walks, and it is derived from the served manifest rather
    than kept beside it, so the two cannot drift the way a second hand-kept list would. The two
    directions are NOT symmetrical, and the asymmetry is the better half of the design:

    - A block declared in the manifest with no entry in `_ENV_RESOLVERS` cannot go unwatched. It
      resolves to `ROOT / path` — the manifest's own declaration — so that failure is
      eliminated by derivation rather than caught by a check.
    - A resolver naming no block IS refused below, because that one cannot be derived away: it
      means this server re-reads a path the manifest never tells an agent it owns.
    """
    entries = []
    for entry in _load_manifest()["expected_from_agent"]:
        entries.append({
            "block": entry.get("block", ""),
            "label": entry.get("label", ""),
            "path": entry.get("path", ""),
            "is_dir": bool(entry.get("is_dir")),
        })
    blocks = {str(entry["block"]) for entry in entries}
    stranded = sorted(set(_ENV_RESOLVERS) - blocks)
    if stranded:
        raise Refused(
            f"{stranded} resolve a path in this server but name no block in "
            f"{STATE_CONTRACT}'s expected_from_agent — an input this server re-reads and the "
            "manifest never declares is one an agent cannot know it owns"
        )
    for entry in entries:
        if not entry["block"] or not entry["path"]:
            raise Refused(f"{STATE_CONTRACT} carries an expected_from_agent entry with no block or no path: {entry}")
    return entries


def _input_path(entry: dict) -> Path:
    """Where `entry`'s block actually lives right now — the reader's own resolver, or the manifest."""
    resolver = _ENV_RESOLVERS.get(str(entry["block"]))
    return resolver() if resolver else _root_for(str(entry["path"]))


def _digest(data: bytes) -> str:
    """One sha256, hex — the same digest shape `tools/relock.py` stamps a skill directory with."""
    return hashlib.sha256(data).hexdigest()


def _dir_snapshot(directory: Path) -> dict:
    """A record directory's count and digest: `*.json`, dotfiles skipped, name and bytes both hashed.

    The name goes into the digest beside the content so a rename with no edit still reads as a
    change — an id is derived from a filename here (`_id_of`), so a rename is a content change to
    every reader that matters. The embedding cache is a SIBLING of the pool rather than a member of
    it (`match.py`'s `EMBEDDING_CACHE_SUFFIX`), so a ranking does not make its own corpus look edited.
    """
    files = sorted(p for p in directory.glob("*.json") if not p.name.startswith("."))
    parts = []
    for path in files:
        parts.append(f"{path.name}\0{_digest(path.read_bytes())}")
    return {"present": True, "count": len(files), "sha256": _digest("\n".join(parts).encode())}


def _file_snapshot(path: Path) -> dict:
    """One file's count and digest — non-blank lines for `.jsonl`, 1 for anything else."""
    data = path.read_bytes()
    if path.suffix == ".jsonl":
        count = len([line for line in data.decode("utf-8", "replace").splitlines() if line.strip()])
    else:
        count = 1
    return {"present": True, "count": count, "sha256": _digest(data)}


def _snapshot(entry: dict) -> dict:
    """One input as it is on disk right now: `present`, `count`, `sha256`, and `error` when unread.

    A path that is not there is `present: false` and never an error, because on a deployed machine
    that is an ordinary state rather than a fault, and answering it with an exception would make
    the ordinary look broken. Be precise about WHICH ordinary state, though. Since #118 every one
    of these paths resolves inside the clone at `$RECRUITING_REPO_DIR`, so an absent input means
    the practice has not written that file yet — a fresh run's ordinary state, and the one
    `pool_stats`' `next` block is about — rather than a seeding step nobody ran. The reading only
    changes when the pull could not run, and `reload_inputs`' `pull` block is what says so. A path
    that is there and cannot be READ is a third fact and says so in `error` with null counts,
    because a corrupt input reported as absent is a corrupt input nobody goes looking for.
    """
    path = _input_path(entry)
    absent = {"present": False, "count": 0, "sha256": ""}
    try:
        if not path.exists():
            return absent
        return _dir_snapshot(path) if entry["is_dir"] else _file_snapshot(path)
    except OSError as exc:
        return {"present": True, "count": None, "sha256": None, "error": str(exc)}


PULL_TIMEOUT = 20  # seconds; a hung remote must become a named refusal, never a tool that hangs


def _git(*args: str, cwd: Path) -> subprocess.CompletedProcess:
    """One git command in `cwd`, time-boxed, never raising for a non-zero exit."""
    return subprocess.run(  # noqa: S603 -- fixed argv, no shell, our own clone as cwd
        ["git", "-C", str(cwd), *args],
        capture_output=True, text=True, timeout=PULL_TIMEOUT, check=False,
    )


# `https://<user>:<token>@host/...`. git echoes a remote URL back in most of its failure messages,
# and `_pull` publishes those messages to whoever holds the bearer token. `deploy.md` recommends
# an SSH deploy key, which carries no secret in the URL, but the Dockerfile installs
# `ca-certificates` so an operator MAY use an HTTPS remote — and the one who does should not
# discover this by finding their token in a tool result. Redacted rather than refused: the message
# is still the most useful thing we can hand back.
_URL_CREDENTIAL = re.compile(r"(?<=://)[^/\s@]+(?=@)")


def _said(run: subprocess.CompletedProcess) -> str:
    """What git said, with any credential embedded in a remote URL removed."""
    return _URL_CREDENTIAL.sub("<redacted>", (run.stderr or run.stdout).strip())[:1000]


def _head(root: Path) -> str | None:
    """The clone's current commit, or None when there is no clone this server can ask.

    None covers three different facts — no checkout at that path, no `git` on the machine, and a
    `rev-parse` that did not finish — and the caller's message names all three rather than
    picking one, because guessing which would be a confident sentence about a machine nobody is
    watching.
    """
    try:
        run = _git("rev-parse", "HEAD", cwd=root)
    except (OSError, subprocess.SubprocessError):
        return None
    return run.stdout.strip() or None


def _pull() -> dict:
    """Bring the working-files clone up to date, and REPORT the outcome rather than raise it.

    **This is the half of #118 that closes the loop.** The agent writes a profile in its own
    clone, commits, pushes; this pulls; `reload_inputs` re-reads what arrived. Before it, the
    agent's own repository and this machine's disk were two trees with nothing between them.

    Four properties, each earned by a way this can go wrong on a machine nobody is watching:

    - **`--ff-only`.** This clone is a reader. A pull that would merge is a pull that would leave
      a conflicted tree on a machine with no one at the keyboard, so it refuses instead and git's
      own message says why.
    - **It never raises.** Every failure — no `$RECRUITING_REPO_DIR`, not a checkout, no network,
      no key, a non-fast-forward, no `git` on the machine, a remote that hangs — comes back as
      `pull_error` and `pulled: false`, and the re-read still happens on whatever is on disk. A
      stale read that says it is stale is worth more than an exception, because the counts and
      digests are still true.
    - **The reason is git's own sentence, not a re-classification of it.** git already names all
      four ("Could not resolve host", "Permission denied (publickey)", "Not possible to
      fast-forward", "detected dubious ownership"); a table here that mapped them to our own
      words would be a second vocabulary to keep in step with git's, and the first message it
      failed to match would read as an unknown error.
    - **Time-boxed.** `auto_stop_machines` wakes this machine for one request; a remote that never
      answers would hold that request open until the client gave up, and the caller would have no
      idea which half was stuck.
    """
    path = _clone_root()
    if path is None:
        return {
            "pulled": False,
            "commit_before": None,
            "commit_after": None,
            "pull_error": (
                f"no ${REPO_DIR_VAR} is set, so there is no clone to pull \N{EM DASH} this server is "
                f"reading its own tree at {ROOT}. Everything below is what is on that disk now."
            ),
        }
    before = _head(path)
    if before is None:
        return {
            "pulled": False,
            "commit_before": None,
            "commit_after": None,
            "pull_error": (
                f"${REPO_DIR_VAR} is {path}, which this server could not read a commit from: "
                "there is no clone there, or `git` is not installed on this machine, or the read "
                "did not finish. Nothing was pulled; the counts below are whatever is on that "
                "disk right now."
            ),
        }
    try:
        run = _git("pull", "--ff-only", cwd=path)
    except subprocess.TimeoutExpired:
        return {
            "pulled": False,
            "commit_before": before,
            "commit_after": before,
            "pull_error": (
                f"the pull did not finish within {PULL_TIMEOUT}s and was stopped, so this read is "
                "of the clone as it stood before it. Nothing on this machine is broken by that."
            ),
        }
    except OSError as exc:
        return {
            "pulled": False,
            "commit_before": before,
            "commit_after": before,
            "pull_error": (
                f"git could not be run ({exc}), so this read is of the clone at {before[:12]}, "
                "as it already stood. Nothing on this machine is broken by that."
            ),
        }
    after = _head(path) or before
    if run.returncode != 0:
        said = _said(run) or f"git pull exited {run.returncode} with nothing to say"
        return {
            "pulled": False,
            "commit_before": before,
            "commit_after": after,
            "pull_error": (
                f"the pull did not run, so this read is of the clone at {after[:12]}, as it "
                f"already stood. git said: {said}"
            ),
        }
    return {"pulled": True, "commit_before": before, "commit_after": after}


def _take_snapshots(entries: Sequence[dict]) -> tuple[dict[str, dict], str]:
    """Every declared input snapshotted once, with the timestamp the set was taken at.

    Takes its entries rather than re-deriving them: the caller has already parsed the manifest to
    build the row list, and a second parse could disagree with the first if the file changed in
    between — which would surface as a `KeyError` out of a tool whose contract says a refusal is a
    value, not a traceback.
    """
    taken = datetime.now(timezone.utc).isoformat(timespec="seconds")
    return {entry["block"]: _snapshot(entry) for entry in entries}, taken


def _prior(since: object, blocks: Sequence[str]) -> tuple[dict[str, dict], list[str]]:
    """The caller's own previous snapshot, and any key in it this server declares no input for.

    An unusable key is REPORTED rather than dropped, and it takes the declared block names to know
    which those are: a caller carrying a stale or mistyped key — from a manifest that has since
    lost a block, or from a fat finger — otherwise gets `changed: false` for a file nobody looked
    at, which is the one answer that looks like good news and means nothing. A value that is not an
    object is unusable for the same reason and is reported the same way.
    """
    if not isinstance(since, dict):
        return {}, []
    declared = set(blocks)
    known = {str(k): v for k, v in since.items() if str(k) in declared and isinstance(v, dict)}
    return known, sorted(str(k) for k in since if str(k) not in known)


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
    server, by the same ruling. Since #118 there is a path in the other direction, which is not the
    same thing: the machine holds a CLONE of the practice's repository and `reload_inputs` pulls
    it, so a file you commit and push arrives when you ask for it. Nothing here reaches back to
    you, and a change to `skills/` or `mcp/` is still a redeploy — the clone carries working
    files, never the code or the skills this server serves.

    The manifest is scanned for contact-shaped strings before anything from it is served — the
    same scan `tools/check_targets.py` runs over a target — and a hit refuses by JSON path without
    repeating the value. The scan is inside `_load_manifest`, so it covers `reload_inputs`' rows as
    well as this resource: both read the file through that one function. Nothing in a hand-written
    manifest of field NAMES should ever trip it; the scan is what makes that a checked fact rather
    than a confident sentence.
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


@served(annotations=READ_ONLY_EXTERNAL)
def reload_inputs(since: dict = {}) -> dict:  # noqa: B006
    """Pull the working-files clone, re-read every declared input, and say what moved.

    Call with no arguments for a `snapshot`; hand it back as `since` on your next call to see
    `before`/`after`/`changed` per input. Never refuses: a pull that fails is reported in
    `pull_error` and the re-read happens anyway, on whatever is on disk. Full contract:
    skill://recruiting-service/references/tool-contract.md.
    """
    pull = _pull()
    try:
        entries = _declared_inputs()
        after, taken = _take_snapshots(entries)
    except Refused as exc:
        return {"refused": str(exc), "pull": pull}
    before, unknown = _prior(since, [entry["block"] for entry in entries])
    rows = []
    for entry in entries:
        block = entry["block"]
        was = before.get(block)
        rows.append({
            "block": block,
            "label": entry["label"],
            "machine_path": str(_input_path(entry)),
            "is_dir": entry["is_dir"],
            "before": was,
            "after": after[block],
            "changed": was is not None and was != after[block],
        })
    changed = [row["block"] for row in rows if row["changed"]]
    payload = {
        "reloaded_at": taken,
        "pull": pull,
        "inputs": rows,
        "snapshot": after,
        "changed": changed,
        "compared_against": sorted(before) or None,
        "binding": LOCAL_BINDING,
    }
    if unknown:
        payload["unknown_blocks"] = unknown
        payload["unknown_blocks_note"] = (
            f"`since` carried {unknown}, which this server declares no input for (or carried "
            "something that is not a snapshot object). Nothing was compared for those names "
            "\N{EM DASH} read `state://contract` for the blocks it does declare."
        )
    if not before:
        payload["note"] = (
            "no `since` was supplied, so every `before` is null and every `changed` is false \N{EM DASH} "
            "that is the absence of a comparison, not the absence of a change. Pass `snapshot` "
            "back as `since` on your next call to get one."
        )
    elif not changed:
        payload["note"] = (
            "nothing moved between the snapshot you supplied and the disk right now. That is a "
            "measured fact, not a default: every count and digest above was re-taken just now."
        )
    return payload


# --- the order a cold client meets this practice (#112) ----------------------------------------
# A client lists tools in registration order and the first one it reads is the first thing it
# learns about this system. This tuple IS that order, and it is the fresh run's own shape: what is
# on file, what moved since you looked, then the rank / judge / validate loop, then the four
# capture surfaces, then the two readings over what capture wrote, then the two measurement verbs
# a settled practice reaches for last. `@served` above carries each tool's annotations; this
# carries the door.

REGISTRATION_ORDER = (
    pool_stats,  # the entry point the instructions name, and the only honest answer when empty
    reload_inputs,  # what moved since your last look — the other half of "what is on file"
    match_roles,
    match_bench,
    make_judgment,
    validate_record,
    list_board_openings,
    check_posting_still_open,
    edgar_search,
    newswire_fetch,
    coverage_report,
    search_plan,
    calibrate,
    gaps_report,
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

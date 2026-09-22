# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Rebuild skills-lock.json — the drift check over this plugin's authored skills.

The generator's own lock discipline (sift.skills.lock: a sha256 per skill directory plus the date
it was last verified), hand-adopted per #405's ruling so the hand-written references rot visibly
instead of silently. Run after any deliberate skill edit:

    uv run --script tools/relock.py                             # verify: exits 2 naming any drifted skill
    uv run --script tools/relock.py --refresh                   # re-stamp every drifted entry
    uv run --script tools/relock.py --refresh skills/so-what    # re-stamp only what you re-read

A stamp is a claim that a person re-read that content, so the scoped form is the honest one when
several entries have drifted and you have reviewed one: a bare `--refresh` makes that claim about
all of them. Names that are not locked paths are refused rather than ignored.

**It is also this repository's one gate, so it runs five checks that are not about the lock at
all**, and a reader of the name alone would not expect any of them: `check_targets.main()`, the
mechanical half of the target contract (#45's AC-3); `check_registration_order()`, which reds
on a served tool defined below `mcp/server.py`'s own reconciler (#112, convention C15);
`check_links.main()`, which reds on a relative reference under `skills/` that does not resolve
(#120); `check_conventions_citations.main()`, which reds on a line-number citation of
`mcp/server.py` inside `docs/architecture/conventions.md` (#122); and `check_plugin_manifest()`,
which reds on a skill directory `.claude-plugin/plugin.json` does not name (#68); and
`check_skill_budgets.main()`, which reds on a skill body, description or reference over the
2026-09-16 directive's §10.1/§10.2 budgets or a `generated_from` that is not one line; and
`check_vendor_names.main()`, which reds on a vendor name in a skill's prose (§10.4). All seven are run
for the same stated reason — there is nowhere else that runs on every change — and all seven make
this command exit 2 on a tree whose skills are all clean. Said here rather than left for someone to
discover from a failure message about a file this tool's name does not mention.

Staleness windows are per-skill (the #405 argument: sourcing content rots in days, elicitation
holds for months) and checked here too — a stale-but-unchanged skill is named, not failed.

#33 inverted the check: it used to iterate WINDOWS (a hand-kept list) and simply never saw a
directory absent from it — how `skills/hiring-triggers`, `skills/company-discovery` and
`skills/posted-demand` went unlocked for two whole tickets (#29, #30) despite `source-rules.md`
becoming load-bearing. It now walks `skills/*/` and reds by name on anything WINDOWS or EXCLUDED
does not cover — the same "walk the tree, don't carry a list" shape as `sift/checks/
agent_readable.py`, `served_acceptance.py` and `stale_citations.py` in the generator.

#63: the hash walks *committed* content, not the working tree — `git ls-files` under a skill
directory for the file list, `git show HEAD:<path>` for each blob's bytes — so an untracked file
(a scratch note, a stray artifact) can never skew a stamp. PR #60 stamped `skills/coverage` against
a tree that hashed differently once merged, because the old on-disk walk hashed whatever sat next
to the tracked files at stamp time; nothing tied the stamp to a commit. A tree that is not a git
checkout (a deployed image) falls back to the old on-disk walk and says so on stderr — the deployed
check is the same check, not a weaker one. #87: that same commit-only rule now also refuses a
BOOTSTRAP stamp — a directory this lock has never seen at all — while it holds uncommitted content,
because an entirely untracked directory has no tracked files for `git ls-files` to find and hashes
the same as an empty one; before #87 that hash was stamped on sight as if it had been reviewed.

#98 and #107: `STANDALONE` lets paths outside `skills/` carry a window too — `mcp/state_contract.json`
(a file) and `field-reports/2026-09-08-v2-acceptance` (a directory) today — hashed and refused
exactly like a skill, since `directory_hash`/`_dirty_files` already run through `git ls-files`
rather than assume either shape.

#91: `skills-lock.json`'s top-level `_meta` key states its own date convention (`verified_dates:
UTC`) so a reader never has to trust that `datetime.now(timezone.utc)` on this line is still what
wrote the file below it.
"""

from __future__ import annotations

import ast
import hashlib
import json
import subprocess
import sys
from datetime import date, datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_conventions_citations  # noqa: E402 -- sibling script, path set immediately above
import check_links  # noqa: E402 -- sibling script, path set immediately above
import check_skill_budgets  # noqa: E402 -- sibling script, path set immediately above
import check_vendor_names  # noqa: E402 -- sibling script, path set immediately above
import check_targets  # noqa: E402 -- sibling script, path set immediately above

ROOT = Path(__file__).resolve().parent.parent
SKILLS_ROOT = ROOT / "skills"
LOCK = ROOT / "skills-lock.json"
PLUGIN_MANIFEST = ROOT / ".claude-plugin" / "plugin.json"

# Declared staleness windows, in days — domain judgments, argued on the line. Every directory
# under skills/ must appear here or in EXCLUDED; a directory in neither reds rather than guesses.
WINDOWS = {
    "skills/recruiting-support": 180,  # elicitation and the input contract; judgment that holds for months
    "skills/role-brief": 180,  # framing rules pinned to one worked example; re-read the example to re-verify
    "skills/recruiting-service": 90,  # the served tool surface; re-read whenever mcp/server.py changes
    "skills/deployment-audit": 90,  # the Fly surface; re-read whenever fly.toml or the deploy changes
    "skills/mcp-local-test": 90,  # the local-session bridge; re-read whenever .mcp.json or mcp/server.py's transport block changes
    "skills/hiring-triggers": 14,  # source-rules.md is now what the connectors read their kinds from; rots in weeks (spec §12.4)
    "skills/company-discovery": 14,  # ecosystem-surfaces.md's named programs get renamed; rots in weeks (spec §12.4)
    "skills/posted-demand": 14,  # agency-domains.md's live list; rots in weeks (spec §12.4)
    "skills/coverage": 30,  # the CLI wrapper's own judgment (the reading-to-move table's wording,
    # the drop-heavy threshold) rots in weeks; the reading arithmetic itself is imported from
    # skills/recruiting-support/scripts/coverage.py, not vendored here (#65 ended that interim)
    "skills/candidate-marketing": 30,  # buyer-classes.md's firm-side titles drift slower than a feed (14d) and this is not framing-only (180d)
    "skills/so-what": 30,  # card-shape.md pins the connector's exposed surface and its costs; re-read whenever a tier or a transform moves
    "skills/search-init": 90,  # categories rot in months (spec §12.4) and this skill only reads that
    # table; 90 rather than recruiting-support's 180 because it also cites coverage's reading names
    # and the profile contract's shape, which move with the wave-5 rebuild
}

# A directory under skills/ deliberately outside the lock: {"skills/<name>": "reason — YYYY-MM-DD"}.
# Empty today — the same dated, reasoned-exception shape as this repo's `cq-allow` convention and
# the generator's `EXEMPTIONS.md`, never a silent skip.
EXCLUDED: dict[str, str] = {}

# Subtrees a locked entry deliberately does NOT hash, per subtree: {"skills/<name>": ("sub", ...)}.
#
# A stamp in this lock means "a person re-read this content". That claim cannot be made about
# generated output and should not be asked for: `skills/recruiting-support/scripts/` is rendered by
# `tools/render_scripts.py` from the sift generator's own tested modules, so it changes on every
# re-render, drifts this entry every time, and nobody reads the diff — on 2026-09-15 that produced
# two re-stamps in one day, neither of which meant what a stamp is supposed to mean. Spending the
# lock's one signal there is what makes it stop being read at all.
#
# The shape is the generator's own: `sift/skills/lock.py`'s `content_hash` takes `exclude_subtree`
# and its docstring names `{"scripts"}` for exactly this case — a skill whose named subtree is
# rendered rather than authored (dmg-sift #744, which also covers the half that is not fixable from
# here: the lock records a `source` field distinguishing generated entries from hand-written ones,
# and the staleness walk throws it away, so a generated entry ages on a human's clock).
#
# WHAT STILL CHECKS THE EXCLUDED CONTENT, because a gate that drops something silently is worse
# than one that never had it: `tools/render_scripts.py`, run bare, rebuilds every script from the
# generator and reds on any that differs from its render. That is a stronger guarantee than this
# lock ever gave — byte-identical output rather than "somebody says they looked" — but it is a
# SEPARATE command needing `$SIFT_GENERATOR`, and this repository has no CI to run either. So the
# exclusion is printed on the entry's own line, naming the checker, rather than left for a reader
# to infer from a hash that quietly covers less than its name suggests.
GENERATED_SUBTREES: dict[str, tuple[str, ...]] = {
    "skills/recruiting-support": ("scripts",),
}

# Lockable paths outside skills/ — declared explicitly rather than discovered by a walk, because
# there are only two today and no directory to iterate them from. `directory_hash`/`_dirty_files`
# already work on a single file or a whole directory alike (both run through `git ls-files`), so
# this needs no new machinery, only a window each.
STANDALONE = {
    # The served manifest whose `fields` block now carries the C11 field rules (owned/cached/
    # read_never_stored) that used to live only in target-contract.md; its own `_readme` says
    # relock never sees it, and until #98 that was true. Same window as the skills that cite it.
    "mcp/state_contract.json": 14,
    # Not a plain report: it ships two RUNNABLE scripts (mcpcall.py, 08-contact-shape-scan.py) that
    # each read mcp/server.py's own shape — a protocol handshake, a pattern crossing to
    # check_targets.py — and can drift from it exactly the way a skill drifts from the feed or
    # table it cites. The capture files beside them are frozen history and do not rot on their own,
    # but nothing here can tell "a runnable drifted" apart from "a capture was corrected" except a
    # human re-review, so the whole directory shares the runnables' window (#107). Named to this one
    # report rather than all of field-reports/, which is an append-only archive no one should have
    # to re-review just because an unrelated later report was added.
    "field-reports/2026-09-08-v2-acceptance": 14,
}

# The lock file's own date convention, stated once rather than left for a reader to guess from the
# code (#91): every `verified` date below is `datetime.now(timezone.utc).date()` — UTC, never the
# host's local date — so a run on a machine three zones over stamps the same day this one would.
LOCK_META = {
    "verified_dates": "UTC",
    "regime": "every path stamped here is hand-written and gated by this lock; rendered artifacts "
    "(skills/recruiting-support/scripts, gated by tools/render_scripts.py) are never stamped — an "
    "artifact is under exactly one of the two (docs/decisions/2026-09-22-skill-provenance.md)",
}


def _git(*args: str) -> subprocess.CompletedProcess[bytes]:
    """Run git against ROOT; the caller decides what a non-zero exit means."""
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True)


def _is_excluded(git_path: str, rel: str) -> bool:
    """Whether `git_path` sits under one of `rel`'s declared generated subtrees."""
    return any(
        git_path.startswith(f"{rel}/{sub}/") for sub in GENERATED_SUBTREES.get(rel, ())
    )


def _tracked_files(rel: str) -> list[str] | None:
    """Git-relative paths tracked under `rel`, or None when ROOT is not a git checkout.

    Paths under a `GENERATED_SUBTREES` entry are dropped here rather than at each call site, so the
    hash and the uncommitted-change refusal cannot disagree about what this entry covers.
    """
    result = _git("ls-files", "-z", "--", rel)
    if result.returncode != 0:
        return None
    return [p for p in result.stdout.decode().split("\0") if p and not _is_excluded(p, rel)]


def _directory_hash_on_disk(path: Path) -> str:
    """sha256 over every file under `path`, path-and-content, sorted — the pre-#63 fallback shape."""
    digest = hashlib.sha256()
    for file in sorted(p for p in path.rglob("*") if p.is_file()):
        digest.update(str(file.relative_to(path)).encode())
        digest.update(file.read_bytes())
    return digest.hexdigest()


def directory_hash(rel: str) -> str:
    """sha256 over `rel`'s committed content: git ls-files + git show HEAD:<path>, sorted.

    An untracked file under `rel` never reaches this digest, so it can never skew a stamp (#63).
    Falls back to hashing the on-disk tree, noisily, when ROOT is not a git checkout.
    """
    tracked = _tracked_files(rel)
    if tracked is None:
        print(f"{rel}: not a git checkout — hashing on-disk content instead of HEAD", file=sys.stderr)
        return _directory_hash_on_disk(ROOT / rel)

    digest = hashlib.sha256()
    prefix = f"{rel}/"
    for git_path in sorted(tracked):
        digest.update(git_path[len(prefix) :].encode())
        digest.update(_git("show", f"HEAD:{git_path}").stdout)
    return digest.hexdigest()


def _dirty_files(rel: str) -> list[str]:
    """Paths under `rel` with uncommitted changes, per `git status --porcelain`."""
    result = _git("status", "--porcelain", "--", rel)
    return [
        line[3:]
        for line in result.stdout.decode().splitlines()
        if line and not _is_excluded(line[3:], rel)
    ]


def discovered_skills() -> list[str]:
    """Every directory directly under skills/ — the walk this check reds against, never a list."""
    return sorted(f"skills/{p.name}" for p in SKILLS_ROOT.iterdir() if p.is_dir())


def check_plugin_manifest() -> int:
    """Red, by name, on a discovered skill directory `plugin.json`'s `skills` array does not list.

    #68: the manifest named five directories by hand while eleven were served — a plugin install
    and a live connection gave two different working knowledges of the same repository, and nothing
    counted the gap. This walks `discovered_skills()`, the same walk the lock uses, rather than
    trusting the manifest's own list to be complete.
    """
    try:
        manifest = json.loads(PLUGIN_MANIFEST.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"{PLUGIN_MANIFEST.relative_to(ROOT)}: NOT CHECKED — unreadable: {exc}")
        return 2
    named = {entry.removeprefix("./skills/") for entry in manifest.get("skills", [])}
    missing = [rel for rel in discovered_skills() if rel.removeprefix("skills/") not in named]
    if missing:
        print(
            f"{PLUGIN_MANIFEST.relative_to(ROOT)}: does not name {missing} — a directory under "
            "skills/ the plugin does not ship, or a manifest that fell behind it"
        )
        return 2
    print(f"{PLUGIN_MANIFEST.relative_to(ROOT)}: names every skill directory")
    return 0


SERVER = ROOT / "mcp" / "server.py"


def check_registration_order() -> int:
    """Red on a `@served` tool defined below `_register(...)`, which nothing else can catch.

    **The two lines an import-time guard structurally cannot see (#112).** `mcp/server.py` splits
    "what a tool is" from "where it sits in the door": functions carry `@served`, and a
    `REGISTRATION_ORDER` tuple registers them in the order a cold client meets them. `_register`
    reconciles the two at import by walking `globals()`, and that walk is bounded by its own call
    site — so a `@served` function defined ABOVE the call is caught in both directions, and one
    defined below it is in neither set and registers silently. Moving the call to the foot of the
    module shrank that window from 121 lines to two; it cannot close it, because `globals()` at
    line N cannot contain line N+1.

    This closes it from outside, where the whole file is readable at once. `ast`, not a regex: a
    decorator is a syntax fact and the parser already knows it. Convention C15's obligation 2.

    **The window is the module's TOP LEVEL** (`tree.body`), and that limit is named here rather
    than left as an absence, per C10: a `@served` function nested one block down below the call —
    inside an `if` or a `try` at module scope — executes at import, lands in `globals()`, and
    still prints "the door is complete". Measured, not assumed (canon-conformance, 2026-09-08).
    Not widened, because the honest widening is not `ast.walk`: a `@served` nested inside another
    FUNCTION never executes at import and is not a ghost tool at all, so walking everything would
    red on a shape that is correct. `mcp/server.py` defines every tool at top level and a reviewer
    can see that in one screen; if that ever stops being true, the fix is to walk module-level
    blocks specifically rather than to walk everything.
    """
    try:
        tree = ast.parse(SERVER.read_text(encoding="utf-8"))
    except (OSError, SyntaxError) as exc:
        print(f"registration: NOT CHECKED — {SERVER} is unreadable: {exc}")
        return 2

    call = max(
        (n.lineno for n in ast.walk(tree)
         if isinstance(n, ast.Call) and getattr(n.func, "id", None) == "_register"),
        default=None,
    )
    if call is None:
        print(f"registration: NOT CHECKED — no _register(...) call in {SERVER.name}; has the split moved?")
        return 2

    # Both node types, and the async one is not hypothetical: FastMCP serves async tools and this
    # file already defines a top-level `async def`. Matching `FunctionDef` alone made an
    # `@served async def` below the call invisible to BOTH guards — `_register`'s walk cannot see
    # it for the same reason it misses the sync case, and this check skipped it by node type. A
    # gate whose whole product is one sentence cannot afford a shape that makes that sentence
    # false (architecture re-pass, 2026-09-08, measured: the async ghost printed "the door is
    # complete" and exited 0).
    late = [
        node.name
        for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.lineno > call
        and any(getattr(d.func, "id", None) == "served" for d in node.decorator_list if isinstance(d, ast.Call))
    ]
    if late:
        print(
            f"{SERVER.relative_to(ROOT)}: {late} carry @served below the _register(...) call at "
            f"line {call}, so they register with nothing and no client can call them. _register's "
            "own walk cannot see them — move them above the call."
        )
        return 2
    print(f"{SERVER.relative_to(ROOT)}: no @served tool below _register(...) — the door is complete")
    return 0


def _exclusion_note(rel: str) -> str:
    """What this entry's hash deliberately does not cover, and what covers it instead.

    Printed on the clean line rather than documented only in `GENERATED_SUBTREES`, because a hash
    that covers less than its entry name suggests is exactly the kind of thing a reader should not
    have to go and discover.
    """
    subtrees = GENERATED_SUBTREES.get(rel, ())
    if not subtrees:
        return ""
    named = ", ".join(f"{sub}/" for sub in subtrees)
    return f" — not hashing {named} (generated; `tools/render_scripts.py` checks it)"


def _refresh_scope(argv: list[str]) -> tuple[bool, frozenset[str]]:
    """Whether `--refresh` was asked for, and which paths it was scoped to (#166).

    Bare `--refresh` re-stamps every drifted entry, unchanged. `--refresh <path>...` re-stamps only
    the named ones and leaves every other drifted entry failing by name.

    The scope exists because a stamp is a claim that a person re-read that content, and a bulk
    refresh makes the same claim about everything that happens to have drifted — laundering the
    ones nobody read. Without a per-path scope the only way to record one real re-review was to
    forge the rest, which is why the drifted entries this repository carried sat un-refreshed
    rather than being cleared wrongly.
    """
    if "--refresh" not in argv:
        return False, frozenset()
    after = argv[argv.index("--refresh") + 1 :]
    named = [arg.rstrip("/") for arg in after if not arg.startswith("-")]
    return True, frozenset(named)


def main() -> int:
    """Verify (default) or refresh the lock; a directory with no declared window reds by name."""
    refresh, scope = _refresh_scope(sys.argv[1:])
    lockable = {*discovered_skills(), *STANDALONE}
    if unknown := sorted(scope - lockable):
        for rel in unknown:
            print(f"refused: --refresh {rel} names no locked path — this lock covers {', '.join(sorted(lockable))}")
        return 2
    today = datetime.now(timezone.utc).date()
    recorded = json.loads(LOCK.read_text()) if LOCK.exists() else {}
    failed = False
    out: dict[str, dict] = {"_meta": LOCK_META}

    for rel in [*discovered_skills(), *STANDALONE]:
        if rel in EXCLUDED:
            continue
        window = WINDOWS.get(rel, STANDALONE.get(rel))
        if window is None:
            failed = True
            print(f"{rel}: NOT LOCKED — declare a window in WINDOWS or a dated exclusion in EXCLUDED")
            continue

        current = directory_hash(rel)
        entry = recorded.get(rel)

        # A stamp is taken against a commit, never against a tree about to change: refuse to write
        # a new stamp — bootstrapping a path this lock has never seen, or --refresh re-stamping one
        # that drifted — while `rel` has uncommitted changes, naming them (#63). The bootstrap case
        # matters on its own: a brand-new, entirely untracked directory has no tracked files at all,
        # so `directory_hash` hashes nothing and returns sha256 of the empty string — indistinguishable
        # from a genuinely empty, committed skill — and used to be stamped on sight as if that
        # untracked content had been reviewed (#87).
        # Scoped `--refresh` (#166): bare refreshes everything drifted, named refreshes only those.
        may_refresh = refresh and (not scope or rel in scope)
        about_to_stamp = entry is None or (may_refresh and entry["sha256"] != current)
        if about_to_stamp:
            dirty = _dirty_files(rel)
            if dirty:
                failed = True
                if entry is not None:
                    out[rel] = entry
                for path in dirty:
                    print(f"{rel}: refuses to stamp — uncommitted change at {path}")
                continue

        if entry is None:
            # First time this path is seen, and nothing under it is uncommitted (just checked
            # above): stamped on sight, same as before #33. --refresh is for a deliberate re-review
            # of DRIFTED content, not for bootstrapping a new skill.
            out[rel] = {"sha256": current, "verified": today.isoformat(), "stale_after_days": window}
            print(f"{rel}: stamped")
        elif entry["sha256"] != current:
            if may_refresh:
                out[rel] = {"sha256": current, "verified": today.isoformat(), "stale_after_days": window}
                print(f"{rel}: stamped")
            else:
                failed = True
                out[rel] = entry
                print(f"{rel}: DRIFTED — content changed since {entry['verified']}; re-review it, then --refresh")
        else:
            out[rel] = entry
            age = (today - date.fromisoformat(entry["verified"])).days
            if age > entry.get("stale_after_days", window):
                print(f"{rel}: stale — unchanged but {age}d old against a {window}d window; re-verify its facts")
            else:
                print(f"{rel}: clean ({age}d old){_exclusion_note(rel)}")

    LOCK.write_text(json.dumps(out, indent=2) + "\n")

    # `targets/` is a corpus directory, not a skill, so the hash-and-window walk above never
    # touches it — this is the one gate the repository has, so it runs the mechanical target
    # contract check too (#45's AC-3), and since #112 the served-registration check below.
    if check_targets.main() != 0:
        failed = True

    if check_registration_order() != 0:
        failed = True

    # #120: every relative reference under skills/ is a resource a served reader follows by name.
    if check_links.main() != 0:
        failed = True

    # #122: mcp/server.py is cited by name in conventions.md, never by a line that reshapes weekly.
    if check_conventions_citations.main() != 0:
        failed = True

    # #68: plugin.json ships every skill directory this walk finds, not a hand-typed subset.
    if check_plugin_manifest() != 0:
        failed = True

    # §10.1/§10.2 of the 2026-09-16 directive: skill bodies, descriptions and references stay inside
    # the budgets a cold agent pays for, and `generated_from` is one line the ladder can read.
    if check_skill_budgets.main() != 0:
        failed = True

    # §10.4: skills speak in capabilities; a vendor's name lives on the binding side only.
    if check_vendor_names.main() != 0:
        failed = True

    return 2 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())

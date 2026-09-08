# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Rebuild skills-lock.json — the drift check over this plugin's authored skills.

The generator's own lock discipline (sift.skills.lock: a sha256 per skill directory plus the date
it was last verified), hand-adopted per #405's ruling so the hand-written references rot visibly
instead of silently. Run after any deliberate skill edit:

    uv run --script tools/relock.py            # verify: exits 2 naming any drifted skill
    uv run --script tools/relock.py --refresh  # re-stamp only the entries that drifted

Staleness windows are per-skill (the #405 argument: sourcing content rots in days, elicitation
holds for months) and checked here too — a stale-but-unchanged skill is named, not failed.

#33 inverted the check: it used to iterate WINDOWS (a hand-kept list) and simply never saw a
directory absent from it — how `skills/hiring-triggers`, `skills/company-discovery` and
`skills/posted-demand` went unlocked for two whole tickets (#29, #30) despite `source-rules.md`
becoming load-bearing. It now walks `skills/*/` and reds by name on anything WINDOWS or EXCLUDED
does not cover — the same "walk the tree, don't carry a list" shape as `sift/checks/
agent_readable.py`, `served_acceptance.py` and `stale_citations.py` in the generator.
"""

from __future__ import annotations

import hashlib
import json
import sys
from datetime import date, datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_targets  # noqa: E402 -- sibling script, path set immediately above

ROOT = Path(__file__).resolve().parent.parent
SKILLS_ROOT = ROOT / "skills"
LOCK = ROOT / "skills-lock.json"

# Declared staleness windows, in days — domain judgments, argued on the line. Every directory
# under skills/ must appear here or in EXCLUDED; a directory in neither reds rather than guesses.
WINDOWS = {
    "skills/recruiting-support": 180,  # elicitation and the input contract; judgment that holds for months
    "skills/sourcing-sweep": 30,  # board endpoints and live segments; sourcing content rots in days
    "skills/role-brief": 180,  # framing rules pinned to one worked example; re-read the example to re-verify
    "skills/recruiting-service": 90,  # the served tool surface; re-read whenever mcp/server.py changes
    "skills/deployment-audit": 90,  # the Fly surface; re-read whenever fly.toml or the deploy changes
    "skills/hiring-triggers": 14,  # source-rules.md is now what the connectors read their kinds from; rots in weeks (spec §12.4)
    "skills/company-discovery": 14,  # ecosystem-surfaces.md's named programs get renamed; rots in weeks (spec §12.4)
    "skills/posted-demand": 14,  # agency-domains.md's live list; rots in weeks (spec §12.4)
    "skills/coverage": 30,  # vendors the factory's coverage.py as an interim; #25 rendered the real
    # script (skills/recruiting-support/scripts/coverage.py) for the served coverage_report tool but
    # left this skill's own CLI wrapper as-is on the owner's ruling — see the #25 PR's finding
    "skills/candidate-marketing": 30,  # buyer-classes.md's firm-side titles drift slower than a feed (14d) and this is not framing-only (180d)
    "skills/so-what": 30,  # card-shape.md pins the connector's exposed surface and its costs; re-read whenever a tier or a transform moves
}

# A directory under skills/ deliberately outside the lock: {"skills/<name>": "reason — YYYY-MM-DD"}.
# Empty today — the same dated, reasoned-exception shape as this repo's `cq-allow` convention and
# the generator's `EXEMPTIONS.md`, never a silent skip.
EXCLUDED: dict[str, str] = {}


def directory_hash(path: Path) -> str:
    """sha256 over every file under `path`, path-and-content, sorted — the generator's shape."""
    digest = hashlib.sha256()
    for file in sorted(p for p in path.rglob("*") if p.is_file()):
        digest.update(str(file.relative_to(path)).encode())
        digest.update(file.read_bytes())
    return digest.hexdigest()


def discovered_skills() -> list[str]:
    """Every directory directly under skills/ — the walk this check reds against, never a list."""
    return sorted(f"skills/{p.name}" for p in SKILLS_ROOT.iterdir() if p.is_dir())


def main() -> int:
    """Verify (default) or refresh the lock; a directory with no declared window reds by name."""
    refresh = "--refresh" in sys.argv
    today = datetime.now(timezone.utc).date()
    recorded = json.loads(LOCK.read_text()) if LOCK.exists() else {}
    failed = False
    out: dict[str, dict] = {}

    for rel in discovered_skills():
        if rel in EXCLUDED:
            continue
        if rel not in WINDOWS:
            failed = True
            print(f"{rel}: NOT LOCKED — declare a window in WINDOWS or a dated exclusion in EXCLUDED")
            continue

        window = WINDOWS[rel]
        current = directory_hash(ROOT / rel)
        entry = recorded.get(rel)

        if entry is None:
            # First time this directory is seen: stamped on sight, same as before #33. --refresh
            # is for a deliberate re-review of DRIFTED content, not for bootstrapping a new skill.
            out[rel] = {"sha256": current, "verified": today.isoformat(), "stale_after_days": window}
            print(f"{rel}: stamped")
        elif entry["sha256"] != current:
            if refresh:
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
                print(f"{rel}: clean ({age}d old)")

    LOCK.write_text(json.dumps(out, indent=2) + "\n")

    # `targets/` is a corpus directory, not a skill, so the hash-and-window walk above never
    # touches it — this is the one gate the repository has, so it runs the mechanical target
    # contract check too (#45's AC-3).
    if check_targets.main() != 0:
        failed = True

    return 2 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())

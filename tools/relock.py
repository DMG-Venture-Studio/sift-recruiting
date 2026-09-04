# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Rebuild skills-lock.json — the drift check over this plugin's authored skills.

The generator's own lock discipline (sift.skills.lock: a sha256 per skill directory plus the date
it was last verified), hand-adopted per #405's ruling so the hand-written references rot visibly
instead of silently. Run after any deliberate skill edit:

    uv run --script tools/relock.py            # verify: exits 2 naming any drifted skill
    uv run --script tools/relock.py --refresh  # re-stamp after a deliberate edit

Staleness windows are per-skill (the #405 argument: sourcing content rots in days, elicitation
holds for months) and checked here too — a stale-but-unchanged skill is named, not failed.
"""

from __future__ import annotations

import hashlib
import json
import sys
from datetime import date, datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOCK = ROOT / "skills-lock.json"
# Per-skill staleness windows, in days — domain judgments, stated here where they are argued.
SKILLS = {
    "skills/recruiting-support": 180,  # elicitation and the input contract; judgment that holds for months
    "skills/sourcing-sweep": 30,  # board endpoints and live segments; sourcing content rots in days
    "skills/role-brief": 180,  # framing rules pinned to one worked example; re-read the example to re-verify
    "skills/recruiting-service": 90,  # the served tool surface; re-read whenever mcp/server.py changes
    "skills/deployment-audit": 90,  # the Fly surface; re-read whenever fly.toml or the deploy changes
}


def directory_hash(path: Path) -> str:
    """sha256 over every file under `path`, path-and-content, sorted — the generator's shape."""
    digest = hashlib.sha256()
    for file in sorted(p for p in path.rglob("*") if p.is_file()):
        digest.update(str(file.relative_to(path)).encode())
        digest.update(file.read_bytes())
    return digest.hexdigest()


def main() -> int:
    """Verify (default) or refresh the lock; drift and staleness are named per skill."""
    refresh = "--refresh" in sys.argv
    today = datetime.now(timezone.utc).date()
    recorded = json.loads(LOCK.read_text()) if LOCK.exists() else {}
    failed = False
    out = {}
    for rel, window in SKILLS.items():
        current = directory_hash(ROOT / rel)
        entry = recorded.get(rel, {})
        if refresh or not entry:
            out[rel] = {"sha256": current, "verified": today.isoformat(), "stale_after_days": window}
            print(f"{rel}: stamped")
            continue
        out[rel] = entry
        if entry["sha256"] != current:
            failed = True
            print(f"{rel}: DRIFTED — content changed since {entry['verified']}; re-review it, then --refresh")
        else:
            age = (today - date.fromisoformat(entry["verified"])).days
            if age > entry.get("stale_after_days", window):
                print(f"{rel}: stale — unchanged but {age}d old against a {window}d window; re-verify its facts")
            else:
                print(f"{rel}: clean ({age}d old)")
    LOCK.write_text(json.dumps(out, indent=2) + "\n")
    return 2 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())

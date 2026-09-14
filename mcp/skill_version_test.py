# /// script
# requires-python = ">=3.11"
# dependencies = ["fastmcp>=3,<4", "fastembed>=0.4,<1", "numpy>=1.26,<3", "starlette>=0.40,<2"]
# ///
"""`state://skill-versions` must carry every skill's own `skills-lock.json` entry, verbatim.

#159's version half, mechanized: a consumer that pinned a copy of a skill must be able to compare
this resource's `sha256` against its own copy and tell whether the served skill has moved. This
reads the real server's resource and `skills-lock.json` directly — never a hand-kept expectation —
and reds on any mismatch or omission. Run with `uv run --script mcp/skill_version_test.py`.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "mcp"))
import server as srv  # noqa: E402 -- sibling module, path set immediately above

FAILURES = 0


def _fail(message: str) -> None:
    global FAILURES
    FAILURES += 1
    print(f"FAIL {message}")


def _ok(message: str) -> None:
    print(f"ok   {message}")


def main() -> int:
    """Every skill directory's served version equals its `skills-lock.json` entry, exactly."""
    lock = json.loads((ROOT / "skills-lock.json").read_text(encoding="utf-8"))
    contract_version = json.loads((ROOT / "contract.json").read_text(encoding="utf-8"))["version"]

    served = srv.skill_versions()
    if "refused" in served:
        _fail(f"state://skill-versions refused on a clean tree: {served['refused']}")
        return 2

    if served.get("contract_version") != contract_version:
        _fail(
            f"served contract_version {served.get('contract_version')!r}, "
            f"contract.json says {contract_version!r}"
        )
    else:
        _ok(f"contract_version matches contract.json: {contract_version}")

    skill_dirs = sorted(p.name for p in (ROOT / "skills").iterdir() if p.is_dir())
    if not skill_dirs:
        _fail("no directories under skills/ at all -- has the layout moved?")
    served_skills = served.get("skills", {})
    for name in skill_dirs:
        expected = lock.get(f"skills/{name}")
        if expected is None:
            _fail(f"{name}: skills-lock.json carries no entry to compare against")
            continue
        got = served_skills.get(name)
        if got != expected:
            _fail(f"{name}: served {got!r}, skills-lock.json says {expected!r}")
        else:
            _ok(f"{name}: served version matches skills-lock.json (sha256 {expected['sha256'][:12]})")

    extra = sorted(set(served_skills) - set(skill_dirs))
    if extra:
        _fail(f"state://skill-versions names {extra}, which is not a directory under skills/")

    print(f"\n{FAILURES} failure(s)" if FAILURES else "\nevery served skill version matches skills-lock.json")
    return 2 if FAILURES else 0


if __name__ == "__main__":
    raise SystemExit(main())

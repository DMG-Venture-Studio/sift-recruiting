# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Red on a skill whose instruction files exceed the budgets a cold agent pays for on every read.

The 2026-09-16 directive (`field-reports/2026-09-16-live-run-directive.md` §10.1, §10.2) measured
what a cold agent loads before its first tool call — 13,865 words across the skill bodies, another
53,000 across references, descriptions that carry workflow steps rather than routing — and set
budgets: a body of at most 500 words, a description of at most 300 characters that says when to use
the skill and what it is not for, a reference file of at most 1,500 words, and a `generated_from`
of one line (`hand-built` or `rendered@<sha>`) so the promotion ladder (§11) has something to read.

Every skill was over every budget on the day this landed, so the rewrite happens skill by skill and
`NOT_YET_REWRITTEN` names the ones still pending. That set only ever shrinks: an entry whose skill
is already within budget is itself a failure, so a stale allowance cannot sit unnoticed. The
provenance line is checked for every skill, allowed or not, because it landed in one change.

Runs from `tools/relock.py` — the one gate here — and standalone:
    uv run --python 3.13 --script tools/check_skill_budgets.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS_ROOT = ROOT / "skills"

BODY_WORDS = 500
DESCRIPTION_CHARS = 300
REFERENCE_WORDS = 1500
ROUTING_CLAUSES = ("Use when", "Not for")
PROVENANCE = re.compile(r"^(hand-built|rendered@[0-9a-f]{7,40})$")

# budget-allow: skills not yet rewritten to the §10.1/§10.2 budgets. Remove an entry when its
# skill is rewritten; never add one. The check reds an entry whose skill is already within budget.
NOT_YET_REWRITTEN: dict[str, str] = {
    "skills/candidate-marketing": "2026-09-22 awaiting rewrite",
    "skills/company-discovery": "2026-09-22 awaiting rewrite",
    "skills/coverage": "2026-09-22 awaiting rewrite",
    "skills/deployment-audit": "2026-09-22 awaiting rewrite",
    "skills/hiring-triggers": "2026-09-22 awaiting rewrite",
    "skills/mcp-local-test": "2026-09-22 awaiting rewrite",
    "skills/posted-demand": "2026-09-22 awaiting rewrite",
    "skills/recruiting-service": "2026-09-22 awaiting rewrite",
    "skills/recruiting-support": "2026-09-22 awaiting rewrite",
    "skills/role-brief": "2026-09-22 awaiting rewrite",
    "skills/search-init": "2026-09-22 awaiting rewrite",
    "skills/so-what": "2026-09-22 awaiting rewrite",
}


def split_frontmatter(text: str) -> tuple[dict[str, str], str]:
    """The top-level scalar frontmatter keys and the body; nested keys (`capability_slots`) are skipped."""
    if not text.startswith("---\n"):
        return {}, text
    head, _, body = text[4:].partition("\n---\n")
    keys = {
        key: value.strip()
        for line in head.splitlines()
        if line and not line[0].isspace() and ":" in line
        for key, value in [line.split(":", 1)]
    }
    return keys, body


def word_count(text: str) -> int:
    """Whitespace-separated tokens — the coarse count the budgets were set in."""
    return len(text.split())


def budget_problems(skill_dir: Path) -> list[str]:
    """Every budget the skill's SKILL.md body, description and references break, by name."""
    keys, body = split_frontmatter((skill_dir / "SKILL.md").read_text(encoding="utf-8"))
    problems: list[str] = []
    if (words := word_count(body)) > BODY_WORDS:
        problems.append(f"body is {words} words, over {BODY_WORDS}")
    description = keys.get("description", "")
    if (chars := len(description)) > DESCRIPTION_CHARS:
        problems.append(f"description is {chars} chars, over {DESCRIPTION_CHARS}")
    if missing := [clause for clause in ROUTING_CLAUSES if clause not in description]:
        problems.append(f"description lacks the routing clause(s) {missing}")
    for ref in sorted((skill_dir / "references").glob("*.md")):
        if (words := word_count(ref.read_text(encoding="utf-8"))) > REFERENCE_WORDS:
            problems.append(f"references/{ref.name} is {words} words, over {REFERENCE_WORDS}")
    return problems


def provenance_problem(skill_dir: Path) -> str | None:
    """A `generated_from` that is not the one-line `hand-built` or `rendered@<sha>` form, or is absent."""
    keys, _ = split_frontmatter((skill_dir / "SKILL.md").read_text(encoding="utf-8"))
    value = keys.get("generated_from")
    if value is None:
        return "generated_from is absent; the promotion ladder has nothing to read"
    if not PROVENANCE.match(value):
        return f"generated_from is not one line of `hand-built` or `rendered@<sha>`: {value[:60]!r}"
    return None


def main(skills_root: Path = SKILLS_ROOT, allowed: dict[str, str] = NOT_YET_REWRITTEN) -> int:
    """Walk every skill directory; exit 2 on any budget break outside the allowance or any stale allowance."""
    failed = False
    found = {f"{skills_root.name}/{p.name}": p for p in sorted(skills_root.iterdir()) if p.is_dir()}
    for rel in sorted(set(allowed) - set(found)):
        print(f"{rel}: allowed but no such skill directory — remove its NOT_YET_REWRITTEN entry")
        failed = True
    for rel, skill_dir in found.items():
        if (bad := provenance_problem(skill_dir)) is not None:
            print(f"{rel}: {bad}")
            failed = True
        problems = budget_problems(skill_dir)
        if rel in allowed and not problems:
            print(f"{rel}: within budget — remove its NOT_YET_REWRITTEN entry ({allowed[rel]})")
            failed = True
        elif rel in allowed:
            print(f"{rel}: over budget, allowed pending rewrite ({len(problems)} problem(s))")
        elif problems:
            for problem in problems:
                print(f"{rel}: {problem}")
            failed = True
        else:
            print(f"{rel}: within budget")
    return 2 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())

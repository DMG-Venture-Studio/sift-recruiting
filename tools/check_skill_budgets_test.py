# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""`check_skill_budgets.py` reds on each budget by name, accepts a skill within them, and reds a stale allowance.

Run with `uv run --python 3.13 --script tools/check_skill_budgets_test.py`.
"""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_skill_budgets as csb  # noqa: E402 -- sibling script, path set immediately above

FAILURES = 0

GOOD_DESCRIPTION = "Use when a fixture needs a skill within budget. Not for anything else → nowhere."


def _check(condition: bool, message: str) -> None:
    global FAILURES
    print(("ok   " if condition else "FAIL ") + message)
    FAILURES += 0 if condition else 1


def _skill(root: Path, name: str, *, body_words: int = 10, description: str = GOOD_DESCRIPTION,
           provenance: str | None = "hand-built", reference_words: int = 0) -> Path:
    """Write one fixture skill with the given shape and return its directory."""
    skill_dir = root / name
    (skill_dir / "references").mkdir(parents=True)
    lines = [f"name: {name}", f"description: {description}"]
    if provenance is not None:
        lines.append(f"generated_from: {provenance}")
    lines += ["capability_slots:", "  - name: record-source", "    intent: nested key, ignored"]
    text = "---\n" + "\n".join(lines) + "\n---\n" + " ".join(["word"] * body_words) + "\n"
    (skill_dir / "SKILL.md").write_text(text, encoding="utf-8")
    if reference_words:
        (skill_dir / "references" / "long.md").write_text(" ".join(["w"] * reference_words), encoding="utf-8")
    return skill_dir


def main() -> int:
    """Each budget reds by name; a conforming skill passes; a stale allowance reds."""
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "skills"
        root.mkdir()
        good = _skill(root, "good")
        _check(csb.budget_problems(good) == [], "a skill within every budget reports no problem")
        _check(csb.provenance_problem(good) is None, "a one-line hand-built provenance is accepted")

        keys, body = csb.split_frontmatter((good / "SKILL.md").read_text())
        _check("capability_slots" in keys and "name" in keys and body.strip() == " ".join(["word"] * 10),
               "frontmatter splits into top-level keys and the body")

        long_body = _skill(root, "long-body", body_words=csb.BODY_WORDS + 1)
        _check(any("body is" in p for p in csb.budget_problems(long_body)), "a body over the word budget is named")

        long_desc = _skill(root, "long-desc", description=GOOD_DESCRIPTION + " x" * 200)
        _check(any("description is" in p for p in csb.budget_problems(long_desc)),
               "a description over the character budget is named")

        no_route = _skill(root, "no-route", description="Does things. Use when needed.")
        _check(any("routing clause" in p and "Not for" in p for p in csb.budget_problems(no_route)),
               "a description without a Not-for clause is named")

        bad_yaml = _skill(root, "bad-yaml", description="Run it: now. " + GOOD_DESCRIPTION)
        _check(any("YAML" in p for p in csb.budget_problems(bad_yaml)),
               "an unquoted description holding a colon and a space is named")

        long_ref = _skill(root, "long-ref", reference_words=csb.REFERENCE_WORDS + 1)
        _check(any("references/long.md" in p for p in csb.budget_problems(long_ref)),
               "a reference over the word budget is named by file")

        prose = _skill(root, "prose", provenance="hand-built 2026-09-07 (#21, wave 4). Implements spec §4.5")
        _check(csb.provenance_problem(prose) is not None, "a provenance paragraph is refused")
        absent = _skill(root, "absent", provenance=None)
        _check(csb.provenance_problem(absent) is not None, "an absent provenance is refused")
        rendered = _skill(root, "rendered", provenance="rendered@029156b")
        _check(csb.provenance_problem(rendered) is None, "rendered@<sha> is accepted")

        _check(csb.main(root, {}) == 2, "the walk reds with the over-budget fixtures present")
        allow = {f"skills/{n}": "fixture" for n in ("long-body", "long-desc", "no-route", "bad-yaml", "long-ref", "prose", "absent")}
        _check(csb.main(root, allow) == 2, "an allowed skill with a bad provenance still reds")
        for name in ("prose", "absent"):
            (root / name / "SKILL.md").write_text(
                (root / name / "SKILL.md").read_text().replace("---\nname", "---\ngenerated_from: hand-built\nname", 1)
                if name == "absent" else
                (root / name / "SKILL.md").read_text().replace("hand-built 2026-09-07 (#21, wave 4). Implements spec §4.5", "hand-built"))
        # `prose` and `absent` are now within budget AND allowed: a stale allowance must red.
        _check(csb.main(root, allow) == 2, "an allowance for a skill already within budget reds")
        allow = {k: v for k, v in allow.items() if k not in ("skills/prose", "skills/absent")}
        _check(csb.main(root, allow) == 0, "the walk is green once every over-budget skill is allowed and no allowance is stale")
        _check(csb.main(root, {**allow, "skills/nowhere": "fixture"}) == 2, "an allowance for a missing directory reds")

    print(f"\n{FAILURES} failure(s)" if FAILURES else "\nevery budget reds by name and a conforming skill passes")
    return 2 if FAILURES else 0


if __name__ == "__main__":
    raise SystemExit(main())

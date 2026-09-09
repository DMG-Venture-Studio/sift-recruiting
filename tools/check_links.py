# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Walk every served skill doc and red on a path-shaped reference that does not resolve.

#120: `company-discovery/SKILL.md` named the renamed `sourcing-sweep` twice and two references sat
one `../` short — three dead relative paths a reader follows over the wire as `skill://` names, so
a wrong one is a resource that is not there. Nothing walked these before; this does, the same
walk-the-tree shape as `relock.py`'s own skill discovery.

Two shapes of reference are read, because nothing in `skills/` stops the next writer from using
markdown link syntax where today everyone happens to use backticks (#120's follow-up): a backtick
span, and a markdown link's `](target)`. Both feed the same candidate filter and the same resolver.

What counts as a checkable reference: a span with no whitespace, containing `/`, ending in a known
extension or a trailing `/`, and shaped like a path rather than a URL, a CLI invocation, or a
`<placeholder>` template — `./` and `../` resolve from the citing file, a `skills/`-or-sibling-
top-level prefix resolves from the repository root, and a bare `references/` / `scripts/` /
`assets/` prefix resolves from the citing file's own skill root (the common convention: a file
already inside `references/` still writes `references/sibling.md`). A bare filename with no `/` at
all (`categories.md` in prose after the full path was already given) is ambiguous prose, not a
link, and is out of scope on purpose — false alarms there would train people to ignore this check.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"

BACKTICK_RE = re.compile(r"`([^`\s]+)`")
MD_LINK_RE = re.compile(r"\]\(([^)\s]+)\)")
BAD_CHARS = set("<>*?${}")
PATH_EXTENSIONS = {"md", "json", "jsonl", "py", "sh", "txt", "pdf"}
ROOT_PREFIXES = ("skills/", "docs/", "tools/", "connectors/", "mcp/", "field-reports/")
SKILL_PREFIXES = ("references/", "scripts/", "assets/")


def _skill_root(path: Path) -> Path:
    """The `skills/<name>/` directory `path` sits under — where a bare `references/...` resolves."""
    directory = path.parent
    while directory.parent != SKILLS:
        directory = directory.parent
    return directory


def _candidates(text: str) -> list[str]:
    """Backtick and markdown-link spans shaped like a checkable relative path (module docstring)."""
    found = []
    for span in BACKTICK_RE.findall(text) + MD_LINK_RE.findall(text):
        if "/" not in span or "://" in span or span.startswith("http"):
            continue
        if any(c in BAD_CHARS for c in span):
            continue
        if not (span.endswith("/") or span.rsplit(".", 1)[-1] in PATH_EXTENSIONS):
            continue
        if span.startswith(("./", "../")) or span.startswith(ROOT_PREFIXES) or span.startswith(SKILL_PREFIXES):
            found.append(span)
    return found


def _resolve(span: str, doc: Path) -> Path:
    """The filesystem path a reader following `span` from `doc` would land on."""
    clean = span.split("#", 1)[0]
    if clean.startswith(("./", "../")):
        return (doc.parent / clean).resolve()
    if span.startswith(SKILL_PREFIXES):
        return (_skill_root(doc) / clean).resolve()
    return (ROOT / clean).resolve()


def main() -> int:
    """Red, by doc and by span, on every relative reference under skills/ that does not resolve."""
    failed = False
    for doc in sorted(SKILLS.rglob("*.md")):
        for span in _candidates(doc.read_text(encoding="utf-8")):
            target = _resolve(span, doc)
            if not target.exists():
                failed = True
                print(f"{doc.relative_to(ROOT)}: `{span}` does not resolve (looked for {target})")
    if not failed:
        print(f"{SKILLS.relative_to(ROOT)}: every relative reference resolves")
    return 2 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())

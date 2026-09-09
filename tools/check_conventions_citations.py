# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Red on a line-number citation of `mcp/server.py` inside `docs/architecture/conventions.md`.

#122: three such citations (`mcp/server.py:1136-1140`, `:397`, `:1912`) had all drifted onto
unrelated code — the file every architecture review is read against, citing coordinates nobody
recomputes when the file it cites is 1900+ lines and reshaped often (C9). C15 already names this
class in passing and cites itself by name only; this is the mechanical half, scoped the way the
generator's #340 remedy is scoped, small enough to carry here: `mcp/server.py` is cited by function
or constant name (`` `mcp/server.py`'s `_rendered` ``) — grep survives a rename of the *line*,
never of the name — and a line-number citation of it is the defect this reds on, not a coordinate
this walk tries to resolve. Citations of any other file are out of this check's scope (#122's own).
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONVENTIONS = ROOT / "docs" / "architecture" / "conventions.md"

CITATION_RE = re.compile(r"mcp/server\.py`?:\d+")


def main() -> int:
    """Red, by line, on every `mcp/server.py:<line>` citation `conventions.md` still carries."""
    text = CONVENTIONS.read_text(encoding="utf-8")
    failed = False
    for lineno, line in enumerate(text.splitlines(), start=1):
        for match in CITATION_RE.finditer(line):
            failed = True
            print(
                f"{CONVENTIONS.relative_to(ROOT)}:{lineno}: {match.group()!r} cites mcp/server.py "
                "by line — name the function or constant instead (#122); a line number in a "
                "1900+-line file that reshapes often is stale by the next edit."
            )
    if not failed:
        print(f"{CONVENTIONS.relative_to(ROOT)}: no line-number citation of mcp/server.py")
    return 2 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())

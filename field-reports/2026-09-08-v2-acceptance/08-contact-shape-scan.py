# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Spec §11's contact-shape floor, run over everything the acceptance run wrote.

Committed beside its output because that output is the evidence for one row of the does-NOT-count
table, and a result nobody can re-run is a claim rather than a check. The two patterns are
`tools/check_targets.py`'s own (`EMAIL_RE`, `PHONE_RE`), restated here rather than imported: that
tool walks `ROOT/targets` and this walks five roots, and the point of the scan is the roots.

    uv run --script <this file>            # from the repository root
"""

import pathlib
import re
import sys

EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[A-Za-z]{2,}")
PHONE = re.compile(r"(?:\+\d{1,3}[\s.-]?)?\(?\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}\b")

ROOTS = [
    pathlib.Path("field-reports/2026-09-08-v2-acceptance"),
    pathlib.Path("targets"),
    pathlib.Path("pool"),
    pathlib.Path("judgments.jsonl"),
    pathlib.Path("sourcing.jsonl"),
]


def files(roots):
    """Every readable file under each root, roots that are themselves files included."""
    for root in roots:
        if not root.exists():
            print(f"NOT SCANNED {root}: does not exist")  # never a silent skip
            continue
        yield from sorted(p for p in ([root] if root.is_file() else root.rglob("*")) if p.is_file())


def main() -> int:
    """Print every contact-shaped string found, then the counts. Exit 2 on any hit."""
    hits, scanned = 0, 0
    for path in files(ROOTS):
        scanned += 1
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError) as exc:
            print(f"NOT SCANNED {path}: {exc}")  # counts as a hit: unread is not clean
            hits += 1
            continue
        for label, pattern in (("email", EMAIL), ("phone", PHONE)):
            for match in pattern.finditer(text):
                hits += 1
                line = text[: match.start()].count("\n") + 1
                print(f"{label.upper():5} {path}:{line}: {match.group(0)!r}")
    print(f"scanned {scanned} file(s) under {', '.join(str(r) for r in ROOTS)}")
    print(f"contact-shaped strings found: {hits}")
    return 2 if hits else 0


if __name__ == "__main__":
    sys.exit(main())

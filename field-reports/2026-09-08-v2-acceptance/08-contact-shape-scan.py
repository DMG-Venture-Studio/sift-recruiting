# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Spec §11's contact-shape floor, run over everything the acceptance run wrote.

Committed beside its output because that output is the evidence for one row of the does-NOT-count
table, and a result nobody can re-run is a claim rather than a check.

**The patterns are taken from `tools/check_targets.py`, never copied.** That tool is where this
repository's contact shapes live (`mcp/server.py` states the one-home rule on the line), so a third
pattern added there tightens this scan on its next run instead of leaving it green against a
snapshot of the old two. What IS local is the walk: the tool walks `ROOT/targets` and this walks
five roots, and the roots are the point of the scan. The crossing goes through the same adapter
`planted-agency-diversion/check_planted.py` uses, so both artifacts in this run cross into that
tool through one function.

    uv run --script <this file>            # from the repository root
"""

import importlib.util
import pathlib
import sys

ADAPTER = pathlib.Path(__file__).parent / "planted-agency-diversion" / "check_planted.py"

# Importing the adapter would otherwise drop a `__pycache__` beside it — a write into the tree this
# scan then walks, which the walk reports as unreadable and counts as a hit. `mcp/server.py` turns
# this off process-wide for the same reason and says so; the reason here is narrower but identical
# in kind: a read must not write into what it is reading.
sys.dont_write_bytecode = True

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


def patterns(root: pathlib.Path):
    """`(EMAIL_RE, PHONE_RE)` off `tools/check_targets.py`, through check_planted's adapter."""
    spec = importlib.util.spec_from_file_location("check_planted", ADAPTER)
    adapter = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(adapter)
    checker = adapter.load_checker(root, "EMAIL_RE", "PHONE_RE")
    return (("email", checker.EMAIL_RE), ("phone", checker.PHONE_RE))


def main() -> int:
    """Print every contact-shaped string found, then the counts. Exit 2 on any hit."""
    hits, scanned = 0, 0
    shapes = patterns(pathlib.Path.cwd())
    for path in files(ROOTS):
        scanned += 1
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError) as exc:
            print(f"NOT SCANNED {path}: {exc}")  # counts as a hit: unread is not clean
            hits += 1
            continue
        for label, pattern in shapes:
            for match in pattern.finditer(text):
                hits += 1
                line = text[: match.start()].count("\n") + 1
                print(f"{label.upper():5} {path}:{line}: {match.group(0)!r}")
    print(f"scanned {scanned} file(s) under {', '.join(str(r) for r in ROOTS)}")
    print(f"contact-shaped strings found: {hits}")
    return 2 if hits else 0


if __name__ == "__main__":
    sys.exit(main())

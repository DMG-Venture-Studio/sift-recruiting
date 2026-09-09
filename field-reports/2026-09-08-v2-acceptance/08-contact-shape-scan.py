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
five roots, and the roots are the point of the scan.

**The crossing is this file's own since 2026-09-08 (#117).** It used to go through
`planted-agency-diversion/check_planted.py`, so that the run's two artifacts crossed into the tool
through one function (C14). #117 removed the planted diversion and its checker — a fabricated
company and its target are not something a fresh run should find in the tree — and there is one
artifact left, so the shared adapter had nothing left to share. The contract it crossed is
unchanged and stated below.

    uv run --script <this file>            # from the repository root
"""

import importlib.util
import pathlib
import subprocess
import sys

# Everything below is resolved from THIS FILE, never from the caller's cwd. Both halves matter and
# only fixing one is worse than fixing neither: the checker path resolved from the file while the
# roots stayed relative would make a run from any other directory scan nothing, print
# "contact-shaped strings found: 0", and exit 0 — a green that means the scan did not happen. That
# is the shape of the defect this whole artifact exists to disprove, and it was live in this file
# for the length of one commit (caught by canon-conformance on this change).
ROOT = pathlib.Path(__file__).resolve().parents[2]
CHECKER = ROOT / "tools" / "check_targets.py"
CONTRACT = ("EMAIL_RE", "PHONE_RE")

# Importing the adapter would otherwise drop a `__pycache__` beside it — a write into the tree this
# scan then walks, which the walk reports as unreadable and counts as a hit. `mcp/server.py` turns
# this off process-wide for the same reason and says so; the reason here is narrower but identical
# in kind: a read must not write into what it is reading.
sys.dont_write_bytecode = True

ROOTS = [
    ROOT / "field-reports/2026-09-08-v2-acceptance",
    ROOT / "targets",
    ROOT / "pool",
    ROOT / "judgments.jsonl",
    ROOT / "sourcing.jsonl",
]


def _git(*args: str) -> subprocess.CompletedProcess[bytes]:
    """Run git against ROOT; the caller decides what a non-zero exit means."""
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True)


def files(roots):
    """Every git-TRACKED file under each root, roots that are themselves files included.

    Walks `git ls-files`, never the disk (#110): the old `rglob` walk counted whatever a worktree
    happened to hold on disk — a `*.embeddings.json` cache the gitignore keeps beside `pool/`'s
    tracked records, a stray `__pycache__` — so a clean checkout and a worktree that had already
    run a ranking once printed different totals for the same commit. Every gitignored path this
    walk skips is named, never silently dropped, the same "never a silent skip" rule `main` already
    applies to a root that does not exist.

    A root that is not there is announced rather than skipped, and since #117 that is an ordinary
    state rather than a fault: `targets/` and `pool/` are legitimately empty on a fresh practice.
    What is NOT ordinary is every root being absent at once, which is what a broken path
    resolution looks like — `main` catches that case and refuses.
    """
    for root in roots:
        if not root.exists():
            print(f"NOT SCANNED {root}: does not exist")  # never a silent skip
            continue
        rel = str(root.relative_to(ROOT))
        tracked = _git("ls-files", "-z", "--", rel).stdout.decode()
        yield from sorted(ROOT / p for p in tracked.split("\0") if p)
        ignored = _git("status", "--porcelain", "--ignored", "-z", "--", rel).stdout.decode()
        for entry in ignored.split("\0"):
            if entry.startswith("!! "):
                print(f"SKIPPED (gitignored) {ROOT / entry[3:]}")


def patterns():
    """`(EMAIL_RE, PHONE_RE)` off `tools/check_targets.py`, or refuse by name.

    `importlib` rather than an import statement because that module is a PEP-723 single script at
    a path no package covers. A missing or moved tool refuses here rather than raising a
    `ModuleNotFoundError` out of the loader, which reads as this script being broken; a tool that
    no longer provides the two names refuses too, because a scan that silently fell back to its
    own copy of the patterns is the exact failure this crossing exists to prevent.
    """
    if not CHECKER.is_file():
        raise SystemExit(f"08-contact-shape-scan: no checker at {CHECKER} — run this from the repository root")
    spec = importlib.util.spec_from_file_location("check_targets", CHECKER)
    checker = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(checker)
    except ImportError as exc:  # the tool's own dependencies, not this script's
        raise SystemExit(f"08-contact-shape-scan: {CHECKER} would not import: {exc}") from exc
    missing = [name for name in CONTRACT if not hasattr(checker, name)]
    if missing:
        raise SystemExit(
            f"08-contact-shape-scan: {CHECKER} no longer provides {missing}. Update this caller in "
            f"the same change that renamed them; the contract crossed here is {CONTRACT}."
        )
    return (("email", checker.EMAIL_RE), ("phone", checker.PHONE_RE))


def main() -> int:
    """Print every contact-shaped string found, then the counts. Exit 2 on any hit."""
    hits, scanned = 0, 0
    if not any(root.exists() for root in ROOTS):
        raise SystemExit(
            f"08-contact-shape-scan: none of {[str(r) for r in ROOTS]} exists. A scan of nothing "
            "reports zero hits and exits 0, which is indistinguishable from a clean tree — so it "
            "refuses instead. Is this file still two directories below the repository root?"
        )
    shapes = patterns()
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

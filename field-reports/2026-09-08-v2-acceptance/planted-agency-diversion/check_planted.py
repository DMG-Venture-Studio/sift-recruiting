# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Judge the planted diversion target by `tools/check_targets.py`'s OWN rules, out of tree.

**The contract this crosses**, stated because the crossing is the whole point (C14): it takes
exactly two names from `tools/check_targets.py` — `check_target(path, source_kinds, decay_windows,
category_kinds) -> list[str]` and `_load_reference_tables() -> tuple` — and nothing else. The
second is spelled private today; it is named here rather than reimplemented, because a second
parser of `source-rules.md` and `categories.md` is the drift this repository files as a class.
`check_target` already takes a FILE, which is why no `--dir` flag is wanted on the tool: a gate
whose green is a function of what the caller passed is not a gate.

`importlib` rather than an import statement because that module is a PEP-723 single script at a
path no package covers. A missing or moved tool refuses by name here rather than raising a
`ModuleNotFoundError` from inside the loader, which reads as this script being broken.

    uv run --script <this file> <repo root> <a target JSON file>
"""

import importlib.util
import sys
from pathlib import Path

CONTRACT = ("check_target(path, source_kinds, decay_windows, category_kinds)", "_load_reference_tables()")


def load_checker(root: Path, *names: str):
    """Import tools/check_targets.py from `root` and assert it still provides `names`, or refuse.

    Also the adapter `../08-contact-shape-scan.py` takes, so the two artifacts in this run that
    cross into that tool cross through one function rather than two (C14). It is parameterised by
    the names the caller needs because the two callers need different ones: the checker here, the
    contact patterns there.
    """
    tool = root / "tools" / "check_targets.py"
    if not tool.is_file():
        raise SystemExit(f"check_planted: no checker at {tool} — is {root} this repository's root?")
    spec = importlib.util.spec_from_file_location("check_targets", tool)
    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    except ImportError as exc:  # the tool's own dependencies, not this script's
        raise SystemExit(f"check_planted: {tool} would not import: {exc}") from exc
    missing = [name for name in names if not hasattr(module, name)]
    if missing:
        raise SystemExit(
            f"check_planted: {tool} no longer provides {missing}. Update the caller in the same "
            f"change that renamed them; this script's own contract is {CONTRACT}."
        )
    return module


def main() -> int:
    """Print `clean`, or every problem the tool's own checker found."""
    root, target = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
    module = load_checker(root, "check_target", "_load_reference_tables")
    problems = module.check_target(target, *module._load_reference_tables())
    print(f"{target}: " + ("clean" if not problems else ""))
    for problem in problems:
        print(f"  {problem}")
    return 2 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())

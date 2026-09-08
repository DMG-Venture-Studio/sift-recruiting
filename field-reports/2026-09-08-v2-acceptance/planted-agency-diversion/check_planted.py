# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Run tools/check_targets.py's own checker over the planted diversion target.

The tool walks ROOT/targets by design; the planted target is deliberately NOT there. This imports
its checker unchanged and points it at the one file, so the same rules decide.
"""
import importlib.util, sys
from pathlib import Path

root = Path(sys.argv[1]).resolve()
spec = importlib.util.spec_from_file_location("check_targets", root / "tools" / "check_targets.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

tables = mod._load_reference_tables()
target = Path(sys.argv[2])
problems = mod.check_target(target, *tables)
print(f"{target}: " + ("clean" if not problems else ""))
for p in problems:
    print(f"  {p}")
raise SystemExit(2 if problems else 0)

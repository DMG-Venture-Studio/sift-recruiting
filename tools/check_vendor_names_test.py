# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""`check_vendor_names.py` reds on a vendor name in prose, accepts the allowed identifier forms, and
reads its vendor list off connectors/. Run with `uv run --python 3.13 --script tools/check_vendor_names_test.py`.
"""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_vendor_names as cvn  # noqa: E402 -- sibling script, path set immediately above

FAILURES = 0


def _check(condition: bool, message: str) -> None:
    global FAILURES
    print(("ok   " if condition else "FAIL ") + message)
    FAILURES += 0 if condition else 1


def main() -> int:
    """Prose reds; identifiers, paths, hosts and the ledger value pass; the vendor list is read, not typed."""
    ok_text = (
        "call `acme_people_search` on `connectors/acme.connector.json`, then `connector://acme/notes`; "
        "the host is `api.acme.io`; the ledger source is `acme-people-search`; see "
        "`field-reports/2026-09-07-fly-headless-acme-session.md`; `mount_acme()` is gone.\n"
    )
    _check(cvn.offending_lines(ok_text, "acme") == [], "every allowed form passes")
    bad = "Acme's index does not hold everyone.\nthe Acme row should be pin\n"
    hits = cvn.offending_lines(bad, "acme")
    _check([n for n, _ in hits] == [1, 2], "prose naming the vendor reds by line")
    _check(cvn.offending_lines("`acme_id` beside Acme prose", "acme") != [], "an identifier does not launder prose on the same line")
    _check(cvn.offending_lines("apollo is another vendor", "acme") == [], "another vendor's name is not this vendor's hit")

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp); (root / "connectors").mkdir(); (root / "skills" / "s" / "references").mkdir(parents=True)
        _check(cvn.main(root / "skills", root / "connectors") == 2, "no connector declarations means nothing checked, and that reds")
        (root / "connectors" / "acme.connector.json").write_text("{}")
        _check(cvn.vendors(root / "connectors") == ["acme"], "the vendor list is read off connectors/*.connector.json")
        (root / "skills" / "s" / "SKILL.md").write_text("use `acme_people_search`\n")
        _check(cvn.main(root / "skills", root / "connectors") == 0, "a tree with only allowed forms is green")
        (root / "skills" / "s" / "references" / "r.md").write_text("Acme knows best\n")
        _check(cvn.main(root / "skills", root / "connectors") == 2, "a reference naming the vendor in prose reds")

    print(f"\n{FAILURES} failure(s)" if FAILURES else "\nvendor prose reds, allowed forms pass, vendors are read not typed")
    return 2 if FAILURES else 0


if __name__ == "__main__":
    raise SystemExit(main())

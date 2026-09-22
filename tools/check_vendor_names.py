# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Red on a vendor name in a skill's prose — skills speak in capabilities, bindings name vendors.

§10.4 of the 2026-09-16 directive: a skill body or reference names a capability
(`org.enrich_by_domain`), never a tool or a vendor, and the vendor's own know-how lives beside its
binding as `connectors/<vendor>.notes.md`, served at `connector://<vendor>/notes` and named by
`resolve_bindings` as `vendor_notes` only when that vendor resolves. The vendors are read off
`connectors/*.connector.json` — never a list typed here — and every `skills/**/*.md` is walked.

What stays allowed, each for a stated reason, is `ALLOWED`: the connector's own tool and field
identifiers (`apollo_people_search`, `buyers[].apollo_id`) are contract vocabulary pending a
vocabulary ruling (CLAUDE.md rules 1 and 3 — a rename is a records-and-contract change in one
commit); the declaration path and the note address are the binding side by definition; egress
hostnames are audit facts; `apollo-people-search` is a `sourcing.jsonl` `source` value; and a
cited field report keeps its filename. Anything else that matches a vendor name reds by file and
line. Runs from `tools/relock.py` and standalone:
    uv run --python 3.13 --script tools/check_vendor_names.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS_ROOT = ROOT / "skills"
CONNECTORS = ROOT / "connectors"

# vendor-allow: identifier, path, host and ledger-value forms that legitimately carry the name.
ALLOWED = re.compile(
    r"{v}_[a-z_]+|[a-z_]+_{v}\b|connectors/{v}\.|connector://{v}/|[a-z]+\.{v}\.io|{v}-people-search"
    r"|fly-headless-{v}-session",
    re.I,
)


def vendors(connectors: Path = CONNECTORS) -> list[str]:
    """Every `<vendor>.connector.json` stem under connectors/ — the bindings side names them."""
    return sorted(p.name.removesuffix(".connector.json") for p in connectors.glob("*.connector.json"))


def offending_lines(text: str, vendor: str) -> list[tuple[int, str]]:
    """(line number, line) for every line naming `vendor` outside the allowed forms."""
    allowed = re.compile(ALLOWED.pattern.replace("{v}", re.escape(vendor)), re.I)
    name = re.compile(rf"\b{re.escape(vendor)}\b", re.I)
    hits = []
    for n, line in enumerate(text.splitlines(), 1):
        stripped = allowed.sub("", line)
        if name.search(stripped):
            hits.append((n, line.strip()))
    return hits


def main(skills_root: Path = SKILLS_ROOT, connectors: Path = CONNECTORS) -> int:
    """Walk every skill markdown file; exit 2 on a vendor name outside the allowed forms."""
    names = vendors(connectors)
    if not names:
        print("vendor names: no connectors/*.connector.json to read vendors from — nothing checked")
        return 2
    failed = False
    for f in sorted(skills_root.rglob("*.md")):
        text = f.read_text(encoding="utf-8")
        for vendor in names:
            for n, line in offending_lines(text, vendor):
                print(f"{f.relative_to(skills_root.parent)}:{n}: names {vendor!r} in prose — {line[:100]}")
                failed = True
    if not failed:
        print(f"vendor names: none of {names} appears in skill prose outside the allowed forms")
    return 2 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())

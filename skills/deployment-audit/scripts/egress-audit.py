#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""egress-audit.py -- compare a consumer's own run record against connectors/*.json (#161).

The owner's ruling of 2026-09-14 (#161's two amendment comments) settled the shape: a consuming
agent is never asked to certify its own containment, because in the one case that matters -- the
box reached a host nothing declared -- the witness is the system that just failed. So a consumer
hands over two things instead of a verdict: the rows its own leg made or attempted
(`connectors/run-record.schema.json`), and its platform's own bound egress policy, read back from
the control plane rather than self-reported. This script computes the verdict.

Four groups, every one split by witness (`self` -- the leg's own code made the request and saw the
outcome; `pin` -- the leg called a hosted service's own client at one address and is repeating that
service's declared host):

  1. declared and reached       -- from the rows, for declared hosts a row actually reached
  2. declared and never reached -- declared hosts no row reached
  3. refused by containment     -- rows the leg's own platform blocked before they left the box
  4. bound policy vs. declared  -- the control-plane allowlist beside the declared set; a host
                                    bound but undeclared is this audit's one hard failure (AC-1),
                                    computed here, never taken from a row's own claim

The declared set is never a list typed into this script -- it is derived from connectors/*.json at
run time by walking every `url` / `list_endpoint` / `content_endpoint` value, so the check does not
drift the first time a declaration changes. A row's own `declaration` and `declaration_version`
name what the leg BUILT ITS CALL AGAINST; this script cross-checks that against the connector
file's own current `version` and refuses -- names the row, the file, the version -- rather than
silently mis-reading a stale charter as a wrong host.

Usage:
    egress-audit.py audit --record run-record.json [--connectors-dir connectors] [--json]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[3]
DEFAULT_CONNECTORS_DIR = ROOT / "connectors"
SCHEMA_FILENAME = "run-record.schema.json"

ENDPOINT_KEYS = {"url", "list_endpoint", "content_endpoint"}
REQUIRED_ROW_FIELDS = ("host", "declaration", "declaration_version", "outcome", "refused_by_containment", "witness")
WITNESS_VALUES = {"self", "pin"}


class AuditRefusal(Exception):
    """A missing record, a malformed one, or a stale declaration reference -- named, never a pass."""


def _urls_in(obj: Any):
    """Every URL string sitting under an endpoint-shaped key anywhere under `obj`, recursively.

    Keyed rather than a bare regex scan so a placeholder URL inside prose (boards.declaration.json's
    `attribution.headers.User-Agent` example carries `https://github.com/you/your-repo`) is never
    mistaken for a declared endpoint -- only the field names a real endpoint actually lives under.
    """
    if isinstance(obj, dict):
        for key, value in obj.items():
            if key in ENDPOINT_KEYS and isinstance(value, str) and value.startswith(("http://", "https://")):
                yield value
            else:
                yield from _urls_in(value)
    elif isinstance(obj, list):
        for item in obj:
            yield from _urls_in(item)


def _declaration_files(connectors_dir: Path) -> list[Path]:
    """Every declaration this audit governs -- the schema file names the shape, not a host."""
    return sorted(p for p in connectors_dir.glob("*.json") if p.name != SCHEMA_FILENAME)


def load_declared(connectors_dir: Path) -> tuple[dict[str, list[str]], dict[str, str | None]]:
    """The declared set, derived fresh: host -> declaring file(s); file -> that file's `version`.

    Never a list typed into this script (#161's own done-means) -- the first time a declaration
    changes, the next run reads the change.
    """
    by_host: dict[str, set[str]] = {}
    versions: dict[str, str | None] = {}
    for path in _declaration_files(connectors_dir):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise AuditRefusal(f"{path} is not valid JSON ({exc}) -- fix the declaration before auditing against it") from exc
        relpath = f"{connectors_dir.name}/{path.name}"
        versions[relpath] = data.get("version") if isinstance(data, dict) else None
        for url in _urls_in(data):
            host = urlsplit(url).hostname
            if host:
                by_host.setdefault(host.lower(), set()).add(relpath)
    return {host: sorted(files) for host, files in by_host.items()}, versions


def load_run_record(path: Path) -> dict:
    """Parse and shape-check a run record -- refuses by name rather than passing an unaudited leg."""
    if not path.exists():
        raise AuditRefusal(f"no run record at {path}")
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise AuditRefusal(f"{path} is not valid JSON ({exc})") from exc
    if not isinstance(record, dict) or not isinstance(record.get("rows"), list):
        raise AuditRefusal(f"{path} carries no `rows` list -- a leg that attempted nothing is `rows: []`, never a missing key")

    bound_policy = record.get("bound_policy")
    if not isinstance(bound_policy, dict) or not isinstance(bound_policy.get("hosts"), list) or "read_at" not in bound_policy:
        raise AuditRefusal(
            f"{path} carries no usable `bound_policy` (needs `hosts` and `read_at`, read back from the "
            "leg's own platform control plane) -- a run record narrating only its own rows is exactly "
            "the self-testimony this audit refuses to accept"
        )

    for index, row in enumerate(record["rows"]):
        if not isinstance(row, dict):
            raise AuditRefusal(f"{path}'s row {index} is not an object")
        missing = [field for field in REQUIRED_ROW_FIELDS if field not in row]
        if missing:
            raise AuditRefusal(f"{path}'s row {index} is missing {missing}")
        if row["witness"] not in WITNESS_VALUES:
            raise AuditRefusal(
                f"{path}'s row {index} carries no valid witness mark (got {row['witness']!r}, "
                f"need one of {sorted(WITNESS_VALUES)})"
            )
        if not isinstance(row["refused_by_containment"], bool):
            raise AuditRefusal(
                f"{path}'s row {index}'s `refused_by_containment` must be true or false, "
                f"got {row['refused_by_containment']!r}"
            )
        if row["declaration"] is None and row["declaration_version"] is not None:
            raise AuditRefusal(
                f"{path}'s row {index} has declaration=null but declaration_version="
                f"{row['declaration_version']!r} -- a null declaration must carry a null declaration_version"
            )
    return record


def check_declaration_versions(record: dict, path: Path, file_versions: dict[str, str | None]) -> None:
    """Every row's `declaration_version` must match its named file's own `version`, read fresh.

    This is the stale-charter refusal the owner's ruling calls for: without it, a row built against
    an old declaration reads as a mystery host mismatch instead of as what it is.
    """
    for index, row in enumerate(record["rows"]):
        declaration = row["declaration"]
        if declaration is None:
            continue
        if declaration not in file_versions:
            raise AuditRefusal(f"{path}'s row {index} names declaration {declaration!r}, which is not a connector file this audit found on disk")
        actual = file_versions[declaration]
        if actual != row["declaration_version"]:
            raise AuditRefusal(
                f"{path}'s row {index} names {declaration} at declaration_version "
                f"{row['declaration_version']!r}, but that file's own `version` on disk is {actual!r} -- "
                "this run record was built against a stale declaration; regenerate it against the "
                "current version before auditing again"
            )


def _witness_marks(host: str, rows: list[dict]) -> list[str]:
    return sorted({row["witness"] for row in rows if row["host"].lower() == host})


def _covers(declared: str, host: str) -> bool:
    """Whether one declared host names `host` — exactly, or as a per-tenant template.

    Workday serves every employer from its own `<tenant>.wd<N>.myworkdayjobs.com`, so its
    declaration can only name the shape: each `{placeholder}` stands for one DNS label's worth of
    characters, never a dot, so a template cannot swallow a different domain.
    """
    if "{" not in declared:
        return declared == host
    pattern = "".join(
        "[a-z0-9-]+" if part.startswith("{") else re.escape(part)
        for part in re.split(r"(\{[^}]*\})", declared)
        if part
    )
    return re.fullmatch(pattern, host) is not None


def build_report(record: dict, declared_by_host: dict[str, list[str]]) -> dict:
    """The four groups, each split by witness, plus AC-3's statement and AC-4's blind-spot count."""
    rows = record["rows"]
    declared_hosts = set(declared_by_host)
    bound_hosts = {h.lower() for h in record["bound_policy"]["hosts"]}

    reached_rows = [r for r in rows if not r["refused_by_containment"]]
    refused_rows = [r for r in rows if r["refused_by_containment"]]
    reached_hosts = {r["host"].lower() for r in reached_rows}
    refused_hosts = {r["host"].lower() for r in refused_rows}

    def declared(host: str) -> bool:
        return any(_covers(d, host) for d in declared_hosts)

    def named_by_none(hosts: set[str]) -> list[str]:
        return sorted(d for d in declared_hosts if not any(_covers(d, h) for h in hosts))

    declared_and_reached = sorted(h for h in reached_hosts if declared(h))
    declared_and_never_reached = named_by_none(reached_hosts)
    undeclared_reached = sorted(h for h in reached_hosts if not declared(h))  # AC-3's own condition, informational
    undeclared_in_bound_policy = sorted(h for h in bound_hosts if not declared(h))  # AC-1, the hard failure

    return {
        "declared_and_reached": [
            {"host": h, "witness": _witness_marks(h, reached_rows)} for h in declared_and_reached
        ],
        "declared_and_never_reached": declared_and_never_reached,
        "refused_by_containment": [
            {"host": h, "witness": _witness_marks(h, refused_rows)} for h in sorted(refused_hosts)
        ],
        "bound_policy": {
            "read_at": record["bound_policy"]["read_at"],
            "bound_and_declared": sorted(h for h in bound_hosts if declared(h)),
            "bound_not_declared": undeclared_in_bound_policy,
            "declared_not_bound": named_by_none(bound_hosts),
        },
        "every_reached_host_declared": not undeclared_reached,
        "undeclared_reached": undeclared_reached,
        "witness_counts": {
            "self": sum(1 for r in rows if r["witness"] == "self"),
            "pin": sum(1 for r in rows if r["witness"] == "pin"),
        },
        "fail": bool(undeclared_in_bound_policy),
    }


BLIND_SPOT_NOTE = (
    "This report's own blind spot: {self} row(s) were witnessed directly by the leg's own code "
    "(self); {pin} row(s) were taken on a hosted service's own word because the leg's box made one "
    "call to one address and could not see what that service did next (pin). This practice's own "
    "served surface contributes nothing to the second list -- since #156 and #157 it reaches no "
    "host at all (skills/deployment-audit/references/reachable-hosts.md)."
)


def render_text(report: dict) -> str:
    lines: list[str] = []

    def section(title: str, body: list[str]) -> None:
        lines.append(f"\n{title}")
        if body:
            lines.extend(f"  {line}" for line in body)
        else:
            lines.append("  (none)")

    section(
        f"Declared and reached ({len(report['declared_and_reached'])}):",
        [f"{e['host']} [{', '.join(e['witness'])}]" for e in report["declared_and_reached"]],
    )
    section(
        f"Declared and never reached ({len(report['declared_and_never_reached'])}):",
        report["declared_and_never_reached"],
    )
    section(
        f"Refused by containment, host named ({len(report['refused_by_containment'])}):",
        [f"{e['host']} [{', '.join(e['witness'])}]" for e in report["refused_by_containment"]],
    )

    bp = report["bound_policy"]
    lines.append("\nBound policy vs. declared set (read at {}):".format(bp["read_at"]))
    lines.append(f"  bound and declared: {', '.join(bp['bound_and_declared']) or '(none)'}")
    lines.append(f"  declared but not bound: {', '.join(bp['declared_not_bound']) or '(none)'}")
    if bp["bound_not_declared"]:
        lines.append(f"  bound but NOT declared -- FAIL ({len(bp['bound_not_declared'])}):")
        for host in bp["bound_not_declared"]:
            lines.append(f"    - {host}: bound by the leg's own control plane but no connectors/*.json "
                          f"declaration names it -- a declaration for {host} would have to exist for "
                          "this host to pass")
    else:
        lines.append("  bound but not declared: (none)")

    if report["every_reached_host_declared"]:
        lines.append("\nEvery reached host is declared: yes.")
    else:
        lines.append(
            "\nEvery reached host is declared: no -- reached with no declaration naming it: "
            + ", ".join(report["undeclared_reached"])
        )

    lines.append("\n" + BLIND_SPOT_NOTE.format(**report["witness_counts"]))
    lines.append(
        "\nVerdict: "
        + (
            f"FAIL -- {len(report['bound_policy']['bound_not_declared'])} host(s) bound by the "
            "control plane have no declaration."
            if report["fail"]
            else "PASS -- every host the control plane binds is declared. This is evidence about "
            "the consumer's platform bindings, not a promise about its behaviour."
        )
    )
    return "\n".join(lines)


def cmd_audit(args: argparse.Namespace) -> int:
    connectors_dir = Path(args.connectors_dir)
    record_path = Path(args.record)
    try:
        declared_by_host, file_versions = load_declared(connectors_dir)
        record = load_run_record(record_path)
        check_declaration_versions(record, record_path, file_versions)
    except AuditRefusal as exc:
        print(f"refused: {exc}", file=sys.stderr)
        return 2

    report = build_report(record, declared_by_host)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(render_text(report))
    return 2 if report["fail"] else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    a = sub.add_parser("audit", help="compare a consumer's run record against connectors/*.json")
    a.add_argument("--record", required=True, help="the consumer's run record (connectors/run-record.schema.json shape)")
    a.add_argument("--connectors-dir", default=str(DEFAULT_CONNECTORS_DIR), help="default: this repo's connectors/")
    a.add_argument("--json", action="store_true")
    a.set_defaults(fn=cmd_audit)
    args = parser.parse_args()
    return args.fn(args)


if __name__ == "__main__":
    raise SystemExit(main())

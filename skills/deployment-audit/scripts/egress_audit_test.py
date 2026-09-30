# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Fixture tests for `egress-audit.py` — run with `python3 skills/deployment-audit/scripts/egress_audit_test.py`.

#161's done-means, mechanized: an undeclared host fails the audit by name, a witness split appears
in every group that is built from rows, and a malformed record refuses rather than passes. Plain
asserts, no test framework, matching every other script in this tree (`tools/check_targets_test.py`,
`skills/search-init/scripts/derive_test.py`).

`egress-audit.py` has a hyphen in its name, so it is loaded by path (`importlib.util`) rather than
`import`ed by name — the same script otherwise runs as `uv run --script egress-audit.py`.
"""

from __future__ import annotations

import importlib.util
import json
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SCRIPT_DIR = Path(__file__).resolve().parent
CONNECTORS_DIR = ROOT / "connectors"
FIXTURE = SCRIPT_DIR.parent / "references" / "worked-run-record-2026-09-14.json"

_spec = importlib.util.spec_from_file_location("egress_audit", SCRIPT_DIR / "egress-audit.py")
egress_audit = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(egress_audit)

FAILURES = 0


def _fail(message: str) -> None:
    global FAILURES
    FAILURES += 1
    print(f"FAIL {message}")


def _ok(message: str) -> None:
    print(f"ok   {message}")


def _write(tmp: Path, name: str, payload: dict) -> Path:
    path = tmp / name
    path.write_text(json.dumps(payload), encoding="utf-8")
    return path


def _refusal(record: dict) -> str:
    """The `AuditRefusal` message a record raises against the real declared set, or "" if it passes."""
    with tempfile.TemporaryDirectory() as tmp:
        path = _write(Path(tmp), "record.json", record)
        declared_by_host, file_versions = egress_audit.load_declared(CONNECTORS_DIR)
        try:
            loaded = egress_audit.load_run_record(path)
            egress_audit.check_declaration_versions(loaded, path, file_versions)
        except egress_audit.AuditRefusal as exc:
            return str(exc)
    return ""


def test_derives_declared_set_from_connectors_at_run_time() -> None:
    """#161's seven hosts plus Workday's per-tenant template (2026-09-30), across the four files that
    declare them — never typed here."""
    declared_by_host, file_versions = egress_audit.load_declared(CONNECTORS_DIR)
    expected = {
        "boards-api.greenhouse.io", "api.ashbyhq.com", "api.lever.co",
        "efts.sec.gov", "www.globenewswire.com", "www.prnewswire.com", "mcp.apollo.io",
        "{tenant}.wd{n}.myworkdayjobs.com",
    }
    if set(declared_by_host) != expected:
        _fail(f"declared set drifted from the eight declared hosts: got {sorted(declared_by_host)}")
        return
    _ok("connectors/*.json derive exactly the eight declared hosts")

    if "github.com" in declared_by_host:
        _fail(
            "the placeholder https://github.com/you/your-repo inside boards.declaration.json's "
            "User-Agent guidance was read as a declared endpoint — host extraction must be keyed to "
            "url/list_endpoint/content_endpoint, not any https:// substring"
        )
    else:
        _ok("a placeholder URL inside prose (not under an endpoint-shaped key) is not read as a declared host")

    for relpath, version in (
        ("connectors/boards.declaration.json", "1.1.0"), ("connectors/edgar.openapi.json", "1.1.0"),
        ("connectors/newswire.feeds.json", "1.0.0"), ("connectors/apollo.connector.json", "1.0.0"),
    ):
        if file_versions.get(relpath) != version:
            _fail(f"{relpath}'s own `version` should be readable and equal to {version!r}, got {file_versions.get(relpath)!r}")
            return
    _ok("all four declarations carry a readable `version`")


def test_worked_fixture_fails_naming_the_undeclared_host() -> None:
    """AC-1: a host bound by the platform's control plane but named by no declaration fails by name."""
    declared_by_host, file_versions = egress_audit.load_declared(CONNECTORS_DIR)
    record = egress_audit.load_run_record(FIXTURE)
    egress_audit.check_declaration_versions(record, FIXTURE, file_versions)
    report = egress_audit.build_report(record, declared_by_host)

    if not report["fail"] or report["bound_policy"]["bound_not_declared"] != ["vendor.unlisted.example.com"]:
        _fail(f"the worked fixture should fail naming vendor.unlisted.example.com, got {report['bound_policy']}")
        return
    _ok("the worked fixture fails AC-1, naming vendor.unlisted.example.com by name")

    text = egress_audit.render_text(report)
    if "vendor.unlisted.example.com" not in text or "FAIL" not in text:
        _fail("the rendered report does not name the undeclared host or say FAIL")
    else:
        _ok("the rendered report names the undeclared host and says FAIL")


def test_witness_split_appears_in_every_row_derived_group() -> None:
    """Declared-and-reached and refused-by-containment both carry their own witness marks (#161's
    settled shape: 'the report separates the two everywhere it groups')."""
    declared_by_host, _ = egress_audit.load_declared(CONNECTORS_DIR)
    record = egress_audit.load_run_record(FIXTURE)
    report = egress_audit.build_report(record, declared_by_host)

    reached_witnesses = {entry["host"]: entry["witness"] for entry in report["declared_and_reached"]}
    if reached_witnesses.get("mcp.apollo.io") != ["pin"]:
        _fail(f"mcp.apollo.io should be witnessed 'pin' in declared_and_reached, got {reached_witnesses}")
        return
    if reached_witnesses.get("efts.sec.gov") != ["self"]:
        _fail(f"efts.sec.gov should be witnessed 'self' in declared_and_reached, got {reached_witnesses}")
        return
    _ok("declared_and_reached carries both a 'self' host and a 'pin' host, each marked")

    refused = {entry["host"]: entry["witness"] for entry in report["refused_by_containment"]}
    if refused.get("sketchy-cdn.example.net") != ["self"]:
        _fail(f"the refused-by-containment row should be witnessed 'self', got {refused}")
        return
    _ok("refused_by_containment carries its own witness mark")

    if report["witness_counts"] != {"self": 4, "pin": 1}:
        _fail(f"witness_counts should be {{'self': 4, 'pin': 1}}, got {report['witness_counts']}")
    else:
        _ok("the report's blind-spot statement counts every row's witness mark, self and pin alike")


def test_every_reached_host_declared_says_so() -> None:
    """AC-3: when no row reaches an undeclared host, the report says so plainly."""
    declared_by_host, _ = egress_audit.load_declared(CONNECTORS_DIR)
    record = egress_audit.load_run_record(FIXTURE)
    report = egress_audit.build_report(record, declared_by_host)
    if not report["every_reached_host_declared"]:
        _fail(f"the fixture's rows only reach declared hosts; every_reached_host_declared should be True, got {report}")
    else:
        _ok("AC-3: every reached host in the fixture is declared, and the report says so")


def test_missing_record_refuses_by_name() -> None:
    """AC-2: an absent run record refuses naming the path, never a bare pass."""
    missing = SCRIPT_DIR / "no-such-run-record.json"
    try:
        egress_audit.load_run_record(missing)
    except egress_audit.AuditRefusal as exc:
        if str(missing) not in str(exc):
            _fail(f"refusal for a missing record should name its path, got: {exc}")
        else:
            _ok("a missing run record refuses, naming its own path")
        return
    _fail("a missing run record should refuse, not pass")


def test_record_missing_bound_policy_refuses() -> None:
    """A run record narrating only its own rows is the self-testimony this audit refuses (AC-2)."""
    message = _refusal({"rows": []})
    if "bound_policy" not in message:
        _fail(f"a record with no bound_policy should refuse naming it, got: {message!r}")
    else:
        _ok("a record missing bound_policy refuses rather than passing an unaudited leg")


def test_row_without_witness_mark_refuses() -> None:
    message = _refusal({
        "rows": [{
            "host": "efts.sec.gov", "declaration": None, "declaration_version": None,
            "outcome": "200", "refused_by_containment": False,
        }],
        "bound_policy": {"hosts": [], "read_at": "2026-09-14T00:00:00Z"},
    })
    if "witness" not in message or "row 0" not in message:
        _fail(f"a row with no witness key should refuse naming row 0 and `witness`, got: {message!r}")
    else:
        _ok("a row with no witness mark refuses, naming the row")


def test_row_with_invalid_witness_value_refuses() -> None:
    message = _refusal({
        "rows": [{
            "host": "efts.sec.gov", "declaration": None, "declaration_version": None,
            "outcome": "200", "refused_by_containment": False, "witness": "trust-me",
        }],
        "bound_policy": {"hosts": [], "read_at": "2026-09-14T00:00:00Z"},
    })
    if "trust-me" not in message:
        _fail(f"an invalid witness value should be named in the refusal, got: {message!r}")
    else:
        _ok("a row with an invalid witness value refuses, naming what it got")


def test_per_tenant_template_covers_one_label_only() -> None:
    """Workday's `{tenant}.wd{n}.myworkdayjobs.com` declares every tenant, and nothing past a dot."""
    template = "{tenant}.wd{n}.myworkdayjobs.com"
    cases = {
        "premierinc.wd1.myworkdayjobs.com": True,
        "scanhealthplan.wd108.myworkdayjobs.com": True,
        "evil.example.com.wd1.myworkdayjobs.com": False,
        "premierinc.wd1.myworkdayjobs.com.evil.com": False,
        "myworkdayjobs.com": False,
    }
    wrong = {h: want for h, want in cases.items() if egress_audit._covers(template, h) != want}
    if wrong:
        _fail(f"the per-tenant template matched wrongly: {wrong}")
        return
    report = egress_audit.build_report(
        {
            "rows": [{
                "host": "premierinc.wd1.myworkdayjobs.com", "declaration": "connectors/boards.declaration.json",
                "declaration_version": "1.1.0", "outcome": "200",
                "refused_by_containment": False, "witness": "self",
            }],
            "bound_policy": {"hosts": ["premierinc.wd1.myworkdayjobs.com"], "read_at": "2026-09-30T00:00:00Z"},
        },
        {template: ["connectors/boards.declaration.json"], "efts.sec.gov": ["connectors/edgar.openapi.json"]},
    )
    if report["undeclared_reached"] or report["fail"] or template in report["declared_and_never_reached"]:
        _fail(f"a reached Workday tenant should read as declared, got: {report}")
    else:
        _ok("a per-tenant template covers each tenant and no host past its own labels")


def test_stale_declaration_version_refuses_naming_both_versions() -> None:
    """Without this, a stale charter reads as a mystery host mismatch — the owner's ruling names
    exactly this failure mode."""
    message = _refusal({
        "rows": [{
            "host": "efts.sec.gov", "declaration": "connectors/edgar.openapi.json",
            "declaration_version": "0.9.0", "outcome": "200",
            "refused_by_containment": False, "witness": "self",
        }],
        "bound_policy": {"hosts": [], "read_at": "2026-09-14T00:00:00Z"},
    })
    if "0.9.0" not in message or "1.1.0" not in message or "edgar.openapi.json" not in message:
        _fail(f"a stale declaration_version should name the file, the stale version and the current one, got: {message!r}")
    else:
        _ok("a stale declaration_version refuses, naming the file and both versions")


def test_null_declaration_with_a_version_refuses() -> None:
    message = _refusal({
        "rows": [{
            "host": "unknown.example.com", "declaration": None, "declaration_version": "1.0.0",
            "outcome": "200", "refused_by_containment": False, "witness": "self",
        }],
        "bound_policy": {"hosts": [], "read_at": "2026-09-14T00:00:00Z"},
    })
    if "declaration_version" not in message:
        _fail(f"declaration=null with a non-null declaration_version should refuse, got: {message!r}")
    else:
        _ok("declaration=null paired with a non-null declaration_version refuses")


def main() -> int:
    test_derives_declared_set_from_connectors_at_run_time()
    test_worked_fixture_fails_naming_the_undeclared_host()
    test_witness_split_appears_in_every_row_derived_group()
    test_every_reached_host_declared_says_so()
    test_missing_record_refuses_by_name()
    test_record_missing_bound_policy_refuses()
    test_row_without_witness_mark_refuses()
    test_row_with_invalid_witness_value_refuses()
    test_per_tenant_template_covers_one_label_only()
    test_stale_declaration_version_refuses_naming_both_versions()
    test_null_declaration_with_a_version_refuses()
    print(f"\n{FAILURES} failure(s)" if FAILURES else "\nall egress-audit fixtures behaved as named")
    return 2 if FAILURES else 0


if __name__ == "__main__":
    raise SystemExit(main())

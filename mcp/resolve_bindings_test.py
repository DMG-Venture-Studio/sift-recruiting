# /// script
# requires-python = ">=3.11"
# dependencies = ["fastmcp>=3,<4", "fastembed>=0.4,<1", "numpy>=1.26,<3", "starlette>=0.40,<2"]
# ///
"""`resolve_bindings` against three tool lists — run with `uv run --script mcp/resolve_bindings_test.py`.

Directive §9's own proof (2026-09-16): the attached Apollo connector's REAL names and Tower's
REGISTERED names must both resolve `record-enrichment` and `counterparty-source`; a list carrying
neither returns `unresolved` naming the slot. Fixture A's names and parameter names are read off
the connector's own tool schemas as this session saw them (2026-09-17); fixture B's are the names
`bindings.json` records for Tower, with the parameters the connector declaration documents.
"""

from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
FAILURES = 0


def _ok(msg: str) -> None:
    print(f"  ok   {msg}")


def _fail(msg: str) -> None:
    global FAILURES
    FAILURES += 1
    print(f"  FAIL {msg}")


def _tool(name: str, description: str, *fields: str) -> dict:
    return {"name": name, "description": description,
            "input_schema": {"type": "object", "properties": {f: {"type": "string"} for f in fields}}}


# A — the attached connector's real names and parameter names (schemas read 2026-09-17).
ATTACHED = [
    _tool("mcp__claude_ai_Apollo_io__apollo_organizations_enrich",
          "Use the Organization Enrichment endpoint to enrich data for 1 company. CREDIT COST: Exactly 1 credit if found.",
          "_conversation_ref", "_rationale", "domain"),
    _tool("mcp__claude_ai_Apollo_io__apollo_organizations_lookup",
          "Default free organization discovery tool. Find organization candidates using a fuzzy company name.",
          "_conversation_ref", "q_organization_fuzzy_name", "q_organization_domains_list", "organization_ids",
          "currently_using_any_of_technology_uids", "page", "per_page"),
    _tool("mcp__claude_ai_Apollo_io__apollo_mixed_people_api_search",
          "Searches Apollo's global people database. This endpoint does not return email addresses or phone numbers.",
          "_conversation_ref", "person_titles", "person_seniorities", "q_organization_domains_list",
          "currently_using_any_of_technology_uids", "organization_ids", "page"),
    _tool("mcp__claude_ai_Apollo_io__apollo_organizations_job_postings",
          "Use the Organization Job Postings endpoint to retrieve the current job postings for a company. 1 credit per request.",
          "_conversation_ref", "id", "page", "per_page"),
    _tool("mcp__claude_ai_Apollo_io__apollo_people_match",
          "Use the People Enrichment endpoint to enrich data for 1 person.",
          "domain", "email", "first_name", "last_name", "id", "name", "organization_name", "reveal_personal_emails"),
    _tool("mcp__claude_ai_Apollo_io__apollo_sequences_create", "Create a sequence.", "name"),
    _tool("mcp__claude_ai_Apollo_io__apollo_emailer_campaigns_add_contact_ids", "Add contacts to a sequence.", "emailer_campaign_id", "contact_ids"),
    _tool("mcp__claude_ai_Apollo_io__apollo_emailer_messages_send_now", "Send an email message now.", "emailer_message_id"),
]

# B — Tower's registered names, as bindings.json records them.
TOWER = [
    _tool("apollo_people_search", "Who holds this title at this domain; person ids and employer, never an email.", "person_titles", "q_organization_domains_list"),
    _tool("apollo_people_enrich", "The reveal: email and phone for one person.", "email", "first_name", "last_name", "domain"),
    _tool("apollo_org_lookup", "Resolve a name or domain to an Apollo organization id.", "name", "domain"),
    _tool("apollo_enrich", "Stage, headcount, revenue and funding history for one domain.", "domain"),
    _tool("apollo_organization_job_postings", "One named org's postings.", "id", "page"),
    _tool("apollo_sequence_create", "Create a sequence, inactive.", "name"),
    _tool("apollo_sequence_add_contacts", "Enroll contacts.", "sequence_id", "contact_ids"),
    _tool("apollo_email_send", "One-off email, held for a human.", "to", "subject", "body"),
]

# C — a host with neither: nothing here names, shapes or describes any capability.
NEITHER = [
    _tool("read_file", "Read a file from disk.", "path"),
    _tool("web_search", "Search the web.", "query"),
]

MUST_RESOLVE = {
    "record-enrichment": ("org.enrich_by_domain", "org.resolve_by_name"),
    "counterparty-source": ("person.search_by_title_at_domain", "person.reveal_contact"),
}


def test_both_name_sets_resolve_the_two_slots(srv) -> None:
    for label, tools in (("attached connector", ATTACHED), ("Tower", TOWER)):
        out = srv.resolve_bindings(tools)
        if "refused" in out:
            _fail(f"{label}: refused: {out['refused']}")
            continue
        for slot, caps in MUST_RESOLVE.items():
            for cap in caps:
                answer = out["slots"][slot]["capabilities"][cap]
                if answer["resolved_tool"]:
                    _ok(f"{label}: {slot}/{cap} -> {answer['resolved_tool']} ({answer['confidence']})")
                else:
                    _fail(f"{label}: {slot}/{cap} unresolved: {answer.get('unresolved')} {answer.get('candidates', '')}")
        # the reveal spends and is gated; the enrich spends; the search is free
        rc = out["slots"]["counterparty-source"]["capabilities"]["person.reveal_contact"]
        if rc["spends"] and rc["gated"]:
            _ok(f"{label}: the reveal reads spends=true gated=true")
        else:
            _fail(f"{label}: the reveal should spend and be gated, got {rc}")
        if not out["slots"]["counterparty-source"]["capabilities"]["person.search_by_title_at_domain"]["spends"]:
            _ok(f"{label}: the title search reads free")
        else:
            _fail(f"{label}: the title search should not spend")


def test_the_real_enrich_resolves_at_the_schema_rung(srv) -> None:
    out = srv.resolve_bindings(ATTACHED)
    a = out["slots"]["record-enrichment"]["capabilities"]["org.enrich_by_domain"]
    if a["confidence"] == "schema" and a["resolved_tool"].endswith("apollo_organizations_enrich"):
        _ok("org.enrich_by_domain resolves apollo_organizations_enrich by its `domain` parameter")
    else:
        _fail(f"expected a schema-rung resolution to apollo_organizations_enrich, got {a}")


def test_a_host_with_neither_returns_unresolved_naming_the_slot(srv) -> None:
    out = srv.resolve_bindings(NEITHER)
    if "record-enrichment/org.enrich_by_domain" in out["unresolved"] and "counterparty-source/person.reveal_contact" in out["unresolved"]:
        _ok(f"neither: {len(out['unresolved'])} capabilities unresolved, each named slot/capability")
    else:
        _fail(f"neither: expected named unresolved entries, got {out['unresolved']}")
    rows = [r for r in out["table"] if r["slot"] == "record-enrichment"]
    if rows and all(r["tool"] == "unresolved" for r in rows):
        _ok("the table says `unresolved` in the tool column for record-enrichment")
    else:
        _fail(f"table rows for record-enrichment: {rows}")


def test_notes_to_read_names_the_vendor_note_only_when_it_resolves(srv) -> None:
    """§10.4: the vendor's note is named once a slot it provides resolves, and never otherwise."""
    resolved = srv.resolve_bindings(TOWER)
    if resolved.get("notes_to_read") == ["connector://apollo/notes"]:
        _ok("Tower's names resolve, so notes_to_read names connector://apollo/notes once")
    else:
        _fail(f"expected ['connector://apollo/notes'], got {resolved.get('notes_to_read')}")
    if all(s.get("vendor_notes") == "connector://apollo/notes" for s in resolved["slots"].values()):
        _ok("every slot this vendor provides carries vendor_notes")
    else:
        _fail(f"vendor_notes missing on a slot: {[(k, v.get('vendor_notes')) for k, v in resolved['slots'].items()]}")
    neither = srv.resolve_bindings(NEITHER)
    if neither.get("notes_to_read") == []:
        _ok("a host with neither resolves nothing, so notes_to_read is empty")
    else:
        _fail(f"expected [] for a host with neither, got {neither.get('notes_to_read')}")


def test_ambiguity_is_returned_not_guessed(srv) -> None:
    two = [_tool("vendor_a_organizations_enrich", "enrich an organization", "domain"),
           _tool("vendor_b_organizations_enrich", "enrich an organization", "domain")]
    a = srv.resolve_bindings(two)["slots"]["record-enrichment"]["capabilities"]["org.enrich_by_domain"]
    if a["resolved_tool"] is None and a.get("candidates") == sorted(t["name"] for t in two):
        _ok(f"two equal fits come back as candidates, not a pick: {a['unresolved'][:60]}")
    else:
        _fail(f"expected an ambiguous answer naming both, got {a}")


def test_a_bad_tool_list_is_refused_by_name(srv) -> None:
    for bad in ("not a list", [{"description": "no name"}]):
        out = srv.resolve_bindings(bad)  # type: ignore[arg-type]
        if "refused" in out and "tools" in out["refused"]:
            _ok(f"{type(bad).__name__}: refused naming `tools`")
        else:
            _fail(f"{type(bad).__name__}: expected a refusal naming `tools`, got {out}")


def main() -> int:
    with tempfile.TemporaryDirectory() as tmpdir:
        os.environ["RECRUITING_CORPUS_CACHE_DIR"] = str(Path(tmpdir) / "corpus")
        import server as srv  # noqa: E402 -- deferred: env var above must be set first

        test_both_name_sets_resolve_the_two_slots(srv)
        test_the_real_enrich_resolves_at_the_schema_rung(srv)
        test_a_host_with_neither_returns_unresolved_naming_the_slot(srv)
        test_ambiguity_is_returned_not_guessed(srv)
        test_notes_to_read_names_the_vendor_note_only_when_it_resolves(srv)
        test_a_bad_tool_list_is_refused_by_name(srv)
    print(f"\n{FAILURES} failure(s)" if FAILURES else "\nboth name sets resolve, neither is named, ambiguity is returned")
    return 2 if FAILURES else 0


if __name__ == "__main__":
    raise SystemExit(main())

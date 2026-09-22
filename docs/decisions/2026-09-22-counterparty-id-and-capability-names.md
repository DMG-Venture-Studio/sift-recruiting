# `buyers[].counterparty_id`, and capability ids in skill prose

**Date:** 2026-09-22 (operator's ruling on the recommendation; CLAUDE.md rule 1 — vocabulary,
records and checker in one commit)

**Why:** §10.4 leaves skills speaking in capabilities and bindings naming vendors. The last vendor
names in skill prose were identifiers: the target contract's `buyers[].apollo_id` and the
connector's tool names (`apollo_people_enrich` and six more). Both are the wrong layer — the id is
whatever the `counterparty-source` binding returned, and a practice bound to another counterparty
source would carry that vendor's id in the same field.

## The rule

- `buyers[].counterparty_id` replaces `buyers[].apollo_id` in `target-contract.md`,
  `tools/check_targets.py` (`BUYER_KEYS`, the #131 refusal), `mcp/state_contract.json` and every
  skill. No target on file carried the field on this date, so no record moved.
- Skill prose names capabilities, never tool names: `person.search_by_title_at_domain`,
  `person.reveal_contact`, `org.resolve_by_name`, `org.enrich_by_domain`,
  `outreach.sequence_create`, `outreach.sequence_add_contacts`, `outreach.email_send`
  (`bindings.capabilities.json`). Tool names live in `bindings.json` and `connectors/apollo.notes.md`.
- The `sourcing.jsonl` `source` value for the second rung is `people-search`, not
  `apollo-people-search`; the ledger held no such row and the coverage example asset moved with it.
- `tools/check_vendor_names.py` no longer allows identifier forms; it allows the declaration path,
  the note address, egress hostnames, one cited field-report filename and the retired
  `mount_apollo()` in the served contract's changelog.

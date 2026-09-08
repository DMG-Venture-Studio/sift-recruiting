# The input contract is load-bearing

Every JD enters the pool as one JSON file conforming to `jd-input-contract.md`. The
contract exists because the *narrative* fields (title, mandate, context) feed the embedding while
the *structured* fields (company type, stage, sector, remote posture) feed preference annotation —
a JD with a rich narrative and empty structured fields will rank on similarity but can never be
checked against what the candidate asked for. Never invent field values the source material does
not support — leave them null and say so.

**`narrative` is derived, not authored.** Both record classes are ranked on one field name, and a
role's is `"<title>. <mandate> <context>"`. Rewrite it whenever you edit any of those three. The
MCP server's `validate_record` catches a `narrative` out of step with its own sources; nothing
else does.

**`contract.json` is what turns a preference into a mark.** It declares the dimensions compared on
every ranked row — the field, the kind (`equality`, `membership`, `gate`, `ordinal_within`), the
weight the mark carries into the ledger, and any query-relative override. A candidate states the
same values flat on their own profile (`sector`, `remote_posture`), because a ranking reads the
wanted value at `query[field]`; `preferences[]` stays the elicitation record — the candidate's own
words, weight and kind — and the two must agree (dmg-sift #472).

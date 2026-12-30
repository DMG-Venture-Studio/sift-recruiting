# Building the buyer list

For each buyer-bearing target, resolve the firm and ask who holds the deciding title there. **Never
a name lifted from the event that seeded the target** — the round or the deal names the firm, never
the person (ruled 2026-09-09, #131); the person always comes from the lookup below, the same
mechanism the enrichment connector's note (the `vendor_notes` address `resolve_bindings` returns) states for a card's person cell, scoped
here by `buyer-classes.md`'s title set rather than by seat category.

**No tool fills `counterparty-source`?** Report the firm and the deciding titles as a research task and
write no `buyers` row: a row needs a `counterparty_id`, and only the lookup supplies one.

1. **Resolve the firm's domain.** From the release itself first — it is free and it is the surface
   the event already cites. `org.resolve_by_name` and `org.enrich_by_domain` are not in the consumer's part
   today, so when the release does not yield a domain, resolving one is a research task, not an
   the connector call — say so rather than guessing.
2. **Search by title at that domain**, `counterparty-source`, 0 credits. The title set per class is
   `buyer-classes.md` — read it there, do not improvise titles at the keyboard.
3. **Widen by seniority when the title pass is thin.** A title pass at a small firm returns one or
   two people; the same domain by seniority returns the bench. Both are the same free endpoint. Say
   which pass produced each row.

**Read what comes back honestly.** The free surface returns `first_name`, a masked
`last_name_obfuscated`, `title`, an `id`, and **availability flags** — `has_email`, `has_direct_phone`.
Those flags say a reveal *could* return a value. **They are not values and they are not permission**:
nothing here has an email or a phone, and this connector cannot get one.

**A firm with no hit is a finding, not a blank.** Say the firm, the titles tried, and the domain — a
sponsor whose talent lead is not in the connector's index still exists, and that is a research task, not
an absence of a buyer.

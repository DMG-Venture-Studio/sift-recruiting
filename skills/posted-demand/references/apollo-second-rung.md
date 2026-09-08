# The second rung — Apollo people-search, zero credits

`vendor_people_search` finds employers **currently posting** a swept title even when the sweep has
no board slug for them yet — a different failure mode than the first rung, which needs a slug to
start from. Filter on `q_organization_job_titles` (the profile's `search_plan.posted_demand.titles`)
and `organization_job_posted_at_range` (a recent window — days, not months, since a stale posted-at
range returns employers who are no longer hiring). It is the same endpoint `counterparty-source`
uses for "who holds this title at this domain" — here it is asked "which employers are posting this
title" instead, and it costs nothing either way.

**This rung only ever names an employer — it never itself becomes a pool record.** Every company it
surfaces goes through the same board-slug hunt and ATS re-verification as any other lead: find the
employer's own board, call the board API, and only a record that survives that call (or is honestly
marked HTML-only per the honesty rules) reaches formatting. A `vendor_people_search` hit with no
discoverable employer board is exactly the `poster: agency` or unidentifiable-employer case
(`poster-and-agency-diversion.md`) — it is evidence a title is being hired for, not evidence of who
to pool.

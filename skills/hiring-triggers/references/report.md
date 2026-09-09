# After the run — the report

Say all of it, in this order:

1. **What was read**: which feeds and queries, which windows — and `refused_feeds` and
   `empty_feeds` by name. A run that read six of nine feeds is a six-feed run.
2. **Events by kind**, including the `unclassified` share.
3. **Items dropped, each with its reason**, and every `unruled` source × kind, so
   `source-rules.md` gains a row or an explicit decision not to have one.
4. **Targets written and targets updated**, separately — an update is the motion working, not a
   quiet run.
5. **Targets with `confirmed_by: null`**, named. These are the research queue.
6. **Boards hunted, found and not found.**
7. **Credits spent**, stated against what was declared.
8. **Append the sourcing ledger**: one `sourcing.jsonl` row per feed `newswire_fetch` read this
   run, exactly nine keys — `sweep` (this run's own ISO timestamp, the same value on every row of
   the run), `motion: "hiring-triggers"`, `source` (the feed id), `query` (the feed's declared
   `kind` — this row is about the feed's own claim, not a search string), `returned` (events this
   run whose `sources` include the feed), `new_to_pool` (targets written from that feed's events
   this run), `dead_on_verify` (events from that feed that failed confirmation in Step 3),
   `excluded` (events from that feed dropped by reading — point 3 above already named each one and
   its reason; this row carries the count, never the reason), `scope` (the one candidate id this row
   belongs to, or `[]` for an unscoped sweep, stated as such). **A run scoped to more than one
   candidate writes one row per candidate per feed, not one shared row** — each stating only that
   candidate's own counts off that feed's events (their own `kinds`/`sectors`, step 0), never the
   whole feed's counts credited to every candidate the run served (`../../posted-demand/references/
   sourcing-jsonl.md`, #105). Shape, from 2026-09-07's count on `globenewswire/financing`, run for
   one candidate:
   ```json
   {"sweep": "2026-09-07T09:00Z", "motion": "hiring-triggers", "source": "globenewswire/financing",
    "query": "growth_round", "returned": 19, "new_to_pool": 11, "dead_on_verify": 0, "excluded": 4,
    "scope": ["priya-backend-ic"]}
   ```
   Append it the way `../../posted-demand/references/agency-domains.md` appends its own rows: through
   `coverage.py record --ledger sourcing.jsonl --motion hiring-triggers --source <feed id> --query
   <declared kind> --returned <n> --new-to-pool <n> --dead-on-verify <n> --excluded <n> --scope
   <candidate id>` once #25 renders that verb, and by hand until then — one call per candidate the
   run served, one line each, sorted keys, never a tenth key or a renamed one of these nine.

Then `so-what` takes the confirmed targets and the bench, and `coverage` reads whether the window
turned up what this practice expected — including, per feed, the share this step's own `excluded`
count kept out (`../../coverage/SKILL.md`).

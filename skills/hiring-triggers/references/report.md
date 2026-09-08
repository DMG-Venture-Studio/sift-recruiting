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
   its reason; this row carries the count, never the reason), `scope` (the candidate ids the run
   was for, or `[]` for an unscoped sweep, stated as such). Shape, from 2026-09-07's count on
   `globenewswire/financing`:
   ```json
   {"sweep": "2026-09-07T09:00Z", "motion": "hiring-triggers", "source": "globenewswire/financing",
    "query": "growth_round", "returned": 19, "new_to_pool": 11, "dead_on_verify": 0, "excluded": 4,
    "scope": []}
   ```
   Append it the way `../../posted-demand/references/agency-domains.md` appends its own rows: through
   `coverage.py record --ledger sourcing.jsonl --motion hiring-triggers --source <feed id> --query
   <declared kind> --returned <n> --new-to-pool <n> --dead-on-verify <n> --excluded <n> --scope
   <candidate id>` once #25 renders that verb, and by hand until then — one line, sorted keys,
   never a tenth key or a renamed one of these nine.

Then `so-what` takes the confirmed targets and the bench, and `coverage` reads whether the window
turned up what this practice expected — including, per feed, the share this step's own `excluded`
count kept out (`../../coverage/SKILL.md`).

# Step 4 — the ledger

**Every reveal, draft and float is one row in `judgments.jsonl`, through
`../../recruiting-support/scripts/record.py`, the day it happens.** Never by hand, never later from
memory.

```
uv run --script skills/recruiting-support/scripts/record.py record \
  --ledger judgments.jsonl --candidate <profile id> --role <role side, below> \
  --judgment floated --unlisted --note "<act>: <what happened, and what did not>"
```

- **`--unlisted` is the honest state for a target-side pair**, and spec §4.7 calls for `--unlisted`-*style*
  honesty here: there is no role record to rank against, so the machine has **no** opinion, and the row
  records that rather than implying one.
- **The role side, read off the target — never re-derived.** Posting-led:
  `postings_seen[].pool_id` once the posting has graduated, and while it is still `null`, the
  board's own `postings_seen[].posting_id` with the note saying the pool id is not knowable yet.
  **Do not derive a pool id from the slug rule**: applying it is `posted-demand`'s job, a second
  unchecked implementation produces a join key that silently never joins, and `pool_id` is the
  field the contract declares for exactly this. Buyer-led: the target id, because the pair judged
  is (candidate, target) and there is no seat at that company.
- **`float.py float` is the practice's existing packager and it does not compose here.** It requires
  `--roles` and `--ranking`, and a target-side pair has neither — there is no pool record and
  nothing ranked it. That is why this motion records through `record.py` directly, which is the
  same write path `float.py` itself uses.
- **The note opens with the act** — `draft:`, `sequence_draft:`, `sequence:` (for
  `sequence_create_and_run`), `send:` (for `send_via_email_cc`), `reveal:`, `float:` — and a
  `reveal:` note carries the estimated and the actual cost. `record.py`'s judgment vocabulary is
  closed at four words and none of them names an act, so the note is what tells them apart.
- **A `reveal:` row is also how the session's cap is counted.** `practice.json`'s
  `reveal.per_session_cap` bounds `reveal:` rows written this session; count them before the next
  reveal and refuse by name at the cap, per `references/the-tier.md`.
- **A row is written for what happened, not for what the tier could have done.** A run that drafted
  and sent nothing writes a `draft:` row and no others, and the absence of a `reveal:` row is the
  proof that nothing was revealed.
- **A pool-record pair records like a role-side pair.** With `--pool` (#74) the role in the row is the pool record's id and the machine side comes from the ranking that produced it; nothing about the row's shape changes for that branch.

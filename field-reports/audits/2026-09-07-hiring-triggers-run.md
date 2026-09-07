# Hiring-triggers run evidence — 2026-09-07

PR #42's body carried this inline ("In one example — live, 2026-09-07"). `newswire_fetch` reads a
rolling window of ~20 items per feed, so the run behind these counts is gone from the capture
surface within days — unrecoverable by construction, the same shape #33 gave a durable home to for
the paid-key evidence (`2026-09-07-vendor-credit-cost.md`, cited rather than restated). This is
documentation, not a merge gate — nothing fails a build on this folder's contents.

## Feeds and counts

Nine feeds read. `refused_feeds` empty, `empty_feeds` empty. 173 events: `growth_round` 56,
`new_ceo` 19, `exec_departure` 19, `unclassified` 79. 3 deduplicated, 0 withheld, 0 `unruled`.

## The four named drops

All from `globenewswire/financing` (19 items returned that day, every one classified
`growth_round` by the feed's declared kind rather than by item content):

1. A Nasdaq inducement-grant notice.
2. A second Nasdaq inducement-grant notice.
3. A distribution agreement.
4. A mining company paying BLM claim fees.

None is a financing event. A feed's declared kind is a claim about the feed, not the item — the
drop rate itself is not aggregated anywhere in the system, so this record is the only durable
trace of these four.

## Merge transcript (AC-3, Netcapital)

Two distinct 8-K Item 5.02 resignations — Cecilia Lenk (2026-08-19) and Avi Liss (2026-08-27),
separate accessions, different people, different seats — merged into one file:

```
STATE A written: 1 event, decays 2027-02-15, retrieved 2026-08-25
files in targets/ before the second run: 1
UPDATED targets/netcapital.json: events 2, decays 2027-02-23, retrieved 2026-09-07
files in targets/ after: 1 -> netcapital.json
merged result identical to the committed record: True
```

One file before, one file after; `decays` moved 2027-02-15 → 2027-02-23 because the later event's
window wins.

## Reader

Measured live by the hiring-triggers lane, 2026-09-07 (PR #42); carried into this durable record,
unchanged, by #47.

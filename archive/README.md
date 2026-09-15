# `archive/` — postings that have closed, and the day each one stopped answering

`verify.py verify --pool pool/ --archive archive/` writes here. A record whose board no longer
answers for it is copied here with two fields added — `closure_evidence` (what was actually read,
and where) and `closure_date` — and only then removed from `pool/`. Write-then-unlink, in that
order, so a failed write never loses the record.

**This directory is what makes churn measurable.** `verify.py` reads the dated closures here to
suggest a verify cadence from the practice's own measured median time-to-close, instead of falling
back to a guess. That is the only reason to keep a dead posting: the closure *dates* are the
measurement, and the record beside each one is what makes the date checkable.

**A closed record is the only copy that will ever exist.** The closing-day rule in
`../skills/recruiting-support/references/jd-input-contract.md` is exact about this: while a posting
is live, its own words are the board's copy and this record is a dated cache of them; the day the
board stops answering, every cached field stops being re-fetchable and this becomes the record. No
field moves and no key is renamed on closing day — the Owned/Cached table already says which fields
were never re-fetchable — and `retrieved` records the day the last copy was taken.

## What is here now

Four closures dated 2026-08-28, found by the field run that seeded this directory, and two dated
2026-09-15, found by the migration of that run's pool onto the v2 record contract
(`pointclickcare--svp-gm-acute-payer`, absent from Lever; `unlearn--vp-product`, absent from Ashby).

**Read the current measured cadence with care.** Four of the six closures carry a `closure_date`
equal to their own `retrieved` date, because the 2026-08-28 run captured and buried them in the
same session. That makes the measured median time-to-close 0 days and the suggested cadence 1 day,
which is a true statement about six rows and a misleading one about the market. The number becomes
meaningful once closures are found by a `verify` run that post-dates the capture — the two from
2026-09-15 are the first of that kind.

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

Seven closures. Four dated 2026-08-28, found by the field run that seeded this directory. Two
dated 2026-09-15, found while migrating that run's pool onto the v2 record contract
(`pointclickcare--svp-gm-acute-payer`, absent from Lever; `unlearn--vp-product`, absent from Ashby).

And one that is different in kind: `clover-health--head-of-engineering-data-platform`, found the
same day by a `verify` run over a pool that was already live — the board answered with 65 other
openings and simply no longer carried posting 7983258. **This is the first closure this practice
caught by watching rather than by importing**, which is the whole behaviour the directory exists to
support.

**Why that distinction is the evidence, and not the tidier number beside it.** The same day's fetch
fix took a verify run from 14 open / 4 unverifiable to 18 / 0, which proves only that the checker
can now *reach* a board it previously got a 403 from. This closure proves something strictly
stronger: that the watch catches a **transition** — a posting that was open when the day started
and was gone hours later, distinguished from 65 siblings that were not, by a board that answered
normally throughout. A liveness check that runs and a liveness check that works are different
claims, and only the second one is worth keeping a pool for. It is also the record whose board-stated `first_seen` of 2026-06-04 independently
confirmed the migration's method that morning, so it went from evidence to archive inside a day —
a fair illustration of why `retrieved` dates every cached field.

**Read the current measured cadence with care.** Four of the seven closures carry a
`closure_date` equal to their own `retrieved` date, because the 2026-08-28 run captured and buried
them in the same session. That drags the measured median time-to-close to 0 days and the suggested
cadence to 1 day — a true statement about seven rows and a misleading one about the market, since
the median is still being set by the four same-day rows. The number becomes meaningful as closures
accumulate that were found by `verify` runs post-dating their capture; there are three of those
now, and the Clover one above is the first found by watching a live pool rather than by importing
an old one.

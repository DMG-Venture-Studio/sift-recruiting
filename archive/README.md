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

---

**Addendum, 2026-09-16.** The paragraph above ("Read the current measured cadence with care") was
right about the defect and is now out of date about the remedy: `verify.py` no longer counts
imported closures at all, so the reader no longer has to hold the caveat in their head.

A closure whose `closure_date` equals its own `retrieved` date was never watched closing — the
practice met a posting that was already dead and recorded both facts in one breath. `measured_churn`
now excludes those from the sample, names the excluded ids, and applies `MIN_CHURN_SAMPLE` to the
observed count alone. What the same command prints today:

```
measured churn: 4 observed closure(s), 4 imported and excluded; large enough to trust as a rate.
suggested verify cadence: 9 day(s) — half the measured median time-to-close
                          (18.0 day(s) over 4 observed closure(s))
```

Against the "1 day, large enough to trust as a rate" this directory used to produce. Nothing about
the archive changed; the eight records are the same eight. Only the arithmetic stopped treating an
import as an observation.

**The count in "What is here now" has moved on too: eight closures, not seven.**
`9amhealth--vp-data` closed on 2026-09-16 — and it is the row the ranking had placed **first**,
which is the sharpest possible argument for checking liveness before reading an ordering. The
observed four are now `9amhealth--vp-data`, `clover-health--head-of-engineering-data-platform`,
`pointclickcare--svp-gm-acute-payer` and `unlearn--vp-product`; the imported four are the
2026-08-28 cohort (`abridge`, `candid-health`, `komodo-health`, `overjet`).

**And the sharper finding this directory produced, 2026-09-16.** Asked what these eight closed
postings serve at their own URLs *today*, seven answered HTTP 200 and three served the complete,
unmodified advert — `abridge--head-of-data-science` still returns 66 KB titled "Head of Data
Science @ Abridge". None of the eight carries any closure wording anywhere on the page.

That is the argument for why liveness is settled by a board's listing API and never by fetching
the posting URL, and it is exactly what every `closure_evidence` field here already says: "absent
from Abridge's Ashby posting-api board", not "the page returned 404". A posting page is a static
document that outlives the role it advertises. `verify.py`'s floor no longer fetches one.

Three of the four observed closures share an 18–19 day time-to-close and one is 4 days, which is
what a median of 18.0 is describing. Four rows is over `MIN_CHURN_SAMPLE` and still a small number:
the cadence is now derived from something real, not that it is precise.

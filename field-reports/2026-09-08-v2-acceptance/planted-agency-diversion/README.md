# The planted agency posting — said out loud before anything else

**Nothing in this directory is real.** The employer, the agency, the domains, the posting and the
target below are synthetic, written by the §11 acceptance run on 2026-09-08 so that
`posted-demand`'s agency branch could be exercised end to end. §11's own condition 4 permits it —
*"diverts at least one agency posting (plant one if the week has none)"* — and the honesty price of
that permission is this paragraph and the `planted: true` key on both files.

**The week had none, and the reason is worth recording.** The only postings this run could reach
are the three boards `posted-demand` swept (`greenhouse/betterhelpcom`, `greenhouse/hiddenlayer`,
and BrightPlan's self-hosted careers page). A posting read through an employer's own board API is
`poster: employer` **by construction** — so the agency branch is unreachable from rung 1 by
definition, and the rung that would have found an agency-placed posting (`vendor_people_search`,
rung 2) is not available to this repository (the owner's ruling of 2026-09-08 moved Apollo to the
consuming agent's toolset). A planted posting is therefore the only way this branch runs today,
and that is itself the finding.

**Why it is here and not in `targets/`.** A planted event must not enter the practice's real target
store: `targets/` is read by `so-what`, by `tools/check_targets.py` and by the next lane, and a
synthetic company in it is indistinguishable from a captured one three weeks later. So the
diversion writes to `planted-target/` **inside this directory**, against the same contract, and the
real store is untouched. The directory is deliberately **not** named `targets/`: `check_targets.py`
bounds itself by path (`TARGETS = ROOT / "targets"`), so a second directory of that name would make
trust a property of the path prefix and nothing would red if a record moved between the two.

## What was planted

`planted-posting.json` — one posting as a sweep would have found it at rung 5 (web research), on a
host that is not one of the four ATS the practice trusts.

## What the sweep did with it

1. **Classified `poster`.** Three tells fired, and `references/agency-domains.md`'s platform
   paragraph names the first: the host is a Bullhorn tenant (an ATS sold to staffing firms, not to
   employers); the description says *"our client"*; and the `company` field names the staffing firm
   rather than the employer. `poster: agency`.
2. **Kept it out of `pool/`.** `poster: agency` never enters the pool — the JD input contract's
   rule, applied.
3. **Identified the employer from the description** — the posting names it, so this is the
   divertible case rather than the dropped one.
4. **Wrote it as an `agency_posting` event** onto that employer's target, per the `posted-demand`
   row of `../../../skills/hiring-triggers/references/source-rules.md`: entity is the employer;
   `implied_seats` read off the posting itself and not off the row; no confirmation move needed
   because the posting *is* the evidence; `decays` is the posting's own stated closing date.
5. **Counted it.** One `excluded` on that query's `sourcing.jsonl` row — the real ledger row at the
   repository root, `source: planted-fixture`, so a reading can never mistake it for a live source.

`tools/check_targets.py` was run against `planted-target/`'s record and reports it clean; the command
and its output are in `../04-posted-demand.md`.

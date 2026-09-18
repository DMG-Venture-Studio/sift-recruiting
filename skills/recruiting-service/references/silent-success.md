# The calls that succeed and produce nothing

> **Retired surface, kept as an audit record (2026-09-17).** `make_judgment`, `record.py`,
> `float.py`, `gaps.py` and `train.py` no longer exist in this practice: the judgment ledger was
> retired, because a rank is inferred from the candidate's stated facets and never learns from what
> happened to earlier rows. Sections 1–3 below describe how a judgment row could succeed silently
> while that surface existed. The lesson — a call that succeeds and produces nothing any reader
> can use is the failure to look for — outlives the surface, which is why this file stays.


A refusal is easy to handle: it names itself. These are the opposite — a valid response, a real
row, and nothing downstream will ever read it. Each one below is a **noop with a success receipt**:
the same shape as a program whose import was never wired, which runs, returns, and quietly does
none of the work.

All three were found in one production audit on 2026-09-04. None of them is a defect in a tool.
Each is a caller reaching a write surface without the thing that gives the write meaning.

---

## 1. A judgment with no machine side is a row every reader excludes

**Read this section as history with a live lesson.** The served tool it describes,
`record_judgment(unlisted=True)`, **no longer exists** — #61 replaced `record_judgment` with
`make_judgment`, which takes no `unlisted` and cannot produce a row without a machine side (the
machine's side comes out of the ranking trace, so a pair in a trace always has one and a pair
outside one is refused). The failure below is therefore unreachable from this service as of
2026-09-07. It is kept because the shape is still live one door over: `record.py --unlisted` at the
CLI writes exactly this row, deliberately, when a human chooses it — and the reasons it produces
nothing are unchanged.

**What happened (2026-09-04, on the deployed service).** The `unlisted` path went straight to
`record.py --unlisted` and **never looked the candidate up in the bench directory** — the id was
not checked, because the flag's whole meaning is "this pair is outside the corpora." The row landed
with `machine: null` and came back as JSON.

**Why it produces nothing.** From `record.py`'s own docstring:

> A pair that is in neither corpus is recorded with `--unlisted`: the human's side only, machine
> null, and the row says so. **Without that flag a row with no machine side is refused by the same
> guard `gaps.py` and `train.py` apply on the read side.**

So the flag does not merely skip a check — it marks the row as one the analysis tools are *designed
to exclude*. `gaps_report()` will not count it. `train.py` will not learn from it. It is a line in a
file and nothing more.

**The live instance.** Three rows, written 2026-09-04 01:42, all
`{"candidate": "dana-okonkwo-reyes-001", "judgment": "floated", "machine": null, "unlisted": true}`.
Three successful calls; zero rows any reader will join.

**Status: closed twice over.** sift-recruiting#8 first made the served `record_judgment` resolve
**both** ids on every path — the rule being *`unlisted` lifts the machine-snapshot requirement,
never the reference check* — and #61 then removed the tool entirely: `make_judgment` hands both
directories to `record.py` on every call, so the reference check is the CLI's own, and there is no
flag to lift anything. The same rule is filed factory-side as dmg-sift#512 so it survives the
wave-5 server rebuild.

**When `unlisted` is right.** When the pair genuinely is outside both corpora — an off-corpus
referral, a role you heard about that is not in the pool — and you *intend* a human-side-only
record. That is a real and honest use. It is the default-by-accident that is wrong.

**What to do instead: admit, then float — never float first and admit later.** Put the candidate
in the bench and the role in the pool, *then* rank and judge: `make_judgment` reads the machine's
side out of the ranking's own trace, so the row carries score, rank, tier, pool size, model and
marks **as the human saw them**, and `ranked_at` says when that ranking ran. If
you cannot write those files (see §3 of the tool contract), **say so and stop** — do not reach for
`unlisted` to make the call succeed. The reverse order produces a dangling row now and a
reconciliation problem forever.

The served surface is deliberately narrower than the `record.py` CLI here, and it is not an
inconsistency: that module can write an off-corpus row because a human is standing behind it. A
network caller holding a shared bearer has no identity, so it does not get to put unjoinable rows
into a live shared corpus.

---

## 2. There is no way to create a candidate profile through this service

**What happens.** Nothing. That is the point. Not one served tool writes a bench profile (count
them live with `tools/list`; the count has drifted before). `validate_record` checks a *role* record and writes nothing at all.

**Why it produces the failure it does.** A caller who has just learned about a candidate — from an
email, a conversation, a résumé it cannot attach — has exactly one free-text field on the whole
surface that reaches a row at all: `make_judgment`'s `note` (`record_judgment`'s, in the live
instance below). So that is where the candidate goes. In the live
instance, an entire professional history, a target-role definition, revenue bands and geography
preferences were written into three judgment notes, because the caller had no other door.

**The note is not a home for candidate facts.** A note is commentary on **one decision about one
pair**. It is unbounded free text, so it accepts anything and warns about nothing. Nothing indexes
it, nothing ranks on it, and no profile is ever built from it. Content put there is written down
and simultaneously lost.

**What to do instead.** Candidate facts belong in a bench profile
(`../../recruiting-support/references/candidate-profile-contract.md`) — `narrative` for the prose the
embedding actually reads, `preferences` for the structured wants, `elicitation_notes` for their own
words. If you cannot write files, **emit the profile JSON in your response and tell the operator it
needs to land in the bench directory.** An un-saved profile handed back visibly is worth more than a
saved judgment note that nothing reads.

**If the source material is thin, say which part is thin.** A candidate described in prose with no
résumé on file is a real state; write the profile, and record in `elicitation_notes` that it was
derived from a description rather than from a résumé or an elicitation. A profile that hides its
provenance ranks exactly as confidently as one that earned it.

---

## 3. The elicitation gate cannot be reached from here

**What happens.** `float.py` — the intended path for floating a candidate at a role — refuses a
candidate whose profile does not state an elicitation:

> A candidate whose own record states no elicitation (or states one reading "unelicited") refuses
> floating outright: "run the elicitation playbook first, or record with `--unelicited`".

**Why it produces nothing.** `record.py` has **no elicitation gate at all** (grep it: zero hits).
`make_judgment` shapes its row with `record.py`, not `float.py`. **There is no float tool on this
service.**

So the guard exists, it is well written, and this surface cannot call it. A judgment recorded
through this service has never passed it — not because it was overridden, but because the guarded
path is not wired to the door you came in through. This is the clearest instance of the pattern:
the check is real, the call succeeds, and the two never meet.

**Filed as dmg-sift#513** — a served float verb, or an elicitation check on the served judgment
path. It is the signature shape: a guard that lives only in a CLI script, on a surface whose
consumers cannot run CLI scripts, is a guard that does not exist for them.

**What to do instead.** Read `elicitation_status` off the profile yourself before recording, and say
what you found. `"elicited"` means the playbook was actually run. Anything else — including absent —
means it was not, and a float on that candidate is a judgment nobody's stated preferences back.

---

## The general rule

**A required input that is absent somewhere else in the system is a warning, not a shrug.** If the
material for a claim exists only in a field that no reader consumes, the write succeeded and the
work did not. Before any write through this service, ask: *which reader will join this row, and does
the thing it joins on exist yet?* If you cannot name the reader, you are about to noop.

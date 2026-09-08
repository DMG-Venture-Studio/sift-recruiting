# The six framing rules

## 1 — Open with the thesis — the one fact no single row shows

Derive the opening from the statistics *across* the records: the spread, the pattern, the thing
that is true of the set and invisible in any one entry. The example:

> The spread is the story. Six roles, one skill set, and a $115K gap between the top and bottom of
> the range. Scott has been at one employer since 2011 — he may not know what the market pays him
> today. That conversation is worth more than any single posting below.

Three moves in four sentences: name the cross-record fact ($115K across six roles), explain why it
matters *for this person* (fifteen years at one employer), and convert it into the reader's first
action (have the comp conversation). The number is carried into the margin as its own figure —
`$85K–$200K · POSTED RANGE, 6 ROLES` — so the thesis is checkable.

**A brief that opens with its first entry has no thesis and is a list.** If no cross-record fact
presents itself, that absence is itself the finding — say what the set has in common and why that
is the story, or say plainly that these six roles have nothing in common but the title.

## 2 — Every entry ends in a named verdict a reader can act on

The example's labels: `ASK FIRST`, `STRONGEST FIT`, `CLEAN MATCH`, `DIFFERENT JOB`, `ON-TARGET
SKILLS`, `RIGHT SOUL, WRONG JOB`. Each opens a two-to-four-sentence paragraph that argues it and
lands on an instruction:

> **DIFFERENT JOB** It says expert-level PHP, but this is platform automation tooling, not Laravel
> application work — internal self-service systems, infrastructure-as-code, CI/CD, alongside Go or
> Python and deep Linux. Send it only if Scott wants to move toward platform/infra. If he wants to
> keep building products, it is the wrong door despite the keyword match.

The label set is **open** — invent the label the entry needs. What is closed is the shape:

- Every entry carries exactly one, and it is a **judgment**, never a category ("senior role",
  "remote") and never a score ("0.71", "tier 1"). The score is machine output; the verdict is the
  practice's opinion of it.
- The verdict is the tier and the marks *phrased as a decision*. `RIGHT SOUL, WRONG JOB` is a
  strong narrative match plus a missed stack preference plus a comp miss, said in three words.
- Where the verdict is conditional, state the condition, not the hedge: "Send it only if Scott
  wants to move toward platform/infra."

## 3 — Say the uncomfortable part in the same voice, unburied

One plain sentence, in the entry, where the reader will see it — not a footnote, not a softening,
not a separate "considerations" block. The example does it three times:

> …it asks 2–4 years while paying $185–200K, which reads as a floor written carelessly rather than
> a ceiling.

> The catch is money: $115–130K is the bottom of the senior band here, roughly $60K under PactFi
> for comparable work.

> …this listing was created in October 2024, so it has been open a long time. Worth asking whether
> it is a live search or an evergreen req.

Notice what none of them do: apologise, bury the number, or drop the entry. The awkward fact and
the recommendation live in the same paragraph and the same register.

**A brief with no uncomfortable fact in it has probably buried one.** Before delivering, name the
weakest thing about the strongest entry. If that sentence is not in the draft, put it there.

## 4 — Every number carries its provenance, and the method is stated once

Per entry: comp, location, posting date and board, each attributable. Once, in a closing block:
how the whole thing was verified, and what that verification cost.

> Every posting above was confirmed live on 1 September 2026 against each employer's own hiring
> system — the Greenhouse, Lever and Ashby APIs behind their careers pages — not against the web
> page. […] Roughly three in four search results were stale.

And the date semantics, taught in one breath because the reader will otherwise misread the entries
above:

> Read the dates carefully — they are not the same kind of date. Ashby and Lever report when a
> posting was created; Greenhouse reports when it was last updated, which can refresh without the
> role being new. Anything past 60 days deserves a "is this still live?" first — here, that means
> NMI and especially Loop.

The practice's data already carries all of this: verifier-first liveness from `verify.py`, the
`retrieved` key, the board behind each `verifier.endpoint`, the model id on every ranking. The
brief's job is to **surface** it, once, in the reader's language — not to re-derive it and not to
omit it. State the denominator in the same breath: `6 roles · all verified live 1 Sep 2026`.

## 5 — Name what was left out, and why

Honest kills are part of the deliverable, not internal bookkeeping. The example:

> Two roles were found and deliberately left off. A live PHP role at an adult-content company,
> given fourteen years of ministry and nonprofit work; and two senior PactFi Laravel roles that no
> longer exist — the mid-level posting above is the only survivor of three, worth knowing before
> calling them.

Two exclusions, two different reasons, both stated plainly: one a values conflict named without
euphemism, one a liveness fact that changes how the reader reads an entry that *did* make the cut.
The second is the tell — an exclusion is worth printing when it carries information the surviving
entries cannot. Include the kills the sweep already made (dead postings, stale search results) and
the kills this brief made (the ones judgment dropped), and say which is which.

## 6 — Write for the named reader's next hour

The whole document is ordered by what Chad does first:

- **First**: the comp conversation — the thesis, before any posting.
- **Settle by phone**: the two one-call ambiguities. "The board says hybrid and remote-eligible at
  the same time against a New York address, so remote is genuinely unresolved. […] Both are one
  phone call."
- **Send conditionally, with the condition stated**: "Include it as a mission conversation, not as
  a comparable offer."

Nothing in the example asks the reader to hold two documents at once or to look anything up.
Anything the brief could have resolved and did not becomes an explicit "ask about this," never a
silence.

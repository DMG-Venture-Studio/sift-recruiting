# The worked example, passage by passage

The evidence behind every rule in `../SKILL.md`. Read this before editing a rule — each one was
earned by a specific passage, and a rule changed without checking it against the passage is a rule
changed on taste alone.

**The artifact:** `../assets/Scott_Greenhagen_Role_Brief_2026-09-01.pdf`. One page, six PHP/Laravel
roles, prepared 1 September 2026 for one recruiter about one candidate. Produced by Cowork; the
practice's owner judged it right ("the framing is incredible"), which is why it is the reference
and not merely a sample. It is the only worked example this skill has — every generalization below
is drawn from one instance, and the last section names what one instance cannot settle.

Text quoted here was extracted from the PDF and is verbatim except where an ellipsis marks a cut.

## Anatomy — four zones, in reading order

| Zone | Content |
|---|---|
| **Header** | `CANDIDATE ROLE BRIEF · PREPARED FOR CHAD` · `Senior Web Applications Engineer · PHP / Laravel` · `Scott Greenhagen` · `Nashville, TN — open to remote · 15+ yrs` · `6 roles · all verified live 1 Sep 2026` |
| **Thesis** | Four sentences, with `$85K–$200K / POSTED RANGE, 6 ROLES` pulled into the margin as its own figure |
| **Entries** | Six, each: company + title → context paragraph → verdict label + argument → stack line → metadata strip |
| **Closing** | `How this list was built` — the verification method, the stale-search count, the exclusions, and the date semantics |

Every zone is load-bearing. The header names the reader and the denominator; the thesis carries the
cross-record fact; the entries carry the verdicts; the closing carries provenance and kills.

## The six entries, tabulated

Read down the verdict column: the set descends by **actionability**, not by score and not by comp.
Comp order would be PactFi, Loop, Vultr, Cloudbeds, NMI, DataKind; the brief prints Vultr fourth
and Cloudbeds third, because "clean match, send it" outranks "wrong door despite the keyword
match." Ordering is framing. (Layout — the 3×2 grid this order is printed into — is not.)

| # | Role | Verdict | Comp | Board · date semantics |
|---|---|---|---|---|
| 1 | PactFi · Full Stack Engineer (Laravel) | `ASK FIRST` | $185K–$200K · equity | Ashby · **posted** 1 day ago, 31 Aug 2026 |
| 2 | Loop · Senior Software Engineer | `STRONGEST FIT` | $155K–$195K · equity | Lever · **posted** ~22 months, 23 Oct 2024 |
| 3 | Cloudbeds · Senior Backend Engineer — Booking Engine | `CLEAN MATCH` | $140K–$160K | Greenhouse · **updated** ~7 weeks, 13 Jul 2026 |
| 4 | Vultr · Staff Platform Engineer | `DIFFERENT JOB` | $145K–$160K | Ashby · **posted** 7 days ago, 25 Aug 2026 |
| 5 | NMI · Senior Software Engineer (PHP) | `ON-TARGET SKILLS` | $115K–$130K · bonus | Greenhouse · **updated** ~10 weeks, 25 Jun 2026 |
| 6 | DataKind · Full Stack Software Engineer | `RIGHT SOUL, WRONG JOB` | $85K–$90K | Greenhouse · **updated** 5 days ago, 27 Aug 2026 |

Note the metadata strip switches its own label per board — `POSTED` for Ashby and Lever, `UPDATED`
for Greenhouse. Rule 4 operates at the field level, not only in the closing block: the brief never
prints a date whose meaning it has not already fixed.

## Rule 1 — open with the thesis

> The spread is the story. Six roles, one skill set, and a $115K gap between the top and bottom of
> the range. Scott has been at one employer since 2011 — he may not know what the market pays him
> today. That conversation is worth more than any single posting below.

- **Cross-record, not per-record.** $115K is `$200K − $85K` over the six entries. No single row
  shows it; the reader could compute it, and the brief does it for them.
- **Checkable.** The margin figure `$85K–$200K · POSTED RANGE, 6 ROLES` publishes the inputs, so
  the claim can be audited against the entries below.
- **It resolves to an action**, not an observation: have the comp conversation first.
- **The candidate fact does the work.** "at one employer since 2011" is why the spread matters for
  *this* person — the same $115K spread means something else for a candidate who changed jobs
  twice last year. The thesis is a fact about the set *joined to* a fact about the reader's person.
- **The last sentence outranks the whole list**: "worth more than any single posting below."

## Rule 2 — every entry ends in a named verdict

Full verdict paragraphs, for the two that show the range of the form:

> `STRONGEST FIT` Scott already works this way — Claude Code, Codex, Copilot and Cursor are on his
> resume as routine delivery tools, not experiments. Multi-tenant e-commerce with payments is
> literally the platform he built and ran for ten years. One caveat: this listing was created in
> October 2024, so it has been open a long time. Worth asking whether it is a live search or an
> evergreen req.

> `DIFFERENT JOB` It says expert-level PHP, but this is platform automation tooling, not Laravel
> application work — internal self-service systems, infrastructure-as-code, CI/CD, alongside Go or
> Python and deep Linux. Send it only if Scott wants to move toward platform/infra. If he wants to
> keep building products, it is the wrong door despite the keyword match.

What the six labels have in common:

- All are **judgments**, none are categories or scores. `ON-TARGET SKILLS` is not "matches skills"
  — it is a deliberate compression that says *the skills are the good part*, which sets up the
  comp problem two sentences later.
- All are **two or three words**, in caps, opening the paragraph they justify. The label is a claim
  the following sentences argue; it never floats free.
- Two are **explicitly negative** (`DIFFERENT JOB`, `RIGHT SOUL, WRONG JOB`) and the entries stay
  in the brief anyway, with the condition under which they become sends. This is the printed form
  of "preferences annotate; they never silently filter."
- `ASK FIRST` is a verdict about **the reader's sequence**, not about the role's quality — evidence
  that the label set is open and should be invented per entry.

## Rule 3 — the uncomfortable part, unburied

Three instances, one per problem class:

> **A requirement that reads wrong.** …it asks 2–4 years while paying $185–200K, which reads as a
> floor written carelessly rather than a ceiling.

> **Money.** The catch is money: $115–130K is the bottom of the senior band here, roughly $60K
> under PactFi for comparable work.

> **A liveness doubt about a role it still recommends.** …this listing was created in October 2024,
> so it has been open a long time. Worth asking whether it is a live search or an evergreen req.

- Each sits **inside the verdict paragraph**, in the same register as the recommendation. There is
  no "considerations" section, no footnote, no parenthesis.
- Each is **quantified where the data allows** ("roughly $60K under PactFi for comparable work"),
  and hedged only where the data genuinely stops ("reads as", "worth asking whether").
- The third is the hardest one: it appears in `STRONGEST FIT`, the entry the brief is most
  enthusiastic about. **The strongest entry carries its own weakest fact** — this is the passage
  behind the skill's instruction to name the weakest thing about the strongest entry before
  delivering.

## Continued in

- `references/worked-example-notes-rules-4-6.md` — provenance per number, naming what was left out, the reader's next hour, and what one example does not settle

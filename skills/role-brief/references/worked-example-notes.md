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

## Rule 4 — provenance per number, method once

> Every posting above was confirmed live on 1 September 2026 against each employer's own hiring
> system — the Greenhouse, Lever and Ashby APIs behind their careers pages — not against the web
> page. Of the postings that surfaced in search looking perfectly healthy, Higher Logic, VYNYL,
> Element451, Cover Genius, MicroVentures and 3Pillar's PHP roles had already been taken down, and
> the Loop listing that came up first was dead. Roughly three in four search results were stale.

> Read the dates carefully — they are not the same kind of date. Ashby and Lever report when a
> posting was created; Greenhouse reports when it was last updated, which can refresh without the
> role being new. Anything past 60 days deserves a "is this still live?" first — here, that means
> NMI and especially Loop.

- **The method is stated once**, at the end, not repeated per entry — but the entries are written
  so it applies to all of them without exception ("Every posting above").
- **The cost of the method is published**: six named dead postings and "roughly three in four
  search results were stale." That statistic is what makes "verified live" mean something.
- **The date lesson names the entries it applies to** ("here, that means NMI and especially Loop").
  A general caution the reader must apply themselves would have been half the value.
- **The denominator is in the header** (`6 roles · all verified live 1 Sep 2026`), not buried.

Everything here already exists in the practice's data: `verify.py verify` settles liveness through
each record's `verifier` endpoint before any URL fetch and reports the 60-day staleness window and
roles closing within 14 days; the board behind each verdict is `verifier.endpoint`; the sweep's own
report carries the found-vs-survived-vs-conformed counts; every ranking names its model. The brief
translates; it does not re-derive.

## Rule 5 — name what was left out

> Two roles were found and deliberately left off. A live PHP role at an adult-content company,
> given fourteen years of ministry and nonprofit work; and two senior PactFi Laravel roles that no
> longer exist — the mid-level posting above is the only survivor of three, worth knowing before
> calling them.

- **Two exclusions, two different kinds.** The first is a *judgment* kill — a values conflict,
  stated in one clause with no euphemism and no apology. The second is a *liveness* kill, and it is
  printed because it changes how entry 1 reads: PactFi is hiring one Laravel role where it was
  hiring three, and Chad should know that before the call.
- **The test for printing an exclusion** is in that second clause: it carries information the
  surviving entries cannot. A kill that tells the reader nothing about what remains is bookkeeping.
- The kills span both stages — the sweep's (postings that no longer exist) and the brief's (the
  values conflict) — and the passage makes clear which is which.

## Rule 6 — the named reader's next hour

- **Named in the header**: `PREPARED FOR CHAD`. Once, at the top, no ambiguity about who this is
  for.
- **First action is not a posting.** The thesis sends Chad to the comp conversation before any
  entry.
- **One-call ambiguities are labelled as such**: "The board says hybrid and remote-eligible at the
  same time against a New York address, so remote is genuinely unresolved. And it asks 2–4 years
  while paying $185–200K… Both are one phone call." The brief does not pretend to resolve what it
  could not; it converts each into a scripted question.
- **Conditional sends carry the condition**: "Include it as a mission conversation, not as a
  comparable offer." / "Send it only if Scott wants to move toward platform/infra."
- **Nothing is deferred to another document.** Stack, comp, location, board, date and verdict are
  all in the entry. The reader holds one page.

## What the example does that this skill deliberately does not generalize

- **The layout** — one page, 3×2 grid, two columns, margin figure, small-caps metadata strip. One
  good rendering of these rules, not the rules. A Slack message obeying all six is still a brief.
- **The specific labels.** `ASK FIRST` and `RIGHT SOUL, WRONG JOB` are right for *these* entries.
  The skill fixes the shape of a verdict, not a vocabulary; a fixed label set would become a
  category system, which rule 2 exists to prevent.
- **The six-entry size.** Six is what survived verification here, not a target.
- **The candidate class.** This is a senior individual-contributor engineer, not the CIO/CTO the
  practice's own segments describe. The framing rules are indifferent to seniority; the entry
  content is not, and an executive brief will lean harder on mandate, stage and operating context.

## What one example cannot settle

Named openly, so a second worked example knows what to look for:

- **The role-side brief.** This is candidate-side (roles for a person). A brief prepared for a
  hiring manager about candidates has an untested thesis form and different exclusion ethics.
- **The empty-thesis case.** Every entry here shared one skill set, so a cross-record fact existed.
  What a brief opens with when the set has no pattern is asserted in `../SKILL.md` rule 1, not
  demonstrated here.
- **The large-set case.** Six entries fit one page and one reading. Whether verdict-per-entry
  survives twenty entries, or forces a tiered structure, is unknown.
- **Warmth and pipeline state.** No entry here carried a relationship or a prior judgment. How
  `relationships.jsonl` warmth and pipeline state (a CRM's, since 2026-09-17) enter an entry without becoming clutter is
  untested.

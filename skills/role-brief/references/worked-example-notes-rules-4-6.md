# The worked example — rules 4 to 6, and its limits

Continues `references/worked-example-notes.md`: provenance per number, naming what was left out, the reader's next hour, and what one example does not settle.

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

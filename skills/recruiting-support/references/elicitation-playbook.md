# Eliciting a niche executive's real preferences

At this level the resume says what someone has done; it says almost nothing about what they will
say yes to. Preferences are elicited, never inferred — a candidate whose last three roles were PE
portfolio companies may be precisely the person done with PE. Ask; write down what they said, not
what the pattern suggests.

## The shape of a useful preference

A preference worth recording names a **dimension the pool's structured fields can check**
(company type, stage, sector, functional focus, remote posture, seniority) or an explicit
**narrative theme** the embedding can weigh (e.g. "post-merger integration," "greenfield data
platform"). "Something exciting" is not a preference yet — probe until it lands on a dimension.

## Step 0 — the category, and why it comes first

Before the five questions below, settle **which kind of talent this person is** — the `category`
field, one or more of `ic`, `functional_leader`, `executive`, `over_market_executive`
(`categories.md` is the authority on all four). It comes first because it decides which of the
probes further down are worth the conversation's time, and because everything the sourcing motions
later ask for this person is derived from it.

It is **elicited, not read off the resume.** The title is the least reliable signal in the room: a
VP at a 200-person company and a VP at a 40,000-person one are not the same category, and a
principal engineer who has decided this is the year they run a function is a `functional_leader`
the day they say so, not the day someone gives them the title.

Three questions settle it:

1. **"What is the shape of the seat you want — doing the work, running the people who do it, or
   owning the function and its budget?"** IC, functional leader, executive, in their words.
2. **"Would you take a step you have already taken?"** A first-time VP and a fourth-time VP want
   different things from the same posting; someone who has run the function twice and wants the
   C-seat is `executive` even if their last title was not.
3. **"Is there a package that a posted role would have to beat?"** This is the
   `over_market_executive` question and it has to be asked plainly. "Over-market" means their
   current package exceeds what any posted role in this market will *state* — so demand for them
   has to be created rather than found, and comp **structure** (cash floor versus equity appetite)
   matters more than comp level. It is a second category, not a replacement: someone who elicits
   here almost always carries `["executive", "over_market_executive"]`.

Record the answer as a list, with what they actually said in
`elicitation_notes.category.answer_literal`. Two categories is common and correct — write both, and
both configurations apply. Refusing to pick one is not indecision, it is the answer.

Right after the category, ask the two questions every sourcing motion downstream reads "from the
profile" (`categories.md`'s table):

4. **"What seat names would you want to be posted under?"** — `titles`, a list, in their words
   (`elicitation_notes.titles.answer_literal`). `posted-demand` reads this for every category.
5. **"What named technologies?"** — asked only of an `ic`, the one category `categories.md` gives a
   stack; `stack`, a list, with `elicitation_notes.stack.answer_literal`. An `ic` profile with no
   `stack` is what makes `search-init` refuse rather than plan.

   **Ask a leader the other question instead, not this one.** `company-discovery` inverts from a
   *discovery key*, and a leader's kinds are `segment` and `enterprise_system`
   (`categories.md`'s `keys` cell). The segment is already answered by `market` and `sector`; the
   system of record is the one thing left to ask — *"which systems have you run a function on?"* —
   and it belongs in `elicitation_notes` in their own words. A leader answering "none" here is a
   real answer, and it leaves the `segment` key doing the work. Never ask a leader for a
   technology stack to fill the field: that manufactures a preference they do not hold (rule 4).

**A category is not a filter.** Nothing is excluded from a ranking for being the wrong category; it
configures what each sourcing motion asks and what counts as confirmation. Say that if the candidate
asks — people hear "category" and think "bucket you will not show me things outside of."

## What to ask, and why

Work through these conversationally, in the candidate's language — never as a form:

1. **The operating context they want next.** PE/VC portfolio company in hypergrowth? An
   established corporation whose technology leadership wants fresh blood — often around an
   acquisition? A consulting platform? Ask which of these has felt best *and worst* in their
   history; the worst is as load-bearing as the best.
2. **Sector attachment vs. sector fatigue.** Someone with deep life-sciences history either wants
   to spend that capital or is done with validated systems forever. Ask directly.
3. **The mandate they want.** Build, fix, scale, integrate, or steward? One sentence in their
   words — this feeds the profile narrative and the embedding weighs it heavily.
4. **Non-negotiables.** Remote posture, geography, travel ceiling, title floor, reporting line
   (board? CEO? divisional president?). Record each as the structured field it checks against.
5. **The soft signals worth writing down.** What made them leave the last two roles. What they
   would need to hear in a first call to lean in. These go in the profile narrative — they do not
   filter anything, but they shape how you present matches.

**Two shapes worth listening for.** A disjunction — "X or X-adjacent", "either of these
sectors" — is recorded as a `membership` preference with the full set, never flattened to one
term (the contract supports it; the candidate's words are the set). And credentials — licenses,
designations, certifications they hold — go in the profile's `credentials` list even when no
current role demands them: requirement gates check against it, and an absent list turns every
gate into "could not verify."

## Continued in

- `references/elicitation-probes.md` — the per-category probes, how to record what was said, and what not to do

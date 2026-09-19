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

## Category-specific probes

Run these **in addition to** the five above, for whichever categories the person carries. They exist
because the five general questions are the same for everyone and these are not — each one fills a
`search_plan` parameter that would otherwise be a default nobody chose.

**`ic`** — the two questions a stack-led search lives on:

- **Stack depth.** What have they actually shipped in it, and for how long? "Knows Laravel" and
  "has run a Laravel monolith through two major upgrades" are different searches.
- **Adjacency tolerance.** *Would a PHP shop without Laravel do? Would a Symfony shop?* This is the
  single highest-value answer in an IC elicitation, because it is the difference between a keyword
  that saturates in three sweeps and a search with somewhere to go when it does. Record the set as a
  `membership` preference in their own words, never flattened to the one term.

**`functional_leader`** — vertical attachment and span:

- **Vertical attachment.** Is the domain the point, or the function? Someone who has run data teams
  in healthcare either wants to spend that capital or is done with it forever — the same question
  step 2 asks about sector, asked again about *why* they would take the seat.
- **Span.** How many people, how many sub-functions, what budget — and which of those they want
  more of next. A first-time VP wanting a bigger team and a third-time VP wanting fewer people and
  more surface are both real, and they are opposite searches.

**`executive`** and **`over_market_executive`** — five, and the last is the one people skip:

- **Comp structure**, not comp level: is there a **cash floor** below which the conversation stops,
  and what is the **equity appetite** above it? Record it as
  `candidate_marketing.comp_structure` — `cash_floor_stated`, `equity_appetite_stated` — and the
  numbers themselves in `elicitation_notes`, in their words. An over-market executive's search is
  built on this answer; without it the motion is guessing at the only thing the buyer will ask.
- **Stage appetite.** Growth, hypergrowth, established, turnaround — and which they have *survived*,
  not just worked in.
- **Board versus operator.** Do they want to run it or govern it? A board-curious executive and an
  operating executive get different buyer lists and different briefs.
- **Founder ambitions.** Asked directly, because it is the most common unstated reason a strong
  candidate goes quiet three weeks in.
- **What's pushing, what's pulling.** Ask what would make the move worth it and, if they want to
  say, what isn't working where they are. Offer it as two sides, not an interrogation. Plenty of
  people aren't leaving anything; they'd just go for the right seat, and "nothing, I'd be pulled"
  is a complete answer. Don't press if they pass. Written down in their words it still explains a
  decline months later that no field could, so record what they offer and nothing more.
- **Company shape: which part, how big, how far along — asked separately.** "Startup" is not one
  answer. Ask which *part* of the market (payer, provider, pharma, pharmacy, health-tech software,
  real-world data, clinical trials, digital health), how big in people, and how far along. Each is
  its own `membership` preference, and "early stage, any ownership" leaves ownership unstated on
  purpose rather than unasked.
- **Stage as appetite, never as a survival audit.** Ask which stages they *want* next, and let
  experience be offered rather than extracted. "Which stages have you survived" is the same defect
  as the probe retired above: it presumes damage, and it invites a person to justify their history
  instead of describing their appetite. If they volunteer what a stage was like, that is worth more
  than the answer you would have pulled — record it in their words. (Ruled by the operator,
  2026-09-16.)

## Recording it

Fill `assets/candidate-profile.template.json`:

- `narrative` — their history *as it bears on what they want next*, plus the mandate sentence and
  soft signals, written by you in flowing prose. This is the embedding's query side.
- `preferences` — the structured dimensions, using exactly the contract's vocabulary
  (`company_type`, `company_stage`, `sector`, `functional_focus`, `remote_posture`,
  `seniority`, `location`). Each preference carries `"weight": "must" | "want"` — the match
  annotates both, but a missed "must" is presented first when you read results back.
- `category` — the list from step 0, with the candidate's own words in
  `elicitation_notes.category.answer_literal`. It is the one field nothing downstream can recover:
  a plan derived from a guessed category is wrong in a way that looks fine.
- `titles` — the seat names, a list, with `elicitation_notes.titles.answer_literal`. Nothing
  downstream can recover a guess here either: `search-init` reads it for `posted_demand.titles`.
- `stack` — the named technologies, a list, or `null` for a category with none (every category but
  `ic`), with `elicitation_notes.stack.answer_literal`. `search-init` reads it for
  `company_discovery.stack`; a null one is an answer, and the plan's `keys` names what that
  candidate is discovered by instead.
- `answer_literal` fields — where the template asks for them, keep the candidate's actual words.
  Two months later, "they said PE felt like a meat grinder" beats `company_type: corporate`.

Then hand off: a profile marked `elicitation_status: elicited` with a `category` and no
`search_plan` is exactly what makes `search-init` run. Do **not** write the plan by hand — it is
derived from the category and these answers, and a hand-written one disagrees with its own category
silently (`references/candidate-profile-contract.md`).

## What not to do

- Do not translate one conversation into ten preferences. Three or four that are real beat a
  fence of maybes — every "must" narrows what the annotation can ever mark as satisfied.
- Do not update the profile silently after a match run looks off. Tell the user what you would
  change and why; the profile is theirs.

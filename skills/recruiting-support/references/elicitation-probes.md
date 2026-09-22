# The category-specific probes, and recording the answers

Continues `references/elicitation-playbook.md`: the per-category probes, how to record what was said, and what not to do.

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

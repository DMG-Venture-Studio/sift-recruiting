# Reading a ranking

`rank` returns the pool ordered by embedding similarity of the narrative field, and for each row
an **annotation of which of the candidate's stated preferences it satisfies, misses, or cannot be
checked against** (missing data). Seven rules:

0. **Ties are ties, and tier 1 is the only tie group the output names.** A tier integer here is
   two-valued (dmg-sift #468): tier 1 is the top group whose adjacent gaps are under `TIE_GAP`, and tier 2 is
   everything else. Tier 2 means "not in the top tied group" — **never "second"**, and never a
   statement that two tier-2 rows are close to each other. Read the scores for that.
   `calibrate` also reports the pool's own self-similarity, and when the best match scores below
   the pool's nearest-neighbor mean it states the verdict in words — repeat that verdict to the
   user; never soften it. A **gated-out** row stays in the list: "ranked but not viable" is exactly
   the information a recruiter needs, and a gate marked `cannot_check` means "could not verify,"
   never "cleared."
1. **Always state the denominator.** The output says how many records were ranked and that rank 1
   means "closest of what is on file, not best in the market" — repeat that to the user in your
   own words every time. A self-assembled pool is self-selected; the ranking cannot see what
   nobody found. And an **unstated** preference produces **no mark at all** — absence means
   "never asked," so a two-preference profile is ranked almost purely on narrative similarity,
   and you say so.
2. **Scores and tiers compare only within one embedding configuration.** Every report names the
   model that produced it. A score from one model and a score from another are not comparable, and
   neither are their tiers — a role that sat tier 2 under one model can sit tier 8 under the next
   with nothing about the role having changed. **Marks and recorded judgments do carry across**:
   they are computed from stated values, not from vectors. When you compare a ranking to an older
   one, check the model line first and say so if it moved.
3. **Similarity ranks the story, not the deal.** A high score means the mandate reads like the
   candidate's history. It knows nothing about money, title inflation, or whether the CEO is a
   nightmare — that stays recruiter judgment.
4. **Preferences annotate; they never silently filter.** A role that misses a stated preference
   still appears, marked. The recruiter decides what is disqualifying — often "misses one
   preference" is exactly the conversation worth having with the candidate.
5. **"Cannot be checked" is a finding, not a blank.** It means the file lacks that structured
   field — go enrich it (see `company-research-moves.md`) rather than guessing.

6. **Show the whole slate. The fifteen contains the two.**

   Expect runs where no row satisfies every stated preference — that is what a real market looks
   like against real preferences, and it is the normal case rather than a defect.

   **Narrowing to the "perfect fits" is pure loss, not a trade-off.** The marks have already
   identified which rows satisfy everything — *inside* the ranked list, row by row, with reasons.
   Cutting the list down to those rows deletes the other thirteen and adds no information that was
   not already on the page. The fifteen contains the two. So the question is never "fifteen or
   two", it is "fifteen, or two and the loss of thirteen".

   That is why the deliverable is *here is why this one, here is what it misses, there is no
   perfect fit, you pick* — and why a low satisfaction rate is a fact to state, never a reason to
   show less. Say it plainly ("none of the fifteen matches everything you named; here is how each
   differs"), then show the fifteen.

   **Presenting the slate and sourcing more are not alternatives — do both, and let the human
   choose.** Offering to widen is worth doing regardless of how the slate marks: ten strong,
   well-marked options can still be worth adding to, because the next trigger-sourced company may
   beat all ten and nobody can know that from inside the current pool. So "should we source more?"
   is a standing question with a human answer, never a consequence of a count or a threshold. Any
   verdict about the pool's shape is **one more input to that decision** — it informs, it switches
   nothing, and it may not suppress the ordering or trigger sourcing on its own.

   **This is the same argument the sourcing skills are built on, at the other end of the pipe.**
   `posted-demand` sweeps postings that exist; `hiring-triggers` writes a target from a funding
   round, a CEO change or a carve-out **where no posting exists yet**; `company-discovery` starts
   from an attribute of the company — a stack, an enterprise system, a market segment or an
   ownership shape — and finds the companies that carry it. All three widen the field from different angles,
   for the same reason: a practice that only surfaces perfect, posted fits surfaces almost nothing
   most weeks. Widen at sourcing, annotate at marking, show everything at presentation — narrowing
   never happens in the machinery, only in the candidate's own head, which is where it belongs.

   A stated preference is an input to a conversation, not a filter; people revise what they want
   once they see real roles against it. Presenting a wide, honestly annotated slate costs nothing.
   **Repeatedly coming back with nothing, or very little, is what does damage** — to the
   recruiter's standing, and to the flow of opportunities that standing produces.

7. **State the pool's shape before any row, and never soften it.**

   Every ranking now carries `pool_shape` — each declared dimension's marks counted across the
   whole pool — and `pool_shape_verdict`, one clause per dimension whose satisfied share falls
   below the floor or above the ceiling in `contract.json`'s `pool_shape` block (today 20% and
   90%). Marks are per row and nothing else adds them up, so a dimension that marks the same status
   on every row is invisible row by row; the verdict is the one place that can see it.

   The two ends mean opposite things and the clause says which. **Below the floor** with mostly
   misses: *the pool is the wrong shape for that preference* — the order below cannot show what is
   not in it, and sourcing more (rule 6) is what changes that. **Below the floor** with mostly
   records that state no value: *the records are what the order cannot show through* — enrichment
   is the next move, not re-sourcing. **Above the ceiling**: *that preference separates almost
   nothing here and is worth re-asking* — a query side built by enumerating the corpus matches
   everything (rule 3), and this is how it shows.

   Repeat the verdict to the operator in its own words before the first row, then show every row
   exactly as rule 6 says. A dimension the candidate stated no value for is exempt and reads
   "shown, not judged" (rule 5); a null verdict with thresholds declared means nothing fired, and
   `pool_shape_thresholds: null` means nothing could have. **It informs and switches nothing**: it
   may not suppress the ordering, trim the slate, or trigger sourcing on its own.

Present results to the user as a short ranked list in plain language: role, company, score, which
preferences hold, which miss, which are unknown — and your own one-line read of why each is or is
not worth floating. Never paste raw JSON at a recruiter.

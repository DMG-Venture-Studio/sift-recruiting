# Reading a ranking

`rank` returns the pool ordered by embedding similarity of the narrative field, and for each row
an **annotation of which of the candidate's stated preferences it satisfies, misses, or cannot be
checked against** (missing data). Six rules:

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

Present results to the user as a short ranked list in plain language: role, company, score, which
preferences hold, which miss, which are unknown — and your own one-line read of why each is or is
not worth floating. Never paste raw JSON at a recruiter.

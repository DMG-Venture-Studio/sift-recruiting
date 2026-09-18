# A practice declines a capability, and the generator does not have an opinion

**Date:** 2026-09-17
**What happened:** this practice retired its judgment surface — two served tools, a ranking trace,
a state-contract block, six of the ten rendered scripts, and its contract version went 4.1.0 to
5.0.0 — and **the generator (`dmg-sift`) needed no change at all.** The six scripts are still
rendered by the generator for any practice that wants them; this one stopped asking for the
render (`tools/render_scripts.py` lists four). Render parity is 4 of 4 against generator main
`029156b`, the same commit it was 10 of 10 against that morning.

## Why this is worth a decision record

It is the cleanest evidence yet for the ruling on where the egress line falls (`CLAUDE.md`,
"What this repo is responsible for", and the generator's standing orders): **the judgement is per
practice, and the factory holds the choice rather than the answer.** That ruling was argued in
prose. This is the same principle demonstrated on a different capability, without anyone framing
it that way at the time — a thing that happened rather than a thing predicted.

The operator's line when a generator ticket was proposed for it: *"Idk why we have to hit the
generator, it's not a shared surface."* Which renders a practice keeps, and which surfaces it
serves, is that practice's scoping judgement, decided in the practice's own render list and
server registration. The generator is the place for machinery that is wrong or missing for every
practice (a mark rule, a template, a report block — dmg-sift #760 and #761 that same day), never
for one practice's choice about what to carry.

## The rule, stated once

- **A practice opts out of a capability by not rendering or not serving it.** No generator flag,
  no ticket. Say so in the practice's commit and in `tools/render_scripts.py`'s own docstring.
- **A generator change is warranted only when the machinery is wrong for everyone.**
- **A contract change is a redeploy.** `contract.json` ships inside the image (`deploy.md`,
  Redeploying). Profiles and the corpus do not; they arrive by value.

Recorded by the generator session's own suggestion after it ran the served-SHA check (MATCH on
`33c8bd6`), because the handoff is overwritten every session and this should not be.

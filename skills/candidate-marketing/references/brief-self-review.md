# The brief's self-review and error handling

Continues `references/brief-shape.md`: the self-review pass, error handling, and why there is no worked example.

## The self-review pass — run it over the actual draft, out loud, in order

Any "no" is a rewrite, not a caveat.

1. Is there exactly one named reader and one decision, and is the decision "take a call"?
2. Does it open with a thesis about the **person**, not a summary of their jobs?
3. Does every claim end in a verdict label that is a judgment aimed at **this** buyer — not a category,
   not a score, not one that would fit any buyer?
4. Does **every** claim about the candidate trace to a profile field or a recorded conversation, and
   every claim about the buyer's side to the target's own evidence? Is the method stated once, with the
   three dates distinguished?
5. Is the uncomfortable fact stated plainly and unburied — and does every `comp_structure` flag the
   plan sets appear, either as the candidate's own words or as "not asked"?
6. Are the exclusions named, on both sides, and is the blindness named if the brief is blind?
7. Could this buyer act in their next hour without asking who this person is or looking anything up?

## Error handling

- **The buyer is unnamed** — the counterparty search returned nobody at that domain. **Do not draft
  for "the sponsor".** Report the firm, the titles tried and the domain, and treat it as the research
  task it is. A brief with no named reader has failed rule 1 before it is written.
- **The profile lacks the field a claim would rest on** — write the absence as the finding in the
  reader's language and route it to rule 6 as something to settle on the call. Never fill a field to
  make the brief read better.
- **The target's `confirmed_by` is null** — no brief. The buyer list may be filled as research; the
  document may not name that buyer (`../../hiring-triggers/SKILL.md`'s honesty rules).
- **Every claim earns the same verdict** — the brief has not judged. Re-read the profile; if the
  history genuinely is one thing said five ways, that sameness is the thesis and rule 1 should say so.
- **The candidate has not consented to be named** — write it blind and say so, per rule 5. Do not delay
  the brief to chase consent, and do not name them while chasing it.

## There is no worked example yet, and that is deliberate

`role-brief` earns its rules from one real document the practice's owner judged right
(`../../role-brief/assets/`). This skill has no equivalent, because the §11 over-market-executive
fixture profile does not exist yet — the owner elicits it for the acceptance run. **Writing one to
have an example would fabricate an elicitation**, which is precisely the mistake the
elicited-never-inferred rule exists to stop, and a fabricated worked example teaches every future
reader the wrong thing.

So the rules above are stated against the profile contract and against the parent skill's real
example, and the buyer's side is drawn from a real target — `targets/hiddenlayer.json`'s `growth_round`
event and the Delta-v buyer list built from it at zero credits. **When the fixture is elicited, the
first brief written from it becomes this file's worked example** and every rule above should be
re-quoted from it, the way `role-brief`'s are.

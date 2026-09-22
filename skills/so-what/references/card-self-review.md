# The card's self-review and error handling

Continues `references/card-shape.md`: the self-review pass, error handling, and why there is no worked example.

## The self-review pass — over the actual card, out loud, in order

Any "no" is a rewrite, not a caveat.

1. Did the fence run, and is every exclusion named with its reason?
2. Is the order right — company, role, person, *then* the tier?
3. Does the *why this company, for this candidate, given this trigger* sentence cite both sides?
4. Is the uncomfortable fact in the card **and** in the draft, unburied and unsoftened?
5. Is every cached field dated, and is `warmth` read rather than assumed?
6. Is there an email or a phone anywhere in the card? If so, does its `reveal:` row exist, with the
   estimated and actual cost both in the note, and did the operator's gate say go?
7. Is the candidate named, and if so is the consent recorded in their own words?
8. Could the operator act on this in a minute, and the counterparty in an hour?

## Error handling

- **Every event on the target is `confirmed_by: null`** — no card. Report it as the research task it
  is and name the confirmation move the source rule states.
- **The target is past `decays`** — the **event-backed branches are suppressed** (`implied_seat`,
  `buyer_led`): the decay is this practice's own stated claim about the event's shelf life, and
  outliving it makes that claim research. **The `posting` branch survives**, because a live board
  answers its own freshness. `target-contract.md` states no decay fence at all — that silence is a
  gap this skill reports rather than resolves, and the scoping here is what it applies meanwhile.
- **The profile has no `category`** — say so, name `search-init` as what writes it, and render from
  every branch the target offers. Never infer a category from a title.
- **The board cannot be reached** — say the branch you could not re-read and quote nothing from the
  cache as though it were live. A stale title presented as current is worse than no title.
- **The title pass returns nobody** — widen by seniority, then report the firm, the titles and the
  domain. Do not draft to "the hiring manager".
- **A `requirements` gate the profile cannot answer** — write it as a question on the card. Nothing
  marks a per-record gate, and a gate that reads `cannot_check` means *could not verify*, never
  *cleared*.
- **The operator asks to send with no trace, impersonating rather than copied** — refuse: #129
  superseded the spec's deferred `send_as_operator` with `send_via_email_cc`, and the operator is
  always in copy, never impersonated. Say so rather than sending silently on their behalf.
- **`practice.json` has a tier off, or is missing entirely** — refuse by name, citing the file and
  the tier (`references/the-tier.md`). Never guess a default in either direction.

## There is no worked example in this file yet, and that is deliberate

The rules above were written against, and first exercised on, the four targets and the one elicited
profile on `main` — the run record is `field-reports/audits/2026-09-08-so-what-run.md`, and it is
evidence, not a template. The §11 acceptance run needs three fixture profiles the owner elicits;
**writing a card from a profile nobody elicited would fabricate the elicitation**, which is the
mistake the elicited-never-inferred rule exists to stop, and a fabricated example teaches every
later reader the wrong thing. When those profiles exist, the first card written from one becomes
this file's worked example and every rule above should be re-quoted from it.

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

## Recording it

Fill `assets/candidate-profile.template.json`:

- `narrative` — their history *as it bears on what they want next*, plus the mandate sentence and
  soft signals, written by you in flowing prose. This is the embedding's query side.
- `preferences` — the structured dimensions, using exactly the contract's vocabulary
  (`company_type`, `company_stage`, `sector`, `functional_focus`, `remote_posture`,
  `seniority`, `location`). Each preference carries `"weight": "must" | "want"` — the match
  annotates both, but a missed "must" is presented first when you read results back.
- `answer_literal` fields — where the template asks for them, keep the candidate's actual words.
  Two months later, "they said PE felt like a meat grinder" beats `company_type: corporate`.

## What not to do

- Do not translate one conversation into ten preferences. Three or four that are real beat a
  fence of maybes — every "must" narrows what the annotation can ever mark as satisfied.
- Do not update the profile silently after a match run looks off. Tell the user what you would
  change and why; the profile is theirs.

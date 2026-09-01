# The role-brief skill: distilling the Scott Greenhagen brief into a practice verb

Written 2026-09-01 on the owner's direction. The worked example is
`Scott_Greenhagen_Role_Brief_2026-09-01.pdf` (on the operator's desktop; vendored into the skill's
assets by this work) — a brief Cowork produced that the owner judged "the framing is incredible."
This plan carries the distillation, extracted by reading the PDF closely, so the authoring session
executes against it rather than re-deriving taste from scratch.

## What the skill is

`skills/role-brief/SKILL.md` — a sibling of `sourcing-sweep`, teaching any agent (Cowork, a Tower
agent, a Claude Code session) how to turn the practice's data into a brief **prepared for one
reader making one decision**. Format-agnostic on purpose: the framing rules apply whether the
output is a page, a PDF, or a message. Layout is not this skill's business.

## The six framing rules, each grounded in the worked example

1. **Open with the thesis — the one fact no single row shows.** The example: "The spread is the
   story. Six roles, one skill set, and a $115K gap… He may not know what the market pays him
   today. That conversation is worth more than any single posting below." Derived from the
   cross-record statistics (the spread), not from any entry. A brief that opens with its first
   entry has no thesis and is a list.
2. **Every entry ends in a named verdict a reader can act on.** The example's labels: ASK FIRST,
   STRONGEST FIT, CLEAN MATCH, DIFFERENT JOB, ON-TARGET SKILLS, RIGHT SOUL WRONG JOB. These are
   tier + marks phrased as a decision. The label set is open — invent the label the entry needs —
   but every entry carries one, and it is a judgment, never a category ("senior role") or a score.
3. **Say the uncomfortable part in the same voice, unburied.** The example: "asks 2–4 years while
   paying $185–200K, which reads as a floor written carelessly rather than a ceiling"; "$115–130K
   is roughly $60K under PactFi for comparable work"; "created October 2024 — worth asking whether
   it is a live search or an evergreen req." One plain sentence, where the reader will see it.
4. **Every number carries its provenance, and method is stated once.** The example's closing block:
   verified against the employer's own hiring system, not the web page; "roughly three in four
   search results were stale." And the date semantics taught in one breath: "they are not the same
   kind of date" — created vs updated per board. The practice's data carries all of this
   (verifier-first liveness, the `retrieved` key, the model id); the brief surfaces it.
5. **Name what was left out and why.** The example: two roles found and deliberately excluded —
   one on a values conflict stated plainly (an adult-content company against fourteen years of
   ministry work), one because the senior postings no longer exist. Honest kills are part of the
   deliverable, not internal bookkeeping.
6. **Write for the named reader's next hour.** "Prepared for Chad" — the brief tells Chad what to
   do first (the comp conversation), what to settle by phone (two one-call ambiguities), and what
   to send only conditionally. Audience is a required input: who reads this, and what decision
   are they making.

## The self-review checklist (the headless taste-loop substitute)

Shipped in the skill as a numbered pass the agent runs over its own draft before delivering:
- Does it open with a cross-record thesis, not the first entry?
- Does every entry end in a verdict label that is a judgment?
- Is every number sourced, and the verification method stated once?
- Is at least one uncomfortable fact stated plainly and unburied? (A brief with none has
  probably buried one.)
- Are exclusions named with reasons?
- Could the named reader act on this in their next hour without asking a clarifying question?

## Inputs the skill names

The practice's own surfaces, by verb: `match.py rank --json` (scores, tiers, marks, model),
`verify.py` (liveness + date semantics), the sweep's evidence (verifier bindings, honest kills),
`board.py`/`track.py` where pipeline state matters. The skill instructs: never invent a number the
data does not carry; a fact the data cannot support is a question for the reader, stated as one.

## Structure to build

- `skills/role-brief/SKILL.md` — trigger-shaped description; the six rules, each with its quote
  from the worked example; the checklist; the inputs section; imperative voice; under the
  500-line ceiling.
- `skills/role-brief/assets/Scott_Greenhagen_Role_Brief_2026-09-01.pdf` — the worked example,
  vendored (copy from `~/Desktop/`).
- `skills/role-brief/references/worked-example-notes.md` — the six rules mapped to the PDF
  passage-by-passage (the distillation above, expanded), so a future edit to the skill can be
  checked against what earned each rule.
- `tools/relock.py --refresh` after authoring, so the lock covers the new skill.
- One line in the repo README's skill list.

## What stays out, deliberately

- No layout/rendering guidance — a separate concern (the board's data-then-skill split applies).
- No new scripts, no new verbs in code — this is a skill for the agent driving the practice.
- No generalization here: the factory's class (every matching practice's pack rendering a `brief`
  verb, audience derived at scoping) is filed in dmg-sift with this skill as its worked example.

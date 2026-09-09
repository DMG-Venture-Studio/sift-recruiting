# `relationships.jsonl` — the warmth record's contract (#77)

One JSON object per line, at the plugin root. `../SKILL.md`'s "The warmth record" states the shape
in brief; this is the fuller contract two readers already act on and neither used to state:
`skills/so-what/scripts/pairs.py`'s `read_warmth`, and `scripts/float.py`'s `read_warmth`
(generated — its join is stated below, not changed). `mcp/state_contract.json`'s `relationships`
block scaffolds the same shape and named this ticket as where the rest lives; this file is that
rest.

## The line

```json
{"entity": "Meridian Bio", "warmth": "warm", "basis": "placed their VP Data in 2024; the CEO knows the firm", "recorded": "2026-09-01"}
```

Four fields, all required: `entity` (string — who this reading is about), `warmth` (`warm` or
`cold`, nothing else), `basis` (required whenever `warmth` is stated — a `warm` or `cold` reading
with no `basis` is the bare assertion this field exists to make impossible), `recorded` (ISO date).

## Recency — later lines win

The whole file is read, and the **last** line naming an entity is the answer, never the first: a
re-stated relationship is the current one. Both readers already apply this identically
(`pairs.py`'s `read_warmth`, `float.py`'s `read_warmth`); it is stated here so a third reader does
not have to re-derive it from two implementations that happen to agree.

## An unreadable path refuses by name

A relationship record silently dropped is the case where the next step claims "nobody has said"
about a company somebody DID say something about — worse than being simply wrong, because it is
confident. So a `--relationships` path that **does not exist** is a refusal, by name, exit 2 —
never `cannot_check`, which is a claim about an entity that was checked and found unstated, not
about a path that could not be read at all. `float.py`'s `read_warmth` already refuses this way
(`FloatContractError`); `pairs.py`'s now does too (#77).

An **empty** file at that path is the ordinary, expected state: `relationships.jsonl` is a
committed input (`mcp/state_contract.json`) that starts empty, and every entity reads
`cannot_check` until the first relationship is recorded — which is NOT `cold`.

## The entity ↔ company join

`pairs.py` looks a target up by its own `company` field, matched against a line's `entity`. Exact
string equality silently drops a real relationship the moment the two spellings differ —
`"BetterHelp, Inc."` on a target against `"BetterHelp"` in `relationships.jsonl` used to read
`cannot_check`, though a person recorded the relationship under the name they actually know the
company by.

**The join is exact after the same normalisation `target-contract.md`'s `id` row already
states**: lowercase, drop one trailing legal suffix, hyphenate. `tools/check_targets.py`'s
`slugify` is the one implementation — `pairs.py` imports it rather than restating it, the same
company-slug rule a target's own filename already has to agree with, so a relationship's `entity`
need only agree with the rule that already exists, not a second one invented for this file.

**This join binds `pairs.py` only.** `float.py`'s `found_for` looks a warmth entry up by whatever
id string a caller passes as `--candidate` or `--role` — in every caller today, a candidate or
role record id, never a company name — so it never performs the entity ↔ company join this
section states, and nothing here changes what it does (`float.py` is rendered; its join is stated,
not changed — #77's own non-goal). Should a caller ever want a company-keyed warmth reading
through `float.py`, that is a decision for whoever writes that caller, not for this file or for
`float.py`'s own code.

## Where a buyer's warmth is read the same way

A `buyers[]` row's `firm` (`target-contract.md`'s Growth table, #73/#125) is looked up through
this exact same `read_warmth` — a buyer-led card's audience is the firm, not the target company, so
its warmth is a second, independent call against the same file with the same join rule, never a
guess taken from the buyer's `title`.

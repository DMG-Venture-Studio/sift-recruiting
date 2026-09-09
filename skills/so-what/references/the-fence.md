# Step 1 — which pairs may be shown at all

Run the fence before writing a word:

```
uv run --script skills/so-what/scripts/pairs.py pairs --profile profiles/<id>.json \
  --targets targets/ --relationships relationships.jsonl --contract contract.json
```

It answers three things and nothing else, and you read all three:

1. **May this target be shown.** A target whose every event is `confirmed_by: null` is **not
   shown** — written, kept, and a research task (`../../hiring-triggers/references/target-contract.md`).
   A target past its `decays` date is **not** excluded outright: the decay suppresses the two
   branches whose claim is the event (`implied_seat`, `buyer_led`) and leaves `posting` alone,
   because a live board's freshness is answerable by re-reading it. **The contract states no decay
   fence at all** — `target-contract.md` states one hard fence (`confirmed_by: null`), and for
   `decays` it states value rules and a `verify.py` report. The scoping above is the reading this
   skill applies in the meantime; **since 2026-09-09 the contract's `decays` section states the rule — a passed date suppresses `implied_seats` and the buyers a source rule seeded, never the posting branch — and `scripts/pairs.py` is the reader that enforces it (#72, #128)**,
   never resolved from inside a reader.
2. **Which events a card may cite.** The confirmed ones. An unconfirmed event on an otherwise
   eligible target comes back separately, and it is **named as research and never quoted as fact**.
3. **Which role branch serves this pair**, per category — see `card-shape.md`.

**The script is the fence; it is not the judgment.** It cannot tell you whether `confirmed_by` is
really the company's own surface, whether the entity is the right one, or whether the seat fits this
person. Read its verdict, then do that work yourself.

**A profile with no `category` has not been asked.** The script says so and reports every category's
branch rather than picking one — inferring a category from a title is the exact mistake
`../../recruiting-support/references/categories.md` forbids. Say it on the card, name `search-init` as
what writes it, and render from every branch the target offers rather than guessing which one is his.

**A pool record has no fence of its own (#74).** `poster: agency` never reaches `pool/` (posted-demand diverts it before the record is written), so a candidate against a job description is shown on the JD's own terms; the `confirmed_by` and decay fences are a target's, and `pairs.py --pool` applies neither to a pool record.

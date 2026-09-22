# Stashing the buyers on the target

Write `buyers[]` per `../../hiring-triggers/references/target-contract.md`: `{name, title, counterparty_id,
why}`, and re-read the record against that contract by eye before saving.

- **`name` is written verbatim as the free surface returned it, masking included** — `"Dan Wi***s"`.
  A masked name is not a resolved one, and writing it unmasked-looking is the kind of quiet
  fabrication this practice does not do. `counterparty_id` is the durable locator; resolving the name is a
  reveal, which is not exposed.
- **`why` is this record's own judgment and it is owned.** Which class this person is, which event
  seeded them, and what makes them the decider — not re-fetchable, so it is written once and
  carefully.
- **`name`, `title` and `counterparty_id` are a dated cache.** Delete them and the same free search at the
  same domain returns them; people change seats, so writing them refreshes `retrieved` on the target
  and nothing presents them as current afterwards.
- **Where that line is drawn is the contract's call, not this skill's**
  (`../../hiring-triggers/references/target-contract.md` — a writer inherits the line rather than
  re-deciding it). **And the contract is currently silent about two of these three fields**: its
  owned/cached table places `buyers[].why` under Owned and places `name`, `title` and `counterparty_id` in
  neither column. The reading above is what this motion applies in the meantime; **the silence is a
  gap in the contract and is reported as one**, never resolved from inside a writer.
- **A target that already carries a seeded `buyers` row is filled, never duplicated.** The seed is
  `{name: null, title: "talent or operating partner, <firm>", counterparty_id: null, why: "..."}` — match on
  the firm named in `title`, fill `name` and `counterparty_id`, and **keep the seed's `why`**, extending it
  rather than replacing it. Two rows for one person splits the reasoning in half.
- **No contact detail ever reaches this file.** `tools/check_targets.py` walks every string leaf for
  an email or phone shape and reds by name; that check is the floor, not the standard.

Then re-stamp the lock: `uv run --script tools/relock.py --refresh`, which also runs the target
checker. Both must exit 0.

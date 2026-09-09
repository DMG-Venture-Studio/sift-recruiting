# Step 2 — Shown: render the card

**`card-shape.md` is the authority** — every cell, where it comes from, and the three
role branches. Read it before drafting. In one paragraph:

- **The company** — from the target's structured fields, each of them a **cache as of `retrieved`**
  and never presented as current — `target-contract.md`'s **Cached** row. **`warmth` is read from
  `relationships.jsonl` at render time and never stored** — its **Read, never stored** row; an empty file reads `cannot_check`, which is **not** `cold`.
- **The role**, off whichever branches the script returned:
  - **`posting`** — a live board. **Re-read it.** `postings_seen[].title` is a copy taken on
    `first_seen`; quote the board as it is today, with the date you read it.
  - a `board: null` posting cannot be re-read through an API: the card carries it labelled `unverifiable_url` and the operator re-reads the page by hand (#102).
  - **`pool_record`** — a job description under `pool/`, served directly with `--pool` (#74): the role cell is the JD's `mandate` and `context`; re-read the posting the record names before the card goes out, as for `posting`.
  - **`implied_seat`** — no posting, so the hypothesised seat from `implied_seats[category]`
    verbatim, plus the sentence *why this company, for this candidate, given this trigger*.
  - **`buyer_led`** — the cell is empty and `buyers` is filled: the source rule stated a **buyer**
    where another category gets a seat. The reader is the buyer, not the company. Hand the longer
    document to `../../candidate-marketing/SKILL.md`; this card carries the outreach and the talk track.
- **The likely right person, at 0 credits** — the title pass at the company's own domain, then the
  seniority widening pass when the title pass is thin. Say which pass produced each row. Where the
  target already carries `buyers[]`, that list is a **dated cache** filled at 0 credits — read it
  and say when it was taken, rather than re-searching for the sake of it.
- **Names verbatim, availability flags are not values.** Write `last_name_obfuscated` exactly as the
  surface returned it — `Christian He***m`. `has_email: true` and `has_direct_phone: "Yes"` say a
  reveal *could* return something. They are not values and they are not permission.

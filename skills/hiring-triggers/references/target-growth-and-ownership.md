# What accretes on a target, and what it owns

Continues `references/target-contract.md`: growth (`postings_seen`, `buyers`), warmth, owned versus cached fields, and what `verify.py` does with a target.

## Growth — what accretes on a target

| Field | Type | What it holds |
|---|---|---|
| `postings_seen` | array of `{posting_id, title, first_seen, pool_id}` | Every posting this target has seen on **this company's own board**, whether or not it graduated. `first_seen` is the day it first appeared in a board read: it is the unrecoverable fact and the whole point of the field, because it is what makes "we predicted this seat" checkable after the fact. **`posting_id` has two legal forms, chosen by `board` (#102):** the board API's own id — the locator `connectors/boards.declaration.json`'s `liveness_check` re-reads — when `board` names a slug; else the posting's own URL, a stable locator that still carries `first_seen` for a company with no ATS this repository trusts, and is **never** treated as a board-API id. `pool_id` is `null` until that posting is formatted to the JD input contract and enters `pool/`, and is filled then. **`title` is a copy taken on `first_seen` and may be stale** — re-read the board, never present it as current. Recording every posting and not only the matching ones is deliberate: without the full read, a posting that appears next month is indistinguishable from one that was there all along, and "the seat landed" is exactly the claim this field exists to support. |
| `buyers` | array of `{name, title, counterparty_id, firm, why}` | Who decides, and why you think so. Seeded by the source rule (a growth round names its investor; a carve-out names its sponsor) — **that seed is which firm to search, never a person to write down.** The row itself always comes from the connector people search on the organization, at 0 credits (the connector note states the lookup); **a name lifted from the filing or release itself does not count as a buyer, ever** (ruled 2026-09-09, #131), and `tools/check_targets.py` refuses a `buyers` row with no `counterparty_id` for exactly this reason. When the lookup finds nobody, `buyers` stays empty for that seed — an empty list is the honest state, not a name typed from the event's own text. **`firm` is the buyer's own organisation, as that free surface returns it** — its own field on the same 0-credit result that fills `name`/`title`/`counterparty_id`, never a second call to derive it. A buyer row written before this field existed is backfilled by reading it off that row's own `title` (e.g. "Operating Partner, Delta-v Capital" → `Delta-v Capital`) rather than spending a fresh call for a fact already on disk (#73: a buyer-led card looks warmth up by `firm`, and a title string cannot be joined on mechanically). **Contact details are never here** — email and phone appear only after a recorded reveal, which is the one step that spends. |

## `warmth` — read, never stored

`warmth` is read from `relationships.jsonl` at render time and **never stored as fact**. It appears
in the example above because a rendered card carries it, not because a writer fills it. An empty
relationships ledger reads `cannot_check`, which is not `cold` — nobody has said.

## What this record owns, and what it merely caches

**A store owns what cannot be re-fetched; everything else is a dated convenience nobody may trust
stale.** That rule is the practice's and not this contract's — it governs every store in this
repository and lives as **C11 in `docs/architecture/conventions.md`**, so the three motions that
write `targets/` inherit it rather than each re-deciding (chair's ruling 2026-09-07, established as
a convention by the architecture review the same day). What follows is only its application to a
target.

**The three rows themselves now live in the manifest, not here.** `mcp/state_contract.json` —
served as the `state://contract` resource — carries the **Owned**, **Cached** and **Read, never
stored** rows with their reasons, verbatim as they stood on this page until #62, at
`expected_from_agent` → the `targets` block → `fields`. Read them there; this file cites them and
no longer states them, so there is one source of truth for what a store owns rather than one per
contract document, and an agent holding only the wire can read the rows at all (#62, resolving
dmg-sift#609 and closing the move #59 asked for).

**No served tool writes this directory — and since #61 no served tool writes anything at all.**
`targets/` is written by the skills through the filesystem, and the served write surface is not this
file's to describe: read it off `../../recruiting-service/references/tool-contract.md`, which is
where what the server serves is stated. The ruling this contract depends on is the owner's of
2026-09-07, recorded verbatim on #13: *the served surface owns no durable state; every served tool
is read-only or pure compute* — so a deployment holding the résumés never becomes a state owner
(see `deploy.md`).

**This paragraph said "read-only apart from the ledger append" until #62, and it had been wrong
since the day #61 landed.** That append became `make_judgment`, which returns the row for the
practice to append in its own repository, so the count of served writes went from one to **zero**
while this sentence went on claiming one (and on 2026-09-17 `make_judgment` itself was retired
with the judgment ledger, so the served surface now shapes no row at all). The trigger underneath it — *if `tool-contract.md` ever
lists a second write, this paragraph is the one that went stale* — could only fire upward, and the
change that actually falsified the paragraph went the other way. **A trigger stated as a
one-directional inequality is half a trigger.** So, as an equality: the number of writes
`tool-contract.md` lists is **zero**, and this paragraph is stale the moment it is anything else,
in either direction. Nothing mechanical enforces the count; the check that can actually fail is the
two greps in `../../deployment-audit/SKILL.md`, which read the served code rather than this
sentence.

## What `verify.py` does and does not do with a target

It reads two dates: `retrieved` for staleness and `decays` for decay. It cannot check liveness on a
target and should not be believed if it tries — a target carries no `verifier`, because there is no
board API that can be asked whether an event is still true, and a target may carry no `source_url`
at all. Read the decay and staleness sections of its report for a target directory; the liveness
section is about postings.

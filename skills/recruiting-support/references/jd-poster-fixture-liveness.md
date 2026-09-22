# The JD record's `poster`, `fixture` and liveness fields

Continues `references/jd-input-contract.md`: `poster` and the agency rule, `fixture`, and the liveness fields `verify.py` reads.

## `poster` — who placed this posting, and the agency rule

A pool of postings is only as good as the assumption that a posting means an employer is hiring.
Agencies break that assumption in both directions: the same seat appears four times under four
staffing firms, and a "confidential client, Fortune 500" posting is a fishing trip with no seat
behind it. `poster` is what makes the difference sayable.

| Value | What it means | How it is established |
|---|---|---|
| `employer` | The company that will employ the person placed it. | **By construction** when the record was verified through the employer's own ATS API — the sweep writes `poster` at the same moment it writes `verifier`. That is the only free case; every other value is classified from evidence. |
| `agency` | A staffing, contingency or retained firm placed it on someone else's behalf. | The tells, any of which is enough: the posting domain is an agency ATS (Bullhorn, JobDiva, Loxo) or a staffing firm's own careers site; the description says "our client", "a leading provider", "confidential company"; the `company` field is itself a staffing firm; there is no discoverable employer board for the company named. |
| `confidential` | An employer placed it but withheld its own name. | Employer-controlled surface (their own ATS or corporate domain) with the company deliberately unnamed. Different from `agency`: the seat is real and the board is real, the name is not stated. |
| `aggregator` | The posting was found on a site that republishes other people's postings. | The surface is an aggregator and no original could be found. An aggregator record that *can* be traced to its origin is re-classified as whatever the origin is, and its `source_url` becomes the origin. |
| `null` | Nobody has established it. | Honest, and it means the record has not passed the agency check — say so in the sweep report rather than defaulting it to `employer`. |

**The rule: a record whose `poster` is `agency` never enters `pool/`.** Not filtered at read time,
not marked and shown — it is not written there. What happens instead:

- **If the employer can be identified from the posting**, the record is written to `targets/` as an
  event of kind `agency_posting` on **the employer**, per the target contract and the
  `agency_posting` row in `../../hiring-triggers/references/source-rules.md`. Someone is paying a
  third party to fill that seat, which is a stronger hiring signal than most press events — it is a
  trigger, and it should be treated as one.
- **If the employer cannot be identified**, the record is dropped and the drop is **a line in the
  sweep report** — never a silent skip. A posting that vanishes without a sentence is a seat nobody
  will look for again.

Either way the diversion is counted: one `excluded` on the sweep's own `sourcing.jsonl` row. The
row shape and how to count it are in `../../posted-demand/references/agency-domains.md`, beside the
domain list the classifier grows.

**No maintained public list of agency domains exists** — the research behind this rule (2026-09-03)
found a 2012 gist of about forty. So the classifier is the evidence rule above, plus a list this
repository grows itself: `../../posted-demand/references/agency-domains.md`, which the sweep appends
to every time it classifies one.

## `fixture` — an example record must say so

On 2026-09-04 an agent ranked a candidate against three seeded example JDs and reported them to an
operator as live targets. Every one had `(example)` in its `company`, and **nothing in the tool
response said so** — the payload the agent read was indistinguishable from a real ranking.

So a record that is not a live opening declares it: `"fixture": true`. `match_roles` reads it and
returns a `warnings` entry naming every fixture among the ranked rows.

Two tells are honoured, because the field is new and the fixtures already on disk predate it:

- `fixture: true` — the explicit declaration, and what you write from now on.
- `(example)` anywhere in `company` — this repository's existing convention, kept as a fallback so
  the records already written are covered without being edited.

Neither is inferred from anything else: a real company that happens to be small is not a fixture,
and a record with neither tell is treated as live. **The default is "this is real", so the burden is
on whoever seeds an example to say it is one.**

## Liveness fields — what `verify.py` reads

| Field | Type | What it holds |
|---|---|---|
| `verifier` | `{endpoint, locator}` \| null | The authoritative source that can state whether this posting is still listed: the board API URL the sweep actually called, and the substring (usually the posting id) that appears in that endpoint's response if and only if this role is still listed. `verify.py` settles liveness through it first and falls back to fetching `source_url` when it is absent or unreachable — **never** guessing CLOSED from a fetch failure. Absent on a record verified only through HTML; a fabricated endpoint is worse than none. |
| `closes` | ISO date \| null | The closing date **the posting itself states**. Absent otherwise, and never inferred from a posting date plus a typical window. `verify.py` reports roles closing within 14 days off this field, and the board shows it beside each row. |

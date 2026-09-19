# sift-recruiting-support-edition

> **Proprietary — all rights reserved.** See `LICENSE`. Access — including to the served MCP endpoint — conveys no rights beyond limited evaluation; outputs (rankings, marks, briefs) are for internal evaluation only.

## What this is

**A matching engine for one recruiting practice, plus the domain judgment that tells an agent how
to use it.**

Give it a corpus of job postings and one candidate's stated preferences. It returns an ordering
**and**, for every role, a per-dimension verdict against what that person actually said:
`satisfied`, `missed`, or `cannot_check`. The verdicts are the point. An ordering on its own cannot
tell you whether the top row matches on the things the candidate named or merely *reads* similarly
to them — and on this corpus those two answers have disagreed. The marks say which, dimension by
dimension, and `cannot_check` says plainly when nobody knows rather than guessing.

It also keeps the corpus honest as it ages: which postings are still open, which are going stale,
and how fast roles in this market actually close. Liveness is asked of each board's own listing
API, never of the posting page — measured here, seven of eight roles confirmed closed still
answered HTTP 200 at their own URL and three still served the complete advert, because nobody is
obliged to take a page down.

**It is generated, not authored.** sift (`~/Dev/dmg-sift`) is a factory that renders matching
middleware; this repository is one *practice* it rendered, scoped for niche-executive recruiting.
A different practice — supplier deduplication, grant matching — is the same machinery with a
different contract, vocabulary and skills.

### The shape of the whole thing: widen, annotate, never narrow

The practice is built end to end to **widen the field and then make it legible** — narrowing is
something the candidate does, not something the machinery does.

- **Sourcing widens from three angles.** `posted-demand` sweeps postings that exist.
  `hiring-triggers` turns a funding round, a CEO change, a carve-out or a PE deal into a target
  **where no posting exists yet**. `company-discovery` starts from an attribute of the company — a
  stack, an enterprise system, a market segment or an ownership shape — and finds the companies
  that carry it. Trigger-based sourcing exists precisely because a practice that waits for perfect,
  posted fits surfaces almost nothing most weeks.
- **Marking annotates and never filters.** Every row stays in the output carrying its per-dimension
  reasons, including the ones that miss.
- **Presentation shows the whole slate**, because **the fifteen contains the two.** The marks have
  already identified which rows satisfy everything, inside the list, row by row. Cutting down to
  those rows deletes the rest and adds no information that was not already on the page. The choice
  is never "fifteen or two" — it is "fifteen, or two and the loss of thirteen."

A stated preference is an input to a conversation, not a filter: people revise what they want once
they see real roles against it. So a run where nothing satisfies every preference is the normal
case, and a low satisfaction rate is a **fact to state**, never a reason to show less.
`skills/recruiting-support/references/reading-a-ranking.md` rule 6 is the operating version.

Presenting the slate and sourcing more are **not alternatives** — do both, and let the human
choose. Widening is worth offering whatever the slate looks like: ten strong options can still be
worth adding to, because the next trigger-sourced company may beat all ten and nothing inside the
current pool can reveal that. No threshold decides it; any verdict about the pool's shape informs
the decision and switches nothing.

### Three layers, and who may change each

| layer | what it is | who changes it |
|---|---|---|
| **scripts** (`skills/recruiting-support/scripts/`) | the computation — embeddings, similarity, marks, liveness, churn | **nobody by hand.** Rendered from the generator; `tools/render_scripts.py` is the only place a knob is set |
| **skills** (`skills/`) | the domain judgment — how to elicit preferences, hunt postings, read a ranking, write a brief | hand-written here, in prose |
| **corpus** (`pool/`, `staged/`, `archive/`, `profiles/`, `targets/`) | the data this practice has gathered | the operator and the agent, through the contracts below |

### The words this repository uses

- **record** — one JSON file describing one job posting. **pool/** holds live ones, **staged/**
  holds candidates not yet admitted, **archive/** holds closed ones with the evidence that closed
  them. A record never moves backwards and is never deleted.
- **profile** — the candidate side of the match: stated preferences, each with the person's own
  words kept beside the structured value, so a later reader can see what was said versus what was
  encoded.
- **contract.json** — which record fields become marks, and with what vocabulary. Declaring a
  field here is what makes it checked; `validate` then *refuses* any record holding a retired
  value, which is why vocabulary, records and profile must always land in one commit.
- **mark** — one dimension's verdict on one role. Marks never filter silently: a role that misses
  still appears, carrying the reason.
- **no judgment ledger** — retired 2026-09-17. A rank is inferred from the candidate's stated
  facets and never learns from what happened to earlier rows; a pass/fail loop over-indexes on
  score decimals and compounds into fewer results, which is the opposite of what a headhunter
  needs. Where a pair stands (floated, passed, placed) lives wherever the practice keeps its
  pipeline, and nothing here reads it back.

### What it deliberately does not do

It holds as little state as it can, and **it does no network egress** — the agent connecting over
MCP owns that, exactly as it already does for Apollo. That boundary is a decision made for *this*
practice at scoping, not a universal rule of sift's; a practice that ingests records from an HTTP
endpoint would draw it elsewhere. Inside this repository it is absolute. See `CLAUDE.md`.

---

Niche-executive recruiting support, built to the sift scoping interview's own verdict
(`no-infra.md`): at hundreds of roles and a few queries a day, embeddings match in-process —
no store, no service, no bill.

A Claude plugin. Eleven skills carry the domain judgment — `.claude-plugin/plugin.json` is the
list, and the one to trust, because it is what the plugin loader actually reads. The three a
first-time reader wants are `recruiting-support` (preference elicitation, the JD input contract,
company research moves, how to read a ranking), `posted-demand` (how to hunt and verify postings
on employers' own boards, and the agency rule that keeps a fishing trip out of the pool), and
`role-brief` (turning the result into a brief prepared for one named reader making one decision).
Four scripts under `skills/recruiting-support/scripts/` compute what judgment cannot — embeddings,
similarity, marks that never filter silently, liveness and churn, and sourcing coverage.
`mcp/server.py` exposes the same work as MCP tools for an agent that speaks protocol, by driving
those same scripts.

**The scripts are generated, not authored.** They are rendered from the sift generator's own
tested modules; `tools/render_scripts.py` holds this repository's parameterization and is the only
place a knob is set. Run it with `--write` after a generator bump; run it bare to find any script
that has drifted from its render. Never edit one by hand.

Quick start: format JDs to `skills/recruiting-support/references/jd-input-contract.md` → read each
against it → drop in `pool/` → build the candidate profile via the elicitation playbook → rank:

    uv run --script skills/recruiting-support/scripts/match.py rank \
        --query profiles/<id>.json --pool pool/ --contract contract.json --json \
        > rankings/<id>.json

Read the pool-shape verdict before the first row, then show the whole slate. What you then do
with a pair — float it, pass, place — is recorded wherever you keep your pipeline, never here, and
the next ranking is not changed by it.

The other files at the root are decisions, not data: `embedding.json` (which model, and the
measurement behind it), `contract.json` (which dimensions become marks, and — under `query_fields` — what a candidate profile's `category` and `search_plan` must look like), `bindings.json` (which of
the operator's own tools fill which capability slot — delete it and every skill still holds), and
`relationships.jsonl` (stated relationship warmth; empty means nobody has said, which reads
`cannot_check` and never `cold`).

To serve this to an agent that is not on this machine, `deploy.md` is the runbook: one Fly
machine that sleeps until asked, waking on request, with `Dockerfile` and `fly.toml` beside it.
Read its egress section before deploying — the machine that holds the résumés is also the one
that talks to the internet, and that restriction is policy, not enforcement.

`hiring-triggers`, `posted-demand` and `company-discovery` write a fourth directory, `targets/`: one
JSON file per company, holding the company, the public events that put it on file, the seats those
events imply, and — where a buyer or a likely decision-maker is known — an Apollo-sourced people
snapshot (name, title, Apollo id, firm) with its own `retrieved` date. **No contact detail is ever
committed there**: a target carries no email and no phone, and a person is never lifted from a
filing or a release — that name stays in the triggering event's own summary, in prose
(`skills/hiring-triggers/references/target-contract.md`, ruled 2026-09-09, #131).

Built as the worked example for sift's exit-ramp deliverable (DMG-Venture-Studio/dmg-sift#389);
when the pool outgrows ~10k items or gains multiple consumers, re-run the scoping interview and
the full service path takes over.

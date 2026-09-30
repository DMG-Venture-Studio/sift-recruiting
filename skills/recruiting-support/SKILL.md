---
name: recruiting-support
description: Elicit a candidate's preferences, format job descriptions to the contract, rank one side against the other, and read the marks. Use when placing a candidate, adding job descriptions, or asked which roles fit a person. Not for sourcing → posted-demand; not for the served surface → recruiting-service.
generated_from: hand-built
---

# Recruiting support — niche-executive matching, in process

This practice places senior, niche executives, where a candidate's preferences carry as much
weight as their history. Embeddings live in a script you run, not
behind a service.

**The division of labor is the whole design.** You do everything that takes judgment — reading a
résumé, eliciting what the candidate wants, hunting job descriptions, judging a company, reading a
ranking. The rendered scripts do the one thing judgment cannot: compute embeddings and similarity.
Never estimate a similarity yourself; never let a script decide what a candidate wants. The scripts
are generated, never edited by hand (`references/verb-index.md`).
`why:` `docs/decisions/2026-09-22-recruiting-support-rulings.md`

## What to do, by situation

| The user wants | Do |
|---|---|
| To place a candidate | Read the résumé yourself, then **elicit** — `references/elicitation-playbook.md`, every time. Shape per `references/candidate-profile-contract.md`. |
| Job descriptions added | Format each to `references/jd-input-contract.md`, one file per role; check it by reading it (`references/what-nothing-checks.md`); place it in `pool/<candidate>/`. |
| "Which roles fit this candidate?" | `pool/<id>.search.json` first: over 14 days, or null, means search first. Then `scripts/match.py rank --query profiles/<id>.json --pool pool/<id>/ --contract contract.json` (`--json` for a consumer); read it by `references/reading-a-ranking.md`. |
| A role opened — who to float? | The same verb with `--query pool/<candidate>/<role>.json --pool profiles/`. A role's query-relative remote override cannot fire this way; read remote posture off the record. |
| The pool checked for life | `scripts/verify.py verify --pool pool/<id>/ --archive archive/`: each record's own `verifier` first, the URL after, never closed on a fetch failure; stale past 60 days, closing within 14. |
| Which embedding setup | `scripts/calibrate.py --bakeoff` over the real pool; write the winner to `embedding.json`, commit the table, re-render. |
| "Can I trust this ranking?" | `scripts/calibrate.py --ablate <domain terms>` — you choose the terms; `references/comparison-floor.md`. |
| A company vetted | `references/company-research-moves.md`; the contract has fields for what you find. |

Run scripts with `uv run --script` from the plugin root. What you do with a pair is not recorded here: there is no judgment ledger, and a rank never
learns from earlier rows.

## Outreach floors — every act toward a person, in order

1. **Draft first**, as prose for the operator to review.
2. **Inactive on creation.** Nothing sends because it was created.
3. **Confirm before enrolling or activating** — a separate, explicit act.
4. **Cost stated, before and after**, from `bindings.json`'s declared cost.
5. **Warmth stated, never inferred** — from the relationship record, never a tool's output.

Audience flavors the draft; only warmth carries a floor.

## The warmth record

`relationships.jsonl`: one line per entity; `warmth` is `warm` or `cold`; `basis` is required; only
a person's own statement may write a line. **An entity with no line reads `cannot_check`, never
`cold`.** `references/relationships-contract.md`.

`bindings.json` is suggested, never required (`references/bound-tools-and-scope.md`).

## Read next

`references/input-contract.md` and `references/what-nothing-checks.md` before any JD touches the
pool; `references/reading-a-ranking.md` and `references/comparison-floor.md` before interpreting
any `rank` output; `references/categories.md` for the four categories every motion reads.

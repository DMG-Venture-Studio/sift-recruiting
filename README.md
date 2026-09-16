# sift-recruiting-support-edition

> **Proprietary — all rights reserved.** See `LICENSE`. Access — including to the served MCP endpoint — conveys no rights beyond limited evaluation; outputs (rankings, marks, briefs) are for internal evaluation only.

Niche-executive recruiting support, built to the sift scoping interview's own verdict
(`no-infra.md`): at hundreds of roles and a few queries a day, embeddings match in-process —
no store, no service, no bill.

A Claude plugin. Eleven skills carry the domain judgment — `.claude-plugin/plugin.json` is the
list, and the one to trust, because it is what the plugin loader actually reads. The three a
first-time reader wants are `recruiting-support` (preference elicitation, the JD input contract,
company research moves, how to read a ranking), `posted-demand` (how to hunt and verify postings
on employers' own boards, and the agency rule that keeps a fishing trip out of the pool), and
`role-brief` (turning the result into a brief prepared for one named reader making one decision).
Ten scripts under `skills/recruiting-support/scripts/` compute what judgment cannot — embeddings,
similarity, marks that never filter silently, and one validated path into the judgment ledger.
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

Then act on a pair with `float.py` (which records the judgment through `record.py`), or build the
whole bench's state with `board.py build`. Record every float/pass/place/decline the day it
happens — `judgments.jsonl` is the ground truth every later improvement is built from, and
`train.py` unlocks at thirty two-sided rows.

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

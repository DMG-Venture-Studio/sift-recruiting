# sift-recruiting-support-edition

Niche-executive recruiting support, built to the sift scoping interview's own verdict
(`no-infra.md`): at hundreds of roles and a few queries a day, embeddings match in-process —
no store, no service, no bill.

A Claude plugin: the `recruiting-support` skill carries the domain judgment (preference
elicitation, the JD input contract, company research moves, how to read a match), its bundled
script computes what judgment cannot (embeddings and similarity, with preference annotation that
never filters silently), and `mcp/server.py` exposes the same three capabilities as MCP tools for
an agent that speaks protocol. The pool is a directory of JSON files conforming to
`skills/recruiting-support/references/jd-input-contract.md`.

Quick start: format JDs to the contract → `match.py validate` → drop in `pool/` → build the
candidate profile via the elicitation playbook → then match in either direction:
`match.py match --profile <p.json>` (candidate → roles) or `match.py match --jd <jd.json>`
(role → bench, the recruiter's primary motion). Record every float/pass/place/decline with
`match.py record` the day it happens — the judgments file is the ground truth every later
improvement is built from.

Generated-by-hand as the worked example for sift's exit-ramp deliverable
(DMG-Venture-Studio/dmg-sift#389); when the pool outgrows ~10k items or gains multiple consumers,
re-run the scoping interview and the full service path takes over.

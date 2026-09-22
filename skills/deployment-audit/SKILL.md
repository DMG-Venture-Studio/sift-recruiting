---
name: deployment-audit
description: Audit the deployed service on Fly — the volume, what changed when, whether the served code is current — and a consumer's egress against the declarations. Use when asked whether an agent really called this, who wrote rows, or what is in the pool. Not for the local bridge → mcp-local-test.
generated_from: hand-built
---

# Auditing the deployed service

Answer with measured output or do not answer; every answer from memory about the hosted service
has been wrong in a different direction.
`why:` `docs/decisions/2026-09-22-deployment-audit-rulings.md`

## The one thing to know before you start

**This deployment cannot tell you who called it** — structurally: one shared bearer with no scopes
or issuer, no logging middleware (the access log's peer is always the Fly proxy), no author or
session field on any row, and log retention of one boot window. An audit establishes **what** is
on the volume and **when** a file last changed, never **who**. Say so at the top of any finding.

## The order that works

1. **Metadata first, without touching the machine.** `scripts/machine-metadata.sh` — app and
   machine state, the log window, volume snapshots. Costs nothing, starts nothing.
2. **Is the served code current?** `scripts/served-sha.sh` compares `/health`'s SHA against
   `origin/main`; needs the bearer and wakes the machine like any caller. Run it before trusting
   any other finding.
3. **Read the code before the data.** What a tool can do bounds what any caller did: the served
   tools are `../recruiting-service/references/tool-contract.md`; the greps and the negative
   control are `references/write-audit-greps.md`.
4. **Served skills match the lock.** One `SKILL.md` plus `_manifest` per skill directory, counted
   live, each matching `skills-lock.json`'s stamp.
5. **Ask the machine what it thinks it has** — `state://contract` — before you go and look.
   `references/reading-the-machine-state.md`.
6. **Volume last, and only if you must.** `scripts/volume-inventory.sh` starts the machine, reads,
   and stops it: a production action.

What the served surface owns, and why "who wrote these rows" traces to a commit rather than the
deployment: `references/wave-5-declarations.md`. What this machine can reach (nothing):
`references/reachable-hosts.md`.

## Auditing a consumer's egress conformance

This audit is about a **consuming agent's own leg**: did it reach only what `connectors/*.json`
declares? Never accept the agent's own word about itself. Ask for a run record per
`connectors/run-record.schema.json` — one row per outbound request with `host`, the `declaration`
and `declaration_version` it believes covers it, `outcome`, whether containment refused it, and a
`witness` mark (`self` or `pin`) — plus `bound_policy`, the egress allowlist read from its
platform's control plane.

    uv run --script skills/deployment-audit/scripts/egress-audit.py audit --record <path>

It derives the declared set from `connectors/*.json` and reports four groups by witness; a host the
platform binds but no declaration names is the one hard failure. It refuses by name. `references/worked-run-record-2026-09-14.json` carries one of each. **A
clean report is evidence about the consumer's platform bindings, not a promise about its
behaviour.**

## Contamination, and timestamps

Starting the machine or opening SSH writes lines into the log you are reading. **Disclose every
action you took**, with timestamps, so the next reader can subtract you.

A file mtime is the **last** write and says nothing about earlier ones. It can be *consistent
with* a window; it attributes nothing. Say "consistent with, and nothing contradicts it", never
"proves".

## Read next

`references/fly-metadata.md` — every metadata surface and the four missing;
`references/worked-audit-2026-09-04.md` — the audit this skill came from.

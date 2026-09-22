# `deployment-audit`: the rulings its body used to narrate

**Date:** 2026-09-22 (moved out of `skills/deployment-audit/SKILL.md` for the §10.1 budget;
each ruling keeps its own date)

- **Built 2026-09-04** from a live access audit (`references/worked-audit-2026-09-04.md`) that
  refuted one claim, confirmed two, and established that caller attribution is impossible on this
  deployment.
- **`/health` reports the SHA and branch its image was built from (#26).**
- **`state://contract` beats a guess about the volume (#62)**; `reload_inputs()` used to sit
  beside it and is gone (#157) with no read-only replacement.
- **Egress conformance (#161, owner's ruling 2026-09-14)** — the agent's own word about itself is
  the one testimony this audit never accepts, because in the case that matters the witness is the
  system that just failed. The bound policy is read from the platform's control plane, host by
  host.
- **Wave 5** — no composed lifespans, the scope rule, which surfaces are on the tool list; "who
  wrote these rows" traces to a commit rather than the deployment
  (`references/wave-5-declarations.md`).

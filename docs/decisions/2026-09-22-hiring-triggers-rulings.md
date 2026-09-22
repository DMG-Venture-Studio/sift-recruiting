# `hiring-triggers`: the rulings its body used to narrate

**Date:** 2026-09-22 (moved out of `skills/hiring-triggers/SKILL.md` for the §10.1 budget; each
ruling keeps its own date)

- **Built 2026-09-07** (#19, wave 4): spec §0 steps 1–3 and §4.3; the understanding layer is
  `references/source-rules.md`, the record is `references/target-contract.md`.
- **This repository fetches nothing (#156).** The consuming agent's own toolset builds every call
  from the three declarations — the #95 move for Apollo, applied to boards, EDGAR and the wires.
  The deleted `newswire_fetch` used to merge same-headline items across feeds (`_merge_key`,
  case- and punctuation-insensitive) and name `refused_feeds` and `empty_feeds`; the agent now
  does both.
- **A feed's kind is a claim about the feed, not the item** — measured 2026-09-07: all 19 items on
  `globenewswire/financing` arrived `growth_round`, and among them were two Nasdaq inducement-grant
  notices, a distribution agreement and a mining company paying its annual BLM claim fees.
- **EDGAR's filing date is not the event date** — Netcapital's two 8-Ks were filed days after the
  resignations they reported; the corrected date moves `decays`.
- **EDGAR full-text search caps at 100 hits and does not paginate**; Form D volume exceeds that
  daily, so a window is a sample.
- **A profile with no plan refuses by name (#24)**; `scope: []` marks an unscoped run.
- **The fence enforces `confirmed_by: null` (#78)** in `skills/so-what/scripts/pairs.py`; the
  first two honesty rules are spec §11's does-not-count list.
- **A `buyers` row needs an `counterparty_id` (#131)** — the person is always the lookup, never the
  release's own text.

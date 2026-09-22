# Reading the served tools — lanes, warnings, and the state resources

Continues `references/tool-contract.md`: the per-lane shape, `warnings`, what `state://contract` and `load_corpus` rebuild, and the version a pinned copy compares against.

## Lanes — a laned profile's own ranking, coverage and judgment (#153)

A profile whose `search_plan.lanes` (`skill://search-init/SKILL.md`) carries a `kept` lane never
loses the plain, whole-pool/whole-window reading a one-lane practice already sees — every field
this file already documents means exactly what it meant. What is added sits beside it:

- **`match_roles`'s `lanes`** is one entry per kept lane: `lane_id`, `label`, the same shape `_cut`
  gives the top-level ranking (`rows`, `ranked_from`, `provenance_note`, `excluded`,
  `warnings`), but ranked over the pool narrowed to records this lane's own titles or functional
  focus match (`skill://posted-demand/SKILL.md`'s matching-by-function paragraph) — never the whole
  pool re-sorted, and never the top-level ranking's own rows filtered after the fact. A lane with no
  matching pool record refuses by name in its own entry rather than failing the whole call.
- **`coverage_report`'s `lanes`** is one reading per kept lane, over `sourcing.jsonl` rows scoped to
  `<candidate>/<lane id>` (`skill://posted-demand/references/sourcing-jsonl.md`), against that
  lane's own `expected_thickness` — never the whole-window reading re-labelled. This is the fix for
  the class this ticket names: a thin lane inside a thick window used to read `HEALTHY`.

None of this reaches an unlaned profile at all: `_kept_lanes` on a profile with no `search_plan.
lanes` (or none `kept`) returns nothing, and every reply above is exactly its 2.2.0 shape.

## `warnings` — read them, and pass them on

`match_roles` returns a `warnings` list beside the rows. **It is never a refusal** — every warning
is on a ranking worth running. Each names a fact that changes what the result *means* and that no
reader of the rows can recover afterwards:

- **the profile is not marked `elicited`** — its preferences were never confirmed through the
  playbook; do not float this candidate on the strength of them
- **the profile has no `resume_source`** — the narrative that was embedded came from a conversation,
  an email body, or a description. The ranking cannot tell you how good its own input was
- **the profile states no preferences** — no row carries a mark, and absence means "never asked"
- **fixtures were ranked** — named by id. These are example records, not live openings, and
  presenting one as a real role is the exact failure this key exists to stop

An empty list means none of the above applied; it is not a quality score. Surface these to your user
in your own words — a warning absorbed silently is the same as one that never fired.

## `state://contract` — what you bring, and what this machine rebuilds

**Read this before you decide what to carry.** One resource, `state://contract`, served from
`mcp/state_contract.json` beside the server. Three sections, and the first is the shape of the other
two:

- **`owned`** is an empty list, and it is empty by ruling rather than by accident. The served
  surface owns no durable state (owner, 2026-09-07, verbatim on #13). There is nothing on this
  machine that is the only copy of anything.
- **`expected_from_agent`** is every working file **you** own in **your** repository, one entry per
  block: `pool` (the JD corpus, since #118 — tracked in git and written by you), `targets`,
  `bench` (`profiles/`), `sourcing`, `judgments`, `relationships`, `scoping_session`. Each carries `path`, `is_dir`, a `schema` naming the document that states the
  shape (never restating it), and `fields` — which of that record's fields are the only copy of
  something (`owned`) against which are a dated snapshot of somewhere else (`cached`), with the
  reason for each. `rules_declared: false` means that block has not had the conversation yet, which
  is not the same claim as every field being owned.
- **`derived`** is what this machine rebuilds and you should never carry — the embedding caches, the
  index one ranking builds, the ranking traces — each with the call that rebuilds it and why holding
  a copy would be wrong.

**The target contract's Owned/Cached rows live here now.** They were in
`../../hiring-triggers/references/target-contract.md` until #62; that file cites this manifest and no
longer states them, so there is one home rather than one per contract document (dmg-sift#609, #59).

**Descriptive only, and this is the part to plan around.** There is no sync protocol and no tool
that writes a file you own — the same ruling. `load_corpus(records)` is the only direction there is
(#157: the clone and `reload_inputs` are both gone) — you push a corpus BY VALUE and get a digest
back, which is an arrival, not a re-read of anything. Nothing here reaches back to you, and a
change to `skills/` or `mcp/` is still a redeploy (`../../../deploy.md`). An `expected_from_agent`
entry is **not** a promise that a tool here reads that block: `targets`, `relationships` and
`scoping_session` have no reader on this served surface at all — the skills read them through the
filesystem — and the manifest is where you find out which is which before you build on one.

**The manifest is scanned before anything from it is served.** Every string leaf goes through the
same contact-shape patterns `tools/check_targets.py` runs over a target, and a hit refuses by JSON
path **without repeating the value**. A manifest of field names should never trip it; the scan is
what makes that a checked fact rather than a confident sentence.

### `load_corpus` — the one way a corpus reaches this machine (#157)

**What replaced the clone and `reload_inputs`.** There is no path in the other direction any more:
you do not write into a repository this machine pulls from, you call `load_corpus(records)` with
the pool or bench records you are about to rank against, and it hands back `corpus_digest`,
`count` and `expires`. That digest is what `match_roles`, `match_bench` and `calibrate` take as
their first argument. Push the same records again — same content, any order — and you get the same
digest back; change one record and you get a different one.

**Cached, not stored.** A loaded corpus lives under its digest for `CORPUS_TTL_HOURS` hours and is
free to be scrapped sooner — there is no lock, no reservation and no notification when it goes. A
`corpus_digest` a ranking tool no longer recognizes refuses by name (`corpus '<digest>' not
loaded`); the remedy is always the same, call `load_corpus` again, never to coordinate with
whatever else may have called it. Two callers pushing different corpora land at two different
digests and cannot collide by construction — the digest itself is content-addressed scoping, and
there is no bearer identity on this surface to scope by instead (`state://contract`'s own readme
says why: one shared token, no per-caller identity at all).

**`pool_stats` no longer returns `commit`.** There is no clone for a commit to name; the closest
equivalent honest statement is "the records I handed `pool_stats` and `load_corpus` a moment ago,"
which you already hold.

## `state://skill-versions` — the version a pinned copy compares against

One resource, `state://skill-versions`, computed fresh on every read from `contract.json`'s own
`version` and `skills-lock.json`'s per-skill entries — never a static file inside a skill directory,
so a version bump never touches (or drifts) a skill's own `tools/relock.py` hash. Two fields:

- **`contract_version`** — this whole server's own `contract.json` version, one value shared by
  every skill: a served reply's shape is this server's contract, not one skill's own.
- **`skills`** — one entry per directory under `skills/`, each `skills-lock.json`'s own `sha256`,
  `verified` and `stale_after_days`, verbatim (`mcp/skill_version_test.py` asserts the two never
  drift).

A consumer that downloaded a skill's `_manifest` and kept its own copy compares this resource's
`sha256` for that skill against what it kept: unequal means the served skill has moved since the
copy was taken, and `contract_version` says how far the whole surface has moved with it. Refuses by
name when `skills-lock.json` cannot be read, or is missing an entry for a directory this server
finds under `skills/` — the same drift `tools/relock.py` reds on.

**Why not on the auto-generated per-skill `_manifest` itself.** `SkillsDirectoryProvider`'s own
`_manifest` resource (`skill://<name>/_manifest`) is generated by `fastmcp`, not this repository,
purely from what it finds on disk (`path`, `size`, `hash` per file) — extending its shape means
subclassing or forking that provider, which is the rebuild #159's own scope note rules out. A
sibling resource, computed here, states the same fact without touching vendored code.

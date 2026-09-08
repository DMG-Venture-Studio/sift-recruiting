# Ask the machine what it thinks it has, before you go and look (#62)

Two surfaces answer without an SSH session, and either one beats a guess about the volume:

- Read the **`state://contract`** resource. It is the machine's own statement of what it owns
  (nothing), what it expects the practice to bring, and what it rebuilds. Compare its
  `expected_from_agent` blocks against what the image and the volume actually carry — a block
  declared there and absent on disk is the ordinary state on this deployment, not a finding
  (`.dockerignore` keeps `profiles/` and `judgments.jsonl` out of the image on purpose), but it
  is the state you should be able to *state*, not discover.
- Call **`reload_inputs()`**. One row per declared input with `present`, `count` and `sha256`
  under `after`, plus a `snapshot` object to carry. This is the cheapest honest answer to "is
  this machine reading what we think it is reading", and it costs one request and no SSH
  session. It is **read-only and pure compute** — it refreshes nothing and remembers nothing.
  Pass a previous call's `snapshot` back as `since` to get `before`/`changed`; with no `since`
  every `changed` is false, which is the absence of a comparison and not the absence of a
  change. **Note for an auditor specifically:** since the baseline is the one YOU carry, two
  calls of your own bracket exactly the window you are auditing, and no other holder of the
  bearer token can consume your comparison out from under you. `changed: false` still never
  means *this machine is current with the repository* — only the served SHA (check 2)
  answers currency.

Both are new in `contract.json` 2.1.0, and both are read-only — running them is not a
production write, though `reload_inputs` will wake a stopped machine the same way check 2 does.

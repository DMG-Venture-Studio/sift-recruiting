# Ask the machine what it thinks it has, before you go and look (#62)

One surface answers without an SSH session, and it beats a guess about the volume:

- Read the **`state://contract`** resource. It is the machine's own statement of what it owns
  (nothing), what it expects the practice to bring, and what it rebuilds. `expected_from_agent`
  names every working file the practice owns *in the practice's own repository* — never on this
  volume (#157) — so there is nothing on disk here to compare those blocks against any more; the
  block declared and the file existing are now two different repositories by construction, not
  a finding to chase.

**`reload_inputs()` is gone (#157), and there is no read-only replacement for what it answered.**
It used to be the cheapest honest answer to "is this machine reading what we think it is reading"
— one row per declared input, `present`/`count`/`sha256`, a `before`/`after`/`changed` a caller
could bracket a window with. There is nothing left to ask that question of: a corpus is not on
this machine at all until a caller pushes one with `load_corpus(records)`, and what that call
caches is exactly the records the caller handed it, by construction — an auditor who wants to
confirm "the machine sees what I pushed" pushes a known corpus and reads its own `corpus_digest`
back, which is not remote-auditable in the way `reload_inputs` was, because it requires holding
the records already. What `reload_inputs` never answered either — *is this machine current with
the repository's served CODE* — is still `served-sha.sh`'s question (check 2), unaffected by any
of this.

`state://contract` is read-only — reading it is not a production write.

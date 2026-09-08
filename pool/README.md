# `pool/` — the job descriptions this practice ranks against

One role, one JSON file, named `<company-slug>--<role-slug>.json`. **The contract is
`../skills/recruiting-support/references/jd-input-contract.md`** — read a record against it before
it enters this directory, and check it with the served `validate_record` tool, which says what it
did not check.

**You write these, in your own clone of this repository.** Commit, push, then call
`reload_inputs()`; that is what brings a record to the deployed machine, which reads a clone and
writes nothing you own. Worked examples: `../skills/recruiting-support/assets/example-jds/`.

This directory is tracked in git — a job description is a public posting. Two things beside it are
not: the `*.embeddings.json` cache (derived, `.gitignore`d) and the whole directory in a published
image (`.dockerignore`, which is about a registry and not about git).

**A record whose `poster` is `agency` never enters this directory.** It becomes an
`agency_posting` event on the employer's target, or a named drop in the sweep report. The rule and
both branches are in the contract above.

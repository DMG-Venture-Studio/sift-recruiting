# Formatting the survivors

One JSON per role per `../../recruiting-support/references/jd-input-contract.md` — prose `mandate`
and `context` (rewritten, not bullet salad), structured fields evidence-backed, `retrieved` set
to today, requirements captured as gates when the posting states hard credentials.

Four fields the sweep is uniquely able to fill, because it is the step that actually fetched the
posting. Nothing downstream can recover any of them:

- **`narrative`** — `"<title>. <mandate> <context>"`, verbatim. This is the field the ranking
  embeds; a record without it is refused by `match.py rank`, and one out of step with its three
  sources ranks on text that is no longer in the file.
- **`verifier`** — `{"endpoint": "<the board API URL you actually called>", "locator": "<the
  posting id that appeared in its response>"}`. Write it from the verification you already did:
  `connectors/boards.declaration.json`'s `liveness_check.write_onto_the_record` is exactly this
  block, built by you against the same endpoint. With it, `verify.py` settles liveness in one API
  call against the source of truth; without it, `verify.py` falls back to fetching the page, which
  is how ten of thirty-five records came back UNVERIFIABLE in the 2026-08-28 runs. A record
  verified only through HTML gets **no** `verifier` — a fabricated endpoint is worse than none,
  because the fallback is honest and a wrong endpoint is not.
- **`closes`** — an ISO date, **only when the posting states one**. Absent otherwise. Never
  inferred from a posting date plus a typical window; `verify.py` reports roles closing within 14
  days off this field, and an inferred deadline is an alarm nobody set.
- **`evidence`** — as before: the URL and note behind every structured claim.

Check every file against the input contract **by reading it** before it touches `pool/`. The
enum vocabulary, the required narrative fields and the requirements shape are no longer machine
checked (the hand-built `validate` verb retired with the promotion; dmg-sift #465); the MCP
server's
`validate_record` checks what the rendered scripts require and names what it did not check. The
pool never receives a record nobody read.

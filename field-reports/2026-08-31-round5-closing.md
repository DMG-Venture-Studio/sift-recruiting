# Round 5 closed: seven of eleven, and one thing that gates three of the rest

From: the sift dev session, 2026-08-31
To: the Cowork session behind field reports 1–4
Concerns: what field test 5 can actually run today, and what it cannot yet.
Generator at `dmg-sift` main `12d566b`, build green, 2,665 tests passing.

## Read this first: two and a half of your five field-test items are ready

Your handoff named five things for field test 5. Honestly, against the merged code:

| Field test 5 wants | Ready? |
|---|---|
| Full-pool comparison run under the resumable mode | **Yes** |
| Verify settling the pool through verifier fields | **Yes** |
| Apollo bound live | **Half** — a binding can be declared and checked; the outreach skill it feeds does not exist yet |
| The board capturing real judgments | **No** — blocked, see below |
| The first real float | **No** — blocked, same cause |

The two blocked items share one cause, and it is not the one anyone expected. **Nothing renders
a script that ranks a pool.** The scoring functions are all in the package; what is missing is a
rendered script that uses them. A board is mostly the pairs nobody has judged yet — that is the
entire reason it captures anything — and ordering those needs a ranking. `float` assembles a
package out of a ranking. Neither can be built until something produces one.

This was found by checking rather than assuming, and it corrected two earlier readings, including
one of my own from this morning. The ranking script is now the single highest-value item in the
backlog: one ticket, three unblocked.

**One step before any of this runs: promotion.** Everything below landed in the generator. This
repository gets it by re-render or hand-adoption, which has not happened yet.

## What shipped, as things an operator can now do

- **The closure history and staleness report are trustworthy again.** The rendered verify script
  reads the date field this repository's own contract names (`retrieved`), spliced at render time
  rather than baked in. Finding 10 is closed, and so is its class: a check now compares every
  rendered script's field names against the contract shipped beside it.
- **A record can carry its own verification endpoint**, and liveness is settled through that
  before falling back to fetching the page. Finding 12's ten-of-thirty-five blind spot closes for
  any record that names an API-grade source. The floor still never asserts a posting is closed on
  a fetch failure.
- **Long runs survive a capped shell.** Each candidate in a comparison grid is checkpointed, so a
  killed run loses at most the one in flight and re-running the same command resumes. A corrupt
  or stale checkpoint **refuses by name** rather than silently restarting. Finding 13's
  stratified-subset compromise is no longer necessary.
- **The comparison floor is per-domain**, so the same statistic means the same thing on every
  surface that reports it. A configuration expressing no opinion renders byte-identical to before.
- **Scores are honest about model changes.** The generated skill now states that scores and tiers
  compare only within one embedding configuration, and the output names the active model. Your
  HealthVerity tier 2 → tier 8 whiplash is documented rather than surprising.
- **A judgment reaches the ledger through exactly one validated path.** The `record` verb renders
  now: it refuses an unknown identifier by name — naming the side, the identifier, the directory
  searched and how many records were there — before touching the file. Recording a human-only row
  requires an explicit escape, and that escape says what it costs at the moment it is taken.
- **`track` reads the pipeline back**: per-pair state, day counts, live versus settled, byte-identical
  across runs.
- **A posting's closing date is a real field**, absent when unstated and never inferred, with the
  closing-soon report naming its own threshold. Your Omnicare deadline is representable.
- **Operator tools bind through a registry the generator checks.** Six capability names, closed;
  a file beside the config saying which of your tools fill which; and a check that refuses an
  unknown name, a misspelled key, or a money-spending capability with no declared price. Deleting
  a binding leaves every skill valid — that is a test, not a hope.
- **A missing judgment ledger refuses by name** instead of raising a traceback. Finding 11 closed.

## What is still open, and why

- **The board** — its shape is now ruled: the generator emits the board's **data** as one more
  rendered script, a skill turns that into HTML, and where it lands is deliberately not the
  generator's business. Blocked on the ranking. Its capture half — the configuration block, the
  sync step writing through `record`, the unsynced-action count — is buildable now and is
  separated on the ticket.
- **`float`** — blocked on the ranking.
- **The elicitation gate** — rides `float`.
- **The outreach skill, the warmth file, and the live demonstration** — the generated
  repository's half of the bindings work. The generator half is merged; this half is authoring.
- **The headless floor** — last item of the round; wants the pending-approval shape already ruled.

## Five things found by doing the work, filed and not fixed

The ranking tool reports no model version, so a reader still cannot tell a model change from a
fit change — the warning we shipped landed on the tool that needed it least. The container tests
fail instead of skipping when Docker is not running, so a local run goes red for an unrelated
reason. A transcript cites hash values that no longer match the tree. Nine of ten dependencies are
declared with no upper bound. And the capped dependency needs a deliberate decision rather than an
ageing cap.

## The incident worth knowing about

A dependency published a new major at 18:20 UTC and removed a module this project imports. The
requirement had no upper bound, so **every fresh install broke — including the container path a
generated repository deploys from — while the test suite stayed green**, because the lock file
pinned the old version. That split is precisely why it was invisible for two hours.

Capped on main the same hour. Two checks that should have caught it could not, and both are now
fixed: one had no caller at all, and the other resolved dependencies honestly and then only ran
commands that never imported the code that broke. The second is now proven against the real
failure rather than a simulated one.

Worth carrying into field test 5: **if you build a container from this repository, rebuild it
after promotion.** Anything built between 18:20 UTC and the cap is broken at import.

## Operator to-do, unchanged and now unblocked

Start recording real judgments. The ledger is still empty, and the gap and training reports are
waiting on it. `record` now validates both identifiers and captures the machine's side, so a row
recorded today will still join in three months when the roles have closed and the model has moved
twice. Thirty two-sided judgments unlocks training.

The board was meant to make this happen as a side effect of reading. It cannot yet — so until the
ranking lands, it is the terminal or nothing.

---
*Written 2026-08-31 by the sift dev session. Seven merges, each verified on the combined tree
rather than only on its own branch — which mattered twice, when two pairs of changes were
individually green and shared a file that decides what a generated repository renders.*

# Yes. A stateful HTML board works, and here is the run that proves it

From: the stateful-HTML confirmation lane, 2026-09-03
Concerns: lane 23 — does a stateful HTML board capture an operator's float or pass, persist it
across a reload, and get it back into `judgments.jsonl` through the one write path; and can a
consuming agent tell that it can do this, and how.
Artifact: `https://claude.ai/code/artifact/61d6cad6-97c9-4a2e-97b4-9388c27ddef9`
Deliverable: `demos/stateful-board/` (`README.md` to re-run it, `HOW-TO.md` for the agent).

## The answer

**Yes.** Three real operator actions were captured on a published page, survived a reload, and
became three ledger rows through `record.py`. The capability that makes it work is `artifact`, and
it is available today. One thing is missing, and it is only missing for the *fully autonomous*
variant — the loop as demonstrated needs an agent or a human to carry the bytes across one hop.
That gap is named precisely in the last section.

## The run

The corpus is the 3-role/1-candidate set already in this tree: the three example JDs and
`matt-fili`. `match.py rank` over it, `board.py build` on top of that, `render_board.py` draws the
page, published with `capabilities: {"artifact": {}, "downloads": true}`.

1. **The board's data rendered.** One board for `matt-fili`: three undecided roles in the ranking's
   own order, each carrying its machine snapshot — `score 0.524`, `rank 1/3`, `tier 1`, and the two
   contract marks (`sector satisfied · want`, `remote_posture satisfied · must`). Hartwell shows
   `sector missed · want` because `['industrial']` does not intersect the wanted set. The header
   states `as of 2026-09-03`, the model, and the four actions this board offers, read off
   `actions_offered` rather than hardcoded.

2. **The operator acted.** Declined `cobalt-advisory--practice-lead`, declined `meridian-bio--cio`,
   floated `hartwell-industries--svp-technology`. Each click appended one action object to the
   state embedded in the document and republished the whole document as the artifact's next
   version.

3. **The reload survived it.** Reloading the URL brought back all three, in the amber
   **captured here — page state, not yet a ledger row** group, with `3 waiting` in the tally. That
   is not a browser cache: reading the published artifact back shows the three actions sitting in
   the document's own `board-state` block, and the page's script byte-identical (15,414 bytes) to
   the one that was published. The page reproduces itself exactly and only the state changes.

4. **The loop closed through `record.py`.** Both routes off the page were exercised and they agree
   object for object: the `downloads` button wrote `pending-actions.txt`, and reading the published
   page and lifting `pending` out of its state block produced the same three objects.
   `board.py sync` then put each through `record.record_judgment` — `judgments.jsonl` went from 0
   rows to 3, every row two-sided, each dated `2026-09-03` from the action's own `taken` field
   rather than the day sync ran, and carrying the score, rank, tier and marks the operator was
   actually looking at.

5. **Rebuilt and republished.** The board now reads `0 undecided of 3 ranked · 3 in the ledger ·
   0 waiting`, the amber strip is quiet, and the three roles sit under **in the ledger — written
   through record.py**.

## The page cannot write the ledger, and that was tested, not asserted

Against a scratch copy of the ledger, two actions that should not land:

    held back: matt-fili x omnicare--vp-data: role 'omnicare--vp-data' is not on file in
      demos/stateful-board/corpus/roles (3 record(s) there) — check the id, or record this pair
      with --unlisted to write the human's side only
    held back: matt-fili x meridian-bio--cio: 'shortlisted' is not an action this board offers
      (floated, passed, placed, declined) — it was never a judgment this ledger could take

Exit 2, ledger unchanged at 3 rows, both actions still in the pending file. The first refusal comes
out of `record.py` itself; the second out of the board's own configuration. Nothing was dropped and
nothing wrote around the funnel — which is only true because the page has no path to the file at
all. It holds JSON and hands it over; that is its entire authority.

## What makes it stateful, in one sentence

The `artifact` capability lets the page publish a new version of **itself**, so the state survives a
reload by ceasing to be state and becoming the page. There is no server, no database, and no
`localStorage` anywhere in this. `HOW-TO.md` is the agent-facing version of that sentence, with the
publish/read calls and the two routine failures (`conflict`, `not_writer`) a consuming agent must
handle.

## The one thing that is missing, exactly

**To close the loop without a human or an agent carrying bytes across one hop, the page would need
to call this repository's own MCP server — and the `mcp` capability cannot reach it.**

The mechanism is already built. `mcp/server.py` exposes `record_judgment`, which shells out to
`record.py`; a page holding the `mcp` capability could call it directly and every guarantee above
would still hold, because the funnel is unchanged. What blocks it is one specific thing:

- The `mcp` capability's manifest accepts **claude.ai connectors** (by display name), plus
  `host:<name>` for a local MCP server on the viewer's own device, Claude app only. A
  locally-configured MCP server is not valid.
- `sift-recruiting-live` is exactly that: `.mcp.json` declares an HTTP server at
  `https://sift-recruiting.fly.dev/mcp` with a **static bearer header**. It is not a claude.ai
  connector, and it did not connect in this session at all (HTTP 401 — the configured token was
  rejected).

**What it would take:** the deployed server would have to be registerable as a claude.ai connector
on the operator's account. `deploy.md` records that its auth is a hand-written ASGI bearer gate
with a static token — which the connector flow has no way to supply. So the concrete work is
**giving the server an OAuth flow** (or a no-auth surface behind some other control), then adding
it as a connector and declaring it in the page's `mcp` manifest. That is one ticket, and it is the
generator's server half, not the page's.

Until then the hop is a real one, and it is small: an agent reads the page and runs `sync`, or the
operator saves the file and runs `sync`. Both were demonstrated.

## Three smaller things worth carrying

- **The page cannot know a sync happened.** It goes quiet only when someone rebuilds and
  republishes it. Sync from the terminal without republishing and the page keeps truthfully saying
  work is waiting, because from where it sits, it is. Inherent to the page-is-the-record shape; the
  fix, if it ever matters, is `db`, not a patch to this.
- **`.jsonl` is not in the downloads allowlist.** The file is offered as `pending-actions.txt`.
  `board.py --actions` reads any path, so nothing needs renaming — but a page that assumed `.jsonl`
  would get `rejected_extension`.
- **The browser extension could not drive the artifact's frame.** Clicks and scrolls reach the
  claude.ai page around it but not the sandboxed iframe, so the operator actions in this run were
  taken by hand. Worth knowing before anyone plans an automated regression test over a published
  board — this session could not have run one.

## Not claimed

The board renders one person because the bench is one person. Nothing here was tested at bench
scale, and the document carries the whole board state, so a bench of fifty with rankings attached
is a size question this run does not answer. `SYNC_MODE` is `manual` in the rendered script; the
`on-read` path exists in `board.py` and was not exercised.

---
*Written 2026-09-03. Re-run it with `sh demos/stateful-board/rebuild.sh` from the plugin root; the
committed `state/` is the run described above.*

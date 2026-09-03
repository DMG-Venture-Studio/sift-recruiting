# The stateful board, for the agent that will consume it

You are an agent working a recruiting practice. `board.py` gives you the bench's state as JSON.
This page turns that JSON into a surface an operator can act on, and gets their actions back to
you without either of you touching `judgments.jsonl`. Three things to know.

## 1. What makes it stateful: the `artifact` capability

The page is published as a claude.ai Artifact that declares one runtime capability:

```json
{"artifact": {}}
```

That capability lets the page publish a **new version of itself**. Nothing else here is stateful:
there is no server, no database, no `localStorage`. The board's data and every captured action live
as JSON inside a `<script id="board-state" type="application/json">` block in the document, and the
page renders itself from that block. When the operator floats a role:

1. the action is appended to the in-memory state,
2. the page rebuilds the **whole document** from that state — its own CSS and its own script are
   read back out of the live DOM by id, so the new document is a faithful copy of this one with a
   different state block,
3. `await artifact.publish(html)` stores it as the artifact's next version.

Every open view then reloads to that version. **That is the reload-survival mechanism**: the state
survives because it stopped being state and became the page. Reload, open the URL on another
machine, come back next week — the same document is served.

The page never serializes the live DOM, and it never publishes on load. A publish happens only
after somebody acts.

Two failures are routine and the page handles both. `conflict` means somebody else published
first — the shell is already reloading every view to the winner, so the page does nothing. A
read-only viewer gets `not_writer`/`not_granted` on the call, not `null` from `claude.use`, so the
page renders normally and says the action was not saved.

The page also declares `{"downloads": true}`, which is a convenience, not part of the mechanism:
it lets the operator save the pending actions as a file when no agent is in the loop. Note the
allowlist has no `.jsonl` — the file is offered as `pending-actions.txt` and `board.py --actions`
reads any path, so nothing needs renaming.

## 2. How you publish it, and how you read it back

Publish (first time — this mints the URL and sets the capabilities):

```
Artifact  file_path: demos/stateful-board/build/board.html
          capabilities: {"artifact": {}, "downloads": true}
          favicon: 🗂️
```

Republish to the same URL by calling `Artifact` again with the same `file_path` in the same
session, or with `url:` from any other session. **Always read before you republish.** Once the
operator has acted, the live version is the page's own document, not your file — your local copy
is behind, and a blind publish is refused as a conflict.

Read it back:

```
Artifact  action: "read"   url: <the artifact URL>
```

You get the live HTML. The actions the operator captured are in the `board-state` block, under
`pending` — one object per action, already in the shape `board.py sync` reads:

```json
{"candidate": "matt-fili", "role": "cobalt-advisory--practice-lead", "action": "floated",
 "note": null, "taken": "2026-09-03", "machine": { ... the snapshot the operator was looking at ... }}
```

Write those objects, one per line, to the pending-actions file.

Two things to notice about that object. `taken` is the day the operator acted **on the page**, not
the day you sync — `board.py` dates the ledger row by `taken`, so a float that sits unsynced over a
weekend still lands on the day it happened. And `machine` is the snapshot carried on the board row
the operator clicked, so the ledger records the score, rank, tier and marks they were actually
looking at, not whatever the model says today.

## 3. How the loop closes: through `record.py`, never around it

**The page cannot write the ledger and must not be given a way to.** `record.py` is the one
validated write path; `float`, `board sync` and the MCP server all go through it, and that is what
makes a typo'd identifier a named refusal instead of a corrupt row. So:

```sh
uv run --script skills/recruiting-support/scripts/board.py sync \
  --candidates demos/stateful-board/corpus/candidates \
  --roles demos/stateful-board/corpus/roles \
  --rankings demos/stateful-board/state/rankings \
  --ledger demos/stateful-board/state/judgments.jsonl \
  --actions demos/stateful-board/state/pending.jsonl \
  --as-of 2026-09-03
```

`sync` calls `record.record_judgment` once per action. What it cannot record it **holds**: the
action stays in the pending file, you get one `candidate x role: reason` line saying why, and the
exit code is 2. Nothing is ever dropped. Read the held lines and fix the cause — a role that left
the pool, an action the board does not offer, a pair with no ranking to take a machine side from.

Then rebuild and republish, so the page stops claiming work is waiting:

```sh
sh demos/stateful-board/rebuild.sh
```

The row moves out of **Captured here** and into **In the ledger**, and the amber sync strip goes
quiet. That is the whole loop:

    board.py build  →  render_board.py  →  Artifact publish
                                              ↓  operator floats; page republishes itself
                                           Artifact read
                                              ↓  pending actions out as JSONL
                                           board.py sync  →  record.py  →  judgments.jsonl
                                              ↓
                                           board.py build  →  render_board.py  →  Artifact publish

## What this shape is not good for

Reach for the `db` capability instead when the state outgrows the page: more actions than the
document should carry, per-viewer-private state, several operators editing at once, or anything you
want to query without parsing HTML. Here the page **is** the record, the bench is small, and one
operator acts at a time — which is exactly the case `artifact` is for.

`room` is the wrong tool for any of this: it reaches only whoever has the page open right now and
persists nothing.

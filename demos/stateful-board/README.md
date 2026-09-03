# A stateful HTML board over the 3-role/1-candidate corpus

Lane 23's confirmation, built and re-runnable. It answers one question: does a stateful HTML board
actually work — capture an operator's float or pass, persist it across a reload, and get it back
into `judgments.jsonl` through the one write path — and can a consuming agent tell how to use it?

`HOW-TO.md` is the answer for the agent. This file is how to run it.

## What is here

| | |
|---|---|
| `corpus/` | the three example JDs and the one profile already in this tree, copied where `pool/` is not gitignored |
| `state/rankings/matt-fili.json` | `match.py rank --json`, computed once (the first run downloads a ~100 MB model) |
| `state/board.json` | `board.py build --out` — the board's data |
| `state/judgments.jsonl` | the ledger; starts empty |
| `state/pending.jsonl` | actions captured on the page and not yet recorded |
| `assets/board.template.html` | the page: CSS, the app, and a `__BOARD_STATE__` placeholder |
| `render_board.py` | splices one board state plus the pending file into the template |
| `build/board.html` | what gets published |
| `rebuild.sh` | rank, build, render — the three commands, in order |

The split is the round-5 ruling: `board.py` emits the board's **data**, a skill draws the **page**.
`render_board.py` is that drawing half written down so this can be re-run byte for byte.

## Run it

From the plugin root:

```sh
sh demos/stateful-board/rebuild.sh
```

Then publish `demos/stateful-board/build/board.html` as an Artifact with
`capabilities: {"artifact": {}, "downloads": true}`. `HOW-TO.md` has the exact call and what to do
with the operator's actions afterwards.

`AS_OF` pins the day (`2026-09-03` by default) so two runs over unchanged inputs produce identical
bytes. Delete `state/rankings/matt-fili.json` to force a fresh ranking.

## The one rule this demo exists to keep

The page never writes `judgments.jsonl`. It holds actions as page state and hands them over as
JSONL; `board.py sync` puts each one through `record.py`, which checks both identifiers before it
appends. An action it cannot record is held in the pending file with a sentence saying why —
never dropped, never written around.

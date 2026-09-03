#!/bin/sh
# rebuild.sh — rank, build, render. The three commands behind the demo page, in order.
#
# Run from the plugin root: sh demos/stateful-board/rebuild.sh
# AS_OF pins the day so two runs over unchanged inputs produce identical bytes; the ranking is
# computed once and reused, because the first run downloads a ~100 MB embedding model.
set -eu

AS_OF=${AS_OF:-2026-09-03}
D=demos/stateful-board
S=skills/recruiting-support/scripts

# The line the page prints to the operator as the way to close the loop. One source of truth:
# it is passed to the renderer and echoed here, so the page can never show a command nobody ran.
SYNC_COMMAND="uv run --script $S/board.py sync \\
  --candidates $D/corpus/candidates --roles $D/corpus/roles \\
  --rankings $D/state/rankings --ledger $D/state/judgments.jsonl \\
  --actions $D/state/pending.jsonl --as-of $AS_OF"

if [ ! -f "$D/state/rankings/matt-fili.json" ]; then
  echo "== rank (first run downloads the embedding model) =="
  mkdir -p "$D/state/rankings"
  uv run --script "$S/match.py" rank \
    --query "$D/corpus/candidates/matt-fili.json" --pool "$D/corpus/roles" \
    --contract contract.json --json > "$D/state/rankings/matt-fili.json"
fi

echo "== build the board's data =="
touch "$D/state/judgments.jsonl"
uv run --script "$S/board.py" build \
  --candidates "$D/corpus/candidates" --roles "$D/corpus/roles" \
  --rankings "$D/state/rankings" --ledger "$D/state/judgments.jsonl" \
  --actions "$D/state/pending.jsonl" --as-of "$AS_OF" --out "$D/state/board.json"

echo "== draw the page =="
uv run --script "$D/render_board.py" \
  --board "$D/state/board.json" --actions "$D/state/pending.jsonl" \
  --sync-command "$SYNC_COMMAND" --out "$D/build/board.html"

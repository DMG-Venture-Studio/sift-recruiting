#!/usr/bin/env bash
# PostToolUse hook: a write under targets/ runs tools/check_targets.py (0.4s) at once, so a
# contradiction reds at write time instead of at the gate — the two 2026-09-18 contradictions were
# both findable on the write. Exit 2 hands the checker's output back to the agent; anything else
# is silent.
path=$(python3 -c 'import json,sys; d=json.load(sys.stdin); print((d.get("tool_input") or {}).get("file_path",""))' 2>/dev/null)
case "$path" in
    */targets/*.json) ;;
    *) exit 0 ;;
esac
cd "$(dirname "$0")/../.." || exit 0
out=$(uv run --python 3.13 --script tools/check_targets.py 2>&1); code=$?
[ $code -eq 0 ] && exit 0
echo "$out" | grep -v ': clean$' >&2
exit 2

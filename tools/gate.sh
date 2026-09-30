#!/usr/bin/env bash
# The whole gate in one command, sized to the diff — run it once before the PR, not per edit.
#
#   tools/gate.sh          # relock always; suites only when the diff touches code
#   tools/gate.sh --all    # every suite regardless of the diff
#
# relock.py already runs check_targets, so a corpus-only diff (pool/, targets/, field-reports/, …)
# needs no suite; a diff that touches pool/ or staged/ also runs `match.py validate`. Suites run
# eight at a time — most of each one's 4–11s is `uv` startup, not the test. No `set -e`: a red step
# inside a subshell once went to GitHub under a green message (docs/handoff.md, 2026-09-22), so every
# exit code here is read explicitly and the script exits non-zero if any step did.
cd "$(dirname "$0")/.." || exit 2
base=$(git merge-base HEAD origin/main 2>/dev/null || echo HEAD)
changed=$( { git diff --name-only "$base"; git diff --name-only; git ls-files --others --exclude-standard; } | sort -u)
fail=0

out=$(uv run --python 3.13 --script tools/relock.py 2>&1); code=$?
[ $code -eq 0 ] || echo "$out" | grep -vE ': (clean|within budget)' # on red, show what is not clean
printf '%-52s %s\n' "tools/relock.py" "$([ $code -eq 0 ] && echo ok || echo "FAIL ($code)")"
[ $code -eq 0 ] || fail=1

if echo "$changed" | grep -qE '^(pool|staged)/'; then
    for dir in pool/*/ staged/*/; do   # one folder per candidate's search (2026-09-30)
        [ -d "$dir" ] && ls "$dir"*.json >/dev/null 2>&1 || continue
        uv run --python 3.13 --script skills/recruiting-support/scripts/match.py \
            validate --pool "$dir" --contract contract.json >/dev/null 2>&1; code=$?
        printf '%-52s %s\n' "match.py validate $dir" "$([ $code -eq 0 ] && echo ok || echo "FAIL ($code)")"
        [ $code -eq 0 ] || fail=1
    done
fi

corpus='^(pool|staged|archive|profiles|targets|field-reports|docs|\.parallel)/|^(sourcing|relationships)\.jsonl$'
if [ "$1" = "--all" ] || echo "$changed" | grep -vqE "$corpus"; then
    # shellcheck disable=SC2016
    ls mcp/*_test.py tools/*_test.py skills/*/scripts/*_test.py | xargs -P8 -I{} sh -c '
        out=$(uv run --python 3.13 --script "$1" 2>&1); code=$?
        printf "%-52s %-4s %s\n" "$1" "$([ $code -eq 0 ] && echo ok || echo FAIL)" "$(echo "$out" | grep . | tail -1)"
        exit $code' _ {}
    code=$?
    [ $code -eq 0 ] || fail=1
else
    echo "suites skipped: corpus-only diff (relock ran check_targets)"
fi

exit $fail

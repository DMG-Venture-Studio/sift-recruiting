#!/usr/bin/env bash
# Inventory /data on the deployed machine: what exists, how big, when it last changed.
#
# THIS STARTS A PRODUCTION MACHINE. It reads only — no file is written or deleted — but the start,
# the SSH session and the stop all land in the machine's own log. You are in the evidence: disclose
# these actions with timestamps when you report. Requires explicit consent:
#
#   ./volume-inventory.sh --start-the-machine [app-name]
set -euo pipefail

if [ "${1:-}" != "--start-the-machine" ]; then
    echo "refusing: this starts a production machine." >&2
    echo "re-run as: $0 --start-the-machine [app-name]" >&2
    exit 2
fi
APP="${2:-sift-recruiting}"

MACHINE="$(flyctl machine list -a "$APP" --json | python3 -c 'import sys,json; print(json.load(sys.stdin)[0]["id"])')"
WAS="$(flyctl machine list -a "$APP" --json | python3 -c 'import sys,json; print(json.load(sys.stdin)[0]["state"])')"
echo "machine $MACHINE is '$WAS'"

if [ "$WAS" != "started" ]; then
    echo "starting $MACHINE (remember to disclose this) ..."
    flyctl machine start "$MACHINE" -a "$APP"
fi

flyctl ssh console -a "$APP" -C "/bin/sh -c '
    echo \"--- /data\";            ls -la /data
    echo \"--- pool\";             ls -la /data/pool 2>&1
    echo \"--- profiles\";         ls -la /data/profiles 2>&1
    echo \"--- ledger\";           ls -la /data/judgments.jsonl 2>&1; wc -l /data/judgments.jsonl 2>&1
    echo \"--- disk\";             df -h /data
'"

# Leave the machine as it was found.
if [ "$WAS" != "started" ]; then
    echo "restoring machine to 'stopped' ..."
    flyctl machine stop "$MACHINE" -a "$APP"
fi
echo "Done. Read-only: nothing on the volume was modified."

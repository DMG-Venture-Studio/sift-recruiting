#!/usr/bin/env bash
# Read-only metadata sweep of the deployed service. Starts nothing, writes nothing, spends nothing.
# Answers "is it up, did it run recently, what can I still see" before any decision to touch it.
#
#   ./machine-metadata.sh [app-name]        # default: sift-recruiting
set -euo pipefail
APP="${1:-sift-recruiting}"

section() { printf '\n=== %s ===\n' "$1"; }

section "acting as"
flyctl auth whoami

section "app status (state, hostname, image, machines)"
flyctl status -a "$APP"

section "machines — note STATE and LAST UPDATED; a stopped machine with a recent"
echo "                timestamp still proves it ran, after the log has rolled away."
flyctl machine list -a "$APP"

section "log sinks configured in this repo"
if grep -qEi 'logtail|logdna|datadog|sentry|betterstack|axiom' fly.toml deploy.md 2>/dev/null; then
    grep -nEi 'logtail|logdna|datadog|sentry|betterstack|axiom' fly.toml deploy.md
else
    echo "none — retention is the recent buffer only, and there is no archive."
fi

section "retrievable log buffer (usually ONE boot window, not 72h)"
echo "reminder: every source IP is the Fly proxy, never the caller. No UA, no tool name."
flyctl logs -a "$APP" --no-tail || echo "(no buffer available)"

section "volume snapshots — the only historical state"
VOL="$(flyctl machine list -a "$APP" --json 2>/dev/null \
       | python3 -c 'import sys,json; m=json.load(sys.stdin); print((m[0].get("config",{}).get("mounts") or [{}])[0].get("volume",""))' 2>/dev/null || true)"
if [ -n "$VOL" ]; then
    flyctl volumes snapshots list "$VOL" -a "$APP"
    echo "note: stored size is compressed and incremental — it is not a measure of how much data exists."
else
    echo "could not resolve the volume id; run: flyctl volumes list -a $APP"
fi

printf '\nDone. Nothing was started and nothing was written.\n'

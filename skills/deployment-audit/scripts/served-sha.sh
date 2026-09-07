#!/usr/bin/env bash
# Is the deployed image origin/main's head, or has it drifted? /health reports the SHA and branch
# it was built from (#26); this compares them to what git actually says.
#
# A GET to /health is a real request over the bearer gate — it wakes a stopped machine exactly the
# way any caller's traffic would (unlike volume-inventory.sh, it opens no SSH session and leaves no
# console log entry that needs disclosing).
#
#   SIFT_RECRUITING_MCP_TOKEN=<token> ./served-sha.sh [app-name]
set -euo pipefail
APP="${1:-sift-recruiting}"

if [ -z "${SIFT_RECRUITING_MCP_TOKEN:-}" ]; then
    echo "refusing: \$SIFT_RECRUITING_MCP_TOKEN is not set — /health sits behind the bearer gate." >&2
    exit 2
fi

git fetch --quiet origin main || echo "warning: could not fetch origin/main; comparing against the last-known ref." >&2
HEAD="$(git rev-parse origin/main)"

RESPONSE="$(curl -sS -H "Authorization: Bearer ${SIFT_RECRUITING_MCP_TOKEN}" "https://${APP}.fly.dev/health")"
SERVED_SHA="$(printf '%s' "$RESPONSE" | python3 -c 'import sys, json; print(json.load(sys.stdin).get("sha", "unknown"))')"
SERVED_BRANCH="$(printf '%s' "$RESPONSE" | python3 -c 'import sys, json; print(json.load(sys.stdin).get("branch", "unknown"))')"

echo "served:      sha=${SERVED_SHA} branch=${SERVED_BRANCH}"
echo "origin/main: sha=${HEAD}"

if [ "$SERVED_SHA" = "unknown" ]; then
    echo "UNKNOWN — the running image predates #26 (built with no --build-arg GIT_SHA)."
    exit 1
elif [ "$SERVED_SHA" = "$HEAD" ]; then
    echo "MATCH — the deployed image is origin/main's head."
else
    echo "DRIFT — the deployed image is NOT origin/main's head. Redeploy (see deploy.md):"
    echo '  fly deploy --build-arg GIT_SHA=$(git rev-parse origin/main) --build-arg GIT_BRANCH=main'
    exit 1
fi

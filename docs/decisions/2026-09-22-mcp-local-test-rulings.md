# `mcp-local-test`: the rulings its body used to narrate

**Date:** 2026-09-22 (moved out of `skills/mcp-local-test/SKILL.md` for the §10.1 budget)

- **Built 2026-09-18** from the session that found the live server's 401 was an *empty* bearer,
  not a stale one: Claude Code had been launched without Doppler, so the config's
  `${SIFT_RECRUITING_MCP_TOKEN}` expanded to nothing. The old HTTP entry with a header worked only
  when Claude Code itself had been launched under Doppler; the stdio bridge resolves the token on
  every session regardless.
- **Why the bridge mirrors identity.** A bare proxy reports fastmcp's library version and drops
  the skill index — the same drift `mcp/server_test.py` guards on the server side.
- **The cross-skill edge** to `deployment-audit/scripts/served-sha.sh` is stated in the body on
  purpose: it is an edge the lock cannot see (convention C12).

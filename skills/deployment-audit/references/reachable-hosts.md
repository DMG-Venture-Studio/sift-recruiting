# What this machine can reach

`deploy.md`'s "egress compromise" section and `fly.toml`'s header comment are the source of truth,
not this skill — read them there before restating a host as reachable or not. As of #156 (the
2026-09-14 ruling, extending #95's move from Apollo to every remaining reach): **`github.com`,
read-only, for the working-files clone — and nothing else.** The three board hosts
(`boards-api.greenhouse.io`, `api.ashbyhq.com`, `api.lever.co`), `efts.sec.gov`, `globenewswire.com`
and `prnewswire.com` are gone by construction, the same way Apollo (`api.apollo.io`,
`mcp.apollo.io`) already was: no code path from this server reaches any of them, by construction
rather than by a variable someone could set. `connectors/boards.declaration.json`,
`connectors/edgar.openapi.json`, `connectors/newswire.feeds.json` and
`connectors/apollo.connector.json` are all declarations now, never a mount, read by the consuming
agent's own toolset. `github.com` is itself pending removal — #157 replaces the clone with
corpus-by-digest, and until it lands this is the one host on the list, not zero.

# What this machine can reach

`deploy.md`'s "Egress is empty" section and `fly.toml`'s header comment are the source of truth,
not this skill — read them there before restating a host as reachable or not. As of #157: **no
host at all.** `github.com` was the last one — the working-files clone `reload_inputs` pulled — and
#157 removed it along with the clone and the deploy key: a corpus reaches this machine by
`load_corpus(records)` now, pushed BY VALUE, never fetched. The three board hosts
(`boards-api.greenhouse.io`, `api.ashbyhq.com`, `api.lever.co`), `efts.sec.gov`,
`www.globenewswire.com` and `www.prnewswire.com` were already gone by construction since #156, the
same way Apollo
(`api.apollo.io`, `mcp.apollo.io`) already was: no code path from this server reaches any of them,
by construction rather than by a variable someone could set. `connectors/boards.declaration.json`,
`connectors/edgar.openapi.json`, `connectors/newswire.feeds.json` and
`connectors/apollo.connector.json` are all declarations, never a mount, read by the consuming
agent's own toolset.

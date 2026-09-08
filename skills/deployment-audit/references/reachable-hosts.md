# What this machine can reach

`deploy.md`'s "egress compromise" section and `fly.toml`'s header comment are the source of truth,
not this skill — read them there before restating a host as reachable or not. As of #95 (the
2026-09-08 ruling): three board hosts (`boards-api.greenhouse.io`, `api.ashbyhq.com`,
`api.lever.co`) by construction, plus `efts.sec.gov`, `globenewswire.com` and `prnewswire.com` when
`$SIFT_RECRUITING_CONTACT` is set. Apollo (`api.apollo.io`, `mcp.apollo.io`) is not one of them and
carries no code path from this server at all — that surface is the consuming agent's own toolset
part, on its own machine, with its own key; `connectors/apollo.connector.json` here is a
declaration, never a mount.

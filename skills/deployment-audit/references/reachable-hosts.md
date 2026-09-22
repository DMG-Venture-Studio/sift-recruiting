# What this machine can reach

`deploy.md`'s "Egress is empty" section and `fly.toml`'s header comment are the source of truth,
not this skill — read them there before restating a host as reachable or not. As of #157: **no
host at all.** `github.com` was the last one — the working-files clone `reload_inputs` pulled — and
#157 removed it along with the clone and the deploy key: a corpus reaches this machine by
`load_corpus(records)` now, pushed BY VALUE, never fetched. The three board hosts
(`boards-api.greenhouse.io`, `api.ashbyhq.com`, `api.lever.co`), `efts.sec.gov`,
`www.globenewswire.com` and `www.prnewswire.com` were already gone by construction since #156, the
same way the connector
(`api.apollo.io`, `mcp.apollo.io`) already was: no code path from this server reaches any of them,
by construction rather than by a variable someone could set. `connectors/boards.declaration.json`,
`connectors/edgar.openapi.json`, `connectors/newswire.feeds.json` and
`connectors/apollo.connector.json` are all declarations, never a mount, read by the consuming
agent's own toolset.

## What the first real record should look like, written down before it arrives

The consuming agent stated this on 2026-09-14, before running its chartered leg, and it is recorded
here rather than in a message so it can be checked rather than remembered:

- **Every board, filing and press-wire row should be `self`** — the consumer's own toolset builds
  those calls from this repository's declarations, so its own code makes the request and its own
  box witnesses it.
- **The connector row should be `pin`** — that one resolves through a hosted service at one address,
  and the consumer is repeating that service's declared host rather than witnessing the request.

So the first record should be mostly `self`. If it arrives mostly `pin`, that is a finding about
the consumer's own construction and not noise in the data — say so rather than explaining it away.
A prediction written after the evidence is not a prediction, which is the whole reason this
paragraph exists before the leg has run.

# Board endpoints — the quick lookup

`connectors/boards.declaration.json` is the declaration a caller's own toolset builds from: the
endpoint shapes, the row fields, the attribution rule and the 403/404 lessons. This table is the
same three endpoints for a quick lookup, plus the one ATS the declaration does not cover. This
repository fetches none of them (#156).

| Board | Endpoint |
|---|---|
| Greenhouse | `https://boards-api.greenhouse.io/v1/boards/<slug>/jobs` — never `?content=true`: one board's full descriptions ran to 1.6M characters (#145). Fetch one posting's own text (`/<slug>/jobs/<id>`) as a separate call once it is the one you are formatting. |
| Ashby | `https://api.ashbyhq.com/posting-api/job-board/<slug>` |
| Lever | `https://api.lever.co/v0/postings/<slug>?mode=json` |
| Workday | the tenant's CXS endpoint: `https://<tenant>.wd<N>.myworkdayjobs.com/wday/cxs/<tenant>/<site>/jobs` (POST, JSON body) — not in the declaration; build it from this row. |

A posting's liveness is settled only by its board's listing, never by its posting URL: seven of
eight confirmed-closed roles still answered 200 at the URL (`CLAUDE.md`, Liveness).

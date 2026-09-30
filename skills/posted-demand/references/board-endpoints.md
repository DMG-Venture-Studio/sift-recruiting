# Board endpoints — the quick lookup

`connectors/boards.declaration.json` is the declaration a caller's own toolset builds from: the
endpoint shapes, the row fields, the attribution rule and the 403/404 lessons. This table is the
same four endpoints for a quick lookup. This
repository fetches none of them (#156).

| Board | Endpoint |
|---|---|
| Greenhouse | `https://boards-api.greenhouse.io/v1/boards/<slug>/jobs` — never `?content=true` **into your context**: one board's full descriptions ran to 1.6M characters (#145). Fetch one posting's own text (`/<slug>/jobs/<id>`) as a separate call once it is the one you are formatting. A script of your own may take `?content=true` and return only the postings whose body names a key term — 2,611 postings matched in 1.9s, 2026-09-30 — which is the body match `what-to-sweep.md` asks for, without a fetch per posting. |
| Ashby | `https://api.ashbyhq.com/posting-api/job-board/<slug>` |
| Lever | `https://api.lever.co/v0/postings/<slug>?mode=json` |
| Workday | the tenant's CXS endpoint: `https://<tenant>.wd<N>.myworkdayjobs.com/wday/cxs/<tenant>/<site>/jobs` (POST, JSON body, `searchText`; 20 a page) — the declaration's `workday` block has the fields. |

A posting's liveness is settled only by its board's listing, never by its posting URL: seven of
eight confirmed-closed roles still answered 200 at the URL (`CLAUDE.md`, Liveness).

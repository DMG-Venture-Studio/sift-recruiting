# Which declaration reads which source

Continues `references/source-rules.md`: the map from the table's first column to the three connector declarations, and `unclassified` versus `unruled`.

## Which declaration reads which source (capture, since 2026-09-14 — #156)

This table names sources; three declarations name them in turn, and the `source` string each one
states is the one in the table's first column, so an event lands on a row without anyone
re-deriving the map. Nothing on this served surface fetches any of them (#156 — the same move #95
already made for the connector): the consuming agent's own toolset builds the call, against its own
contact and its own rate budget, never a shared one this machine held.

| Source in the table | Declared in | Fetched by |
|---|---|---|
| `edgar/form-d`, `edgar/8-k` | `connectors/edgar.openapi.json`'s `x-sift-queries` (`form_d` \| `officer_change`) | the consuming agent, paced to the SEC's stated ceiling |
| `globenewswire/financing`, `globenewswire/27`, `globenewswire/86`, `globenewswire/11`, `globenewswire/29`, `prn/vc`, `prn/financing`, `prn/m&a`, `prn/personnel` | `connectors/newswire.feeds.json`'s `feeds` | the consuming agent |
| the ATS surfaces the confirmation moves name | `connectors/boards.declaration.json`'s `boards` | the consuming agent |
| enrichment once a company is named | `connectors/apollo.connector.json` — not in the consumer's part today | the consuming agent's own the connector toolset part |

The feed list is `connectors/newswire.feeds.json`; the two EDGAR queries and their text test are
`connectors/edgar.openapi.json`'s `x-sift-queries`. Both files read their kinds off THIS table and
state so; if you change a row's `source` column, change them with it.

### `unclassified` is capture's word; `unruled` is this file's

They look alike and they are not the same fact, so the tools use different words on purpose.

- **`unclassified`** — the capture layer's. This table gives that source SEVERAL rows and only the
  item's own text can choose between them. `prn/personnel` sits on both the `new_ceo` row and the
  `exec_departure` row, and an arrival and a departure are opposite implied seats; `globenewswire/27`
  and `prn/m&a` sit on `pe_platform`, `pe_add_on` and `carve_out`, whose entity rules point at three
  different companies. So the event arrives carrying `kind: "unclassified"`, its `candidate_kinds`,
  and the reason. It is a question this table has already answered several ways, waiting for a
  reader.
- **`unruled`** — this file's, defined in the section below. This table has NO row for that source ×
  kind at all. `implied_seats` is `{}`, `decays` is `null`, and the sweep report names it so this
  file gains a row or an explicit decision not to have one.

They do not convert into one another. An `unclassified` event the understanding layer reads and
still cannot place **stays `unclassified`**, and the sweep report names it; `unruled` is reserved
for the no-row case, exactly as the section below defines it. Neither is ever silently
interpreted, and neither is ever dropped.

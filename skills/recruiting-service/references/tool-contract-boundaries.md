# The served surface's boundaries

Continues `references/tool-contract.md`: the retired judgment tool, the outward and capture surfaces kept as declarations, and what you cannot do from here at all.

## There is no judgment tool (retired 2026-09-17)

`make_judgment` and `gaps_report` are gone, and so is the ranking trace they read. Nothing served
records what you did with a ranked row — floated, passed, placed — and nothing reads such a record
back: a rank is inferred from the candidate's stated facets and never learns from past decisions,
because a pass/fail loop over-indexes on score decimals and compounds into fewer results. Where a
pair stands is your pipeline's job (a CRM such as Loxo, or your own notes). Carry the ids you have
already acted on into the next ranking through `exclude`; that is the whole of what this surface
asks of you about history.

## Outward and Capture — gone (#156), kept as declarations

Until #156 this server served two outward tools (`list_board_openings`, `check_posting_still_open`)
and two capture tools (`edgar_search`, `newswire_fetch`). The owner ruled 2026-09-14: this surface
owns no egress at all, the same argument #95 already applied to the connector — the consuming agent owns
every outbound request, every key and every identity, and this practice's job is the domain
knowledge (skills) and the input/output contracts (declarations), never the reach itself. All four
tools are deleted, and everything they used to fetch is now one of three declarations a consuming
agent's own toolset builds a call from:

| Was served as | Reached | Now declared in | Skill that carries the method |
|---|---|---|---|
| `list_board_openings`, `check_posting_still_open` | Greenhouse, Ashby, Lever | `connectors/boards.declaration.json` | `skill://posted-demand` |
| `edgar_search` | `efts.sec.gov` | `connectors/edgar.openapi.json` | `skill://hiring-triggers` |
| `newswire_fetch` | GlobeNewswire, PR Newswire (nine feeds) | `connectors/newswire.feeds.json` | `skill://hiring-triggers` |
| (never served) | the enrichment and outreach connector | `connectors/apollo.connector.json` | `connector://apollo/notes`, once `resolve_bindings` names it |

Every declaration states the same three things the deleted tools used to hold in code: the
endpoint shape (URL template, response fields, where the rows live), the pace or attribution rule
(your own contact and your own rate budget — never a value this repository sets or shares across
callers), and the skill that explains how to read what comes back. **None of them classifies** —
that has not moved: `kind` is read off `skills/hiring-triggers/references/source-rules.md`, and a
source that table gives several rows is `unclassified` with `candidate_kinds` and the reason.

**`officer_change` never guesses between a departure and an appointment.** A filing whose own text
matches both the declared departure and appointment phrases, or whose declared `items` omit Item
5.02 entirely, is `unclassified` with the reason named rather than a picked side — that judgment
lives in `connectors/edgar.openapi.json`'s `x-sift-queries`, read the same way whether this server
or the consuming agent runs the query.

### Two things the capture declarations state, by construction

- **The reveal is declared and gated, never free.** `person.reveal_contact` — the only step that
  spends at the reveal — is declared in `connectors/apollo.connector.json` with `hitl: gate` since
  2026-09-09 (#130), landing with the approval hold: the card states the estimated cost before, the
  consumer's gate asks the person, the actual cost is recorded after in the ledger row, and
  `practice.json`'s per-session cap refuses by name when reached. This server still serves none of
  it; the consumer's own part does.
- **A funding filter is hidden, not ignored.** `org.resolve_by_name` — not in the consumer's part
  today — offers three on the vendor's own surface; all three are hidden and the reason is in the
  tool's declared description. Honest limit: this is a SCHEMA-level refusal — the parameter is gone,
  so there is no runtime message naming the correction when someone reaches for it. Detection of a
  raise is `connectors/edgar.openapi.json`'s `form_d` query and `connectors/newswire.feeds.json`'s
  financing feeds. If you find yourself wanting to ask the vendor which companies raised, that is
  the correction talking to you.

**One release in two feeds is one event.** It carries `sources` with every feed that ran it. If
those feeds disagree about the kind, the event is `unclassified` and the reason says so — a second
wire copy is not a second event, and the source rules say it is not a confirmation either. Merging
across feeds is now the caller's own work (`skill://hiring-triggers` states the rule: same headline,
case- and punctuation-insensitive, is the same release).


## What you cannot do from here at all

Name these plainly rather than approximating them:

- **Create or update a candidate profile.** No tool writes the bench. See `silent-success.md` §2.
- **Create or update a pool record.** `validate_record` checks one; nothing admits it.
- **Read a record back by id.** Every ranking tool takes the record *as input*; there is no getter.
- **Record what you did with a row, or anything else.** Nothing served here writes any file you
  own — that is the 2026-09-07 ruling, not a gap waiting to be filled — and since 2026-09-17
  nothing here even shapes such a row for you.
- **Push an arbitrary file to this machine.** There is no sync protocol and no general write, by the
  same ruling. What you CAN do since #157 is push a corpus specifically: `load_corpus(records)`
  caches whatever list of records you hand it and returns a digest — that is the one exception, and
  it is a cache, not a file landing anywhere durable. A change to `skills/` or `mcp/` is still a
  redeploy and nothing else (`../../../deploy.md`).
- **Source, discover or search for roles.** There is no crawler. See the SKILL's own section.
- **Learn who called before you.** Stateless, no author fields, and one shared bearer token with no
  per-client identity — the server cannot distinguish two callers at all.

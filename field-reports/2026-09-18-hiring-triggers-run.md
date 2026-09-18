# 2026-09-18 — hiring-triggers run, scoped to `matt-fili`

The first sourcing run driven from a local Claude Code session over the bridge
(`skills/mcp-local-test`), with the Apollo connector attached. `references/report.md`'s eight
points, in order. Credits spent: **0**.

## 1. What was read

- **Prelude.** `pool_stats()` on nothing, then `resolve_bindings` over the 74 Apollo tool names
  this host handed the session. Six of nine capabilities resolved at the name-hint rung; three came
  back ambiguous with candidates named (`person.reveal_contact`: `people_match` vs
  `people_bulk_match`; `org.search_by_stack`: three tools; `outreach.email_send`: three). A first
  call that passed trimmed schemas for six tools and names for the rest resolved five rows to the
  wrong tool at the "schema" rung — a partial list of schemas is worse than none, because a schema
  match on generic fields (`name`, `domain`) outranks a name hint the resolver never reaches. Pass
  every tool's schema or none.
- **Scope.** `profiles/matt-fili.json`'s `search_plan.hiring_triggers`: twelve kinds (every kind but
  `partnership`), sectors `healthcare`, `healthcare_adjacent`, `life_sciences`. The operator's
  narrowing for this run: venture-backed, not payer, provider or pharma.
- **`company-discovery` refused by name**: `search_plan.company_discovery.stack` is null. Nothing to
  invert; the stack is the candidate's to state (rule 3).
- **Wires.** All nine feeds in `connectors/newswire.feeds.json` answered 200 with 20 items each:
  180 items dated 2026-09-15 to 2026-09-18. `refused_feeds: []`, `empty_feeds: []`.
- **EDGAR.** `form_d` for 2026-09-15..18: a 100-hit sample of 1,145 filings (no pagination; a sample,
  never an enumeration). `officer_change`, one request per phrase: `"resigned"` 32 hits (21 carry
  Item 5.02), `"appointed Chief Executive Officer"` 1 (0), `"new Chief Executive Officer"` 1 (1),
  `"interim Chief Executive Officer"` 12 (4). User-Agent was the operator's own contact.

## 2. Events by kind, in the candidate's sectors

| kind | events | carried to a target |
|---|---|---|
| `growth_round` | AVAVA, FIZE Medical, ImpriMed, Ayble Health, GOA Therapeutics | 4 (GOA is pharma: out of the operator's segment) |
| `pe_add_on` | Veridian Healthcare | 1 |
| `new_ceo` | PetMeds, Medical College of Wisconsin | 0 (public; academic provider) |
| `unruled` | Truveta (CEO retires, interim co-CEOs, on `globenewswire/86`), Velocity Clinical Research (new CEO, on `globenewswire/11`) | 2, with `implied_seats: {}` |
| `edgar/8-k` Item 5.02, in sector | PetMeds (all three phrases: `unclassified`), Seer, Lisata Therapeutics, IR-Med | 0 (all public) |

Out of sector but in kind, counted and not carried: Crusoe ($3.9B F), Mission Critical Group,
telMAX, Kastle, Magentic, Viabot, Ravel, Overfuel, Marel, Notes.fm, Stardust Metal, Westgate,
Kirkland Lake, First Mining (raises); MISTRAS/H.I.G. (`pe_platform`); Braille Works/Allyant
(`pe_add_on`); Hebron, Isla Porter, Archwell, SDFM, Surety (`new_ceo`); Gold.com (`exec_departure`);
Nscale, Orion180 (`ipo_prep`).

## 3. Dropped, with reasons; unruled; table gaps

- **Not the kind the feed claims** — securitizations, loans, notes, debt resolutions, an equity
  facility, grants to nonprofits, a share split, a government-investment highlight
  (`globenewswire/financing`, `prn/financing`); UK Form 8.3 dealing disclosures, unnamed scheme
  results, a property acquisition in five languages, a lawyers' list (`globenewswire/27`);
  VP/CBO/CPO/CRO/advisory/board appointments and a brand refresh (`globenewswire/86`, `/11`,
  `prn/personnel`); market-size reports (`/11`); product launches, a growth-fund membership, a
  provider grant (`prn/vc`); every `/29` item (partnerships, outside the candidate's kinds, plus
  BioStem's equity facility on a partnerships feed).
- **Form D**: all 100 sampled filers read by name as funds, SPVs, real-estate vehicles or
  unidentifiable issuers; none opened. The one SPV naming an operating company (Propel(x) — Grep VC
  Surgimatix) was not pursued. **Not checked**, said plainly.
- **Unruled ×2, and the rows to add.** `interim_in_seat`'s source column reads "Press" in prose
  and names only `edgar/8-k` as a source id, so `tools/check_targets.py` places no wire feed on
  it; `new_ceo` does not list `globenewswire/11` (Directors and Officers), which carried a CEO
  appointment. Proposal for the operator: add `globenewswire/86` to `interim_in_seat` and
  `exec_departure`, and `globenewswire/11` to `new_ceo`. Both targets carry the seats withheld.
- **A row that disagrees with the category table.** `pe_add_on`'s `ic` cell ("data and systems
  integration") is a seat `categories.md` does not trigger `ic` on; the checker reds it. Veridian's
  target leaves `ic` empty and says why.

## 4. Targets written and updated

Written 7: `avava`, `ayble-health`, `fize-medical`, `imprimed`, `truveta`,
`velocity-clinical-research`, `veridian-healthcare`. Updated 0 (`targets/` was empty).

## 5. `confirmed_by: null` — the research queue

Six of seven. Ayble Health is confirmed by a founder's post on its own domain (0 of 38 wire
sentences verbatim). The rest, each with its re-check on the record: Truveta (leadership page
still lists Myerson, does not read "interim"; the blog post is the wire republished), AVAVA and
Veridian (no copy on their own sites or the sponsor's), FIZE (own newsroom still on the Series A
item), ImpriMed (press page carries nothing), Velocity (newsroom copy is the wire republished;
leadership page not updated).

## 6. Boards

Readable: Truveta (Greenhouse `truveta`, 42 postings recorded), Ayble (Ashby `ayblehealth`, 5).
Self-hosted: AVAVA (8 postings recorded by URL). Not readable: Velocity (iCIMS), FIZE and ImpriMed
(LinkedIn only), Veridian (none). No posting graduated to `pool/`.

## 7. Credits

0 spent. One free `apollo_organizations_lookup` resolved ImpriMed's domain. No enrichment was
run; the `company_stage` rung on every target comes from the release's own letter or is null.

## 8. Ledger

Eleven `sourcing.jsonl` rows, `sweep: 2026-09-18T19:10Z`, `scope: ["matt-fili"]`: one per wire
feed and one per EDGAR query. `returned` is what the source gave (20 per feed; 100 Form D hits;
46 8-K hits), and the other three columns are dispositions of it — the `record` verb refuses a
disposition larger than `returned`. A feed that declares candidate kinds carries them
comma-joined in `query`.

## What is next

`so-what` over the one confirmed target and the bench; `coverage` over the window; the six
re-checks above; and three decisions for the operator — the stack for `company-discovery`, the
three ambiguous binding rows, and the source-rules rows proposed in point 3.

# Step 3 — QA: confirm, resolve, hunt, read

Three moves in order, none optional, all free.

## Confirm — on a surface the company or a regulator controls

The row names the move. In preference order: **the company's own newsroom on its own domain**; **an
EDGAR filing** (a Form D for a raise, the 8-K itself for an officer change); **the sponsor's own
release** on the sponsor-led rows.

**Confirmation is a conjunction, not a single test: the surface must be one the company or a
regulator controls, AND its content must not be a republished copy of the wire item the event
already cites.** A page can pass the first half and still fail the second — a company newsroom that
republishes the funding release verbatim, word for word, is the company's own domain and still
confirms nothing, because the text adds no independent statement of the fact beyond the wire it
already cites. Check both halves before writing `confirmed_by`; the domain half alone is not enough,
and two operators checking only the domain will read the same newsroom and reach opposite answers.

**What does not confirm, and both cases are live:**

- **A second wire copy of the same release.** The row says so by name.
- **A wire release bylined "News provided by \<the company\>".** That is the company issuing the
  same wire item the event already cites — one surface, not two. Medici Brands' $250M Series B is
  exactly this: the release is the company's, and `medicibrands.com` is a single-page brand
  portfolio whose text contains no occurrence of "million", "Series B", "funding" or "press", with
  `/news`, `/newsroom`, `/press` and `/blog` all 404. Confirmation failed.

**`confirmed_by: null` is a real state and it is load-bearing.** Write the target anyway, keep it,
and **never let `so-what` surface it** — it is a research task, exactly like a `cannot_check` mark
on a ranking. Never fill the field with the press item the event already cites.

An 8-K Item 5.02 is **self-confirming**: the `exec_departure` row says a regulator-controlled
surface needs no second source. Point `confirmed_by` at the filing's own document and say why.

## Resolve the domain

**From the newsroom URL first — it is free.** HiddenLayer's newsroom gave `hiddenlayer.com` at
zero cost. `org.resolve_by_name` and `org.enrich_by_domain` are not in the consumer's part today, so when
the company's own surface does not yield a domain, resolving one is a research task, not the connector
call — say so rather than guessing.

## Hunt the board

**The company's careers page names its own ATS in its apply link.** That is the fastest hunt and it
is authoritative: `patientiq.io/careers` links to `apply.workable.com/patientiq`, which settles it
in one fetch. Endpoints and slugs: `../../posted-demand/SKILL.md`'s board table — do not restate them
here, and re-verify against it, because board content rots in days.

`board.kind` takes the ATS kinds `target-contract.md` declares, and nothing else. **All four —
greenhouse, ashby, lever and workday — are in `connectors/boards.declaration.json` and can be read
and re-verified** by fetching them yourself; Workday was added 2026-09-30, when its CXS listing
answered on five tenants and three of six "no board" Databricks targets turned out to be on it.
Say which you got, and write the hunt onto the target's `board_hunt` either way.

**A company on any other ATS gets `board: null`** and a `board_hunt` naming what it found — PatientIQ is on Workable, so its postings will
never be verifiable through an API this repository trusts, and that is worth recording rather than
leaving blank. So is a hunt that simply failed: Medici Brands and Netcapital both 404 on every slug
tried.

## Read the postings

Fetch the board yourself, per `connectors/boards.declaration.json`, then write every posting into
`postings_seen` with the day you first saw it. Record **all** of them, not only the ones matching
an implied seat: without the full read, a posting that appears next month is indistinguishable
from one that was there all along, and "the seat we predicted landed" is the claim this field
exists to support.

The board read does a second job. Hiring across many functions is one of the two independent
signals `company_stage: hypergrowth` needs
(`../../recruiting-support/references/company-research-moves.md`); the round is the other. One signal
alone is `growth`.

A posting that conforms to the JD input contract and belongs in this practice's segments graduates
into `pool/`, and its `pool_id` is written onto its existing row here. Most will not, and that is
normal.

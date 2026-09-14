# `poster` — who placed this posting, and the agency diversion

Every survivor gets `poster` before it can enter `pool/` — the full rule and value table are
`../../recruiting-support/references/jd-input-contract.md`'s; this is how a sweep applies it:

- **By construction:** a posting verified through the employer's own board API (fetched per
  `connectors/boards.declaration.json`'s `liveness_check`) is `poster: employer` at the same moment
  `verifier` is written — no separate classification step.
- **Everything else is classified from evidence.** Check `agency-domains.md` first — a
  domain already classified there is the fast path, but **re-read the posting anyway**; the file is
  never the verdict. Otherwise apply the tells in the JD contract (agency ATS domain, "our client"
  language, the `company` field naming a staffing firm, no discoverable employer board) or the
  platform tells in `agency-domains.md`. The moment a domain is freshly classified, append a row to
  `agency-domains.md` with its evidence — that is what makes the second encounter fast.
- **`poster: agency` never enters `pool/`.** If the employer can be identified from the posting,
  write it instead as an `agency_posting` event onto that employer's target in `targets/`, per
  `../../hiring-triggers/references/target-contract.md` and the `posted-demand` row in
  `../../hiring-triggers/references/source-rules.md` (entity = the employer; `implied_seats` read off
  the posting itself, not the source-rule row; no confirmation move needed — the posting is the
  evidence; `decays` is the posting's own stated closing date, or `null`, never inferred). If the
  employer cannot be identified, drop the record and say so as **one line in the sweep report** —
  never a silent drop.
- **`confidential` and `aggregator`** follow the JD contract's table exactly — an aggregator that
  can be traced to its origin is re-classified as whatever the origin is, never left as `aggregator`.
- **Nobody has established it yet is `null`**, said honestly in the sweep report — never defaulted
  to `employer`.
- **Either disposition is counted**, whether it became a target event or was dropped: one `excluded`
  on that query's `sourcing.jsonl` row (`sourcing-jsonl.md`).

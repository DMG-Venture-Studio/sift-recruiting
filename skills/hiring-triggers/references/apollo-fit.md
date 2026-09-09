# Where Apollo fits, and where it does not

**Apollo cannot tell you a raise happened, and asking it to is how this motion quietly returns
nothing and reads as a thin market.**

- **Detection is the free press and regulator sources** — GlobeNewswire Financing Agreements, PR
  Newswire's VC and Financing categories, and Form D on EDGAR. Those are where a raise first
  becomes a public fact.
- **Apollo enriches a company the press or EDGAR already named.** `vendor_enrich` fills stage,
  headcount, funding and the canonical domain for one domain you hand it — 1 credit when found, 0
  when not, and you state the cost before the call.
- **The funding filters are hidden on purpose.** `latest_funding_date_range`,
  `latest_funding_amount_range` and `total_funding_range` exist on Apollo's `organizations_lookup`
  and are hidden in `connectors/apollo.connector.json` with the reason on each: Apollo's funding
  record is assembled after the fact and lags the wire — a company measured on 2026-09-07 carried a
  latest round thirteen months stale. **A request for a funding-date filter is refused naming this
  correction**, whichever endpoint offers it.
- **`organization_headcount_growth_range` on people-search is the closest live proxy for "who is
  scaling", and it is a proxy, not a detection.**

Apollo runs from the operator's own session through its connector; nothing here mounts it. The
served declaration in `connectors/apollo.connector.json` — tags and cost per surface — is how this
skill knows which surface it is calling and what it costs (#31, ruled 2026-09-07).

## The lookup: who is the right person — ruled 2026-09-09, #131

**The person on a card or in `buyers` is always found through Apollo people search on the
organization, scoped to the seat — never lifted from a filing or a release.** One free endpoint,
`counterparty-source` (0 credits), filtered by title at the target's domain:

- an **`ic`** seat searches for the hiring manager or the named function's VP (e.g. VP Engineering);
- a **`functional_leader`** seat searches for the executive that seat reports to;
- an **`executive`** seat searches for the CEO or the board.

A trigger event supplies the *why* — the round, the departure, the carve-out — never the *whom*.
This is the same lookup `../../candidate-marketing/references/building-the-buyer-list.md` runs for
a buyer-bearing target's investor side (its own title set is `buyer-classes.md`'s, scoped by buyer
class rather than by seat category) and `../../so-what/references/card-shape.md` runs for a card's
person cell — one mechanism, read here once rather than restated three ways.

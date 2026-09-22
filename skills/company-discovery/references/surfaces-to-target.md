# From a surface hit to a target

Continues `references/ecosystem-surfaces.md`: the free confirmation rung, the filter that does not exist, and how a company list becomes a target.

## The free confirmation rung, and the filter that does not exist

The **organization lookup** is the tool this motion's `org.search_by_attribute` capability resolves
to: **0 credits**, and it takes every kind of attribute this motion inverts from — technologies,
keyword tags, headcount bands, industry codes, location. One tool serves all four key kinds, which
is why the capability is named for the attribute rather than for the stack (measured 2026-09-18,
the audit report cited at the top). People-search is **also** 0 credits and returns the company set
as a side effect of returning people — verified live against the paid key, 2026-09-03 — and remains
the way to reach the *people* at a company once you have one. The filters either takes:

- **`currently_using_any_of_technology_uids[]`** — companies detected running a technology (`stack`).
- **`q_organization_keyword_tags[]`**, **`organization_naics_codes[]`** — companies whose own tags or
  industry code carry the market (`segment`, and often `enterprise_system`).
- **`organization_num_employees_ranges[]`** — the headcount bands from the plan's
  `company_discovery.headcount`.
- **`q_organization_domains_list[]`**, **`person_titles[]`**, **`person_seniorities[]`** — to narrow
  to the people who would know, once you have companies.

**Do not filter on funding to get stage.** `latest_funding_date_range`,
`latest_funding_amount_range` and `total_funding_range` are **not on the connector MCP surface** — the
same correction that moved `growth_round` detection to press and EDGAR
(`../../hiring-triggers/references/source-rules.md`). Stage is filled **after** the company is
named, by `organizations/enrich`, and `organization_headcount_growth_range` is the closest live
proxy for "who is scaling" — a proxy, not a stage. A discovery sweep that filters on funding returns
nothing and reads as a thin market, which is the worst possible failure: a wrong answer that looks
like a finding.

Two honest limits on every one of these filters. They are **vendor-detected**, not observed by you —
so they are a lead, not `discovery_key.evidence`; go get one of the seven surfaces above before
writing the field. And they are a claim about *now*, with no date on it, which is exactly what
surfaces 4 and 7 give you and this does not.

**Measured 2026-09-18, 0 credits, both forms of the query.** An attribute query (healthcare
keywords plus the headcount bands a leadership plan already carries) returned ten companies, all
ten new to this practice. A technology query (Snowflake and Databricks plus a healthcare keyword)
returned five, including a news network and a consumer-goods maker. **The attribute query was the
cleaner of the two**, which is the vendor-detection limit above showing up in the results.

## From company list to target

1. **Confirm the key** on one of the seven surfaces and write `discovery_key.evidence` —
   `{url, note}`, with the note naming the surface class and the date of the item.
2. **Resolve the domain** — the company's own site, or enrichment once it is named.
3. **Hunt the board slug** and read it through the ATS API, exactly as `posted-demand` does. Every
   posting the board showed goes into `postings_seen` with its `first_seen`; graduating a
   conforming one into `pool/` is `posted-demand`'s motion, so `pool_id` stays null here.
4. **Write the target** with `origin: "discovery"`.

A company with a board and **no** matching posting is not a failure — it is the **speculative
approach** case, and it is the whole reason this motion exists. The target says: they carry the key,
here is the evidence, nobody has posted. `so-what` is what turns that into a sentence for a
candidate; this motion's job ends at the evidence.

Discovery targets carry **no event by default**, so nothing states a decay window and `decays` is
`null` (`../../hiring-triggers/references/target-contract.md`). They do not expire on their own —
they go stale, on `retrieved`, like everything else. A discovery target that later picks up a real
event gets that event's decay.

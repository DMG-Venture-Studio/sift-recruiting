# Ecosystem surfaces — finding companies from a discovery key

`company-discovery` runs the query inverted. Posted demand asks *which company posted this seat*;
this asks **which companies carry this attribute**, and then whether any of them has a board worth
watching. It is what a sweep does when a keyword saturates — and, for a niche, it is the only
motion with anywhere left to go.

The **discovery key** is that attribute, and it has four kinds: a technology `stack`, an
`enterprise_system`, a market `segment`, or an `ownership` shape (`../SKILL.md`'s step 0 states
where each kind's value comes from). Generalized off the stack alone on 2026-09-18 —
`field-reports/2026-09-18-company-discovery-generalization-audit.md`, the operator's call.

The order is fixed: **discovery key → ecosystem surfaces → company list → board check → target.**
Output is a `targets/<slug>.json` with `origin: "discovery"` and, above all,
**`discovery_key.evidence` filled** — a discovery target whose key is a guess is worth nothing,
because the key *is* the entire claim.

## The seven surface classes

Every surface below answers "who carries this?" with a different strength of evidence. **Five of the
seven are ecosystem-neutral** — a partner directory, a conference, a blog, a meetup and this
practice's own archive exist for a claims platform and a market segment exactly as they do for a
web framework. Only classes 3 and 6 presuppose software, and they serve the `stack` kind alone. Write the
strength into the note, because the next reader cannot tell a manifest from a meetup by the URL.

| # | Surface | What it yields | Evidence strength |
|---|---|---|---|
| 1 | **The key's own partner or member directory** | For a stack or a system: agencies and consultancies certified in it, and often their clients. For a segment: the trade body's member list. For an ownership key: the sponsor's own portfolio page. Named, current, maintained by whoever owns the thing. Named, current, maintained by whoever owns the technology. | **Strong** for the partner; *indirect* for the client — a partner's case study naming a client is the real find. |
| 2 | **Conference sponsors and speakers** | Sponsors buy booths because their engineers use the thing or they sell to people who do; a speaker from company X on topic Y is company X running Y. | Sponsor: **weak** (may be selling to the ecosystem). Speaker: **strong** — a named engineer describing their own production system. |
| 3 | **Package-registry maintainers** *(`stack` only)* | The registry the stack uses (Packagist, PyPI, npm, RubyGems, Maven Central, NuGet) — who publishes packages, and under which company's org. | **Strong.** Nobody maintains a package for a stack they do not run. |
| 4 | **Engineering, product and practitioner blogs** | A post about running the thing in production, with the company's name on it — an engineering blog for a stack, a clinical-informatics or data-platform post for a system or a segment. | **Strongest single item**, and the best `stack.evidence` URL you will find. Date it: a 2019 post is evidence of 2019. |
| 5 | **Meetup organizers and hosts** | Who runs the local user group, and whose office it meets in. | **Moderate** for the host (they have people who care), weak for attendance. |
| 6 | **Public GitHub orgs with the framework in a manifest** *(`stack` only)* | `composer.json`, `requirements.txt`, `package.json`, `Gemfile`, `pom.xml` in a company's own public org. | **Strong**, and it is the one surface that is machine-checkable. Search code by manifest, not by README. |
| 7 | **Companies that posted for the key in the last two years** | This repository's own `pool/` and its archive — a company that posted for the stack, the system or the segment in 2025 still carries it in 2026. | **Strong, free, and nobody else has it.** Read the archive before going outside; it is the cheapest surface on this list, the only one already keyed to this practice's market, and the one that serves every key kind. |

**Confirm the surface before you trust its name.** Every named program below is a kind of surface
plus the name it usually goes by. Partner programs get renamed, developer portals get replaced, and
conferences end. Check the current URL on the first sweep for a key and record it in `evidence`
with the date — an evidence array full of dead program names is how a discovery target becomes
unfalsifiable.

## Per-key surfaces

For this practice's market: the application stacks a niche-skill IC is hired for, and the systems
and segments a healthcare analytics leader is hired to run. Each cell names the surface to go find,
in the class it belongs to. **The `kind` column says which discovery key each row serves** — the
bottom three rows are the ones a `functional_leader` or `executive` plan reaches, and they were
already here before the key was generalized, which is what made the generalization cheap.

| Key | kind | Partner directory (1) | Conference (2) | Registry (3) | Manifest tell (6) |
|---|---|---|---|---|---|
| **PHP / Laravel** | `stack` | Laravel's own partner program | Laracon (US/EU/AU), and regional Laravel meetups (5) | Packagist | `composer.json` requiring `laravel/framework` |
| **Python / Django** | `stack` | Django Software Foundation corporate members | DjangoCon, PyCon sponsors and talks | PyPI | `requirements.txt` / `pyproject.toml` naming `django` |
| **Ruby / Rails** | `stack` | Rails Foundation members | Rails World, regional Ruby conferences | RubyGems | `Gemfile` with `rails` |
| **JS / React / Node** | `stack` | — (no single owner; use 2, 3, 6) | React and Next.js conferences | npm | `package.json` dependencies |
| **Java / Spring** | `stack` | the Spring vendor's partner listings | SpringOne and regional JVM conferences | Maven Central group ids | `pom.xml` / `build.gradle` |
| **.NET** | `stack` | the Microsoft partner directory | .NET and regional Microsoft-stack conferences | NuGet | `.csproj` package references |
| **Cloud data platforms** (Snowflake, Databricks) | `stack` | each vendor's partner network — the richest directory on this list, because implementation partners publish client case studies | each vendor's annual summit: sponsors, and above all the customer talks | — | — |
| **Analytics engineering** (dbt and its neighbours) | `stack` | the vendor's partner directory | its annual conference and community forum | PyPI / npm packages | project repos in a company org |
| **Healthcare enterprise systems** (the major EHR vendors) | `enterprise_system` | the EHR vendor's developer/app program listings — the surface that names who is building against it | **HIMSS, ViVE, HLTH exhibitor and speaker lists** — the strongest healthcare-specific surface here, because exhibitors state what they run and speakers describe it | — | — |
| **Claims, RWD and health-data platforms** | `enterprise_system` | data vendors' partner listings | the same three healthcare conferences, plus academic and policy venues | — | public repos of health-data tooling |
| **A named market segment** (healthcare data and analytics, value-based care) | `segment` | trade-body and association member directories | the segment's own conferences: exhibitor and speaker lists | — | — |
| **A sponsor's portfolio** | `ownership` | the sponsor's own portfolio page — the directory that names every company it owns | the sponsor's press page and its operating-partner talks | — | — |

For a key not in this table: work the seven classes in order — the class list is the durable part,
the table is only this practice's current market written out. A `segment` or `ownership` key uses
classes 1, 2, 4 and 7; classes 3 and 6 are `stack`-only and say so.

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
`latest_funding_amount_range` and `total_funding_range` are **not on the Apollo MCP surface** — the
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

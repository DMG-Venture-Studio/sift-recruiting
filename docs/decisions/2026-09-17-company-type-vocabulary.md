# `company_type`: who owns it, from evidence, and null where evidence does not say

**Date:** 2026-09-17
**Why:** `pe_vc_portfolio` (21) conflated two ownership structures a candidate cares about
separately, and `corporate` (17) conflated public companies with private ones. The directive's
vocabulary splits both, and this migration assigns a value **only where the record's own evidence
states it** — the same rule as `company_stage`, for the same reason: a value asserts, null does not.

## The vocabulary (11)

`public_company` · `private_company` · `pe_backed` · `vc_backed` · `bootstrapped` · `nonprofit` ·
`government` · `academic_research_lab` · `corporate_research_lab` · `consulting_firm` · `other`

The directive's list, adopted whole so a future record can carry any of them. Seven carry zero
records today.

## What sources each value

- **`vc_backed`** — a named venture round or venture investors cited in the record's evidence. Where
  the record cited none, the Apollo enrichment of 2026-09-17 did (Gravie, Strive, Tebra, Trella),
  and that response is now in the record's `evidence`.
- **`pe_backed`** — PE ownership stated: Premise Health ("OMERS Private Equity-owned"),
  PointClickCare ("private, PE-backed"), Swoop ("New Mountain Capital … PE-backed"), Norstella
  ("Warburg Pincus lists Norstella as a portfolio investment").
- **`public_company`** — listed (IQVIA, Veeva, CVS, Clover), **or a subsidiary of a listed parent**:
  RayzeBio (BMS), Clario (Thermo Fisher), Medidata (Dassault Systèmes), SCA Health (Optum /
  UnitedHealth), CVS Omnicare. The vocabulary carries no `subsidiary`, and "who owns it" for a
  wholly-owned unit is the listed parent. Where one record for a company stated it and a sibling
  did not, the sibling takes the corpus-sourced value (Medidata ×2, UnitedHealth ×3, Komodo ×2).
- **`nonprofit`** — PPFA ("501(c)(3)"), Highmark (Apollo: "nonprofit … BCBS licensee").
- **`private_company`** — PSG, a subsidiary of EPIC Insurance Brokers, itself privately held.

## Null is a result (8 records)

Cotiviti, GuideWell, HealthVerity, Ingram, Kipu, Pivotal, Revance and Surescripts state no
ownership in the record and were not enriched (staged/archive, or no domain in evidence). Several
are knowable from the world — Revance is listed, Cotiviti is PE-owned — but the record does not say,
and the rule is the record's own evidence. They are the enrichment queue.

## Not declared as a dimension yet

The candidate has stated no `company_type` preference. The directive itself notes a candidate who
says "early-stage, any ownership" leaves this unstated on purpose. The field rule and records are
ready; the mark waits for a stated preference.

## The mapping

| record | old | new |
|---|---|---|
| `9amhealth--vp-data` | pe_vc_portfolio | vc_backed |
| `abridge--head-of-data-science` | pe_vc_portfolio | vc_backed |
| `adonis--director-data-science-ml` | pe_vc_portfolio | vc_backed |
| `candid-health--engineering-leader-infrastructure-platform` | pe_vc_portfolio | vc_backed |
| `clario--head-of-rd-ai-integrations` | corporate | public_company |
| `clover-health--head-of-engineering-data-platform` | None | public_company |
| `concertai--vp-imaging-workflow-products` | pe_vc_portfolio | vc_backed |
| `cotiviti--vp-engineering` | pe_vc_portfolio | null |
| `cvs-omnicare--cido` | corporate | public_company |
| `gravie--vp-data` | pe_vc_portfolio | vc_backed |
| `guidewell--vp-ai-factory` | corporate | null |
| `healthverity--svp-product` | pe_vc_portfolio | null |
| `highmark--vp-reserving-forecasting-trend-analytics` | corporate | nonprofit |
| `ingram-content--vp-application-services` | corporate | null |
| `innovaccer--head-of-product-population-health` | pe_vc_portfolio | vc_backed |
| `iqvia--head-of-product-media-os` | corporate | public_company |
| `kipu-health--vp-sales-engineering-solution-architecture` | pe_vc_portfolio | null |
| `komodo-health--group-vp-sales` | pe_vc_portfolio | vc_backed |
| `komodo-health--vp-revenue-intelligence` | pe_vc_portfolio | vc_backed |
| `medidata--svp-product` | corporate | public_company |
| `medidata--vp-professional-services-data` | corporate | public_company |
| `norstella--vp-strategic-accounts-rwd` | pe_vc_portfolio | pe_backed |
| `overjet--head-of-product-rcm` | pe_vc_portfolio | vc_backed |
| `pivotal-health--head-of-data-engineering` | pe_vc_portfolio | null |
| `planned-parenthood-federation-of-america--svp-development-data-operations-and-technology` | other | nonprofit |
| `pointclickcare--svp-gm-acute-payer` | pe_vc_portfolio | pe_backed |
| `premise-health--vp-business-applications` | pe_vc_portfolio | pe_backed |
| `psg--svp-gm-artemetrx` | corporate | private_company |
| `rayzebio--vp-data-analytics-ai-technology` | corporate | public_company |
| `revance--head-of-enterprise-applications` | corporate | null |
| `sca-health--vp-data-ai` | corporate | public_company |
| `strive-health--vp-data-platform` | None | vc_backed |
| `surescripts--vp-product-innovation-pa` | corporate | null |
| `swoop--vp-data-myhealthteam` | pe_vc_portfolio | pe_backed |
| `tebra--head-of-ai-engineering` | pe_vc_portfolio | vc_backed |
| `trella-health--vp-data-strategy` | pe_vc_portfolio | vc_backed |
| `unitedhealth--vp-ai-ml-engineering-medicare` | corporate | public_company |
| `unitedhealth--vp-people-analytics-data-strategy` | corporate | public_company |
| `unitedhealth--vp-product-clinical-analytics` | corporate | public_company |
| `unlearn--vp-product` | pe_vc_portfolio | vc_backed |
| `veeva--senior-director-data-cloud-solution-consulting` | corporate | public_company |

## Related ruling, same day — the `vertical` exclusion boundary

Declaring `vertical` as an exclusion of `[pharma_biotech, payer, provider]` makes Adonis, Pivotal
and Tebra miss: they carry `provider` because they sell to health systems. **Operator's ruling,
2026-09-17: leave it.** The exclusion is on the segment, not on the employer's legal form — a SaaS
company in the provider segment is in the provider segment. The three rows stay in the ranking with
the mark naming why (rule 6), and the labels are not touched.

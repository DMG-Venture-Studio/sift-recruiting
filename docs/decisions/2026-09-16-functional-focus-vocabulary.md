# `functional_focus`: 31 free-text values onto a 14-value vocabulary

**Date:** 2026-09-16
**Why:** the first live run found `functional_focus` reaching no mark at all. It is not a declared
dimension, and it could not usefully become one: across the 41 records in `pool/`, `staged/` and
`archive/` there were **31 distinct values, 24 of them occurring exactly once**. The candidate's
profile had to list 26 values to cover that spread, and even declared, a near-unique-per-record
field cannot match. This file is the audit trail for the data change that fixes it.

**Read this before trusting a `functional_focus` mark.** Every value below was re-derived from the
role's own title and mandate. Nothing was mapped by string similarity alone, and the exceptions
section exists because string similarity would have got them wrong.

## The vocabulary (14)

`data_platform_engineering` · `analytics_bi` · `data_science_ml` · `ai_engineering` ·
`data_products` · `product_management` · `sales_engineering_solutions` · `sales_leadership` ·
`professional_services_consulting` · `enterprise_it_applications` · `clinical_informatics` ·
`actuarial_finance_analytics` · `people_analytics` · `general_management`

A record carries a **list of up to 3**, ordered most-central first. Membership marks on any overlap
(`match.py`'s `membership_mark`), so a record listing three is easier to satisfy than one listing
one — keep the list to what the role actually centres on, never a hedge.

## Why this is a per-record table and not a value map

**One old value maps to two different new ones depending on the role.** `commercial_technology`
covers Norstella's *VP, Strategic Accounts — RWD*, which is a sales seat, and Komodo Health's
*VP, Revenue Intelligence & Growth Systems*, which is an internal analytics-and-systems seat. A
31-row value→value table would silently mislabel one of them.

So the authority is the per-record table below. The value-level column is a **default**, useful for
a new record arriving with an old-vocabulary string, and it is wrong wherever the exceptions say so.

## Exceptions — where the old string would have misled

| Record | Old value | Mapped to | Why not the obvious one |
|---|---|---|---|
| `norstella--vp-strategic-accounts-rwd` | `commercial_technology` | `sales_leadership` | "Strategic Accounts" is a quota-carrying seat; the word "technology" describes what is sold, not what is run. |
| `komodo-health--vp-revenue-intelligence` | `commercial_technology` | `analytics_bi`, `enterprise_it_applications` | Same old value as the row above, opposite kind of seat: internal revenue analytics and the systems under it. |
| `psg--svp-gm-artemetrx` | `analytics` | `general_management`, `analytics_bi` | An SVP/GM owns a P&L. Mapping the bare string `analytics` would lose the general-management half, which is the larger half. |
| `pointclickcare--svp-gm-acute-payer` | `data_products_general_management` | `general_management`, `data_products` | Order matters: GM first. The record's own string put data products first and the title does not. |
| `cvs-omnicare--cido` | `digital_data_ai_transformation` | `general_management`, `enterprise_it_applications` | A divisional CIDO is an officer of the division, not an AI engineering leader. |
| `planned-parenthood…--svp-development-data…` | `development_data_operations` | `analytics_bi`, `data_platform_engineering` | "Development" here is fundraising, not software development. The obvious engineering reading is wrong. |
| `cotiviti--vp-engineering` | `product_engineering` | `data_platform_engineering` | Nearest available; the vocabulary has no general software-engineering value. Flagged below as a known gap. |
| `veeva--senior-director-data-cloud-solution-consulting` | `solutions_engineering` | `sales_engineering_solutions`, `professional_services_consulting` | Veeva's solution consulting is pre-sales *and* delivery; one value loses half the seat. |

## The table — all 41 records

| Record | Old | New (ordered) |
|---|---|---|
| `9amhealth--vp-data` | `full_stack_data_leadership` | `data_platform_engineering`, `analytics_bi` |
| `adonis--director-data-science-ml` | `applied_ai` | `data_science_ml` |
| `clario--head-of-rd-ai-integrations` | `ai_ml_platform` | `ai_engineering`, `data_platform_engineering` |
| `clover-health--head-of-engineering-data-platform` | `data_platform_engineering` | `data_platform_engineering` |
| `concertai--vp-imaging-workflow-products` | `ai_imaging_data_products` | `data_products`, `ai_engineering`, `clinical_informatics` |
| `cvs-omnicare--cido` | `digital_data_ai_transformation` | `general_management`, `enterprise_it_applications` |
| `gravie--vp-data` | `data_platform` | `data_platform_engineering`, `analytics_bi` |
| `highmark--vp-reserving-forecasting-trend-analytics` | `actuarial_analytics` | `actuarial_finance_analytics` |
| `iqvia--head-of-product-media-os` | `healthcare_media_data_platform` | `data_products`, `data_platform_engineering` |
| `komodo-health--group-vp-sales` | `sales_leadership` | `sales_leadership` |
| `pivotal-health--head-of-data-engineering` | `data_platform_engineering` | `data_platform_engineering` |
| `planned-parenthood-federation-of-america--svp-development-data-operations-and-technology` | `development_data_operations` | `analytics_bi`, `data_platform_engineering` |
| `psg--svp-gm-artemetrx` | `analytics` | `general_management`, `analytics_bi` |
| `rayzebio--vp-data-analytics-ai-technology` | `data_analytics_ai_technology` | `data_platform_engineering`, `analytics_bi`, `ai_engineering` |
| `strive-health--vp-data-platform` | `data_platform` | `data_platform_engineering` |
| `tebra--head-of-ai-engineering` | `ai_engineering_enablement` | `ai_engineering` |
| `trella-health--vp-data-strategy` | `data_platform` | `data_platform_engineering`, `analytics_bi` |
| `veeva--senior-director-data-cloud-solution-consulting` | `solutions_engineering` | `sales_engineering_solutions`, `professional_services_consulting` |
| `cotiviti--vp-engineering` | `product_engineering` | `data_platform_engineering` |
| `guidewell--vp-ai-factory` | `enterprise_ai_platform` | `ai_engineering`, `data_platform_engineering` |
| `healthverity--svp-product` | `data_products` | `data_products` |
| `ingram-content--vp-application-services` | `enterprise_it` | `enterprise_it_applications` |
| `innovaccer--head-of-product-population-health` | `data_products` | `data_products`, `clinical_informatics` |
| `kipu-health--vp-sales-engineering-solution-architecture` | `sales_engineering` | `sales_engineering_solutions` |
| `medidata--svp-product` | `clinical_data_products` | `data_products`, `clinical_informatics` |
| `medidata--vp-professional-services-data` | `data_consulting_services` | `professional_services_consulting` |
| `norstella--vp-strategic-accounts-rwd` | `commercial_technology` | `sales_leadership` |
| `premise-health--vp-business-applications` | `enterprise_applications` | `enterprise_it_applications` |
| `revance--head-of-enterprise-applications` | `enterprise_applications` | `enterprise_it_applications` |
| `sca-health--vp-data-ai` | `enterprise_data_and_ai` | `data_platform_engineering`, `ai_engineering` |
| `surescripts--vp-product-innovation-pa` | `analytics_product` | `data_products`, `clinical_informatics` |
| `swoop--vp-data-myhealthteam` | `data_platform` | `data_platform_engineering`, `analytics_bi` |
| `unitedhealth--vp-ai-ml-engineering-medicare` | `ai_ml_platform` | `ai_engineering`, `data_platform_engineering` |
| `unitedhealth--vp-people-analytics-data-strategy` | `people_analytics` | `people_analytics`, `analytics_bi` |
| `unitedhealth--vp-product-clinical-analytics` | `analytics_product` | `data_products`, `analytics_bi`, `clinical_informatics` |
| `abridge--head-of-data-science` | `data_science` | `data_science_ml` |
| `candid-health--engineering-leader-infrastructure-platform` | `data_platform` | `data_platform_engineering` |
| `komodo-health--vp-revenue-intelligence` | `commercial_technology` | `analytics_bi`, `enterprise_it_applications` |
| `overjet--head-of-product-rcm` | `product_leadership` | `product_management` |
| `pointclickcare--svp-gm-acute-payer` | `data_products_general_management` | `general_management`, `data_products` |
| `unlearn--vp-product` | `ai_product` | `product_management`, `ai_engineering` |

## Known gaps in the vocabulary

- **No general software-engineering value.** `cotiviti--vp-engineering` is a plain VP Engineering
  seat and lands on `data_platform_engineering` because nothing fits better. If a second such role
  arrives, add `software_engineering` rather than stretching this one further.
- **`clinical_informatics` is doing two jobs** — clinical-domain product work (Medidata,
  Surescripts, Innovaccer) and genuine clinical informatics. It is worth splitting the first time a
  record needs the narrower sense.
- **No comp/finance value beyond `actuarial_finance_analytics`**, which reads actuarial-first. One
  record uses it (Highmark) and it fits; a pure FP&A analytics seat would not.

## What this does not do

It does not make `functional_focus` a good dimension on its own. It makes it a *checkable* one.
Whether the marks it produces separate roles usefully is a question for the judgment ledger, which
holds 3 rows against the 30 `train.py` requires — so this change may be justified by legibility, and
may not claim a measured improvement, per the promotion ladder's evidence rule.

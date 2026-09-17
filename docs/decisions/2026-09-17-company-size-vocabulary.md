# `company_size`: headcount bands from Apollo, null where not enriched

**Date:** 2026-09-17
**Why:** the field did not exist (0 of 41 stated). The directive names it, reuses the
`search_plan` bands so the two agree, and names Apollo org enrichment as a source.

## The vocabulary (6)

`1_50` · `51_200` · `201_1000` · `1001_5000` · `5001_10000` · `10001_plus`

## Source

`estimated_num_employees` from Apollo organizations/enrich, 2026-09-17, cited in each enriched
record's `evidence` with the count. 14 pool companies enriched on the operator's $5 approval;
Pivotal Health was not, because no domain for it appears in its evidence and a guessed domain
enriches the wrong company. Staged and archive records are not enriched and stay null.

## Distribution (pool)

`201_1000` 6 · `10001_plus` 3 · `51_200` 2 · `5001_10000` 2 · `1001_5000` 1 · null 1

## Not declared as a dimension yet

No `company_size` preference is stated in the profile. Field rule and records are ready.

## The mapping

| record | old | new |
|---|---|---|
| `9amhealth--vp-data` | None | null |
| `abridge--head-of-data-science` | None | null |
| `adonis--director-data-science-ml` | None | 51_200 |
| `candid-health--engineering-leader-infrastructure-platform` | None | null |
| `clario--head-of-rd-ai-integrations` | None | null |
| `clover-health--head-of-engineering-data-platform` | None | null |
| `concertai--vp-imaging-workflow-products` | None | 1001_5000 |
| `cotiviti--vp-engineering` | None | null |
| `cvs-omnicare--cido` | None | 10001_plus |
| `gravie--vp-data` | None | 201_1000 |
| `guidewell--vp-ai-factory` | None | null |
| `healthverity--svp-product` | None | null |
| `highmark--vp-reserving-forecasting-trend-analytics` | None | 10001_plus |
| `ingram-content--vp-application-services` | None | null |
| `innovaccer--head-of-product-population-health` | None | null |
| `iqvia--head-of-product-media-os` | None | 10001_plus |
| `kipu-health--vp-sales-engineering-solution-architecture` | None | null |
| `komodo-health--group-vp-sales` | None | 201_1000 |
| `komodo-health--vp-revenue-intelligence` | None | null |
| `medidata--svp-product` | None | null |
| `medidata--vp-professional-services-data` | None | null |
| `norstella--vp-strategic-accounts-rwd` | None | null |
| `overjet--head-of-product-rcm` | None | null |
| `pivotal-health--head-of-data-engineering` | None | null |
| `planned-parenthood-federation-of-america--svp-development-data-operations-and-technology` | None | 5001_10000 |
| `pointclickcare--svp-gm-acute-payer` | None | null |
| `premise-health--vp-business-applications` | None | null |
| `psg--svp-gm-artemetrx` | None | 201_1000 |
| `rayzebio--vp-data-analytics-ai-technology` | None | 201_1000 |
| `revance--head-of-enterprise-applications` | None | null |
| `sca-health--vp-data-ai` | None | null |
| `strive-health--vp-data-platform` | None | 201_1000 |
| `surescripts--vp-product-innovation-pa` | None | null |
| `swoop--vp-data-myhealthteam` | None | null |
| `tebra--head-of-ai-engineering` | None | 201_1000 |
| `trella-health--vp-data-strategy` | None | 51_200 |
| `unitedhealth--vp-ai-ml-engineering-medicare` | None | null |
| `unitedhealth--vp-people-analytics-data-strategy` | None | null |
| `unitedhealth--vp-product-clinical-analytics` | None | null |
| `unlearn--vp-product` | None | null |
| `veeva--senior-director-data-cloud-solution-consulting` | None | 5001_10000 |

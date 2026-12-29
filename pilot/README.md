# Naa Na Sad Tay Pa-Catering? — 2025 data pilot

## Scope and results

The [filtered public CSV export](https://lovethephilippines.com/api/export/agency-awards?agency=city-of-cagayan-de-oro&year=2025&category=all) contains 1,167 unique award IDs for the City of Cagayan de Oro, Misamis Oriental. The export is derived from PhilGEPS via BetterGov.PH and Love the Philippines (CC BY 4.0 for the latter's derived work). Dates in the export span January 3 through December 9, 2025, with rows in all 12 months. The annual completeness of the mirror has not been independently established.

| Title screen | Candidate rows | Office matched | Candidate contract value | Office-matched contract value |
| --- | ---: | ---: | ---: | ---: |
| All food-related candidates | 145 | 105 (72.4%) | ₱156,581,142.45 | ₱133,288,058.45 (85.1%) |
| Food title without a mixed-package flag | 85 | 75 (88.2%) | ₱28,557,190.45 | ₱24,539,295.45 (85.9%) |
| Mixed package or lot requiring review | 60 | 30 (50.0%) | ₱128,023,952.00 | ₱108,748,763.00 (84.9%) |

The follow-up prioritized the highest-value unverified awards. It added **24 matches covering ₱119,287,635.45**. City bid covers supplied 18, an RFQ supplied one, and end-user rows in the city's 2025 second-semester Procurement Monitoring Report supplied five. The report matches used exact contract amounts and consistent procurement descriptions for PRs `25-0281`, `25-0535`, `25-0539`, `25-1937`, and `25-2072`. [Procurement Monitoring Report, pp. 297–300](https://www.cagayandeoro.gov.ph/index.php/procurement-monitoring-report.html?download=11245:city-government-of-cagayan-de-oro-submission-of-pmr-for-fy-2025-2nd-sem#page=297)

## Files and matching rules

- `cdo-awards-2025.csv` is the source export with its two attribution lines above the CSV headers.
- `cdo-catering-office-matches-2025.csv` has one row per candidate award ID, with the title, amount, purchase request number, match status, and evidence links. `award_date` preserves the date in the export.
- The screen matched the exported award title on catering variants, meal, snack, breakfast, lunch, dinner, or food pack as whole words. The title of the underlying notice, where available, supplied the purchase request number. The export title supplied the number for the other 27 candidates. Flagging words included venue, accommodation, other items, and numbered lots. This screen can miss generic titles and requires line-level review to confirm food-only amounts.
- Each match uses an explicitly documented requisition office or end-user unit. RFQs, purchase orders, and bid covers were linked by their printed purchase request ID. The five monitoring-report rows were linked by exact contract amount and procurement description. Names were normalized for case, whitespace, wrapped lines, and identifiable typos. Forty rows remain unverified. The largest is PR `24-1268` at ₱6,561,250.00. The city link labeled for that bid serves a PDF for a different project.
- Example PR `25-1366` links a ₱76,995 meal and snack award to the Community Improvement Division. [Award record](https://lovethephilippines.com/agency-awards/c3a62cc8-f257-4f88-8814-9fe931585000) · [City RFQ](https://www.cagayandeoro.gov.ph/phocadownloadpap/25-1366.pdf#page=1)

## What the pilot supports

The office ranking covers documented end users. For example, the ₱12.94 million Sendong commemoration food-pack bid names the **City Social Welfare and Development Office** on its cover and a continuing **Non-Office** allotment in its funding section. End-user assignment alone cannot establish the office budget that funded an award. [City bid cover](https://www.cagayandeoro.gov.ph/phocadownloadpap/403-2024%20PBD.pdf#page=1) · [Funding section](https://www.cagayandeoro.gov.ph/phocadownloadpap/403-2024%20PBD.pdf#page=38)

Verify dates before interpreting monthly timing. For example, the export lists December 9 for PR `25-2072`, while the city's notice of award is dated September 12. The purchase request and ₱6,398,920 contract amount agree. [Export detail](https://lovethephilippines.com/agency-awards/8919514b-447c-4d2b-a201-3e13fba79d7f) · [City notice](https://ulis.cagayandeoro.gov.ph/index.php/transparency-report/procurement-transparency/public-bidding/notice-of-award.html?download=9932%3Asupply-and-delivery-of-morning-snack-and-other-items-pr-no-25-2072-dated-may-8-2025-sn-83-2025&start=300#page=1)

Amounts are published contract values. They do not measure payments, food-only value in bundled contracts, budget shares, or waste. Office budget shares would require a verified funding-year and office appropriation match.

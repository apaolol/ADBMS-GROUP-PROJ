# Naa Na Sad Tay Pa-Catering? — 2025 data pilot

## Scope and results

The [filtered public CSV export](https://lovethephilippines.com/api/export/agency-awards?agency=city-of-cagayan-de-oro&year=2025&category=all) contains 1,167 unique award IDs for the City of Cagayan de Oro, Misamis Oriental. The export is derived from PhilGEPS via BetterGov.PH and Love the Philippines (CC BY 4.0 for the latter's derived work). Dates in the export span January 3 through December 9, 2025, with rows in all 12 months. The annual completeness of the mirror has not been independently established.

| Title screen | Candidate rows | Office matched | Candidate contract value | Office-matched contract value |
| --- | ---: | ---: | ---: | ---: |
| All food-related candidates | 145 | 81 (55.9%) | ₱156,581,142.45 | ₱14,000,423.00 (8.9%) |
| Food title without a mixed-package flag | 85 | 73 (85.9%) | ₱28,557,190.45 | ₱11,416,555.00 (40.0%) |
| Mixed package or lot requiring review | 60 | 8 (13.3%) | ₱128,023,952.00 | ₱2,583,868.00 (2.0%) |

## Files and matching rules

- `cdo-awards-2025.csv` is the source export with its two attribution lines above the CSV headers.
- `cdo-catering-office-matches-2025.csv` has one row per candidate award ID, with the title, amount, purchase request number, match status, and evidence links. `award_date` preserves the date in the export.
- The screen matched the exported award title on catering variants, meal, snack, breakfast, lunch, dinner, or food pack as whole words. The title of the underlying notice, where available, supplied the purchase request number. The export title supplied the number for the other 27 candidates. Flagging words included venue, accommodation, other items, and numbered lots. This screen can miss generic titles and requires line-level review to confirm food-only amounts.
- A match required a single purchase request ID and a City of Cagayan de Oro document printing that ID together with an explicit requisition office or end-user unit. The source set included the city's RFQ, purchase order, award, bid, and contract archives. Names were normalized for case, whitespace, wrapped lines, and identifiable typos. All 145 candidates had one purchase request ID. The 64 unverified rows lacked a confirmed office under this rule.
- Example PR `25-1366` links a ₱76,995 meal and snack award to the Community Improvement Division. [Award record](https://lovethephilippines.com/agency-awards/c3a62cc8-f257-4f88-8814-9fe931585000) · [City RFQ](https://www.cagayandeoro.gov.ph/phocadownloadpap/25-1366.pdf#page=1)

## What the pilot supports

The office matches support a view of documented award values, with coverage shown by both row count and pesos. A citywide office ranking would leave most of the candidate value unattributed. For example, the ₱12.94 million Sendong commemoration food-pack contract was funded from a continuing **Non-Office** allotment. Preserve that funding category for future analysis without treating it as the end-user office. [City bidding document](https://www.cagayandeoro.gov.ph/phocadownloadpap/403-2024%20PBD.pdf#page=38) · [City contract](https://ulis.cagayandeoro.gov.ph/index.php/transparency-report/procurement-transparency/public-bidding/contract.html?download=8458%3Asupply-and-delivery-of-food-packs-pr-no-24-5177-dated-nov-13-2024&start=300#page=1)

Verify dates before interpreting monthly timing. For example, the export lists December 9 for PR `25-2072`, while the city's notice of award is dated September 12. The purchase request and ₱6,398,920 contract amount agree. [Export detail](https://lovethephilippines.com/agency-awards/8919514b-447c-4d2b-a201-3e13fba79d7f) · [City notice](https://ulis.cagayandeoro.gov.ph/index.php/transparency-report/procurement-transparency/public-bidding/notice-of-award.html?download=9932%3Asupply-and-delivery-of-morning-snack-and-other-items-pr-no-25-2072-dated-may-8-2025-sn-83-2025&start=300#page=1)

Amounts are published contract values. They do not measure payments, food-only value in bundled contracts, budget shares, or waste. Office budget shares would require a verified funding-year and office appropriation match.

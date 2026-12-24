from pathlib import Path

import duckdb


SILVER_QUERY = r"""
    WITH candidates AS (
        SELECT DISTINCT
            TRIM(award_id) AS award_id,
            CAST(award_date AS DATE) AS award_date,
            TRIM(title) AS award_title,
            CAST(amount_php AS DECIMAL(18, 2)) AS amount_php,
            NULLIF(TRIM(awardee_name), '') AS supplier,
            TRIM(page_url) AS award_url
        FROM bronze
        WHERE starts_with(award_date, '2025-')
          AND regexp_matches(title, '\b(cater\w*|meals?|snacks?|breakfast|lunch|dinner|food packs?)\b', 'i')
    ),
    evidence AS (
        SELECT DISTINCT
            TRIM(award_id) AS award_id,
            NULLIF(TRIM(notice_title), '') AS notice_title,
            NULLIF(TRIM(purchase_request), '') AS purchase_request,
            scope,
            CASE WHEN match_status = 'matched'
                 AND NULLIF(TRIM(requesting_office), '') IS NOT NULL
                 AND NULLIF(TRIM(office_document_url), '') IS NOT NULL
                THEN upper(regexp_replace(TRIM(requesting_office), '\s+', ' ', 'g'))
            END AS requesting_office,
            NULLIF(TRIM(office_document_url), '') AS office_document_url
        FROM bronze_matches
    )
    SELECT candidates.*, evidence.notice_title, evidence.purchase_request,
           COALESCE(evidence.scope, 'needs_review') AS scope,
           evidence.requesting_office, evidence.office_document_url,
           CASE WHEN evidence.requesting_office IS NULL THEN 'Unverified'
                ELSE 'Matched' END AS office_status
    FROM candidates
    LEFT JOIN evidence USING (award_id)
"""


def main():
    bronze = Path(__file__).resolve().with_name("bronze.parquet")
    matches = bronze.with_name("bronze_office_matches.parquet")
    if not bronze.is_file() or not matches.is_file():
        raise SystemExit("Run extract.py to create the Bronze files first.")

    silver = bronze.with_name("silver.parquet")
    with duckdb.connect() as connection:
        connection.read_parquet(str(bronze)).create_view("bronze")
        connection.read_parquet(str(matches)).create_view("bronze_matches")
        connection.sql(SILVER_QUERY).create_view("catering")
        invalid = connection.sql("""
            SELECT COUNT(*) FROM (
                SELECT award_id FROM catering GROUP BY award_id
                HAVING COUNT(*) > 1 OR award_id IS NULL OR award_id = ''
                   OR COUNT(amount_php) <> COUNT(*) OR MIN(amount_php) <= 0
            )
        """).fetchall()[0][0]
        if invalid:
            raise SystemExit(f"Silver validation failed for {invalid} award IDs.")
        connection.table("catering").write_parquet(str(silver))
    print(f"Wrote {silver}")


if __name__ == "__main__":
    main()

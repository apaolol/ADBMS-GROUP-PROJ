from pathlib import Path

import duckdb


GOLD_QUERY = """
    SELECT office_status, requesting_office, scope,
           CAST(date_trunc('month', award_date) AS DATE) AS award_month,
           COUNT(*) AS award_count, SUM(amount_php) AS award_amount_php
    FROM silver
    GROUP BY office_status, requesting_office, scope, award_month
    ORDER BY award_month, office_status, requesting_office, scope
"""


def main():
    silver = Path(__file__).resolve().with_name("silver.parquet")
    if not silver.is_file():
        raise SystemExit("Run transform.py to create silver.parquet first.")

    gold = silver.with_name("gold.parquet")
    with duckdb.connect() as connection:
        connection.read_parquet(str(silver)).create_view("silver")
        connection.sql(GOLD_QUERY).write_parquet(str(gold))
    print(f"Wrote {gold}")


if __name__ == "__main__":
    main()

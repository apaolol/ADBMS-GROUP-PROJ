from pathlib import Path

import duckdb


def main():
    folder = Path(__file__).resolve().parent
    sources = (
        ("cdo-awards-2025.csv", "bronze.parquet", 2),
        ("cdo-catering-office-matches-2025.csv", "bronze_office_matches.parquet", 0),
    )
    with duckdb.connect() as connection:
        for source, output, skip in sources:
            rows = connection.read_csv(
                str(folder / "pilot" / source), header=True, all_varchar=True, skiprows=skip
            )
            rows.write_parquet(str(folder / output))
            print(f"Wrote {output}")


if __name__ == "__main__":
    main()

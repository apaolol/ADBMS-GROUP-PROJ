# Naa Na Sad Tay Pa-Catering?

2025 Cagayan de Oro catering and meal awards, using the take-home's DuckDB, Parquet, and Streamlit structure.

Run from this folder.

```powershell
python -m pip install -r requirements.txt
python extract.py
python transform.py
python gold.py
python -m streamlit run app.py
```

| Stage | Output | What it does |
| --- | --- | --- |
| Bronze | `bronze.parquet`, `bronze_office_matches.parquet` | Lands the award export and office evidence as text. |
| Silver | `silver.parquet` | Screens 2025 food-related titles, types dates and amounts, and joins office evidence by award ID. |
| Gold | `gold.parquet` | Totals award counts and amounts by month, scope, requesting office, and verification status. |

Expect **145 candidates**, including **105 office-matched awards (₱133,288,058.45)** and **40 office-unverified awards (₱23,293,084.00)**. These are published contract amounts and include mixed packages.

The dashboard includes monthly trends, office verification, office rankings, and a filterable award table with source links. Monthly charts use the export date.

[Pilot sources and matching rules](pilot/README.md) · [Take-home reference](../ADBMS%20TAKE%20HOME%20ACT/BAUTRO_PARQUET/adbms_act/)

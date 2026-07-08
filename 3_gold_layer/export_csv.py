import duckdb
from pathlib import Path

DB_FILE = Path("data/gold/airbnb_gold.duckdb")

con = duckdb.connect(str(DB_FILE))

tables = ["dim_city", "dim_room_type", "dim_day_type", "fact_listings"]

for table in tables:
    output_path = f"data/gold/{table}.csv"
    try:
        con.execute(f"COPY {table} TO '{output_path}' (HEADER, DELIMITER ',')")
        print(f"Exported: {output_path}")
    except Exception as e:
        print(f"Failed to export {table}: {e}")

con.close()
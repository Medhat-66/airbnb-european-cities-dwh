import pandas as pd
from pathlib import Path
from datetime import datetime, timezone

RAW_DATA_DIR = Path("data/raw")
BRONZE_OUTPUT_DIR = Path("data/bronze")
BRONZE_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

EXPECTED_CITIES = [
    "amsterdam", "athens", "barcelona", "berlin", "budapest",
    "lisbon", "london", "paris", "rome", "vienna",
]
EXPECTED_DAY_TYPES = ["weekdays", "weekends"]


def parse_filename(file_path: Path) -> dict:
    stem = file_path.stem.lower()
    parts = stem.split("_")
    if len(parts) != 2 or parts[1] not in EXPECTED_DAY_TYPES:
        raise ValueError(f"Unexpected file name: {file_path.name}")

    city, day_type_raw = parts
    day_type = "weekday" if day_type_raw == "weekdays" else "weekend"
    return {"city": city, "day_type": day_type}


def ingest_single_file(file_path: Path, load_timestamp: str) -> pd.DataFrame:
    metadata = parse_filename(file_path)

    df = pd.read_csv(file_path)

    df["source_city"] = metadata["city"]
    df["source_day_type"] = metadata["day_type"]
    df["source_file_name"] = file_path.name
    df["ingestion_timestamp"] = load_timestamp

    return df


def run_bronze_ingestion() -> pd.DataFrame:
    csv_files = sorted(RAW_DATA_DIR.glob("*.csv"))

    if not csv_files:
        raise FileNotFoundError(
            f"No CSV files found in {RAW_DATA_DIR}. "
            "Make sure the 20 Kaggle files are placed there."
        )

    print(f"Found {len(csv_files)} CSV files. Ingesting...")

    load_timestamp = datetime.now(timezone.utc).isoformat()
    all_dataframes = []

    for file_path in csv_files:
        try:
            df = ingest_single_file(file_path, load_timestamp)
            all_dataframes.append(df)
            print(f"  Loaded: {file_path.name}  ({len(df)} rows)")
        except ValueError as e:
            print(f"  Warning - skipped file: {e}")

    bronze_df = pd.concat(all_dataframes, ignore_index=True)

    csv_out = BRONZE_OUTPUT_DIR / "bronze_listings.csv"
    parquet_out = BRONZE_OUTPUT_DIR / "bronze_listings.parquet"

    bronze_df.to_csv(csv_out, index=False)
    bronze_df.to_parquet(parquet_out, index=False)

    print(f"\nSaved successfully:")
    print(f"  {csv_out}  ({len(bronze_df)} total rows)")
    print(f"  {parquet_out}")

    return bronze_df


if __name__ == "__main__":
    run_bronze_ingestion()
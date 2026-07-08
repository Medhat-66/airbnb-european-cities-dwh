import pandas as pd
import numpy as np
from pathlib import Path

BRONZE_FILE = Path("data/bronze/bronze_listings.csv")
SILVER_OUTPUT_DIR = Path("data/silver")
SILVER_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def load_bronze() -> pd.DataFrame:
    df = pd.read_csv(BRONZE_FILE)
    print(f"Loaded bronze data: {df.shape[0]} rows, {df.shape[1]} columns")
    return df


def drop_unused_columns(df: pd.DataFrame) -> pd.DataFrame:
    columns_to_drop = ["Unnamed: 0"]
    existing = [c for c in columns_to_drop if c in df.columns]
    df = df.drop(columns=existing)
    print(f"Dropped columns: {existing}")
    return df


def standardize_categorical_columns(df: pd.DataFrame) -> pd.DataFrame:
    if "room_type" in df.columns:
        df["room_type"] = df["room_type"].str.strip().str.lower()

    if "source_city" in df.columns:
        df["source_city"] = df["source_city"].str.strip().str.lower()

    if "source_day_type" in df.columns:
        df["source_day_type"] = df["source_day_type"].str.strip().str.lower()

    return df


def enforce_dtypes(df: pd.DataFrame) -> pd.DataFrame:
    bool_columns = ["room_shared", "room_private", "host_is_superhost"]
    for col in bool_columns:
        if col in df.columns:
            df[col] = df[col].astype(bool)

    int_columns = ["multi", "biz", "bedrooms"]
    for col in int_columns:
        if col in df.columns:
            df[col] = df[col].astype(int)

    float_columns = [
        "realSum", "person_capacity", "cleanliness_rating",
        "guest_satisfaction_overall", "dist", "metro_dist",
        "attr_index", "attr_index_norm", "rest_index",
        "rest_index_norm", "lng", "lat",
    ]
    for col in float_columns:
        if col in df.columns:
            df[col] = df[col].astype(float)

    return df


def remove_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    before = len(df)
    df = df.drop_duplicates()
    after = len(df)
    print(f"Removed {before - after} duplicate rows")
    return df


def handle_price_outliers(df: pd.DataFrame, lower_quantile=0.01, upper_quantile=0.99) -> pd.DataFrame:
    if "realSum" not in df.columns:
        return df

    lower_bound = df["realSum"].quantile(lower_quantile)
    upper_bound = df["realSum"].quantile(upper_quantile)

    before = len(df)
    df = df[(df["realSum"] >= lower_bound) & (df["realSum"] <= upper_bound)]
    after = len(df)

    print(f"Price outlier filtering: kept rows between {lower_bound:.2f} and {upper_bound:.2f}")
    print(f"Removed {before - after} outlier rows ({(before - after) / before * 100:.2f}%)")

    return df


def add_derived_features(df: pd.DataFrame) -> pd.DataFrame:
    if "realSum" in df.columns and "person_capacity" in df.columns:
        df["price_per_person"] = df["realSum"] / df["person_capacity"]

    return df


def run_silver_cleaning() -> pd.DataFrame:
    df = load_bronze()
    df = drop_unused_columns(df)
    df = standardize_categorical_columns(df)
    df = enforce_dtypes(df)
    df = remove_duplicates(df)
    df = handle_price_outliers(df)
    df = add_derived_features(df)

    csv_out = SILVER_OUTPUT_DIR / "silver_listings.csv"
    parquet_out = SILVER_OUTPUT_DIR / "silver_listings.parquet"

    df.to_csv(csv_out, index=False)
    df.to_parquet(parquet_out, index=False)

    print(f"\nSaved successfully:")
    print(f"  {csv_out}  ({len(df)} total rows)")
    print(f"  {parquet_out}")

    return df


if __name__ == "__main__":
    run_silver_cleaning()
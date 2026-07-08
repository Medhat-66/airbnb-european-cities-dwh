import pandas as pd
from pathlib import Path

BRONZE_FILE = Path("data/bronze/bronze_listings.csv")

pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)


def main():
    df = pd.read_csv(BRONZE_FILE)

    print("=" * 60)
    print("SHAPE")
    print("=" * 60)
    print(df.shape)

    print("\n" + "=" * 60)
    print("COLUMNS AND DTYPES")
    print("=" * 60)
    print(df.dtypes)

    print("\n" + "=" * 60)
    print("NULL COUNTS")
    print("=" * 60)
    print(df.isnull().sum())

    print("\n" + "=" * 60)
    print("DUPLICATE ROWS")
    print("=" * 60)
    print(df.duplicated().sum())

    print("\n" + "=" * 60)
    print("BASIC STATS (numeric columns)")
    print("=" * 60)
    print(df.describe())

    print("\n" + "=" * 60)
    print("CORRELATION WITH PRICE (realSum)")
    print("=" * 60)
    if "realSum" in df.columns:
        numeric_df = df.select_dtypes(include="number")
        correlations = numeric_df.corr(numeric_only=True)["realSum"].sort_values(ascending=False)
        print(correlations)
    else:
        print("Column 'realSum' not found. Check actual column names above.")

    print("\n" + "=" * 60)
    print("ROWS PER CITY")
    print("=" * 60)
    if "source_city" in df.columns:
        print(df["source_city"].value_counts())


if __name__ == "__main__":
    main()
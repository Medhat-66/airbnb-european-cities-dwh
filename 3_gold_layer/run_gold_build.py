import duckdb
from pathlib import Path

SQL_FILE = Path("3_gold_layer/build_star_schema.sql")
DB_FILE = Path("data/gold/airbnb_gold.duckdb")

DB_FILE.parent.mkdir(parents=True, exist_ok=True)


def main():
    con = duckdb.connect(str(DB_FILE))

    sql_script = SQL_FILE.read_text(encoding="utf-8")

    print(f"Running {SQL_FILE} ...\n")
    result = con.execute(sql_script)

    try:
        rows = result.fetchall()
        columns = [desc[0] for desc in result.description]
        print(f"{' | '.join(columns)}")
        print("-" * 40)
        for row in rows:
            print(row)
    except Exception:
        pass

    print(f"\nGold database saved at: {DB_FILE}")
    con.close()


if __name__ == "__main__":
    main()
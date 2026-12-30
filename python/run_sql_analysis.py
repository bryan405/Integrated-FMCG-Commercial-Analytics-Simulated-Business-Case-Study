"""Run the business analysis queries and save each result as a CSV file.

Usage:
    python python/run_sql_analysis.py                    # saves to sql/business_analysis/results
    python python/run_sql_analysis.py --output my_folder

The queries run in DuckDB, a small local database. No account or connection is needed.
"""
import argparse
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
SQL_FOLDER = ROOT / "sql" / "business_analysis"


def main():
    parser = argparse.ArgumentParser(description="Run the business analysis queries.")
    parser.add_argument("--data", type=Path, default=ROOT / "data")
    parser.add_argument("--output", type=Path, default=SQL_FOLDER / "results")
    options = parser.parse_args()
    options.output.mkdir(parents=True, exist_ok=True)

    database = duckdb.connect()
    load_script = (SQL_FOLDER / "00_load_data.sql").read_text(encoding="utf-8")
    folder = options.data.resolve().as_posix().replace("'", "''")
    database.execute(load_script.replace("{data}", folder))

    for query_file in sorted(SQL_FOLDER.glob("0[1-9]_*.sql")):
        result = database.execute(query_file.read_text(encoding="utf-8")).df()
        result.to_csv(options.output / f"{query_file.stem}.csv", index=False, encoding="utf-8")
        print(f"\n{query_file.name}: {len(result)} rows\n{result.to_string(index=False)}")


if __name__ == "__main__":
    main()

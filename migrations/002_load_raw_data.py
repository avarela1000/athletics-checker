"""Loads the raw CSV files into raw_ tables, exactly as they are."""

import pandas as pd

WHY = ("copies the messy CSVs from raw/ into raw_students, raw_waivers and "
       "raw_visits without changing anything, so the cleaning happens in SQL "
       "where we can count every step.")


def run(conn, project_dir):
    for name in ("students", "waivers", "visits"):
        # dtype=str and keep_default_na=False keep every value as the
        # exact text in the file: "001234" stays "001234", blanks stay "".
        df = pd.read_csv(
            project_dir / "raw" / f"{name}.csv",
            dtype=str,
            keep_default_na=False,
        )
        df.to_sql(f"raw_{name}", conn, index=False, if_exists="replace")

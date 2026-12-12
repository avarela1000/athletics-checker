"""Loads the raw check-in sheet into raw_checkins, exactly as it is."""

import pandas as pd

WHY = ("copies raw/checkins.csv into raw_checkins without changing "
       "anything, so the cleaning and splitting into tables happens in SQL "
       "where we can count every step.")


def run(conn, project_dir):
    # dtype=str and keep_default_na=False keep every value as the exact
    # text in the file: "6:02" stays "6:02", "Yes" stays "Yes".
    df = pd.read_csv(
        project_dir / "raw" / "checkins.csv",
        dtype=str,
        keep_default_na=False,
    )
    df.to_sql("raw_checkins", conn, index=False, if_exists="replace")

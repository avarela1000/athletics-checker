"""
Looks at the raw sign-in sheet with pandas and counts the problems.

    python tools/count_raw_problems.py
"""

from pathlib import Path

import pandas as pd

RAW = Path(__file__).resolve().parent.parent / "raw"
df = pd.read_csv(RAW / "checkins.csv", dtype=str, keep_default_na=False)

print(f"checkins.csv: {len(df)} rows")
print(f"columns: {list(df.columns)}")
print()
print(df.head(3).to_string(index=False))
print()

# Problem 1: hours without a leading zero ("6:02"), which sort wrong as text
p1 = df["check_in_time"].str.fullmatch(r"\d{4}-\d\d-\d\d \d:\d\d").sum()
print("1. check_in_time hour is one digit (6:02, not 06:02):", p1)

# Problem 2: times with no seconds (SQLite's standard is HH:MM:SS)
p2 = (~df["check_in_time"].str.fullmatch(r"\d{4}-\d\d-\d\d \d\d:\d\d:\d\d")).sum()
print("2. check_in_time not in YYYY-MM-DD HH:MM:SS format:", p2)

# Problem 3: no check-out time at all
print("3. rows with no check-out time (there's no column for it):", len(df))

# Problem 4: waiver stored as Yes/No text on every check-in row
print("4. waiver_signed values:", df["waiver_signed"].value_counts().to_dict())

# Problem 5: people who checked in without a waiver
p5 = (df["waiver_signed"].str.strip().str.lower() == "no").sum()
print("5. check-ins by someone with no waiver:", p5)

# Problem 6: person info repeated on every check-in row
print("6. check-in rows per ID (more than 1 = repeated info):",
      df["id_number"].value_counts().max())

# Problem 7: guests are mixed in with students and faculty
print("7. rows by role:", df["role"].value_counts().to_dict())

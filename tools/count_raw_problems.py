"""
Counts the problems in the raw CSV files with pandas.

    python tools/count_raw_problems.py
"""

from pathlib import Path

import pandas as pd

RAW = Path(__file__).resolve().parent.parent / "raw"

students = pd.read_csv(RAW / "students.csv", dtype=str, keep_default_na=False)
waivers = pd.read_csv(RAW / "waivers.csv", dtype=str, keep_default_na=False)
visits = pd.read_csv(RAW / "visits.csv", dtype=str, keep_default_na=False)

print(f"students.csv: {len(students)} rows, columns {list(students.columns)}")
print(f"waivers.csv:  {len(waivers)} rows, columns {list(waivers.columns)}")
print(f"visits.csv:   {len(visits)} rows, columns {list(visits.columns)}")
print()


def fixed(ids):
    return ids.str.strip().str.zfill(6)


# Problem 1: student IDs that lost their leading zeros
p1 = (students["student_id"].str.len() < 6).sum()
print("1. students.student_id missing leading zeros:", p1)

# Problem 2: the same student entered more than once
p2 = fixed(students["student_id"]).duplicated().sum()
print("2. students duplicate rows (same ID once zeros are fixed):", p2)

# Problem 3: names with no text, or extra spaces
p3a = (students["name"].str.strip() == "").sum()
p3b = ((students["name"] != students["name"].str.strip())
       | students["name"].str.contains("  ")).sum() - p3a
print("3. students.name blank:", p3a, "| with extra spaces:", p3b)

# Problem 4: class year that isn't a year
p4 = (~students["class_year"].str.fullmatch(r"20\d\d")).sum()
print("4. students.class_year blank or 'N/A':", p4)

# Problem 5: waiver dates written MM/DD/YYYY instead of YYYY-MM-DD
p5 = waivers["signed_date"].str.fullmatch(r"\d\d/\d\d/\d{4}").sum()
print("5. waivers.signed_date in MM/DD/YYYY format:", p5)

# Problem 6: waivers signed twice, or for IDs not on the roster
roster = set(fixed(students["student_id"]))
w_ids = fixed(waivers["student_id"])
print("6. waivers duplicate students:", w_ids.duplicated().sum(),
      "| IDs not on the roster:", (~w_ids.isin(roster)).sum())

# Problem 7: visits with no check-out time (forgot to sign out)
p7 = (visits["check_out_time"].str.strip() == "").sum()
print("7. visits.check_out_time blank:", p7)

# Problem 8: check-out earlier than check-in (typed in the wrong boxes)
t_in = pd.to_datetime(visits["check_in_time"].str.replace("T", " "))
t_out = pd.to_datetime(visits["check_out_time"].str.replace("T", " "), errors="coerce")
print("8. visits with check-out before check-in:", (t_out < t_in).sum())

# Problem 9: timestamps with a 'T' in the middle
p9 = visits["check_in_time"].str.contains("T").sum()
print("9. visits.check_in_time with a 'T':", p9)

# Problem 10: visits for IDs that aren't registered students
p10 = (~fixed(visits["student_id"]).isin(roster)).sum()
print("10. visits for IDs not on the roster:", p10)

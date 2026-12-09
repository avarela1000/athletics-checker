"""
Makes the made-up sample data in raw/.

None of these people are real. Names are random first + last name
combinations, and every ID, date and visit is generated here. That
keeps us inside the class data rules (no individual-level data about
real college students or employees).

The data is messy on purpose, the way a real sign-in sheet would be,
so our migrations have real cleaning work to do in SQL.

Run it from the project folder:   python tools/make_sample_data.py
(It always makes the same data, because the random seed is fixed.)
"""

import csv
import random
from datetime import date, datetime, timedelta
from pathlib import Path

random.seed(2026)

RAW = Path(__file__).resolve().parent.parent / "raw"
RAW.mkdir(exist_ok=True)

FIRST = [
    "Avery", "Blake", "Carmen", "Dante", "Elena", "Felix", "Gianna", "Hector",
    "Imani", "Jalen", "Kira", "Luca", "Maya", "Nico", "Olivia", "Parker",
    "Quinn", "Rosa", "Silas", "Tessa", "Uriel", "Valeria", "Wes", "Ximena",
    "Yusuf", "Zoe", "Aiden", "Bianca", "Caleb", "Daria",
]
LAST = [
    "Alvarez", "Brennan", "Castillo", "Dawson", "Ellis", "Fischer", "Garza",
    "Hughes", "Ibarra", "Jensen", "Kowalski", "Lindqvist", "Moreno", "Nakamura",
    "Okafor", "Patel", "Quintero", "Ramsey", "Sullivan", "Torres", "Underwood",
    "Vasquez", "Whitaker", "Yamada", "Zimmerman",
]

N_STUDENTS = 75

# ---------------------------------------------------------------
# Clean "truth" first
# ---------------------------------------------------------------
ids = random.sample(range(1200, 2000), N_STUDENTS)
names = set()
students = []
for sid in ids:
    while True:
        name = f"{random.choice(FIRST)} {random.choice(LAST)}"
        if name not in names:
            names.add(name)
            break
    students.append({
        "student_id": f"{sid:06d}",
        "name": name,
        "class_year": str(random.choice([2027, 2028, 2029, 2030])),
    })

# ---------------------------------------------------------------
# students.csv, made messy
# ---------------------------------------------------------------
rows = [dict(s) for s in students]

for r in random.sample(rows, 20):          # leading zeros lost
    r["student_id"] = str(int(r["student_id"]))
for r in random.sample(rows, 10):          # stray spaces around names
    r["name"] = f"  {r['name']} "
for r in random.sample(rows, 3):           # double space inside a name
    r["name"] = r["name"].replace(" ", "  ", 1)
year_rows = random.sample(rows, 10)
for r in year_rows[:6]:                    # "N/A" class year
    r["class_year"] = "N/A"
for r in year_rows[6:]:                    # blank class year
    r["class_year"] = ""

# 4 duplicate rows: same student entered twice, ID typed differently
for s in random.sample(students, 4):
    rows.append({
        "student_id": str(int(s["student_id"])),
        "name": s["name"],
        "class_year": s["class_year"],
    })

# 3 junk rows with no name
for sid in (1100, 1101, 1102):
    rows.append({"student_id": f"{sid:06d}", "name": "", "class_year": ""})

random.shuffle(rows)
with open(RAW / "students.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["student_id", "name", "class_year"])
    w.writeheader()
    w.writerows(rows)

# ---------------------------------------------------------------
# waivers.csv: 60 of 75 students signed (15 never did)
# ---------------------------------------------------------------
signed = random.sample(students, 60)
waivers = []
for s in signed:
    d = date(2026, 8, 20) + timedelta(days=random.randint(0, 80))
    waivers.append({"student_id": s["student_id"], "signed_date": d})

for w_ in random.sample(waivers, 5):       # signed a second time later
    waivers.append({
        "student_id": w_["student_id"],
        "signed_date": w_["signed_date"] + timedelta(days=random.randint(5, 30)),
    })
for sid in (1050, 1051, 1052):             # waivers for IDs not on the roster
    waivers.append({"student_id": f"{sid:06d}", "signed_date": date(2026, 9, 2)})

w_rows = []
for i, w_ in enumerate(waivers):
    sid = w_["student_id"]
    if random.random() < 0.25:
        sid = str(int(sid))
    d = w_["signed_date"]
    # 25 dates written the American way, MM/DD/YYYY
    d_text = d.strftime("%m/%d/%Y") if i % 3 == 0 and i < 75 else d.isoformat()
    w_rows.append({"student_id": sid, "signed_date": d_text})

random.shuffle(w_rows)
with open(RAW / "waivers.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["student_id", "signed_date"])
    w.writeheader()
    w.writerows(w_rows)

# ---------------------------------------------------------------
# visits.csv: four weeks, Nov 9 - Dec 6
# ---------------------------------------------------------------
# Some students come a lot, some rarely, 8 never come.
never = set(s["student_id"] for s in random.sample(students, 8))
weights = {
    s["student_id"]: (0 if s["student_id"] in never
                      else random.choice([1, 1, 2, 3, 5, 8]))
    for s in students
}
pool = [sid for sid, wt in weights.items() for _ in range(wt)]

HOURS = [6, 7, 8, 11, 12, 13, 15, 15, 16, 16, 16, 17, 17, 17, 18, 18, 19, 20]

visits = []
start = date(2026, 11, 9)
for day in range(28):
    d = start + timedelta(days=day)
    n = random.randint(12, 18) if d.weekday() < 5 else random.randint(5, 9)
    for _ in range(n):
        sid = random.choice(pool)
        t_in = datetime(d.year, d.month, d.day,
                        random.choice(HOURS), random.randint(0, 59))
        t_out = t_in + timedelta(minutes=random.randint(25, 110))
        visits.append([sid, t_in, t_out])

v_rows = []
for sid, t_in, t_out in visits:
    v_rows.append({
        "student_id": sid,
        "check_in_time": t_in.strftime("%Y-%m-%d %H:%M:%S"),
        "check_out_time": t_out.strftime("%Y-%m-%d %H:%M:%S"),
    })

for r in random.sample(v_rows, 20):        # forgot to sign out
    r["check_out_time"] = ""
closed = [r for r in v_rows if r["check_out_time"]]
for r in random.sample(closed, 6):         # in and out typed in the wrong boxes
    r["check_in_time"], r["check_out_time"] = r["check_out_time"], r["check_in_time"]
for r in random.sample(v_rows, 30):        # "T" between date and time
    r["check_in_time"] = r["check_in_time"].replace(" ", "T")
for r in random.sample(v_rows, int(len(v_rows) * 0.15)):
    r["student_id"] = str(int(r["student_id"]))

for _ in range(12):                        # ID typos: nobody on the roster
    t_in = datetime(2026, 11, random.randint(9, 30), random.choice(HOURS), 0)
    v_rows.append({
        "student_id": f"{random.randint(3000, 3999):06d}",
        "check_in_time": t_in.strftime("%Y-%m-%d %H:%M:%S"),
        "check_out_time": (t_in + timedelta(minutes=45)).strftime("%Y-%m-%d %H:%M:%S"),
    })

v_rows.sort(key=lambda r: r["check_in_time"].replace("T", " "))
with open(RAW / "visits.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["student_id", "check_in_time", "check_out_time"])
    w.writeheader()
    w.writerows(v_rows)

print(f"students.csv: {len(rows)} rows")
print(f"waivers.csv:  {len(w_rows)} rows")
print(f"visits.csv:   {len(v_rows)} rows")

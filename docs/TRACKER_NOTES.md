# Notes for the Project Tracker

These are drafts for the tracker sections, filled in with the real
output from our code. Read each one, put it in your own words where the
tracker asks for that, and remember the syllabus rule: say which AI you
used (Claude) and paste your exact prompts.

---

## Our data (name and link)

**DeVries Gym sign-in sample data.** It's made up by our team with
`tools/make_sample_data.py` (fixed random seed, so it's the same every
time). The files are in `raw/`: `students.csv`, `waivers.csv` and
`visits.csv`.

**Data rules:** none of these people are real. Every name, ID, date
and visit is generated. There's no individual-level data about real
students or employees, and we own the data because we made it.
**Is it big enough for three tables?** Yes: 82 student rows, 68 waiver rows and 361
visit rows, which become 3 linked tables.

**Created:** Dec 8, 2026, covering four weeks of visits (Nov 9 – Dec 6).

---

## First look and what's messy (from `python tools/count_raw_problems.py`)

- `students.csv`: 82 rows, columns student_id, name, class_year
- `waivers.csv`: 68 rows, columns student_id, signed_date
- `visits.csv`: 361 rows, columns student_id, check_in_time, check_out_time

| # | Problem | Column | Count |
|---|---|---|---|
| 1 | IDs lost their leading zeros ("1428" instead of "001428") | students.student_id | 24 |
| 2 | Same student entered twice | students.student_id | 4 |
| 3 | Blank names / names with extra spaces | students.name | 3 / 10 |
| 4 | Class year blank or "N/A" | students.class_year | 13 |
| 5 | Dates written MM/DD/YYYY | waivers.signed_date | 23 |
| 6 | Waiver signed twice / for an ID not on the roster | waivers.student_id | 5 / 3 |
| 7 | Forgot to sign out (blank check-out) | visits.check_out_time | 20 |
| 8 | Check-out earlier than check-in (typed in the wrong boxes) | visits | 6 |
| 9 | Timestamps with a "T" in the middle | visits.check_in_time | 30 |
| 10 | Visits for IDs that aren't registered | visits.student_id | 12 |

The pandas code for each count is in `tools/count_raw_problems.py`.

---

## Who the app is for and what it does

The **front desk** checks people in and out, **athletics staff** see who
has or hasn't signed a waiver, and **public safety** can see how many
people are in the gym.

1. **See how many people are in the gym** (Dashboard, Check In)
2. **Record each student's gym history** (Check In saves visits; Attendance History shows them)
3. **See who has or hasn't filled out a waiver** (Waiver Management)

---

## Page outline

| Page | What someone picks | What they see | Query behind it |
|---|---|---|---|
| Dashboard | Time period for top users | People inside, today's visits, waiver counts, top gym users | `current_occupancy` view (visits JOIN students LEFT JOIN waivers); CTE for top users |
| Student Roster | Search box; new student form | Every student, waiver status, total visits | `student_summary` view (students LEFT JOIN waivers LEFT JOIN visits, GROUP BY) |
| Check In | Student ID, Check In / Check Out | Success or error message, who's inside | INSERT / UPDATE visits; checks waiver first |
| Waiver Management | Student to mark as signed; search | Students missing a waiver, everyone's status | Anti join: students LEFT JOIN waivers WHERE waiver IS NULL |
| Attendance History | Status filter; search | Every visit with times and minutes | visits JOIN students, filtered with ? parameters |
| Our Dataset | A table | Raw vs. cleaned row counts, the whole table | SELECT * from the chosen table |

---

## Schema (ERD)

The Mermaid code is in `docs/erd.md`. Paste it into mermaid.live for the screenshot.

**Schema check: three questions the app asks**
1. *Who is in the gym right now, and did they sign a waiver?* Uses visits (no check-out yet), students (name) and waivers (LEFT JOIN, since some may be missing).
2. *Who hasn't signed a waiver?* Uses students and waivers (anti join).
3. *Who uses the gym the most?* Uses visits (count per student) and students (name).

All three work with this schema.

---

## Migration log

| # | File | What it changes | Why we needed it | Row counts before → after |
|---|---|---|---|---|
| 1 | `001_create_tables.sql` | Creates students, waivers and visits with primary keys, foreign keys, CHECK rules and the "one open visit per student" index | The app needs the tables, and the rules stop bad data from getting in | All tables 0 → 0 |
| 2 | `002_load_raw_data.py` | Loads the 3 CSVs into raw_students, raw_waivers and raw_visits as plain text | Keeps the original data untouched so the cleaning can happen in SQL, step by step | raw_students 0 → 82, raw_waivers 0 → 68, raw_visits 0 → 361 |
| 3 | `003_clean_students_and_waivers.sql` | Fixes leading zeros, trims names, drops blank and duplicate students; fixes MM/DD/YYYY dates, keeps each student's first waiver, drops waivers for unknown IDs | Duplicate and blank students would break the roster and counts; waivers have to match real students | students 0 → 75 (from 82 raw), waivers 0 → 60 (from 68 raw) |
| 4 | `004_clean_visits.sql` | Fixes leading zeros and "T" timestamps, swaps backwards check-in/out, closes forgotten sign-outs at 10 PM and marks them auto_closed, drops visits for unknown IDs | Forgotten sign-outs would make people look like they're still inside; unknown IDs break the foreign key | visits 0 → 349 (from 361 raw) |
| 5 | `005_create_views.sql` | Creates the `current_occupancy` and `student_summary` views | The dashboard and roster use the same joins, so they're saved once | No row changes |

---

## The rebuild check

Delete `project.db`, then run `python rebuild.py`. Paste what it prints.
It should end with:

```
Done. Final row counts:
  raw_students   82
  raw_visits     361
  raw_waivers    68
  students       75
  visits         349
  waivers        60
```

---

## The queries that answer our question

All of them are in `docs/showcase_queries.sql`. Run them with
`python tools/run_showcase_queries.py`.

**Q1, LEFT JOIN across 3 tables + GROUP BY: every student's waiver status and visit count.**
13 students have 0 visits, and they still show up because of the LEFT JOIN.
An inner JOIN would have dropped them. *Do we believe it?* Yes: we
checked that Q6 (NOT EXISTS) finds the same 13 students with no visits.

**Q2, aggregation: busiest days of the week.**
Weekdays average 14–15.5 visits a day, and weekends about 7. *Do we believe
it?* Yes. Every day of the week appears exactly 4 times in our four
weeks, so the averages are fair. Fewer people coming on weekends makes sense for a campus gym. But this is
sample data, so we'd want real sign-ins before telling athletics anything.

**Q3, aggregation: busiest hour.** 5 PM (67 visits), then 4 PM and 6 PM, which is right after classes.

**Q4, CTE: top gym users and how long they stay.**
The top users came 12–14 times in four weeks and stay about 56–70
minutes. *Do we believe it?* Mostly. We left the auto-closed visits out of the average
minutes, because their 10 PM check-out time was made up by our cleaning.
Without that, the averages would be too high.

**Q5, anti join (LEFT JOIN … IS NULL): students with no waiver.** 15 students.
This matches 75 students − 60 waivers.

**Q6, anti join (NOT EXISTS): registered students who never came.** 13 students.

**Q7: visits by students with no waiver on file.** 50 visits by 12
students, from before the new app. The new check-in page blocks this.

---

## The app: where user input goes into a query

Every one of these goes in as a `?` parameter, never pasted into the SQL
string. They're all in `database.py`.

| Page | User input | Function | Query |
|---|---|---|---|
| Student Roster | Search box | `get_students_table` | `WHERE name LIKE ? OR student_id LIKE ?` |
| Student Roster | Name, ID, class year | `add_student` | `INSERT INTO students ... VALUES (?, ?, ?)` |
| Check In | Student ID | `check_in_student` | `INSERT INTO visits ... VALUES (?, ?)` |
| Check In | Student ID | `check_out_student` | `UPDATE visits SET check_out_time = ? WHERE student_id = ? ...` |
| Waiver Management | Search box | `get_waiver_list` | `WHERE name LIKE ? OR student_id LIKE ?` |
| Waiver Management | Student picked | `sign_waiver` | `INSERT INTO waivers ... VALUES (?, ?)` |
| Attendance History | Search box | `get_visit_history` | `WHERE (s.name LIKE ? OR s.student_id LIKE ?)` |
| Dashboard | Time period | `get_top_visitors` | `WHERE check_in_time >= datetime(?, ?)` and `LIMIT ?` |
| Our Dataset | Table picked | `get_table` | Table names can't be `?` parameters, so it only accepts names from a fixed list |

---

## Showcase plan (one idea)

Each person explains one table and one query:

- **Nolan:** `visits` and the check-in page (INSERT/UPDATE), plus Q4 (the CTE)
- **Anthony:** `students` and the roster page, plus Q1 (the 3-table LEFT JOIN)
- **Lillian:** `waivers` and the waiver page, plus Q5 (the anti join)

---

## Defect log ideas (real things that happened, so write them in your words)

1. **Dec 8, Claude.** The first SQL version saved timestamps with SQLite's
   `datetime('now', 'localtime')`. In a Codespace, "local" time is UTC, so
   every check-in would be 5 hours off. We caught it because our own
   "what could go wrong" plan warned about it, and we fixed it by making
   Eastern-time timestamps in Python (`zoneinfo`).
2. **Dec 8, Claude.** It gave us `database.py` and pages, but `database.py`
   ended up inside `app_pages/`. The app crashed with
   `ModuleNotFoundError: No module named 'database'`. We fixed it by moving it next to `app.py`.
3. **Dec 8, Claude.** It gave us a new roster page as `student_roster.py`,
   but our app opens `students.py`. Students added on the website were
   never saved. We caught it by running a SELECT on the database and seeing only the 2
   starting students, and fixed it by replacing `students.py`.
4. **Dec 8, Claude.** The first SQL version had 2 tables with no foreign key,
   which would only get about 8 of 15 points for tables and joins. We caught it by comparing it to the
   rubric, and rebuilt it as 3 linked tables with migrations.
5. **Our old code (found Dec 8).** The old history page sorted times
   *after* turning them into text like "Dec 08, 2026 - 07:48 PM", so they
   sorted alphabetically instead of by time. The SQL version uses
   `ORDER BY check_in_time`.

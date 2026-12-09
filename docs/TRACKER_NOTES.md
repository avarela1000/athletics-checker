# Notes for the Project Tracker

These are drafts for the tracker sections, filled in with the real
output from our code. Read each one, put it in your own words where the
tracker asks for that, and remember the syllabus rule: say which AI you
used (Claude) and paste your exact prompts.

---

## Our data (name and link)

**DeVries Gym sign-in sheet (sample).** It's in `raw/checkins.csv`.

**Data rules:** our team made this data up. None of the 40 people are
real, so there's no individual-level data about real students or
employees, and we own it because we made it.
**Is it big enough for three tables?** Yes. The one flat sheet splits into people, waivers and visits.

**Date:** all 40 check-ins are from Nov 19, 2026.

---

## First look and what's messy (from `python tools/count_raw_problems.py`)

**40 rows.** Columns: checkin_id, name, id_number, role, check_in_time, waiver_signed.

```
checkin_id          name id_number    role   check_in_time waiver_signed
         1  Maya Johnson     24817 Student 2026-11-19 6:02           Yes
         2 Daniel Okafor     10234 Faculty 2026-11-19 6:08           Yes
         3   Priya Patel     24928 Student 2026-11-19 6:15           Yes
```

| # | Problem | Column | Count |
|---|---|---|---|
| 1 | Hour has no leading zero ("6:02"), so times sort wrong as text ("10:05" comes before "6:02") | check_in_time | 23 |
| 2 | Times aren't in SQLite's standard `YYYY-MM-DD HH:MM:SS` format (no seconds) | check_in_time | 40 |
| 3 | No check-out time recorded at all | (missing column) | 40 |
| 4 | Waiver is stored as "Yes"/"No" text, repeated on every check-in row | waiver_signed | 29 Yes / 11 No |
| 5 | People checked in without a waiver | waiver_signed | 11 |
| 6 | Person info (name, role) is repeated on every check-in instead of stored once | name, role | every row |

The pandas code for each count is in `tools/count_raw_problems.py`.

---

## Who the app is for and what it does

The **front desk** checks people in and out, **athletics staff** see who
has or hasn't signed a waiver, and **public safety** can see how many
people are in the gym.

1. **See how many people are in the gym** (Dashboard, Check In)
2. **Record everyone's gym history** (Check In saves visits; Attendance History shows them)
3. **See who has or hasn't filled out a waiver** (Waiver Management)

---

## Page outline

| Page | What someone picks | What they see | Query behind it |
|---|---|---|---|
| Dashboard | Nothing | People inside, today's visits, waiver counts, breakdown by role | `current_occupancy` view (visits JOIN people LEFT JOIN waivers); CTE for the role breakdown |
| Gym Roster | Search, role filter; new-person form | Everyone, their role, waiver status, total visits | `person_summary` view (people LEFT JOIN waivers LEFT JOIN visits, GROUP BY) |
| Check In | ID number, Check In / Check Out | Success or error message, who's inside | INSERT / UPDATE visits; checks for a waiver first |
| Waiver Management | Person to mark as signed; search | Who's missing a waiver, everyone's status | Anti join: people LEFT JOIN waivers WHERE waiver IS NULL |
| Attendance History | Role, status, search | Every visit with times | visits JOIN people, filtered with ? parameters |
| Our Dataset | A table | Row counts, the whole table | SELECT * from the chosen table |

---

## Schema (ERD)

The Mermaid code is in `docs/erd.md`. Paste it into mermaid.live for the screenshot.

**Schema check: three questions the app asks**
1. *Who is in the gym right now, and did they sign a waiver?* Uses visits (no check-out yet), people (name, role) and waivers (LEFT JOIN, since some are missing).
2. *Who hasn't signed a waiver?* Uses people and waivers (anti join).
3. *Which group (students, faculty or guests) is most often missing a waiver?* Uses people and waivers, grouped by role.

All three work with this schema.

---

## Migration log

| # | File | What it changes | Why we needed it | Row counts before → after |
|---|---|---|---|---|
| 1 | `001_create_tables.sql` | Creates people, waivers and visits with primary keys, foreign keys, CHECK rules and the "one open visit per person" index | The app needs the tables, and the rules stop bad data from getting in | All tables 0 → 0 |
| 2 | `002_load_raw_data.py` | Loads `checkins.csv` into raw_checkins as plain text | Keeps the original sheet untouched so all cleaning happens in SQL | raw_checkins 0 → 40 |
| 3 | `003_clean_people_and_waivers.sql` | Splits out one row per person (trimmed, role capitalized), and one waiver row for each "Yes" | The sheet repeats person info on every row; the "No" people get no waiver row so the anti join can find them | people 0 → 40, waivers 0 → 29 (40 rows − 11 "No") |
| 4 | `004_clean_visits.sql` | One visit per sign-in row; fixes times from `6:02` to `06:02:00`; closes past visits with no check-out at 10 PM and marks them auto_closed | Times sorted wrong as text, and with no check-out everyone would look like they're still inside | visits 0 → 40; badly formatted times 40 → 0 |
| 5 | `005_create_views.sql` | Creates the `current_occupancy` and `person_summary` views | The dashboard and roster use the same joins, so they're saved once | No row changes |

**Cleaning counts before and after** (from showcase query Q7):

```
      source  total_rows  times_not_in_standard_format
raw_checkins          40                            40
      visits          40                             0
```

---

## The rebuild check

Delete `project.db`, then run `python rebuild.py`. Paste what it prints.
It should end with:

```
Done. Final row counts:
  people         40
  raw_checkins   40
  visits         40
  waivers        29
```

---

## The queries that answer our question

All of them are in `docs/showcase_queries.sql`. Run them with
`python tools/run_showcase_queries.py`.

**Q1, LEFT JOIN across 3 tables + GROUP BY: everyone's waiver status and visit count.**
The 11 people with no waiver still show up as "Missing" because of the
LEFT JOIN. An inner JOIN would have dropped them.

**Q2, aggregation: check-ins by role.** Students 26 (65%), faculty 8 (20%), guests 6 (15%).
*Do we believe it?* For this sample, yes, because it matches counting the role column
in the CSV by hand. But it's one morning of made-up data, so it can't tell
athletics what a normal week looks like.

**Q3, aggregation: busiest hour.** 6 AM had the most check-ins (7), then about
5 per hour until noon. Only 1 PM is lower, because the sheet stops at 1:07 PM.

**Q4, CTE: which group is most often missing a waiver?**
Guests 33% signed (2 of 6), students 77% (20 of 26), faculty 88% (7 of 8).
*Do we believe it?* The direction makes sense, since guests don't go through
student or faculty onboarding. But with only 6 guests, one or two people would change the
percentage a lot.

**Q5, anti join (LEFT JOIN … IS NULL): who hasn't signed a waiver.** 11 people.
This matches the 11 "No" answers on the original sheet, and 40 people − 29 waivers = 11.

**Q6, anti join (NOT EXISTS): check-ins by someone with no waiver.** 11 check-ins.
The old sheet let them in anyway. The new check-in page blocks this.

**Q7, cleaning check:** 40 badly formatted times before, 0 after.

---

## The app: where user input goes into a query

Every one of these goes in as a `?` parameter, never pasted into the SQL
string. They're all in `database.py`.

| Page | User input | Function | Query |
|---|---|---|---|
| Gym Roster | Search box, role filter | `get_people_table` | `WHERE (name LIKE ? OR person_id LIKE ?) AND role = ?` |
| Gym Roster | Name, ID, role | `add_person` | `INSERT INTO people ... VALUES (?, ?, ?)` |
| Check In | ID number | `check_in_person` | `INSERT INTO visits ... VALUES (?, ?)` |
| Check In | ID number | `check_out_person` | `UPDATE visits SET check_out_time = ? WHERE person_id = ? ...` |
| Waiver Management | Search box | `get_waiver_list` | `WHERE name LIKE ? OR person_id LIKE ?` |
| Waiver Management | Person picked | `sign_waiver` | `INSERT INTO waivers ... VALUES (?, ?)` |
| Attendance History | Role, status, search | `get_visit_history` | `WHERE (p.name LIKE ? OR p.person_id LIKE ?) AND p.role = ?` |
| Our Dataset | Table picked | `get_table` | Table names can't be `?` parameters, so it only accepts names from a fixed list |

---

## Showcase plan (one idea)

Each person explains one table and one query:

- **Nolan:** `visits` and the check-in page (INSERT/UPDATE), plus Q6 (NOT EXISTS anti join)
- **Anthony:** `people` and the roster page, plus Q1 (the 3-table LEFT JOIN)
- **Lillian:** `waivers` and the waiver page, plus Q4 (the CTE)

---

## Defect log ideas (real things that happened, so write them in your words)

1. **Dec 8, Claude.** The first SQL version saved timestamps with SQLite's
   `datetime('now', 'localtime')`. In a Codespace, "local" time is UTC, so
   every check-in would be 5 hours off. We caught it because our own
   "what could go wrong" plan warned about it, and we fixed it by making
   Eastern-time timestamps in Python (`zoneinfo`).
2. **Dec 8, Claude.** It gave us `database.py`, but the file ended up inside
   `app_pages/`. The app crashed with
   `ModuleNotFoundError: No module named 'database'`. We fixed it by moving it next to `app.py`.
3. **Dec 8, Claude.** It gave us a new roster page as `student_roster.py`,
   but our app opens `students.py`. People added on the website were
   never saved. We caught it by running a SELECT on the database and seeing only the 2
   starting students, and fixed it by replacing `students.py`.
4. **Dec 9, Claude.** After the roster saved to SQL, the check-in page still
   used the old Python dictionary, so it said IDs we had just added didn't
   exist. We fixed it by switching `check_in.py` to the database.
5. **Dec 9, Claude.** It made up its own sample data and added a "class year"
   field we didn't need, instead of using our team's sign-in sheet. We had it
   switch to our data and replace class year with role.
6. **Found while cleaning.** Times like `6:02` and `10:05` sort wrong as
   text, so "10:05" came before "6:02". Migration 004 pads them to `06:02:00`.

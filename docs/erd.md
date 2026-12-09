# ERD: DeVries Gym database

Paste the code block below into https://mermaid.live to draw it.

```mermaid
erDiagram
    STUDENTS ||--o| WAIVERS : "signs (0 or 1)"
    STUDENTS ||--o{ VISITS : "makes (0 or many)"

    STUDENTS {
        TEXT student_id PK "6 digits, keeps leading zeros"
        TEXT name "NOT NULL"
        INTEGER class_year "can be blank"
    }

    WAIVERS {
        INTEGER waiver_id PK
        TEXT student_id FK "UNIQUE, references STUDENTS"
        TEXT signed_date "YYYY-MM-DD"
    }

    VISITS {
        INTEGER visit_id PK
        TEXT student_id FK "references STUDENTS"
        TEXT check_in_time "YYYY-MM-DD HH:MM:SS"
        TEXT check_out_time "NULL while inside"
        INTEGER auto_closed "1 = forgot to sign out"
    }
```

## How to read it

- **students** is the center. Every waiver and every visit points back
  to one student through `student_id` (a foreign key).
- **students → waivers is one-to-zero-or-one.** `UNIQUE` on
  `waivers.student_id` means a student can't have two waivers. A student
  with no waiver row hasn't signed, which is what the anti join finds.
- **students → visits is one-to-many.** Each check-in adds a row. While
  someone is in the gym, `check_out_time` is empty (NULL). A unique index
  makes sure each student has at most one open visit.

## How it connects to the app

| Page | Tables it uses |
|---|---|
| Dashboard | visits + students + waivers (`current_occupancy` view), CTE on visits |
| Student Roster | students + waivers + visits (`student_summary` view) |
| Check In | visits (INSERT / UPDATE), students + waivers to check first |
| Waiver Management | students LEFT JOIN waivers (anti join) |
| Attendance History | visits JOIN students |
| Our Dataset | every table, raw and cleaned |

The raw tables (`raw_students`, `raw_waivers`, `raw_visits`) are loading
tables for the messy CSVs. They aren't in the ERD because the app never
joins them; the cleaning migrations copy from them into the three tables.

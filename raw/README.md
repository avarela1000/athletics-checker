# Raw data

`checkins.csv` is our team's made-up sample of the DeVries Gym sign-in
sheet. **None of these are real people.** We wrote it ourselves so the
project follows the class data rules (no individual-level data about
real students or employees).

| Column | What it is |
|---|---|
| checkin_id | Row number of the check-in |
| name | Person's name |
| id_number | Student, faculty or guest ID |
| role | Student, Faculty or Guest |
| check_in_time | When they checked in, like `2026-11-19 6:02` |
| waiver_signed | Yes or No |

40 rows, all from Nov 19, 2026. Don't fix this file by hand: the
migrations clean it and split it into three tables in SQL.

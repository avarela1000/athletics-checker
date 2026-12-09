import sqlite3
from contextlib import closing

import pandas as pd

DB_PATH = "gym.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


# ---------------------------------------------------------------
# CREATE TABLE
# ---------------------------------------------------------------
# student_id is TEXT (not INTEGER) so IDs like "001234" keep
# their leading zeros. SQLite has no BOOLEAN type, so waiver and
# inside are stored as 0 (False) / 1 (True).
CREATE_STUDENTS_TABLE = """
CREATE TABLE IF NOT EXISTS students (
    student_id  TEXT    PRIMARY KEY,
    name        TEXT    NOT NULL,
    waiver      INTEGER NOT NULL DEFAULT 0 CHECK (waiver IN (0, 1)),
    inside      INTEGER NOT NULL DEFAULT 0 CHECK (inside IN (0, 1))
);
"""


# Every check-in and check-out gets its own row, for students and
# guests. Guests aren't in the students table, so the name is
# saved here too. Times are stored as text like
# "2026-12-08 14:15:00", which sorts correctly as text.
CREATE_ATTENDANCE_TABLE = """
CREATE TABLE IF NOT EXISTS attendance (
    record_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    person_id     TEXT    NOT NULL,
    name          TEXT    NOT NULL,
    visitor_type  TEXT    NOT NULL CHECK (visitor_type IN ('Student', 'Guest')),
    action        TEXT    NOT NULL CHECK (action IN ('Check In', 'Check Out')),
    time          TEXT    NOT NULL
);
"""


def create_tables():
    with closing(get_connection()) as conn:
        conn.execute(CREATE_STUDENTS_TABLE)
        conn.execute(CREATE_ATTENDANCE_TABLE)
        conn.commit()


# ---------------------------------------------------------------
# DATA LOAD (replaces the starting Python dictionary)
# ---------------------------------------------------------------
# INSERT OR IGNORE skips a row whose student_id already exists,
# so Streamlit can run this on every rerun without duplicates.
def load_data():
    with closing(get_connection()) as conn:
        conn.execute("""
            INSERT OR IGNORE INTO students (student_id, name, waiver, inside)
            VALUES
                ('001234', 'Alex Smith', 1, 1),
                ('001235', 'Jordan Lee', 0, 0);
        """)

        # Attendance rows have no natural unique key, so only add
        # the sample records when the table is empty.
        count = conn.execute("SELECT COUNT(*) FROM attendance;").fetchone()[0]
        if count == 0:
            conn.execute("""
                INSERT INTO attendance (person_id, name, visitor_type, action, time)
                VALUES
                    ('001234', 'Alex Smith', 'Student', 'Check In',
                        datetime('now', 'localtime', '-15 minutes')),
                    ('001235', 'Jordan Lee', 'Student', 'Check Out',
                        datetime('now', 'localtime', '-35 minutes')),
                    ('Guest 1', 'Chris Johnson', 'Guest', 'Check In',
                        datetime('now', 'localtime', '-50 minutes'));
            """)
        conn.commit()


def init_db():
    create_tables()
    load_data()


# ---------------------------------------------------------------
# SELECT
# ---------------------------------------------------------------
def get_overview():
    """Returns (total students, currently inside, missing waivers)."""
    with closing(get_connection()) as conn:
        row = conn.execute("""
            SELECT
                COUNT(*),
                COALESCE(SUM(inside), 0),
                COALESCE(SUM(waiver = 0), 0)
            FROM students;
        """).fetchone()
    return row


def get_students_table(search=""):
    """Student directory for display, filtered by name or ID."""
    pattern = f"%{search.strip()}%"
    with closing(get_connection()) as conn:
        return pd.read_sql_query("""
            SELECT
                name        AS "Student Name",
                student_id  AS "Student ID",
                CASE WHEN waiver = 1 THEN 'Signed' ELSE 'Missing' END
                            AS "Waiver Status",
                CASE WHEN inside = 1 THEN 'Inside' ELSE 'Checked Out' END
                            AS "Attendance"
            FROM students
            WHERE name LIKE ? OR student_id LIKE ?
            ORDER BY name;
        """, conn, params=(pattern, pattern))


def get_student(student_id):
    """One student as a dict, or None if the ID doesn't exist."""
    with closing(get_connection()) as conn:
        conn.row_factory = sqlite3.Row
        row = conn.execute(
            "SELECT * FROM students WHERE student_id = ?;",
            (student_id,)
        ).fetchone()
    return dict(row) if row else None


# ---------------------------------------------------------------
# INSERT / UPDATE (called when something changes on the website)
# ---------------------------------------------------------------
def add_student(student_id, name, waiver):
    """Returns True if added, False if the ID already exists."""
    try:
        with closing(get_connection()) as conn:
            conn.execute(
                """
                INSERT INTO students (student_id, name, waiver, inside)
                VALUES (?, ?, ?, 0);
                """,
                (student_id, name, int(waiver))
            )
            conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False


def set_waiver(student_id, signed):
    with closing(get_connection()) as conn:
        conn.execute(
            "UPDATE students SET waiver = ? WHERE student_id = ?;",
            (int(signed), student_id)
        )
        conn.commit()


def set_inside(student_id, inside):
    """Changes inside only. To also log it in attendance history,
    use check_in_student / check_out_student instead."""
    with closing(get_connection()) as conn:
        conn.execute(
            "UPDATE students SET inside = ? WHERE student_id = ?;",
            (int(inside), student_id)
        )
        conn.commit()


# ---------------------------------------------------------------
# ATTENDANCE
# ---------------------------------------------------------------
def _student_attendance(student_id, checking_in):
    action = "Check In" if checking_in else "Check Out"
    with closing(get_connection()) as conn:
        cur = conn.execute(
            "UPDATE students SET inside = ? WHERE student_id = ?;",
            (int(checking_in), student_id)
        )
        if cur.rowcount == 0:
            return False  # no student with that ID

        # Copy the student's name straight from the students table
        conn.execute(
            """
            INSERT INTO attendance (person_id, name, visitor_type, action, time)
            SELECT student_id, name, 'Student', ?, datetime('now', 'localtime')
            FROM students
            WHERE student_id = ?;
            """,
            (action, student_id)
        )
        conn.commit()  # both changes are saved together
    return True


def check_in_student(student_id):
    """Marks the student inside and logs it. False if ID not found."""
    return _student_attendance(student_id, True)


def check_out_student(student_id):
    """Marks the student checked out and logs it. False if ID not found."""
    return _student_attendance(student_id, False)


def record_guest(guest_id, name, action):
    """Logs a guest visit. action is 'Check In' or 'Check Out'."""
    with closing(get_connection()) as conn:
        conn.execute(
            """
            INSERT INTO attendance (person_id, name, visitor_type, action, time)
            VALUES (?, ?, 'Guest', ?, datetime('now', 'localtime'));
            """,
            (guest_id, name, action)
        )
        conn.commit()


def get_dashboard_stats():
    """Returns (checked in now, visits today, completed waivers, missing waivers)."""
    with closing(get_connection()) as conn:
        inside, completed, missing = conn.execute("""
            SELECT
                COALESCE(SUM(inside), 0),
                COALESCE(SUM(waiver = 1), 0),
                COALESCE(SUM(waiver = 0), 0)
            FROM students;
        """).fetchone()

        visits_today = conn.execute("""
            SELECT COUNT(*)
            FROM attendance
            WHERE action = 'Check In'
              AND date(time) = date('now', 'localtime');
        """).fetchone()[0]

    return inside, visits_today, completed, missing


def get_students_inside():
    """Students marked inside, with the time of their latest check-in."""
    with closing(get_connection()) as conn:
        df = pd.read_sql_query("""
            SELECT
                s.name        AS "Student",
                s.student_id  AS "Student ID",
                last_in.time  AS "Check-In Time",
                'Inside'      AS "Status"
            FROM students s
            LEFT JOIN (
                SELECT person_id, MAX(time) AS time
                FROM attendance
                WHERE action = 'Check In'
                GROUP BY person_id
            ) last_in ON last_in.person_id = s.student_id
            WHERE s.inside = 1
            ORDER BY last_in.time;
        """, conn)

    df["Check-In Time"] = (
        pd.to_datetime(df["Check-In Time"])
        .dt.strftime("%I:%M %p")
        .str.lstrip("0")
        .fillna("—")
    )
    return df


def get_attendance_counts():
    """Returns (total records, check ins, check outs)."""
    with closing(get_connection()) as conn:
        return conn.execute("""
            SELECT
                COUNT(*),
                COALESCE(SUM(action = 'Check In'), 0),
                COALESCE(SUM(action = 'Check Out'), 0)
            FROM attendance;
        """).fetchone()


def get_attendance_history(visitor_type="All", action="All"):
    """Attendance records, newest first, with optional filters."""
    query = """
        SELECT
            name          AS "Name",
            visitor_type  AS "Type",
            action        AS "Action",
            person_id     AS "ID",
            time          AS "Time"
        FROM attendance
        WHERE 1 = 1
    """
    params = []

    if visitor_type != "All":
        query += " AND visitor_type = ?"
        params.append(visitor_type)

    if action != "All":
        query += " AND action = ?"
        params.append(action)

    query += " ORDER BY time DESC;"

    with closing(get_connection()) as conn:
        df = pd.read_sql_query(query, conn, params=params)

    df["Time"] = pd.to_datetime(df["Time"]).dt.strftime("%b %d, %Y - %I:%M %p")
    return df

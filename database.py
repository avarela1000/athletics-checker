"""
Every query the website runs lives in this file.

All user input goes into queries as ? parameters, never pasted into
the SQL string. The tables are built by rebuild.py from migrations/.
"""

import sqlite3
from contextlib import closing
from datetime import datetime
from zoneinfo import ZoneInfo

import pandas as pd

from rebuild import DB_PATH, rebuild

# Codespaces run on UTC time, so we make Eastern timestamps ourselves
# instead of trusting SQLite's clock.
LOCAL_TZ = ZoneInfo("America/New_York")


def now_local():
    return datetime.now(LOCAL_TZ).strftime("%Y-%m-%d %H:%M:%S")


def today_local():
    return datetime.now(LOCAL_TZ).strftime("%Y-%m-%d")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON;")   # SQLite needs this every time
    return conn


def init_db():
    """Builds project.db with rebuild.py if it doesn't exist yet."""
    if not DB_PATH.exists():
        rebuild(verbose=False)


def normalize_id(raw_id):
    """'1234' or ' 001234 ' -> '001234'. Returns None if it isn't 1-6 digits."""
    raw_id = (raw_id or "").strip()
    if not raw_id.isdigit() or len(raw_id) > 6:
        return None
    return raw_id.zfill(6)


def _blank_if_missing(series):
    return series.apply(lambda v: "—" if pd.isna(v) else str(int(v)))


def _format_time(series, fmt):
    return pd.to_datetime(series, errors="coerce").dt.strftime(fmt).fillna("—")


# ---------------------------------------------------------------
# Student roster page
# ---------------------------------------------------------------
def get_overview():
    """(total students, currently inside, missing waivers)"""
    with closing(get_connection()) as conn:
        return conn.execute("""
            SELECT
                COUNT(*),
                COALESCE(SUM(inside_now), 0),
                COALESCE(SUM(waiver_status = 'Missing'), 0)
            FROM student_summary;
        """).fetchone()


def get_students_table(search=""):
    """Roster from the student_summary view, filtered by name or ID."""
    pattern = f"%{search.strip()}%"
    with closing(get_connection()) as conn:
        df = pd.read_sql_query("""
            SELECT
                name           AS "Student Name",
                student_id     AS "Student ID",
                class_year     AS "Class Year",
                waiver_status  AS "Waiver Status",
                CASE WHEN inside_now > 0 THEN 'Inside' ELSE 'Checked Out' END
                               AS "Attendance",
                total_visits   AS "Total Visits",
                last_visit     AS "Last Visit"
            FROM student_summary
            WHERE name LIKE ? OR student_id LIKE ?
            ORDER BY name;
        """, conn, params=(pattern, pattern))

    df["Class Year"] = _blank_if_missing(df["Class Year"])
    df["Last Visit"] = _format_time(df["Last Visit"], "%b %d, %Y")
    return df


def add_student(student_id, name, waiver, class_year=None):
    """Returns True if added, False if the ID already exists."""
    try:
        with closing(get_connection()) as conn:
            conn.execute(
                "INSERT INTO students (student_id, name, class_year) VALUES (?, ?, ?);",
                (student_id, name, class_year)
            )
            if waiver:
                conn.execute(
                    "INSERT INTO waivers (student_id, signed_date) VALUES (?, ?);",
                    (student_id, today_local())
                )
            conn.commit()   # student and waiver are saved together
        return True
    except sqlite3.IntegrityError:
        return False


def get_student(student_id):
    """One student (with waiver status and visit totals) as a dict, or None."""
    with closing(get_connection()) as conn:
        conn.row_factory = sqlite3.Row
        row = conn.execute(
            "SELECT * FROM student_summary WHERE student_id = ?;",
            (student_id,)
        ).fetchone()
    return dict(row) if row else None


# ---------------------------------------------------------------
# Check-in page
# ---------------------------------------------------------------
def check_in_student(student_id):
    """Returns (success, message)."""
    student = get_student(student_id)
    if student is None:
        return False, "No student with that ID. Add them on the roster page first."
    if student["waiver_status"] == "Missing":
        return False, f"{student['name']} hasn't signed a waiver yet."
    if student["inside_now"]:
        return False, f"{student['name']} is already checked in."

    with closing(get_connection()) as conn:
        conn.execute(
            "INSERT INTO visits (student_id, check_in_time) VALUES (?, ?);",
            (student_id, now_local())
        )
        conn.commit()
    return True, f"{student['name']} is checked in."


def check_out_student(student_id):
    """Returns (success, message)."""
    with closing(get_connection()) as conn:
        cur = conn.execute(
            """
            UPDATE visits
            SET check_out_time = ?
            WHERE student_id = ? AND check_out_time IS NULL;
            """,
            (now_local(), student_id)
        )
        conn.commit()

    if cur.rowcount == 0:
        return False, "That student isn't checked in."
    student = get_student(student_id)
    return True, f"{student['name']} is checked out."


# ---------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------
def get_dashboard_stats():
    """(inside now, visits today, completed waivers, missing waivers)"""
    with closing(get_connection()) as conn:
        inside = conn.execute(
            "SELECT COUNT(*) FROM current_occupancy;"
        ).fetchone()[0]

        visits_today = conn.execute(
            "SELECT COUNT(*) FROM visits WHERE date(check_in_time) = ?;",
            (today_local(),)
        ).fetchone()[0]

        completed, missing = conn.execute("""
            SELECT
                COALESCE(SUM(waiver_status = 'Signed'), 0),
                COALESCE(SUM(waiver_status = 'Missing'), 0)
            FROM student_summary;
        """).fetchone()

    return inside, visits_today, completed, missing


def get_students_inside():
    """Who's in the gym now (current_occupancy view: 3 tables, LEFT JOIN)."""
    with closing(get_connection()) as conn:
        df = pd.read_sql_query("""
            SELECT
                name           AS "Student",
                student_id     AS "Student ID",
                check_in_time  AS "Check-In Time",
                waiver_status  AS "Waiver"
            FROM current_occupancy
            ORDER BY check_in_time;
        """, conn)

    df["Check-In Time"] = _format_time(df["Check-In Time"], "%I:%M %p").str.lstrip("0")
    return df


def get_top_visitors(days=30, limit=5):
    """Who uses the gym the most (CTE + GROUP BY).

    Average minutes leaves out auto-closed visits, because their
    check-out time was made up by our cleaning step.
    """
    with closing(get_connection()) as conn:
        return pd.read_sql_query("""
            WITH recent_visits AS (
                SELECT
                    student_id,
                    auto_closed,
                    (julianday(check_out_time) - julianday(check_in_time)) * 24 * 60
                        AS minutes
                FROM visits
                WHERE check_in_time >= datetime(?, ?)
            ),
            per_student AS (
                SELECT
                    student_id,
                    COUNT(*) AS visit_count,
                    CAST(ROUND(AVG(CASE WHEN auto_closed = 0 THEN minutes END)) AS INTEGER)
                        AS avg_minutes
                FROM recent_visits
                GROUP BY student_id
            )
            SELECT
                s.name             AS "Student",
                s.student_id       AS "Student ID",
                p.visit_count      AS "Visits",
                p.avg_minutes      AS "Avg Minutes"
            FROM per_student p
            JOIN students s ON s.student_id = p.student_id
            ORDER BY p.visit_count DESC, s.name
            LIMIT ?;
        """, conn, params=(now_local(), f"-{int(days)} days", int(limit)))


# ---------------------------------------------------------------
# Attendance history page
# ---------------------------------------------------------------
def get_visit_counts():
    """(total visits, still inside, auto-closed)"""
    with closing(get_connection()) as conn:
        return conn.execute("""
            SELECT
                COUNT(*),
                COALESCE(SUM(check_out_time IS NULL), 0),
                COALESCE(SUM(auto_closed), 0)
            FROM visits;
        """).fetchone()


def get_visit_history(status="All", search=""):
    """Visit records, newest first. status: All / Still Inside / Checked Out."""
    query = """
        SELECT
            s.name            AS "Name",
            s.student_id      AS "ID",
            v.check_in_time   AS "Check In",
            v.check_out_time  AS "Check Out",
            CAST(ROUND((julianday(v.check_out_time)
                        - julianday(v.check_in_time)) * 24 * 60) AS INTEGER)
                              AS "Minutes",
            CASE WHEN v.auto_closed = 1 THEN 'Forgot to sign out' ELSE '' END
                              AS "Note"
        FROM visits v
        JOIN students s ON s.student_id = v.student_id
        WHERE (s.name LIKE ? OR s.student_id LIKE ?)
    """
    pattern = f"%{search.strip()}%"
    params = [pattern, pattern]

    if status == "Still Inside":
        query += " AND v.check_out_time IS NULL"
    elif status == "Checked Out":
        query += " AND v.check_out_time IS NOT NULL"

    query += " ORDER BY v.check_in_time DESC;"

    with closing(get_connection()) as conn:
        df = pd.read_sql_query(query, conn, params=params)

    df["Check In"] = _format_time(df["Check In"], "%b %d, %Y - %I:%M %p")
    df["Check Out"] = _format_time(df["Check Out"], "%I:%M %p")
    df["Minutes"] = _blank_if_missing(df["Minutes"])
    return df


# ---------------------------------------------------------------
# Waivers page
# ---------------------------------------------------------------
def get_missing_waivers():
    """Students with NO row in waivers (anti join: LEFT JOIN ... IS NULL)."""
    with closing(get_connection()) as conn:
        return pd.read_sql_query("""
            SELECT
                s.name        AS "Student Name",
                s.student_id  AS "Student ID",
                s.class_year  AS "Class Year"
            FROM students s
            LEFT JOIN waivers w ON w.student_id = s.student_id
            WHERE w.student_id IS NULL
            ORDER BY s.name;
        """, conn)


def get_waiver_list(search=""):
    """Every student and their waiver status."""
    pattern = f"%{search.strip()}%"
    with closing(get_connection()) as conn:
        df = pd.read_sql_query("""
            SELECT
                name           AS "Student Name",
                student_id     AS "Student ID",
                waiver_status  AS "Waiver Status",
                signed_date    AS "Signed On"
            FROM student_summary
            WHERE name LIKE ? OR student_id LIKE ?
            ORDER BY waiver_status DESC, name;
        """, conn, params=(pattern, pattern))

    df["Signed On"] = _format_time(df["Signed On"], "%b %d, %Y")
    return df


def sign_waiver(student_id):
    """Returns True if saved, False if they already had one."""
    try:
        with closing(get_connection()) as conn:
            conn.execute(
                "INSERT INTO waivers (student_id, signed_date) VALUES (?, ?);",
                (student_id, today_local())
            )
            conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False


def remove_waiver(student_id):
    with closing(get_connection()) as conn:
        conn.execute("DELETE FROM waivers WHERE student_id = ?;", (student_id,))
        conn.commit()


# ---------------------------------------------------------------
# Data page: show the raw tables for the showcase
# ---------------------------------------------------------------
TABLES = ["students", "waivers", "visits",
          "raw_students", "raw_waivers", "raw_visits"]


def get_table(table_name):
    """Whole table. The name must be in TABLES (table names can't be ? params)."""
    if table_name not in TABLES:
        raise ValueError("Unknown table")
    with closing(get_connection()) as conn:
        return pd.read_sql_query(f'SELECT * FROM "{table_name}";', conn)


def get_row_counts():
    with closing(get_connection()) as conn:
        return {t: conn.execute(f'SELECT COUNT(*) FROM "{t}";').fetchone()[0]
                for t in TABLES}

-- Why: creates the three app tables (students, waivers, visits) with
-- their primary keys, foreign keys and rules, so bad data can't get in.

-- One row per student. student_id is TEXT so "001234" keeps its zeros.
CREATE TABLE students (
    student_id  TEXT    PRIMARY KEY
                        CHECK (length(student_id) = 6
                               AND student_id NOT GLOB '*[^0-9]*'),
    name        TEXT    NOT NULL CHECK (trim(name) <> ''),
    class_year  INTEGER CHECK (class_year BETWEEN 2020 AND 2035)
);

-- One row per signed waiver. UNIQUE means a student can only have one.
-- A student with no row here has NOT signed (see the anti join queries).
CREATE TABLE waivers (
    waiver_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id   TEXT    NOT NULL UNIQUE
                         REFERENCES students (student_id) ON DELETE CASCADE,
    signed_date  TEXT    NOT NULL CHECK (date(signed_date) IS NOT NULL)
);

-- One row per gym visit. check_out_time is NULL while they're inside.
-- auto_closed = 1 means they forgot to sign out and we closed it for them.
CREATE TABLE visits (
    visit_id        INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id      TEXT    NOT NULL
                            REFERENCES students (student_id) ON DELETE CASCADE,
    check_in_time   TEXT    NOT NULL,
    check_out_time  TEXT,
    auto_closed     INTEGER NOT NULL DEFAULT 0 CHECK (auto_closed IN (0, 1)),
    CHECK (check_out_time IS NULL OR check_out_time >= check_in_time)
);

-- A student can't be checked in twice at the same time:
-- only one visit per student may have no check-out time.
CREATE UNIQUE INDEX one_open_visit_per_student
    ON visits (student_id) WHERE check_out_time IS NULL;

CREATE INDEX visits_by_student ON visits (student_id);
CREATE INDEX visits_by_check_in ON visits (check_in_time);

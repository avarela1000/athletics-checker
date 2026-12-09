-- Why: creates the three app tables (people, waivers, visits) with
-- their primary keys, foreign keys and rules, so bad data can't get in.

-- One row per person who uses the gym: students, faculty and guests.
-- person_id is TEXT so IDs are compared exactly, digits only.
CREATE TABLE people (
    person_id  TEXT  PRIMARY KEY
                     CHECK (person_id <> ''
                            AND person_id NOT GLOB '*[^0-9]*'),
    name       TEXT  NOT NULL CHECK (trim(name) <> ''),
    role       TEXT  NOT NULL CHECK (role IN ('Student', 'Faculty', 'Guest'))
);

-- One row per waiver on file. UNIQUE means a person can only have one.
-- A person with no row here has NOT signed (see the anti join queries).
-- signed_date is blank for waivers from the old sign-in sheet, because
-- it only said "Yes", not when they signed.
CREATE TABLE waivers (
    waiver_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    person_id    TEXT    NOT NULL UNIQUE
                         REFERENCES people (person_id) ON DELETE CASCADE,
    signed_date  TEXT    CHECK (signed_date IS NULL
                                OR date(signed_date) IS NOT NULL)
);

-- One row per gym visit. check_out_time is NULL while they're inside.
-- auto_closed = 1 means no check-out was recorded, so we closed it.
CREATE TABLE visits (
    visit_id        INTEGER PRIMARY KEY AUTOINCREMENT,
    person_id       TEXT    NOT NULL
                            REFERENCES people (person_id) ON DELETE CASCADE,
    check_in_time   TEXT    NOT NULL,
    check_out_time  TEXT,
    auto_closed     INTEGER NOT NULL DEFAULT 0 CHECK (auto_closed IN (0, 1)),
    CHECK (check_out_time IS NULL OR check_out_time >= check_in_time)
);

-- Nobody can be checked in twice at the same time:
-- only one visit per person may have no check-out time.
CREATE UNIQUE INDEX one_open_visit_per_person
    ON visits (person_id) WHERE check_out_time IS NULL;

CREATE INDEX visits_by_person ON visits (person_id);
CREATE INDEX visits_by_check_in ON visits (check_in_time);

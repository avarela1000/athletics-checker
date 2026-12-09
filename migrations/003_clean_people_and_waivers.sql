-- Why: splits the one flat sign-in sheet into people and waivers. It
-- trims spaces, fixes capitalization of the role, keeps each ID once,
-- and turns waiver_signed "Yes"/"No" into a waivers row (or none).

-- People --------------------------------------------------------------
-- The sheet has one row per check-in, so a regular would appear many
-- times. GROUP BY the ID keeps one row per person.
INSERT INTO people (person_id, name, role)
SELECT
    trim(id_number)                                    AS person_id,
    MIN(trim(name))                                    AS name,
    MIN(upper(substr(trim(role), 1, 1))
        || lower(substr(trim(role), 2)))               AS role
FROM raw_checkins
WHERE trim(id_number) <> ''
  AND trim(id_number) NOT GLOB '*[^0-9]*'
  AND trim(name) <> ''
GROUP BY trim(id_number);

-- Waivers ---------------------------------------------------------------
-- "Yes" (any capitalization) means a waiver is on file. "No" means no
-- row, which is exactly what the anti join looks for.
-- The sheet doesn't say when they signed, so signed_date stays blank.
INSERT INTO waivers (person_id, signed_date)
SELECT DISTINCT
    trim(id_number),
    NULL
FROM raw_checkins
WHERE lower(trim(waiver_signed)) IN ('yes', 'y')
  AND trim(id_number) IN (SELECT person_id FROM people);

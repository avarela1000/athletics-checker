-- Why: cleans raw_students and raw_waivers in SQL (restores lost leading
-- zeros, trims names, drops blank and duplicate rows, fixes MM/DD/YYYY
-- dates, drops waivers for IDs not on the roster) and fills the real tables.

-- Students ------------------------------------------------------------
-- substr('000000' || id, -6) puts back leading zeros: '1234' -> '001234'.
-- GROUP BY the fixed ID merges duplicate rows into one student.
INSERT INTO students (student_id, name, class_year)
SELECT
    substr('000000' || trim(student_id), -6)         AS fixed_id,
    MIN(replace(trim(name), '  ', ' '))               AS clean_name,
    MAX(CASE
            WHEN trim(class_year) GLOB '20[0-9][0-9]'
            THEN CAST(trim(class_year) AS INTEGER)
        END)                                          AS clean_year
FROM raw_students
WHERE trim(name) <> ''                                -- drop rows with no name
  AND trim(student_id) <> ''
  AND trim(student_id) NOT GLOB '*[^0-9]*'            -- digits only
  AND length(trim(student_id)) <= 6
GROUP BY fixed_id;

-- Waivers ---------------------------------------------------------------
-- Dates like '09/14/2026' are rewritten as '2026-09-14'.
-- If someone signed twice, we keep their first signature (MIN).
-- Only IDs that exist in students are kept (that's the foreign key).
INSERT INTO waivers (student_id, signed_date)
SELECT
    fixed_id,
    MIN(fixed_date)
FROM (
    SELECT
        substr('000000' || trim(student_id), -6) AS fixed_id,
        CASE
            WHEN trim(signed_date) GLOB '[0-9][0-9]/[0-9][0-9]/[0-9][0-9][0-9][0-9]'
            THEN substr(trim(signed_date), 7, 4) || '-' ||
                 substr(trim(signed_date), 1, 2) || '-' ||
                 substr(trim(signed_date), 4, 2)
            ELSE trim(signed_date)
        END AS fixed_date
    FROM raw_waivers
)
WHERE fixed_id IN (SELECT student_id FROM students)
  AND date(fixed_date) IS NOT NULL
GROUP BY fixed_id;

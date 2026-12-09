-- Why: turns each sign-in row into a visit. Fixes times like
-- '2026-11-19 6:02' into '2026-11-19 06:02:00' so they sort correctly
-- (as text, '10:05' comes before '6:02'), and closes visits from past
-- days that have no check-out time.

INSERT INTO visits (visit_id, person_id, check_in_time, check_out_time, auto_closed)
SELECT
    visit_id,
    person_id,
    t_in,
    -- No check-out was recorded. If the visit was on an earlier day,
    -- close it at 10 PM (closing time) and mark it auto_closed, so we
    -- can leave it out of visit-length math.
    CASE WHEN date(t_in) < date('now', 'localtime')
         THEN date(t_in) || ' 22:00:00'
    END,
    CASE WHEN date(t_in) < date('now', 'localtime') THEN 1 ELSE 0 END
FROM (
    SELECT
        CAST(checkin_id AS INTEGER) AS visit_id,
        trim(id_number)             AS person_id,
        -- 'YYYY-MM-DD H:MM' -> 'YYYY-MM-DD HH:MM:SS'
        substr(trim(check_in_time), 1, 11)
          || substr('0' || substr(trim(check_in_time), 12), -5)
          || ':00'                  AS t_in
    FROM raw_checkins
)
WHERE person_id IN (SELECT person_id FROM people)
  AND datetime(t_in) IS NOT NULL;

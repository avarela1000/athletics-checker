-- Why: cleans raw_visits in SQL (restores leading zeros, fixes the 'T'
-- in timestamps, swaps check-in/out typed in the wrong boxes, closes
-- forgotten sign-outs from past days, drops visits for unknown IDs).

INSERT INTO visits (student_id, check_in_time, check_out_time, auto_closed)
SELECT
    fixed_id,

    -- If check-out is earlier than check-in, the two were swapped
    CASE
        WHEN t_out <> '' AND t_out < t_in THEN t_out
        ELSE t_in
    END,

    CASE
        -- Forgot to sign out on an earlier day: close it at 10 PM
        -- (closing time) and mark it auto_closed so we can leave it
        -- out of visit-length math.
        WHEN t_out = '' AND date(t_in) < date('now', 'localtime')
            THEN date(t_in) || ' 22:00:00'
        WHEN t_out = '' THEN NULL           -- still inside today
        WHEN t_out < t_in THEN t_in         -- swapped
        ELSE t_out
    END,

    CASE
        WHEN t_out = '' AND date(t_in) < date('now', 'localtime') THEN 1
        ELSE 0
    END
FROM (
    SELECT
        substr('000000' || trim(student_id), -6)  AS fixed_id,
        replace(trim(check_in_time), 'T', ' ')    AS t_in,
        replace(trim(check_out_time), 'T', ' ')   AS t_out
    FROM raw_visits
)
WHERE fixed_id IN (SELECT student_id FROM students)   -- unknown IDs dropped
  AND datetime(t_in) IS NOT NULL;

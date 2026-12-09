-- Why: saves the two queries the app uses most as views, so the dashboard
-- and roster pages can SELECT from them instead of repeating the joins.

-- Who is in the gym right now, and have they signed a waiver?
-- 3 tables: visits JOIN students, LEFT JOIN waivers (keeps people with
-- no waiver row, and shows them as 'Missing').
CREATE VIEW current_occupancy AS
SELECT
    s.student_id,
    s.name,
    v.visit_id,
    v.check_in_time,
    CASE WHEN w.waiver_id IS NULL THEN 'Missing' ELSE 'Signed' END AS waiver_status
FROM visits v
JOIN students s       ON s.student_id = v.student_id
LEFT JOIN waivers w   ON w.student_id = s.student_id
WHERE v.check_out_time IS NULL;

-- One row per student with their waiver status and visit totals.
-- LEFT JOIN visits keeps students who have never visited (0 visits).
CREATE VIEW student_summary AS
SELECT
    s.student_id,
    s.name,
    s.class_year,
    CASE WHEN w.waiver_id IS NULL THEN 'Missing' ELSE 'Signed' END AS waiver_status,
    w.signed_date,
    COUNT(v.visit_id)                                              AS total_visits,
    MAX(v.check_in_time)                                           AS last_visit,
    SUM(CASE WHEN v.visit_id IS NOT NULL
              AND v.check_out_time IS NULL THEN 1 ELSE 0 END)      AS inside_now
FROM students s
LEFT JOIN waivers w ON w.student_id = s.student_id
LEFT JOIN visits  v ON v.student_id = s.student_id
GROUP BY s.student_id, s.name, s.class_year, w.waiver_id, w.signed_date;

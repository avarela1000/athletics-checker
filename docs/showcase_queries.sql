-- Showcase queries for the DeVries gym project.
-- Run them all with:   python tools/run_showcase_queries.py

-- Q1. LEFT JOIN across 3 tables + GROUP BY
-- Question: for every student, have they signed a waiver and how many
-- times have they come to the gym? LEFT JOIN keeps students with no
-- waiver and students with 0 visits. (This is the student_summary view
-- that powers the Student Roster page.)
SELECT
    s.name,
    s.student_id,
    CASE WHEN w.waiver_id IS NULL THEN 'Missing' ELSE 'Signed' END AS waiver_status,
    COUNT(v.visit_id) AS total_visits
FROM students s
LEFT JOIN waivers w ON w.student_id = s.student_id
LEFT JOIN visits  v ON v.student_id = s.student_id
GROUP BY s.student_id, s.name, w.waiver_id
ORDER BY total_visits, s.name
LIMIT 10;

-- Q2. Aggregation (GROUP BY)
-- Question: which days of the week are busiest?
SELECT
    CASE strftime('%w', check_in_time)
        WHEN '0' THEN 'Sunday'   WHEN '1' THEN 'Monday'
        WHEN '2' THEN 'Tuesday'  WHEN '3' THEN 'Wednesday'
        WHEN '4' THEN 'Thursday' WHEN '5' THEN 'Friday'
        ELSE 'Saturday'
    END                                            AS day_of_week,
    COUNT(*)                                       AS visits,
    COUNT(DISTINCT date(check_in_time))            AS days_counted,
    ROUND(COUNT(*) * 1.0
          / COUNT(DISTINCT date(check_in_time)), 1) AS avg_visits_per_day
FROM visits
GROUP BY strftime('%w', check_in_time)
ORDER BY strftime('%w', check_in_time);

-- Q3. Aggregation (GROUP BY)
-- Question: what time of day is the gym busiest?
SELECT
    CAST(strftime('%H', check_in_time) AS INTEGER) AS hour_checked_in,
    COUNT(*)                                       AS visits
FROM visits
GROUP BY hour_checked_in
ORDER BY visits DESC
LIMIT 5;

-- Q4. CTE (WITH) + GROUP BY + JOIN
-- Question: who uses the gym the most, and how long do they stay?
-- Visits where they forgot to sign out are left out of the average,
-- because our cleaning step made up that check-out time.
-- (Same query as "Top Gym Users" on the dashboard.)
WITH visit_lengths AS (
    SELECT
        student_id,
        auto_closed,
        (julianday(check_out_time) - julianday(check_in_time)) * 24 * 60 AS minutes
    FROM visits
),
per_student AS (
    SELECT
        student_id,
        COUNT(*) AS visit_count,
        CAST(ROUND(AVG(CASE WHEN auto_closed = 0 THEN minutes END)) AS INTEGER)
            AS avg_minutes
    FROM visit_lengths
    GROUP BY student_id
)
SELECT s.name, p.visit_count, p.avg_minutes
FROM per_student p
JOIN students s ON s.student_id = p.student_id
ORDER BY p.visit_count DESC, s.name
LIMIT 5;

-- Q5. Anti join (LEFT JOIN ... WHERE ... IS NULL)
-- Question: which students have NOT signed a waiver?
-- (Used on the Waiver Management page.)
SELECT s.name, s.student_id
FROM students s
LEFT JOIN waivers w ON w.student_id = s.student_id
WHERE w.student_id IS NULL
ORDER BY s.name;

-- Q6. Anti join (NOT EXISTS)
-- Question: which registered students have never come to the gym?
SELECT s.name, s.student_id
FROM students s
WHERE NOT EXISTS (
    SELECT 1 FROM visits v WHERE v.student_id = s.student_id
)
ORDER BY s.name;

-- Q7. 3-table join + LEFT JOIN + GROUP BY
-- Question (public safety): how many past visits were by students with
-- no waiver on file? The new app blocks this at check-in.
SELECT
    CASE WHEN w.waiver_id IS NULL THEN 'No waiver' ELSE 'Waiver signed' END
        AS waiver_status,
    COUNT(*)                     AS visits,
    COUNT(DISTINCT s.student_id) AS students
FROM visits v
JOIN students s     ON s.student_id = v.student_id
LEFT JOIN waivers w ON w.student_id = s.student_id
GROUP BY waiver_status;

-- Q8. Checking our cleaning: raw rows vs. cleaned rows
SELECT 'students' AS data,
       (SELECT COUNT(*) FROM raw_students) AS raw_rows,
       (SELECT COUNT(*) FROM students)     AS clean_rows
UNION ALL
SELECT 'waivers',
       (SELECT COUNT(*) FROM raw_waivers),
       (SELECT COUNT(*) FROM waivers)
UNION ALL
SELECT 'visits',
       (SELECT COUNT(*) FROM raw_visits),
       (SELECT COUNT(*) FROM visits);

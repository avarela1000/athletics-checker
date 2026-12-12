-- Showcase queries for the DeVries gym project.
-- Run them all with:   python tools/run_showcase_queries.py

-- Q1. LEFT JOIN across 3 tables + GROUP BY
-- Question: for every person, have they signed a waiver and how many
-- times have they come to the gym? LEFT JOIN keeps people with no
-- waiver. (This is the person_summary view behind the Gym Roster page.)
SELECT
    p.name,
    p.role,
    CASE WHEN w.waiver_id IS NULL THEN 'Missing' ELSE 'Signed' END AS waiver_status,
    COUNT(v.visit_id) AS total_visits
FROM people p
LEFT JOIN waivers w ON w.person_id = p.person_id
LEFT JOIN visits  v ON v.person_id = p.person_id
GROUP BY p.person_id, p.name, p.role, w.waiver_id
ORDER BY waiver_status, p.name
LIMIT 10;

-- Q2. Aggregation (GROUP BY)
-- Question: who uses the gym? Check-ins by role.
SELECT
    p.role,
    COUNT(*) AS check_ins,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM visits), 1) AS pct_of_check_ins
FROM visits v
JOIN people p ON p.person_id = v.person_id
GROUP BY p.role
ORDER BY check_ins DESC;

-- Q3. Aggregation (GROUP BY)
-- Question: what time of morning is busiest?
SELECT
    CAST(strftime('%H', check_in_time) AS INTEGER) AS hour,
    COUNT(*)                                       AS check_ins
FROM visits
GROUP BY hour
ORDER BY hour;

-- Q4. CTE (WITH) + GROUP BY + LEFT JOIN
-- Question (public safety): which group is most likely to be missing a
-- waiver? (Same query as "Breakdown by Role" on the dashboard.)
WITH role_people AS (
    SELECT
        p.role,
        COUNT(*) AS people,
        SUM(CASE WHEN w.waiver_id IS NOT NULL THEN 1 ELSE 0 END) AS signed
    FROM people p
    LEFT JOIN waivers w ON w.person_id = p.person_id
    GROUP BY p.role
)
SELECT
    role,
    people,
    signed,
    people - signed                                         AS missing,
    CAST(ROUND(100.0 * signed / people) AS INTEGER) || '%'  AS pct_signed
FROM role_people
ORDER BY 1.0 * signed / people;

-- Q5. Anti join (LEFT JOIN ... WHERE ... IS NULL)
-- Question: who has NOT signed a waiver?
-- (Used on the Waiver Management page.)
SELECT p.name, p.person_id, p.role
FROM people p
LEFT JOIN waivers w ON w.person_id = p.person_id
WHERE w.person_id IS NULL
ORDER BY p.role, p.name;

-- Q6. Anti join (NOT EXISTS) + 3 tables
-- Question (public safety): which check-ins were by someone with no
-- waiver on file? The new check-in page blocks these.
SELECT p.name, p.role, v.check_in_time
FROM visits v
JOIN people p ON p.person_id = v.person_id
WHERE NOT EXISTS (
    SELECT 1 FROM waivers w WHERE w.person_id = v.person_id
)
ORDER BY v.check_in_time;

-- Q7. Checking our cleaning
-- Raw times like '2026-11-19 6:02' sort wrong as text ('10:05' < '6:02').
-- After cleaning, every time is 'YYYY-MM-DD HH:MM:SS'.
SELECT
    'raw_checkins' AS source,
    COUNT(*) AS total_rows,
    SUM(length(check_in_time) <> 19) AS times_not_in_standard_format
FROM raw_checkins
UNION ALL
SELECT
    'visits',
    COUNT(*),
    SUM(length(check_in_time) <> 19)
FROM visits;

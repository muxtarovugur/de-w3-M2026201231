WITH scd2_rev AS (
    SELECT s.branch, ROUND(SUM(f.total_amount), 2) AS revenue_scd2
    FROM fact_enrollments f
    JOIN dim_student s ON f.person_sk = s.person_sk
    GROUP BY s.branch
),
current_student AS (
    SELECT person_id, branch AS current_branch
    FROM dim_student
    WHERE is_current = TRUE
),
scd1_rev AS (
    SELECT cs.current_branch AS branch, ROUND(SUM(f.total_amount), 2) AS revenue_scd1
    FROM fact_enrollments f
    JOIN dim_student s ON f.person_sk = s.person_sk
    JOIN current_student cs ON s.person_id = cs.person_id
    GROUP BY cs.current_branch
)
SELECT
    a.branch,
    a.revenue_scd2,
    b.revenue_scd1,
    ROUND(b.revenue_scd1 - a.revenue_scd2, 2) AS diff_amount
FROM scd2_rev a
JOIN scd1_rev b ON a.branch = b.branch
ORDER BY a.branch;

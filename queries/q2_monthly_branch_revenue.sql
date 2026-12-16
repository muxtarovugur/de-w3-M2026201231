WITH monthly_branch AS (
    SELECT
        b.branch_name,
        d.year,
        d.month,
        COUNT(f.enrollment_sk) AS event_count,
        SUM(f.total_amount) AS total_revenue
    FROM fact_enrollments f
    JOIN dim_branch b ON f.branch_sk = b.branch_sk
    JOIN dim_date d ON f.date_sk = d.date_sk
    GROUP BY b.branch_name, d.year, d.month
)
SELECT branch_name, year, month, event_count, ROUND(total_revenue, 2) AS total_revenue
FROM monthly_branch
ORDER BY month, branch_name;

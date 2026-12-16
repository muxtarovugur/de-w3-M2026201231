WITH monthly_rev AS (
    SELECT
        b.branch_name,
        d.month,
        ROUND(SUM(f.total_amount), 2) AS revenue
    FROM fact_enrollments f
    JOIN dim_branch b ON f.branch_sk = b.branch_sk
    JOIN dim_date d ON f.date_sk = d.date_sk
    GROUP BY b.branch_name, d.month
)
SELECT
    branch_name,
    month,
    revenue,
    LAG(revenue) OVER (PARTITION BY branch_name ORDER BY month) AS prev_month_revenue,
    ROUND(
        (revenue - LAG(revenue) OVER (PARTITION BY branch_name ORDER BY month))
        / NULLIF(LAG(revenue) OVER (PARTITION BY branch_name ORDER BY month), 0) * 100,
        2
    ) AS growth_pct
FROM monthly_rev
ORDER BY branch_name, month;

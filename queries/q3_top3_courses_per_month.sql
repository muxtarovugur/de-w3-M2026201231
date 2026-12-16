WITH monthly_course_sales AS (
    SELECT
        d.month,
        c.item_id,
        c.title,
        c.category,
        SUM(f.quantity) AS total_qty,
        ROUND(SUM(f.total_amount), 2) AS revenue
    FROM fact_enrollments f
    JOIN dim_date d ON f.date_sk = d.date_sk
    JOIN dim_course c ON f.course_sk = c.course_sk
    GROUP BY d.month, c.item_id, c.title, c.category
),
ranked AS (
    SELECT
        *,
        DENSE_RANK() OVER (PARTITION BY month ORDER BY revenue DESC) AS rnk
    FROM monthly_course_sales
)
SELECT month, rnk, item_id, title, category, total_qty, revenue
FROM ranked
WHERE rnk <= 3
ORDER BY month, rnk, item_id;

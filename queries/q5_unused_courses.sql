SELECT c.course_sk, c.item_id, c.title, c.category, c.price
FROM dim_course c
LEFT JOIN fact_enrollments f ON c.course_sk = f.course_sk
WHERE f.enrollment_sk IS NULL
ORDER BY c.item_id;

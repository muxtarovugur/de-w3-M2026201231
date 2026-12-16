-- İndeksdən əvvəl:
DROP INDEX IF EXISTS idx_fact_person_date; DROP INDEX IF EXISTS idx_student_plan;
EXPLAIN ANALYZE
SELECT s.branch, d.month, SUM(f.total_amount)
FROM fact_enrollments f
JOIN dim_student s ON f.person_sk = s.person_sk
JOIN dim_date d ON f.date_sk = d.date_sk
WHERE s.plan = 'premium' AND d.month BETWEEN 6 AND 11
GROUP BY s.branch, d.month;

-- İndeks yaradılması:
CREATE INDEX idx_fact_person_date ON fact_enrollments(person_sk, date_sk);
CREATE INDEX idx_student_plan ON dim_student(plan);

-- İndeksdən sonra:
EXPLAIN ANALYZE
SELECT s.branch, d.month, SUM(f.total_amount)
FROM fact_enrollments f
JOIN dim_student s ON f.person_sk = s.person_sk
JOIN dim_date d ON f.date_sk = d.date_sk
WHERE s.plan = 'premium' AND d.month BETWEEN 6 AND 11
GROUP BY s.branch, d.month;

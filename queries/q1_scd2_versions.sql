WITH version_counts AS (
    SELECT person_id, COUNT(*) AS ver_cnt
    FROM dim_student
    GROUP BY person_id
    ORDER BY ver_cnt DESC, person_id ASC
    LIMIT 1
)
SELECT s.person_sk, s.person_id, s.name, s.branch, s.plan, s.valid_from, s.valid_to, s.is_current
FROM dim_student s
JOIN version_counts v ON s.person_id = v.person_id
ORDER BY s.valid_from;

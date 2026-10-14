USE map_compliance;

SELECT
    Violation_Type,
    COUNT(*) AS total_records
FROM violation_table
GROUP BY Violation_Type
ORDER BY total_records DESC;
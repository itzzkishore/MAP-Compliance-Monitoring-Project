USE map_compliance;

SELECT
    Violation_Type,
    COUNT(*) AS total_records
FROM price_monitoring_table
GROUP BY Violation_Type;
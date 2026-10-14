SELECT COUNT(*) AS invalid_records
FROM violation_table
WHERE Violation_Type = 'No violation'
   OR Violation_date IS NULL;
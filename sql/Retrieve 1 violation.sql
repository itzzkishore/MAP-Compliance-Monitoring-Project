USE map_compliance;

SELECT
    Violation_Type,
    Violation_date,
    homologated_name,
    seller_name,
    SKU,
    PL,
    Marketplace,
    Region,
    MAP_Price,
    LPP,
    Advertised_price,
    Live_link
FROM violation_table
WHERE Violation_Type = 'LPP violation'
ORDER BY Violation_date DESC
LIMIT 1;
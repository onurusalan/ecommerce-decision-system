-- Orphan foreign keys: expected result is zero for every check.
SELECT 'date_orphans' AS check_name, COUNT(*) AS affected_rows
FROM fact_transactions f LEFT JOIN dim_date d ON d.date_key = f.date_key
WHERE d.date_key IS NULL
UNION ALL
SELECT 'product_orphans', COUNT(*)
FROM fact_transactions f LEFT JOIN dim_product p ON p.product_key = f.product_key
WHERE p.product_key IS NULL
UNION ALL
SELECT 'customer_orphans', COUNT(*)
FROM fact_transactions f LEFT JOIN dim_customer c ON c.customer_key = f.customer_key
WHERE c.customer_key IS NULL
UNION ALL
SELECT 'country_orphans', COUNT(*)
FROM fact_transactions f LEFT JOIN dim_country c ON c.country_key = f.country_key
WHERE c.country_key IS NULL;

-- Accounting identity: expected delta is zero apart from floating-point rounding.
SELECT ROUND(
    SUM(net_sales_amount) - (SUM(gross_sales_amount) - SUM(cancellation_amount)),
    6
) AS net_sales_identity_delta
FROM fact_transactions;

-- 1) Executive KPI control total
SELECT
    ROUND(SUM(gross_sales_amount), 2) AS gross_sales,
    ROUND(SUM(cancellation_amount), 2) AS cancellation_amount,
    ROUND(SUM(adjustment_amount), 2) AS stock_adjustment_amount,
    ROUND(SUM(net_sales_amount), 2) AS net_sales,
    COUNT(DISTINCT CASE WHEN analysis_status = 'sale' THEN invoice_no END) AS completed_orders,
    COUNT(DISTINCT CASE WHEN analysis_status = 'cancellation' THEN invoice_no END) AS cancellation_orders,
    COUNT(DISTINCT CASE WHEN analysis_status = 'adjustment' THEN invoice_no END) AS stock_adjustment_invoices
FROM fact_transactions;

-- 2) Monthly trend with month-over-month movement
WITH monthly AS (
    SELECT
        d.year_month,
        SUM(f.net_sales_amount) AS net_sales
    FROM fact_transactions f
    JOIN dim_date d ON d.date_key = f.date_key
    GROUP BY d.year_month
)
SELECT
    year_month,
    ROUND(net_sales, 2) AS net_sales,
    ROUND(LAG(net_sales) OVER (ORDER BY year_month), 2) AS previous_month,
    ROUND(
        (net_sales / NULLIF(LAG(net_sales) OVER (ORDER BY year_month), 0)) - 1,
        4
    ) AS month_over_month_rate
FROM monthly
ORDER BY year_month;

-- 3) Country concentration / Pareto view
WITH country_sales AS (
    SELECT
        c.country,
        SUM(f.gross_sales_amount) AS gross_sales
    FROM fact_transactions f
    JOIN dim_country c ON c.country_key = f.country_key
    GROUP BY c.country
), ranked AS (
    SELECT
        country,
        gross_sales,
        gross_sales / SUM(gross_sales) OVER () AS sales_share
    FROM country_sales
)
SELECT
    country,
    ROUND(gross_sales, 2) AS gross_sales,
    ROUND(sales_share, 4) AS sales_share,
    ROUND(SUM(sales_share) OVER (ORDER BY gross_sales DESC), 4) AS cumulative_sales_share
FROM ranked
ORDER BY gross_sales DESC;

-- 4) High-value customers whose last completed order is ageing
WITH customer_value AS (
    SELECT
        c.customer_id,
        MAX(CASE WHEN f.analysis_status = 'sale' THEN f.invoice_timestamp END) AS last_purchase,
        COUNT(DISTINCT CASE WHEN f.analysis_status = 'sale' THEN f.invoice_no END) AS completed_orders,
        SUM(f.net_sales_amount) AS net_sales
    FROM fact_transactions f
    JOIN dim_customer c ON c.customer_key = f.customer_key
    WHERE c.customer_key <> 0
    GROUP BY c.customer_id
)
SELECT customer_id, last_purchase, completed_orders, ROUND(net_sales, 2) AS net_sales
FROM customer_value
WHERE completed_orders >= 2
ORDER BY last_purchase ASC, net_sales DESC
LIMIT 100;

-- 5) Product cancellation watchlist; minimum sales threshold prevents tiny denominators
SELECT
    p.stock_code,
    p.description,
    ROUND(SUM(f.gross_sales_amount), 2) AS gross_sales,
    ROUND(SUM(f.cancellation_amount), 2) AS cancellation_amount,
    ROUND(
        SUM(f.cancellation_amount) / NULLIF(SUM(f.gross_sales_amount), 0),
        4
    ) AS cancellation_value_rate
FROM fact_transactions f
JOIN dim_product p ON p.product_key = f.product_key
GROUP BY p.stock_code, p.description
HAVING SUM(f.gross_sales_amount) >= 1000
ORDER BY cancellation_amount DESC
LIMIT 50;

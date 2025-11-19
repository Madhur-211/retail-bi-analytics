-- sql/queries.sql
-- Total revenue by month
SELECT EXTRACT(YEAR FROM sale_datetime) AS year,
       EXTRACT(MONTH FROM sale_datetime) AS month,
       SUM(total_amt) AS revenue
FROM fact_sales
GROUP BY year, month
ORDER BY year, month;

-- Top 10 products by profit last 30 days
SELECT p.product_name, SUM(f.profit_amt) AS total_profit
FROM fact_sales f
JOIN dim_products p ON f.product_id = p.product_id
WHERE f.sale_datetime >= CURRENT_DATE - INTERVAL '30 days'
GROUP BY p.product_name
ORDER BY total_profit DESC
LIMIT 10;

-- revenue_by_month
SELECT month, ROUND(SUM(revenue)) AS revenue
FROM sales GROUP BY month ORDER BY month;

-- revenue_by_region
SELECT region, ROUND(SUM(revenue)) AS revenue, COUNT(*) AS orders
FROM sales GROUP BY region ORDER BY revenue DESC;

-- revenue_by_category
SELECT category, ROUND(SUM(revenue)) AS revenue
FROM sales GROUP BY category ORDER BY revenue DESC;

-- top_products
SELECT product, ROUND(SUM(revenue)) AS revenue
FROM sales GROUP BY product ORDER BY revenue DESC LIMIT 5;

-- totals
SELECT ROUND(SUM(revenue)) AS revenue, COUNT(*) AS orders,
ROUND(SUM(revenue) / COUNT(*)) AS avg_order_value FROM sales;


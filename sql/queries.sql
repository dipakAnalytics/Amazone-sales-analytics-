-- Amazon Sales Analysis | SQLite (works in MySQL/PostgreSQL with tiny syntax changes)
-- Table: sales

-- 1. Overall KPIs
SELECT ROUND(SUM(revenue),2) AS total_revenue, COUNT(DISTINCT order_id) AS total_orders,
       SUM(quantity) AS units_sold, ROUND(SUM(revenue)/COUNT(DISTINCT order_id),2) AS avg_order_value
FROM sales WHERE order_status='Delivered';

-- 2. Revenue by category with % share
SELECT category, ROUND(SUM(revenue),0) AS revenue,
       ROUND(100.0*SUM(revenue)/(SELECT SUM(revenue) FROM sales WHERE order_status='Delivered'),1) AS pct_share
FROM sales WHERE order_status='Delivered' GROUP BY category ORDER BY revenue DESC;

-- 3. Top 3 products in each category (window function)
SELECT * FROM (
  SELECT category, product_name, ROUND(SUM(revenue),0) AS revenue,
         RANK() OVER (PARTITION BY category ORDER BY SUM(revenue) DESC) AS rnk
  FROM sales WHERE order_status='Delivered' GROUP BY category, product_name)
WHERE rnk <= 3;

-- 4. Month-over-month revenue growth
WITH m AS (SELECT year_month, SUM(revenue) AS rev FROM sales WHERE order_status='Delivered' GROUP BY year_month)
SELECT year_month, ROUND(rev,0) AS revenue,
       ROUND(100.0*(rev - LAG(rev) OVER (ORDER BY year_month))/LAG(rev) OVER (ORDER BY year_month),1) AS mom_growth_pct
FROM m;

-- 5. Running total of revenue
SELECT year_month, ROUND(SUM(SUM(revenue)) OVER (ORDER BY year_month),0) AS cumulative_revenue
FROM sales WHERE order_status='Delivered' GROUP BY year_month;

-- 6. Does discount increase units sold?
SELECT discount_band, COUNT(*) AS orders, SUM(quantity) AS units, ROUND(AVG(rating),2) AS avg_rating
FROM sales GROUP BY discount_band ORDER BY MIN(discount_pct);

-- 7. Return rate by category
SELECT category, ROUND(100.0*SUM(order_status='Returned')/COUNT(*),2) AS return_rate_pct
FROM sales GROUP BY category ORDER BY return_rate_pct DESC;

-- 8. Top 10 cities by revenue
SELECT city, state, ROUND(SUM(revenue),0) AS revenue FROM sales
WHERE order_status='Delivered' GROUP BY city, state ORDER BY revenue DESC LIMIT 10;

-- 9. Payment method preference
SELECT payment_method, COUNT(*) AS orders, ROUND(100.0*COUNT(*)/(SELECT COUNT(*) FROM sales),1) AS pct
FROM sales GROUP BY payment_method ORDER BY orders DESC;

-- 10. Repeat customers (>= 3 orders)
SELECT customer_id, COUNT(DISTINCT order_id) AS orders, ROUND(SUM(revenue),0) AS spend
FROM sales WHERE order_status='Delivered' GROUP BY customer_id HAVING orders >= 3 ORDER BY spend DESC LIMIT 10;

-- 11. Low-rated products (rating below 4.05), highest price first
SELECT product_name, ROUND(AVG(selling_price),0) AS avg_price, ROUND(AVG(rating),2) AS avg_rating, SUM(quantity) AS units
FROM sales GROUP BY product_name HAVING avg_rating < 4.05 ORDER BY avg_price DESC;

-- 12. Seasonality: Festive Q4 vs rest of year
SELECT CASE WHEN month IN (10,11,12) THEN 'Festive Q4' ELSE 'Rest of Year' END AS season,
       ROUND(SUM(revenue),0) AS revenue, ROUND(SUM(revenue)/COUNT(DISTINCT year_month),0) AS avg_monthly_revenue
FROM sales WHERE order_status='Delivered' GROUP BY season;

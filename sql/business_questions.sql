-- ============================================================
-- BUSINESS ANALYSIS: Sample Superstore
-- Business problem: which categories and sub-categories drag
-- profitability down despite high sales, and which customer
-- segments are worth prioritising?
-- Table: orders (loaded from data/superstore_clean.csv)
-- ============================================================

-- Q1: Revenue and profit per category (detects the "high sales,
-- low profit" pattern that total revenue hides completely)
SELECT
    Category,
    ROUND(SUM(Sales), 2) AS total_sales,
    ROUND(SUM(Profit), 2) AS total_profit,
    ROUND(SUM(Profit) * 100.0 / SUM(Sales), 2) AS profit_margin_pct,
    COUNT(DISTINCT "Order ID") AS total_orders
FROM orders
GROUP BY Category
ORDER BY total_sales DESC;

-- Q2: Sub-categories with NEGATIVE profit (the core of the
-- business recommendation - which products actually lose money)
SELECT
    Category,
    "Sub-Category",
    ROUND(SUM(Sales), 2) AS total_sales,
    ROUND(SUM(Profit), 2) AS total_profit,
    ROUND(AVG(Discount) * 100, 1) AS avg_discount_pct
FROM orders
GROUP BY Category, "Sub-Category"
HAVING total_profit < 0
ORDER BY total_profit ASC;

-- Q3: Monthly sales trend (detects seasonality)
SELECT
    "Order Month" AS month,
    ROUND(SUM(Sales), 2) AS total_sales,
    ROUND(SUM(Profit), 2) AS total_profit,
    COUNT(DISTINCT "Order ID") AS total_orders
FROM orders
GROUP BY "Order Month"
ORDER BY "Order Month";

-- Q4: Customer segmentation - revenue and profit per segment
SELECT
    Segment,
    COUNT(DISTINCT "Customer ID") AS unique_customers,
    ROUND(SUM(Sales), 2) AS total_sales,
    ROUND(SUM(Profit), 2) AS total_profit,
    ROUND(SUM(Sales) / COUNT(DISTINCT "Customer ID"), 2) AS avg_sales_per_customer
FROM orders
GROUP BY Segment
ORDER BY total_profit DESC;

-- Q5: Top 10 most profitable customers (retention candidates)
SELECT
    "Customer Name",
    Segment,
    ROUND(SUM(Sales), 2) AS total_sales,
    ROUND(SUM(Profit), 2) AS total_profit,
    COUNT(DISTINCT "Order ID") AS total_orders
FROM orders
GROUP BY "Customer Name", Segment
ORDER BY total_profit DESC
LIMIT 10;

-- Q6: Discount impact on profit (tests the hypothesis that deep
-- discounting destroys margin rather than buying volume)
SELECT
    CASE
        WHEN Discount = 0 THEN '0% (No Discount)'
        WHEN Discount <= 0.2 THEN '1-20%'
        WHEN Discount <= 0.4 THEN '21-40%'
        ELSE '41%+'
    END AS discount_bracket,
    COUNT(*) AS num_transactions,
    ROUND(SUM(Sales), 2) AS total_sales,
    ROUND(SUM(Profit), 2) AS total_profit,
    ROUND(AVG(Profit), 2) AS avg_profit_per_order
FROM orders
GROUP BY discount_bracket
ORDER BY discount_bracket;

-- Q7: Regional performance (informs resource allocation)
SELECT
    Region,
    ROUND(SUM(Sales), 2) AS total_sales,
    ROUND(SUM(Profit), 2) AS total_profit,
    ROUND(SUM(Profit) * 100.0 / SUM(Sales), 2) AS profit_margin_pct
FROM orders
GROUP BY Region
ORDER BY total_profit DESC;

-- Q8: Average shipping days per ship mode (operational insight)
SELECT
    "Ship Mode",
    ROUND(AVG("Shipping Days"), 1) AS avg_shipping_days,
    COUNT(*) AS num_orders
FROM orders
GROUP BY "Ship Mode"
ORDER BY avg_shipping_days;

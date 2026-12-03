-- ==============================================================================
-- BusinessPulse 360: Advanced Analytical SQL Library
-- Demonstrates production SQL mastery: CTEs, Window Functions, Complex Joins, 
-- Subqueries, Conditional Aggregation, and Business KPI Formulation
-- ==============================================================================

USE businesspulse360;

-- ------------------------------------------------------------------------------
-- QUERY 1: Monthly Revenue, Order Volume, AOV & Month-over-Month (MoM) Growth
-- Concepts: CTE, LAG() Window Function, Rounding, Date Formatting
-- Business Goal: Track executive trajectory and detect growth decelerations
-- ------------------------------------------------------------------------------
WITH monthly_metrics AS (
    SELECT 
        DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m') AS sales_month,
        COUNT(DISTINCT o.order_id) AS total_orders,
        COUNT(DISTINCT o.customer_id) AS active_customers,
        ROUND(SUM(oi.price), 2) AS gross_merchandise_value,
        ROUND(SUM(oi.freight_value), 2) AS total_freight,
        ROUND(SUM(oi.price + oi.freight_value), 2) AS total_revenue,
        ROUND(SUM(oi.price) / NULLIF(COUNT(DISTINCT o.order_id), 0), 2) AS average_order_value
    FROM orders o
    INNER JOIN order_items oi ON o.order_id = oi.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY DATE_FORMAT(o.order_purchase_timestamp, '%Y-%m')
)
SELECT 
    sales_month,
    total_orders,
    active_customers,
    gross_merchandise_value,
    total_revenue,
    average_order_value,
    LAG(total_revenue, 1) OVER (ORDER BY sales_month) AS prev_month_revenue,
    ROUND(
        (total_revenue - LAG(total_revenue, 1) OVER (ORDER BY sales_month)) 
        / NULLIF(LAG(total_revenue, 1) OVER (ORDER BY sales_month), 0) * 100, 
        2
    ) AS mom_revenue_growth_pct,
    ROUND(
        (total_orders - LAG(total_orders, 1) OVER (ORDER BY sales_month)) 
        / NULLIF(LAG(total_orders, 1) OVER (ORDER BY sales_month), 0) * 100, 
        2
    ) AS mom_order_growth_pct
FROM monthly_metrics
ORDER BY sales_month DESC;


-- ------------------------------------------------------------------------------
-- QUERY 2: Repeat Customer Rate & Order Frequency Distribution
-- Concepts: Subquery, Conditional Aggregation (CASE WHEN), Customer Granularity
-- Business Goal: Measure retention health and repeat buyer economics
-- ------------------------------------------------------------------------------
WITH customer_order_counts AS (
    SELECT 
        c.customer_unique_id,
        COUNT(DISTINCT o.order_id) AS completed_orders,
        ROUND(SUM(oi.price), 2) AS lifetime_spend
    FROM customers c
    INNER JOIN orders o ON c.customer_id = o.customer_id
    INNER JOIN order_items oi ON o.order_id = oi.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_unique_id
)
SELECT 
    COUNT(customer_unique_id) AS total_unique_customers,
    SUM(CASE WHEN completed_orders = 1 THEN 1 ELSE 0 END) AS one_time_buyers,
    SUM(CASE WHEN completed_orders > 1 THEN 1 ELSE 0 END) AS repeat_buyers,
    ROUND(
        SUM(CASE WHEN completed_orders > 1 THEN 1 ELSE 0 END) * 100.0 
        / COUNT(customer_unique_id), 
        2
    ) AS repeat_customer_rate_pct,
    ROUND(AVG(completed_orders), 3) AS avg_orders_per_customer,
    ROUND(AVG(lifetime_spend), 2) AS avg_customer_lifetime_spend
FROM customer_order_counts;


-- ------------------------------------------------------------------------------
-- QUERY 3: RFM Base Metrics Calculation (Recency, Frequency, Monetary)
-- Concepts: DATEDIFF, MAX(), Window Function Baseline Reference Date
-- Business Goal: Establish customer behavioral features for segmentation
-- ------------------------------------------------------------------------------
WITH reference_date AS (
    SELECT MAX(order_purchase_timestamp) AS max_purchase_date FROM orders
),
customer_rfm_raw AS (
    SELECT 
        c.customer_unique_id,
        c.customer_state,
        DATEDIFF((SELECT max_purchase_date FROM reference_date), MAX(o.order_purchase_timestamp)) AS recency_days,
        COUNT(DISTINCT o.order_id) AS frequency,
        ROUND(SUM(oi.price), 2) AS monetary
    FROM customers c
    INNER JOIN orders o ON c.customer_id = o.customer_id
    INNER JOIN order_items oi ON o.order_id = oi.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_unique_id, c.customer_state
)
SELECT 
    customer_unique_id,
    customer_state,
    recency_days,
    frequency,
    monetary
FROM customer_rfm_raw
LIMIT 100;


-- ------------------------------------------------------------------------------
-- QUERY 4: RFM Quintile Scoring & Rule-Based Customer Segmentation
-- Concepts: NTILE() Window Function, CASE WHEN Categorization
-- Business Goal: Classify customer base into Champions, Loyal, At Risk, etc.
-- ------------------------------------------------------------------------------
WITH reference_date AS (
    SELECT MAX(order_purchase_timestamp) AS max_purchase_date FROM orders
),
customer_rfm AS (
    SELECT 
        c.customer_unique_id,
        DATEDIFF((SELECT max_purchase_date FROM reference_date), MAX(o.order_purchase_timestamp)) AS recency,
        COUNT(DISTINCT o.order_id) AS frequency,
        SUM(oi.price) AS monetary
    FROM customers c
    INNER JOIN orders o ON c.customer_id = o.customer_id
    INNER JOIN order_items oi ON o.order_id = oi.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_unique_id
),
rfm_scored AS (
    SELECT 
        customer_unique_id,
        recency,
        frequency,
        monetary,
        -- Higher score is better: low recency days = high R_score (5)
        6 - NTILE(5) OVER (ORDER BY recency ASC) AS r_score,
        -- Higher frequency = high F_score
        NTILE(5) OVER (ORDER BY frequency ASC) AS f_score,
        -- Higher monetary = high M_score
        NTILE(5) OVER (ORDER BY monetary ASC) AS m_score
    FROM customer_rfm
),
segmented_customers AS (
    SELECT 
        customer_unique_id,
        recency,
        frequency,
        monetary,
        r_score,
        f_score,
        m_score,
        CASE 
            WHEN r_score >= 4 AND (f_score + m_score) >= 8 THEN 'Champions'
            WHEN r_score >= 3 AND (f_score + m_score) >= 6 THEN 'Loyal Customers'
            WHEN r_score >= 4 AND f_score <= 2 THEN 'New Customers'
            WHEN r_score >= 3 AND (f_score + m_score) BETWEEN 4 AND 6 THEN 'Potential Loyalists'
            WHEN r_score = 2 AND (f_score + m_score) >= 4 THEN 'At Risk'
            WHEN r_score = 1 AND (f_score + m_score) >= 4 THEN 'Cannot Lose Them'
            WHEN r_score <= 2 AND (f_score + m_score) < 4 THEN 'Hibernating'
            ELSE 'Promising'
        END AS rfm_segment
    FROM rfm_scored
)
SELECT 
    rfm_segment,
    COUNT(customer_unique_id) AS customer_count,
    ROUND(COUNT(customer_unique_id) * 100.0 / SUM(COUNT(customer_unique_id)) OVER (), 2) AS customer_pct,
    ROUND(SUM(monetary), 2) AS total_segment_revenue,
    ROUND(SUM(monetary) * 100.0 / SUM(SUM(monetary)) OVER (), 2) AS revenue_pct,
    ROUND(AVG(recency), 1) AS avg_recency_days,
    ROUND(AVG(frequency), 2) AS avg_frequency,
    ROUND(AVG(monetary), 2) AS avg_customer_value
FROM segmented_customers
GROUP BY rfm_segment
ORDER BY total_segment_revenue DESC;


-- ------------------------------------------------------------------------------
-- QUERY 5: Top 10 Product Categories by Revenue & Market Share
-- Concepts: DENSE_RANK() Window Function, SUM() OVER() Grand Total Ratio
-- Business Goal: Identify core revenue generators and category mix
-- ------------------------------------------------------------------------------
WITH category_sales AS (
    SELECT 
        COALESCE(p.product_category_name_english, p.product_category_name, 'Unknown') AS category_name,
        COUNT(DISTINCT oi.order_id) AS total_orders,
        COUNT(oi.order_item_id) AS units_sold,
        ROUND(SUM(oi.price), 2) AS category_revenue,
        ROUND(AVG(oi.price), 2) AS avg_item_price
    FROM order_items oi
    INNER JOIN orders o ON oi.order_id = o.order_id
    LEFT JOIN products p ON oi.product_id = p.product_id
    WHERE o.order_status = 'delivered'
    GROUP BY category_name
),
ranked_categories AS (
    SELECT 
        category_name,
        total_orders,
        units_sold,
        category_revenue,
        avg_item_price,
        DENSE_RANK() OVER (ORDER BY category_revenue DESC) AS revenue_rank,
        ROUND(category_revenue * 100.0 / SUM(category_revenue) OVER (), 2) AS revenue_share_pct
    FROM category_sales
)
SELECT 
    revenue_rank,
    category_name,
    total_orders,
    units_sold,
    category_revenue,
    revenue_share_pct,
    avg_item_price
FROM ranked_categories
WHERE revenue_rank <= 10
ORDER BY revenue_rank ASC;


-- ------------------------------------------------------------------------------
-- QUERY 6: Pareto 80/20 Cumulative Revenue Analysis Across Product Categories
-- Concepts: Cumulative SUM() OVER (ORDER BY ... ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)
-- Business Goal: Detect catalog concentration risk and inventory prioritization
-- ------------------------------------------------------------------------------
WITH category_totals AS (
    SELECT 
        COALESCE(p.product_category_name_english, 'Unknown') AS category_name,
        SUM(oi.price) AS revenue
    FROM order_items oi
    INNER JOIN orders o ON oi.order_id = o.order_id
    LEFT JOIN products p ON oi.product_id = p.product_id
    WHERE o.order_status = 'delivered'
    GROUP BY category_name
),
cumulative_calc AS (
    SELECT 
        category_name,
        ROUND(revenue, 2) AS category_revenue,
        ROUND(SUM(revenue) OVER (ORDER BY revenue DESC ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW), 2) AS running_revenue,
        ROUND(
            SUM(revenue) OVER (ORDER BY revenue DESC ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) * 100.0 
            / SUM(revenue) OVER (), 
            2
        ) AS cumulative_pct,
        ROW_NUMBER() OVER (ORDER BY revenue DESC) AS category_rank,
        COUNT(*) OVER () AS total_category_count
    FROM category_totals
)
SELECT 
    category_rank,
    category_name,
    category_revenue,
    running_revenue,
    cumulative_pct,
    CASE WHEN cumulative_pct <= 80.0 THEN 'Core 80% Contributor' ELSE 'Long Tail 20%' END AS pareto_class
FROM cumulative_calc
ORDER BY category_rank ASC;


-- ------------------------------------------------------------------------------
-- QUERY 7: Seller Performance Matrix: GMV, Volume, Delivery Time & Reviews
-- Concepts: Multi-table JOINs, Aggregate Functions, DATEDIFF, NULLIF
-- Business Goal: Distinguish top-tier sellers from operational laggards
-- ------------------------------------------------------------------------------
SELECT 
    s.seller_id,
    s.seller_state,
    s.seller_city,
    COUNT(DISTINCT oi.order_id) AS total_orders,
    COUNT(oi.order_item_id) AS total_units_sold,
    ROUND(SUM(oi.price), 2) AS gross_sales_value,
    ROUND(AVG(DATEDIFF(o.order_delivered_customer_date, o.order_purchase_timestamp)), 1) AS avg_delivery_days,
    ROUND(
        SUM(CASE WHEN o.order_delivered_customer_date > o.order_estimated_delivery_date THEN 1 ELSE 0 END) * 100.0 
        / NULLIF(COUNT(DISTINCT o.order_id), 0), 
        2
    ) AS late_delivery_rate_pct,
    ROUND(AVG(r.review_score), 2) AS avg_seller_review_score,
    DENSE_RANK() OVER (ORDER BY SUM(oi.price) DESC) AS seller_gmv_rank
FROM sellers s
INNER JOIN order_items oi ON s.seller_id = oi.seller_id
INNER JOIN orders o ON oi.order_id = o.order_id
LEFT JOIN order_reviews r ON o.order_id = r.order_id
WHERE o.order_status = 'delivered'
GROUP BY s.seller_id, s.seller_state, s.seller_city
HAVING total_orders >= 10
ORDER BY gross_sales_value DESC
LIMIT 50;


-- ------------------------------------------------------------------------------
-- QUERY 8: Operational Delivery SLA Performance by Customer State
-- Concepts: Conditional CASE WHEN SLA calculation, DATEDIFF, State Grouping
-- Business Goal: Identify geographic transit bottlenecks and logistics delays
-- ------------------------------------------------------------------------------
SELECT 
    c.customer_state,
    COUNT(DISTINCT o.order_id) AS delivered_orders,
    ROUND(AVG(DATEDIFF(o.order_delivered_customer_date, o.order_purchase_timestamp)), 1) AS avg_actual_delivery_days,
    ROUND(AVG(DATEDIFF(o.order_estimated_delivery_date, o.order_purchase_timestamp)), 1) AS avg_estimated_delivery_days,
    ROUND(AVG(DATEDIFF(o.order_estimated_delivery_date, o.order_delivered_customer_date)), 1) AS avg_days_ahead_of_estimate,
    SUM(CASE WHEN o.order_delivered_customer_date <= o.order_estimated_delivery_date THEN 1 ELSE 0 END) AS on_time_orders,
    SUM(CASE WHEN o.order_delivered_customer_date > o.order_estimated_delivery_date THEN 1 ELSE 0 END) AS late_orders,
    ROUND(
        SUM(CASE WHEN o.order_delivered_customer_date <= o.order_estimated_delivery_date THEN 1 ELSE 0 END) * 100.0 
        / COUNT(o.order_id), 
        2
    ) AS on_time_delivery_rate_pct,
    ROUND(
        SUM(CASE WHEN o.order_delivered_customer_date > o.order_estimated_delivery_date THEN 1 ELSE 0 END) * 100.0 
        / COUNT(o.order_id), 
        2
    ) AS late_delivery_rate_pct
FROM orders o
INNER JOIN customers c ON o.customer_id = c.customer_id
WHERE o.order_status = 'delivered'
  AND o.order_delivered_customer_date IS NOT NULL
GROUP BY c.customer_state
ORDER BY delivered_orders DESC;


-- ------------------------------------------------------------------------------
-- QUERY 9: Customer Review Score vs Delivery Delay Correlation
-- Concepts: CASE WHEN Bins, AVG(), Count, Impact Analysis
-- Business Goal: Quantify customer satisfaction decline due to fulfillment delay
-- ------------------------------------------------------------------------------
WITH delivery_bins AS (
    SELECT 
        o.order_id,
        r.review_score,
        DATEDIFF(o.order_delivered_customer_date, o.order_estimated_delivery_date) AS delay_days,
        CASE 
            WHEN DATEDIFF(o.order_delivered_customer_date, o.order_estimated_delivery_date) <= -5 THEN 'Over 5 Days Early'
            WHEN DATEDIFF(o.order_delivered_customer_date, o.order_estimated_delivery_date) BETWEEN -4 AND 0 THEN 'On Time / 0-4 Days Early'
            WHEN DATEDIFF(o.order_delivered_customer_date, o.order_estimated_delivery_date) BETWEEN 1 AND 3 THEN '1-3 Days Late'
            WHEN DATEDIFF(o.order_delivered_customer_date, o.order_estimated_delivery_date) BETWEEN 4 AND 7 THEN '4-7 Days Late'
            ELSE 'Over 7 Days Late'
        END AS delivery_performance_tier
    FROM orders o
    INNER JOIN order_reviews r ON o.order_id = r.order_id
    WHERE o.order_status = 'delivered'
      AND o.order_delivered_customer_date IS NOT NULL
)
SELECT 
    delivery_performance_tier,
    COUNT(order_id) AS total_orders,
    ROUND(AVG(review_score), 2) AS avg_review_score,
    ROUND(SUM(CASE WHEN review_score = 5 THEN 1 ELSE 0 END) * 100.0 / COUNT(order_id), 1) AS pct_5_star,
    ROUND(SUM(CASE WHEN review_score = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(order_id), 1) AS pct_1_star
FROM delivery_bins
GROUP BY delivery_performance_tier
ORDER BY avg_review_score DESC;


-- ------------------------------------------------------------------------------
-- QUERY 10: Payment Method Revenue Distribution & Average Installments
-- Concepts: GROUP BY, Percentage Calculation, Tier Classification
-- Business Goal: Evaluate fintech friction, financing reliance, and payment mix
-- ------------------------------------------------------------------------------
SELECT 
    payment_type,
    COUNT(DISTINCT order_id) AS transaction_count,
    ROUND(SUM(payment_value), 2) AS total_payment_value,
    ROUND(SUM(payment_value) * 100.0 / SUM(SUM(payment_value)) OVER (), 2) AS payment_value_share_pct,
    ROUND(AVG(payment_installments), 1) AS avg_installments,
    ROUND(AVG(payment_value), 2) AS avg_payment_value,
    MAX(payment_installments) AS max_installments
FROM order_payments
GROUP BY payment_type
ORDER BY total_payment_value DESC;


-- ------------------------------------------------------------------------------
-- QUERY 11: Daily Revenue Trend with 7-Day Centered/Rolling Moving Average
-- Concepts: Rolling Window Frame (ROWS BETWEEN 6 PRECEDING AND CURRENT ROW)
-- Business Goal: Smooth daily noise to expose structural sales trends
-- ------------------------------------------------------------------------------
WITH daily_revenue AS (
    SELECT 
        DATE(o.order_purchase_timestamp) AS order_date,
        COUNT(DISTINCT o.order_id) AS daily_orders,
        ROUND(SUM(oi.price), 2) AS daily_gmv
    FROM orders o
    INNER JOIN order_items oi ON o.order_id = oi.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY DATE(o.order_purchase_timestamp)
)
SELECT 
    order_date,
    daily_orders,
    daily_gmv,
    ROUND(AVG(daily_gmv) OVER (ORDER BY order_date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW), 2) AS moving_avg_7d_gmv,
    ROUND(AVG(daily_orders) OVER (ORDER BY order_date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW), 1) AS moving_avg_7d_orders
FROM daily_revenue
ORDER BY order_date DESC;


-- ------------------------------------------------------------------------------
-- QUERY 12: Seller Late Delivery Outliers with Volume Guardrails
-- Concepts: Subquery, Window Ranking, Percentage Filter
-- Business Goal: Flag operational vendor liabilities for supplier governance
-- ------------------------------------------------------------------------------
WITH seller_sla AS (
    SELECT 
        oi.seller_id,
        s.seller_state,
        COUNT(DISTINCT o.order_id) AS total_orders,
        SUM(CASE WHEN o.order_delivered_customer_date > o.order_estimated_delivery_date THEN 1 ELSE 0 END) AS late_orders,
        ROUND(
            SUM(CASE WHEN o.order_delivered_customer_date > o.order_estimated_delivery_date THEN 1 ELSE 0 END) * 100.0 
            / COUNT(DISTINCT o.order_id), 
            2
        ) AS late_rate_pct,
        ROUND(AVG(r.review_score), 2) AS avg_rating
    FROM order_items oi
    INNER JOIN orders o ON oi.order_id = o.order_id
    INNER JOIN sellers s ON oi.seller_id = s.seller_id
    LEFT JOIN order_reviews r ON o.order_id = r.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY oi.seller_id, s.seller_state
    HAVING total_orders >= 20
)
SELECT 
    seller_id,
    seller_state,
    total_orders,
    late_orders,
    late_rate_pct,
    avg_rating,
    DENSE_RANK() OVER (ORDER BY late_rate_pct DESC) AS risk_rank
FROM seller_sla
WHERE late_rate_pct > 15.0
ORDER BY late_rate_pct DESC
LIMIT 20;

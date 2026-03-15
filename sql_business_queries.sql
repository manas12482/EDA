-- ================================================================
--  TASK 2 — SQL FOR BUSINESS INTELLIGENCE
--  Customer Analytics Dataset
--  Author  : Data Analytics Intern
--  Date    : 2026-03-15
--  DB      : SQLite / PostgreSQL / MySQL compatible
-- ================================================================
--
--  TABLE SCHEMA ASSUMED:
--  customers (
--    customer_id         TEXT PRIMARY KEY,
--    full_name           TEXT,
--    date_of_birth       DATE,
--    gender              TEXT,
--    email               TEXT,
--    phone_number        TEXT,
--    city                TEXT,
--    registration_date   DATE,
--    membership_tier     TEXT,
--    total_purchases     REAL,
--    last_purchase_date  DATE,
--    is_active           INTEGER,   -- 1=active, 0=inactive
--    customer_age        REAL,
--    tenure_days         REAL,
--    days_since_last_purchase REAL,
--    avg_purchase_value  REAL
--  )
-- ================================================================


-- ────────────────────────────────────────────────────────────────
-- Q1.  Top 5 customers by total purchases
--      Business: Identify high-value customers for VIP treatment
-- ────────────────────────────────────────────────────────────────
SELECT
    customer_id,
    full_name,
    city,
    membership_tier,
    ROUND(total_purchases, 2)       AS total_purchases_inr,
    ROUND(avg_purchase_value, 2)    AS monthly_avg_inr
FROM customers
ORDER BY total_purchases DESC
LIMIT 5;


-- ────────────────────────────────────────────────────────────────
-- Q2.  Monthly user acquisition trend
--      Business: Track growth, evaluate campaign effectiveness
-- ────────────────────────────────────────────────────────────────
SELECT
    STRFTIME('%Y-%m', registration_date)    AS registration_month,
    COUNT(*)                                AS new_customers,
    ROUND(SUM(total_purchases), 2)          AS cohort_total_revenue,
    ROUND(AVG(total_purchases), 2)          AS cohort_avg_revenue
FROM customers
GROUP BY STRFTIME('%Y-%m', registration_date)
ORDER BY registration_month;


-- ────────────────────────────────────────────────────────────────
-- Q3.  Revenue & customer count by city
--      Business: Regional performance, resource allocation
-- ────────────────────────────────────────────────────────────────
SELECT
    city,
    COUNT(*)                                AS customer_count,
    ROUND(SUM(total_purchases), 2)          AS total_revenue_inr,
    ROUND(AVG(total_purchases), 2)          AS avg_revenue_per_customer,
    ROUND(MAX(total_purchases), 2)          AS max_purchase,
    ROUND(MIN(total_purchases), 2)          AS min_purchase,
    SUM(CASE WHEN is_active = 1 THEN 1 ELSE 0 END)  AS active_customers,
    ROUND(
        100.0 * SUM(CASE WHEN is_active = 1 THEN 1 ELSE 0 END) / COUNT(*), 1
    )                                       AS active_pct
FROM customers
GROUP BY city
ORDER BY total_revenue_inr DESC;


-- ────────────────────────────────────────────────────────────────
-- Q4.  Membership tier performance comparison
--      Business: Loyalty programme ROI, tier upgrade strategy
-- ────────────────────────────────────────────────────────────────
SELECT
    membership_tier,
    COUNT(*)                                AS customers,
    ROUND(AVG(customer_age), 1)             AS avg_age,
    ROUND(AVG(total_purchases), 2)          AS avg_total_purchases,
    ROUND(AVG(avg_purchase_value), 2)       AS avg_monthly_spend,
    ROUND(AVG(tenure_days), 0)              AS avg_tenure_days,
    SUM(CASE WHEN is_active = 1 THEN 1 ELSE 0 END)  AS active_count,
    ROUND(
        100.0 * SUM(CASE WHEN is_active = 1 THEN 1 ELSE 0 END) / COUNT(*), 1
    )                                       AS retention_rate_pct
FROM customers
GROUP BY membership_tier
ORDER BY avg_total_purchases DESC;


-- ────────────────────────────────────────────────────────────────
-- Q5.  Churned customers (inactive) with high historical value
--      Business: Win-back campaigns — target high-value churned users
-- ────────────────────────────────────────────────────────────────
SELECT
    customer_id,
    full_name,
    city,
    membership_tier,
    ROUND(total_purchases, 2)           AS lifetime_value_inr,
    ROUND(days_since_last_purchase, 0)  AS days_since_purchase,
    email
FROM customers
WHERE is_active = 0
  AND total_purchases > (SELECT AVG(total_purchases) FROM customers)
ORDER BY total_purchases DESC
LIMIT 10;


-- ────────────────────────────────────────────────────────────────
-- Q6.  RFM Segmentation (Recency-Frequency-Monetary)
--      Business: Customer segmentation for targeted marketing
--      Note: Frequency approximated via avg_purchase_value rank
-- ────────────────────────────────────────────────────────────────
WITH rfm_scores AS (
    SELECT
        customer_id,
        full_name,
        membership_tier,
        -- Recency score: lower days_since = more recent = higher score
        CASE
            WHEN days_since_last_purchase <= 600  THEN 3
            WHEN days_since_last_purchase <= 1200 THEN 2
            ELSE 1
        END AS recency_score,
        -- Monetary score: higher spend = higher score
        CASE
            WHEN total_purchases > 35000 THEN 3
            WHEN total_purchases > 15000 THEN 2
            ELSE 1
        END AS monetary_score,
        -- Value score: higher avg monthly spend = higher score
        CASE
            WHEN avg_purchase_value > 700 THEN 3
            WHEN avg_purchase_value > 300 THEN 2
            ELSE 1
        END AS value_score,
        total_purchases,
        avg_purchase_value,
        days_since_last_purchase
    FROM customers
),
rfm_final AS (
    SELECT *,
        recency_score + monetary_score + value_score AS rfm_total
    FROM rfm_scores
)
SELECT
    customer_id,
    full_name,
    membership_tier,
    recency_score,
    monetary_score,
    value_score,
    rfm_total,
    CASE
        WHEN rfm_total >= 8 THEN 'Champions'
        WHEN rfm_total >= 6 THEN 'Loyal Customers'
        WHEN rfm_total >= 4 THEN 'At-Risk Customers'
        ELSE 'Lost Customers'
    END AS rfm_segment,
    ROUND(total_purchases, 2)       AS total_purchases_inr,
    ROUND(avg_purchase_value, 2)    AS monthly_spend_inr
FROM rfm_final
ORDER BY rfm_total DESC;


-- ────────────────────────────────────────────────────────────────
-- Q7.  Gender-wise revenue and age group analysis
--      Business: Demographic targeting for product/campaign design
-- ────────────────────────────────────────────────────────────────
SELECT
    gender,
    CASE
        WHEN customer_age < 25 THEN '18-24'
        WHEN customer_age < 35 THEN '25-34'
        WHEN customer_age < 45 THEN '35-44'
        WHEN customer_age < 55 THEN '45-54'
        ELSE '55+'
    END                             AS age_group,
    COUNT(*)                        AS customers,
    ROUND(SUM(total_purchases), 2)  AS total_revenue_inr,
    ROUND(AVG(total_purchases), 2)  AS avg_revenue,
    ROUND(AVG(avg_purchase_value), 2) AS avg_monthly_spend
FROM customers
GROUP BY gender, age_group
ORDER BY gender, age_group;


-- ────────────────────────────────────────────────────────────────
-- BONUS Q8.  Customers at risk of churning
--            (Active but haven't purchased in > 400 days)
--            Business: Proactive retention — trigger nurture campaign
-- ────────────────────────────────────────────────────────────────
SELECT
    customer_id,
    full_name,
    city,
    membership_tier,
    ROUND(days_since_last_purchase, 0)  AS days_since_last_purchase,
    ROUND(total_purchases, 2)           AS lifetime_value_inr,
    email
FROM customers
WHERE is_active = 1
  AND days_since_last_purchase > 400
ORDER BY days_since_last_purchase DESC;


-- ────────────────────────────────────────────────────────────────
-- UTILITY: Load CSV into SQLite for quick local testing
-- Run these commands in terminal:
--   sqlite3 customers.db
--   .mode csv
--   .import cleaned_customer_data.csv customers
--   .headers on
--   .mode column
--   (then paste any query above)
-- ────────────────────────────────────────────────────────────────

-- ==================================================
-- Cost by Model
-- ==================================================

SELECT
    m.model_name,
    SUM(f.cost_usd) AS total_cost
FROM fact_llm_calls f
JOIN dim_models m
ON f.model_id = m.model_id
GROUP BY m.model_name
ORDER BY total_cost DESC;


-- ==================================================
-- Cost by Feature
-- ==================================================

SELECT
    d.feature_name,
    SUM(f.cost_usd) AS total_cost
FROM fact_llm_calls f
JOIN dim_features d
ON f.feature_id = d.feature_id
GROUP BY d.feature_name
ORDER BY total_cost DESC;


-- ==================================================
-- Top Users
-- ==================================================

SELECT
    user_id,
    SUM(cost_usd) AS total_cost
FROM fact_llm_calls
GROUP BY user_id
ORDER BY total_cost DESC
LIMIT 10;


-- ==================================================
-- Daily Spend
-- ==================================================

SELECT
    event_date,
    SUM(cost_usd) AS total_cost
FROM fact_llm_calls
GROUP BY event_date
ORDER BY event_date;


-- ==================================================
-- Average Latency
-- ==================================================

SELECT
    ROUND(
        AVG(latency),
        2
    ) AS avg_latency
FROM fact_llm_calls;


-- ==================================================
-- Token Usage
-- ==================================================

SELECT
    SUM(tokens_in + tokens_out) AS total_tokens
FROM fact_llm_calls;


-- ==================================================
-- Alert Summary
-- ==================================================

SELECT
    alert_type,
    COUNT(*) AS alert_count
FROM alerts
GROUP BY alert_type
ORDER BY alert_count DESC;


-- ==================================================
-- Daily Alert Trend
-- ==================================================

SELECT
    event_date,
    COUNT(*) AS total_alerts
FROM alerts
GROUP BY event_date
ORDER BY event_date;
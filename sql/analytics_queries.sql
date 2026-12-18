-- ===================================
-- Query 1 : Top Costly Users
-- ===================================

SELECT
    user_id,
    SUM(cost_usd) AS total_cost
FROM fact_llm_calls
GROUP BY user_id
ORDER BY total_cost DESC
LIMIT 10;


-- ===================================
-- Query 2 : Cost by Feature
-- ===================================

SELECT
    f.feature_name,
    SUM(fc.cost_usd) AS total_cost
FROM fact_llm_calls fc
JOIN dim_features f
ON fc.feature_id = f.feature_id
GROUP BY f.feature_name
ORDER BY total_cost DESC;


-- ===================================
-- Query 3 : Cost by Model
-- ===================================

SELECT
    m.model_name,
    SUM(fc.cost_usd) AS total_cost
FROM fact_llm_calls fc
JOIN dim_models m
ON fc.model_id = m.model_id
GROUP BY m.model_name
ORDER BY total_cost DESC;
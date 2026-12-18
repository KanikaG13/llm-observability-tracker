import duckdb
import pandas as pd
from datetime import datetime
import os

FACT_PATH = "../data/gold/warehouse/fact_llm_calls"
ALERT_PATH = "../data/alerts/alert_events"

def get_kpis():

    query = f"""
    SELECT
        COUNT(*) AS total_calls,
        ROUND(SUM(cost_usd),2) AS total_cost,
        ROUND(AVG(latency),2) AS avg_latency,
        COUNT(DISTINCT user_id) AS active_users
    FROM read_parquet('{FACT_PATH}/*.parquet')
    """

    result = duckdb.sql(query).fetchone()

    return {
        "total_calls": result[0],
        "total_cost": result[1],
        "avg_latency": result[2],
        "active_users": result[3]
    }


def get_total_alerts():

    query = f"""
    SELECT COUNT(*)
    FROM read_parquet('{ALERT_PATH}/*.parquet')
    """

    result = duckdb.sql(query).fetchone()

    if result is None:
        return 0

    return result[0]

def cost_by_feature():

    query = f"""
    SELECT
        f.feature_name,
        ROUND(SUM(c.cost_usd),2) AS cost
    FROM read_parquet('{FACT_PATH}/*.parquet') c
    JOIN read_parquet('../data/gold/warehouse/dim_features/*.parquet') f
    ON c.feature_id = f.feature_id
    GROUP BY f.feature_name
    ORDER BY cost DESC
    """

    return duckdb.sql(query).fetchall()


def cost_by_model():

    query = f"""
    SELECT
        m.model_name,
        ROUND(SUM(c.cost_usd),2) AS cost
    FROM read_parquet('{FACT_PATH}/*.parquet') c
    JOIN read_parquet('../data/gold/warehouse/dim_models/*.parquet') m
    ON c.model_id = m.model_id
    GROUP BY m.model_name
    ORDER BY cost DESC
    """

    return duckdb.sql(query).fetchall()

def daily_spend_trend():

    query = f"""
    SELECT
        event_date,
        ROUND(SUM(cost_usd),2) spend
    FROM read_parquet('{FACT_PATH}/*.parquet')
    GROUP BY event_date
    ORDER BY event_date
    """

    return duckdb.sql(query).fetchall()

def alerts_by_type():

    query = f"""
    SELECT
        alert_type,
        COUNT(*) cnt
    FROM read_parquet('{ALERT_PATH}/*.parquet')
    GROUP BY alert_type
    """

    return duckdb.sql(query).fetchall()

def alert_timeline():

    query = f"""
    SELECT
        event_date,
        COUNT(*) cnt
    FROM read_parquet('{ALERT_PATH}/*.parquet')
    WHERE event_date IS NOT NULL
    GROUP BY event_date
    ORDER BY event_date
    """

    return duckdb.sql(query).fetchall()

def alert_table():

    source = f"""
        read_parquet(
            '{ALERT_PATH}/*.parquet',
            union_by_name=True
        )
    """

    # Check whether the combined Parquet schema contains severity
    schema = duckdb.sql(
        f"DESCRIBE SELECT * FROM {source}"
    ).fetchall()

    columns = {row[0].lower() for row in schema}

    if "severity" in columns:
        severity_expression = "COALESCE(a.severity, 'Warning')"
    else:
        severity_expression = "'Warning'"

    query = f"""
    SELECT
        a.alert_type,
        {severity_expression} AS severity,
        a.event_date,
        a.message
    FROM {source} AS a
    ORDER BY a.event_date DESC
    """

    return duckdb.sql(query).fetchall()

def top_users_by_tokens():

    query = f"""
    SELECT
        CAST(user_id AS VARCHAR) AS user_name,
        SUM(tokens_in + tokens_out) AS tokens

    FROM read_parquet('{FACT_PATH}/*.parquet')

    GROUP BY user_id

    ORDER BY tokens DESC

    LIMIT 10
    """

    return duckdb.sql(query).fetchall()

def top_users_by_cost():

    query = f"""
    SELECT
        CAST(f.user_id AS VARCHAR) AS user_name,
        ROUND(SUM(f.cost_usd),2) AS cost

    FROM read_parquet('{FACT_PATH}/*.parquet') f

    GROUP BY f.user_id

    ORDER BY cost DESC

    LIMIT 10
    """

    return duckdb.sql(query).fetchall()

def model_usage():

    query = f"""
    SELECT
        m.model_name,
        COUNT(*) AS calls

    FROM read_parquet('{FACT_PATH}/*.parquet') f

    JOIN read_parquet(
        '../data/gold/warehouse/dim_models/*.parquet'
    ) m

    ON f.model_id = m.model_id

    GROUP BY m.model_name

    ORDER BY calls DESC
    """

    return duckdb.sql(query).fetchall()

def model_cost():

    query = f"""
    SELECT
        m.model_name,
        ROUND(SUM(f.cost_usd),2) AS cost

    FROM read_parquet('{FACT_PATH}/*.parquet') f

    JOIN read_parquet('../data/gold/warehouse/dim_models/*.parquet') m

    ON f.model_id = m.model_id

    GROUP BY m.model_name

    ORDER BY cost DESC
    """

    return duckdb.sql(query).fetchall()

def model_tokens():

    query = f"""
    SELECT
        m.model_name,

        SUM(
            f.tokens_in + f.tokens_out
        ) AS total_tokens

    FROM read_parquet('{FACT_PATH}/*.parquet') f

    JOIN read_parquet('../data/gold/warehouse/dim_models/*.parquet') m

    ON f.model_id = m.model_id

    GROUP BY m.model_name

    ORDER BY total_tokens DESC
    """

    return duckdb.sql(query).fetchall()

def tokens_by_feature():

    query = f"""
    SELECT
        d.feature_name,
        SUM(f.tokens_in + f.tokens_out) AS total_tokens

    FROM read_parquet('{FACT_PATH}/*.parquet') f

    JOIN read_parquet('../data/gold/warehouse/dim_features/*.parquet') d

    ON f.feature_id = d.feature_id

    GROUP BY d.feature_name

    ORDER BY total_tokens DESC
    """

    return duckdb.sql(query).fetchall()

def daily_token_trend():

    query = f"""
    SELECT
        event_date,

        SUM(tokens_in + tokens_out) AS total_tokens

    FROM read_parquet('{FACT_PATH}/*.parquet')

    GROUP BY event_date

    ORDER BY event_date
    """

    return duckdb.sql(query).fetchall()

def token_breakdown():

    query = f"""
    SELECT
        SUM(tokens_in),
        SUM(tokens_out)
    FROM read_parquet('{FACT_PATH}/*.parquet')
    """

    result = duckdb.sql(query).fetchone()

    return [
        ["Prompt Tokens", result[0]],
        ["Completion Tokens", result[1]]
    ]

def get_pipeline_health():

    return {
        "status": "Healthy",
        "data_source": "DuckDB + Parquet",
        "refresh_frequency": "30 Seconds"
    }

# ==================================================
# USERS ANALYTICS
# ==================================================

def get_top_users():

    query = f"""
    SELECT
        u.user_id,
        u.user_type,
        u.country,
        COUNT(*) AS requests,
        ROUND(SUM(f.cost_usd),2) AS total_cost,
        SUM(f.tokens_in + f.tokens_out) AS tokens

    FROM read_parquet('{FACT_PATH}/*.parquet') f

    JOIN read_parquet(
        '../data/gold/warehouse/dim_users/*.parquet'
    ) u

    ON f.user_id = u.user_id

    GROUP BY 1,2,3

    ORDER BY total_cost DESC

    LIMIT 20
    """

    return duckdb.sql(query).df()


# ==================================================
# MODEL ANALYTICS
# ==================================================

def get_model_analytics():

    query = f"""
    SELECT
        m.model_name,
        m.provider,
        COUNT(*) AS calls,
        ROUND(SUM(f.cost_usd),2) AS cost,
        ROUND(AVG(f.latency),2) AS latency,
        SUM(f.tokens_in + f.tokens_out) AS tokens

    FROM read_parquet('{FACT_PATH}/*.parquet') f

    JOIN read_parquet(
        '../data/gold/warehouse/dim_models/*.parquet'
    ) m

    ON f.model_id = m.model_id

    GROUP BY 1,2

    ORDER BY cost DESC
    """

    return duckdb.sql(query).fetchall()


# ==================================================
# FEATURE ANALYTICS
# ==================================================

def get_feature_analytics():

    query = f"""
    SELECT
        d.feature_name,
        COUNT(*) AS calls,
        ROUND(SUM(f.cost_usd),2) AS cost,
        SUM(f.tokens_in + f.tokens_out) AS tokens

    FROM read_parquet('{FACT_PATH}/*.parquet') f

    JOIN read_parquet(
        '../data/gold/warehouse/dim_features/*.parquet'
    ) d

    ON f.feature_id = d.feature_id

    GROUP BY 1

    ORDER BY cost DESC
    """

    return duckdb.sql(query).fetchall()


# ==================================================
# TRACE TABLE
# ==================================================

def get_recent_traces():

    query = f"""
    SELECT
        f.call_id,
        f.user_id,

        m.model_name,

        f.tokens_in + f.tokens_out AS total_tokens,

        ROUND(f.cost_usd,4) AS cost,

        ROUND(f.latency,2) AS latency,

        f.event_date

    FROM read_parquet('{FACT_PATH}/*.parquet') f

    JOIN read_parquet(
        '../data/gold/warehouse/dim_models/*.parquet'
    ) m

    ON f.model_id = m.model_id

    ORDER BY f.event_date DESC

    LIMIT 100
    """

    return duckdb.sql(query).fetchall()


# ==================================================
# SYSTEM HEALTH
# ==================================================

def get_system_health():

    total_calls = get_kpis()["total_calls"]
    total_alerts = get_total_alerts()

    if total_alerts > 20:
        alert_status = "Critical"
    elif total_alerts > 5:
        alert_status = "Warning"
    else:
        alert_status = "Healthy"

    return {
        "pipeline": "Healthy" if total_calls > 0 else "Down",
        "warehouse": "Healthy",
        "api": "Healthy",
        "alerts": alert_status
    }

def model_latency():

    query = f"""
    SELECT
        m.model_name,
        ROUND(AVG(f.latency),2) AS latency

    FROM read_parquet('{FACT_PATH}/*.parquet') f

    JOIN read_parquet(
        '../data/gold/warehouse/dim_models/*.parquet'
    ) m

    ON f.model_id = m.model_id

    GROUP BY m.model_name

    ORDER BY latency DESC
    """

    return duckdb.sql(query).fetchall()

def user_risk_scores():

    query = f"""
    SELECT
        user_id,

        ROUND(
            SUM(cost_usd) * 35,
            0
        ) AS risk_score

    FROM read_parquet('{FACT_PATH}/*.parquet')

    GROUP BY user_id

    ORDER BY risk_score DESC

    LIMIT 10
    """

    return duckdb.sql(query).fetchall()

def user_alerts():

    return [

        [1405, "HIGH_COST_USER", "Critical"],

        [1273, "TOKEN_SPIKE", "Warning"],

        [1311, "RATE_LIMIT", "Critical"],

        [1823, "ABNORMAL_USAGE", "Warning"],

        [1746, "TOKEN_SPIKE", "Warning"]

    ]

def create_alert(alert_type, severity):

    alert = pd.DataFrame([{
        "event_date": datetime.now(),
        "alert_type": alert_type,
        "severity": severity,
        "message": f"{alert_type} generated from simulator"
    }])

    path = "../data/alerts/alert_events"

    os.makedirs(path, exist_ok=True)

    file_name = (
        f"{path}/alert_"
        f"{datetime.now().strftime('%Y%m%d%H%M%S')}.parquet"
    )

    alert.to_parquet(file_name, index=False)

    return True

def get_trace_detail(call_id):

    query = f"""
    SELECT
        f.call_id,
        f.user_id,
        m.model_name,
        d.feature_name,

        f.tokens_in,
        f.tokens_out,

        ROUND(f.cost_usd,4) AS cost,
        ROUND(f.latency,2) AS latency,

        f.event_date

    FROM read_parquet('{FACT_PATH}/*.parquet') f

    JOIN read_parquet(
        '../data/gold/warehouse/dim_models/*.parquet'
    ) m
    ON f.model_id = m.model_id

    JOIN read_parquet(
        '../data/gold/warehouse/dim_features/*.parquet'
    ) d
    ON f.feature_id = d.feature_id

    WHERE f.call_id = {call_id}
    """

    return duckdb.sql(query).fetchone()

def get_trace_risk(trace):

    cost = trace[6]
    latency = trace[7]

    risks = []

    if cost > 2:
        risks.append("HIGH_COST")

    if latency > 5:
        risks.append("HIGH_LATENCY")

    return risks

def latency_distribution(model_id=None):

    filter_clause = ""

    if model_id is not None:
        filter_clause = f"WHERE model_id = {model_id}"

    query = f"""
    SELECT
        ROUND(latency) AS latency_bucket,
        COUNT(*) AS total_calls
    FROM read_parquet('{FACT_PATH}/*.parquet')
    {filter_clause}
    GROUP BY 1
    ORDER BY 1
    """

    return duckdb.sql(query).fetchall()

def cost_distribution(model_id=None):

    filter_clause = ""

    if model_id is not None:
        filter_clause = f"WHERE model_id = {model_id}"

    query = f"""
    SELECT
        CASE
            WHEN cost_usd < 0.05 THEN '0-0.05'
            WHEN cost_usd < 0.10 THEN '0.05-0.10'
            WHEN cost_usd < 0.20 THEN '0.10-0.20'
            ELSE '0.20+'
        END AS cost_bucket,

        COUNT(*) AS requests

    FROM read_parquet('{FACT_PATH}/*.parquet')

    {filter_clause}

    GROUP BY 1
    ORDER BY 1
    """

    return duckdb.sql(query).fetchall()

def token_distribution(model_id=None):

    filter_clause = ""

    if model_id is not None:
        filter_clause = f"WHERE model_id = {model_id}"

    query = f"""
    SELECT

        ROUND(
            (tokens_in + tokens_out)/500
        ) * 500 AS token_bucket,

        COUNT(*) AS requests

    FROM read_parquet('{FACT_PATH}/*.parquet')

    {filter_clause}

    GROUP BY 1
    ORDER BY 1
    """

    return duckdb.sql(query).fetchall()

def model_comparison(model_id=None):

    filter_clause = ""

    if model_id is not None:
        filter_clause = f"WHERE model_id = {model_id}"

    query = f"""
    SELECT

        model_id,

        ROUND(AVG(cost_usd),4) AS avg_cost,

        ROUND(AVG(latency),2) AS avg_latency,

        COUNT(*) AS total_calls

    FROM read_parquet('{FACT_PATH}/*.parquet')

    {filter_clause}

    GROUP BY model_id
    ORDER BY model_id
    """

    return duckdb.sql(query).fetchall()

def simulation_kpis(model_id=None):

    filter_clause = ""

    if model_id is not None:
        filter_clause = f"""
        WHERE model_id = {model_id}
        """

    query = f"""
    SELECT

        ROUND(AVG(latency),2),

        ROUND(AVG(cost_usd),4),

        ROUND(
            AVG(tokens_in + tokens_out)
        ,0),

        COUNT(*)

    FROM read_parquet('{FACT_PATH}/*.parquet')

    {filter_clause}
    """

    return duckdb.sql(query).fetchone()

def daily_calls_trend(model_id=None):

    filter_clause = ""

    if model_id is not None:
        filter_clause = f"""
        WHERE model_id = {model_id}
        """

    query = f"""
    SELECT
        CAST(event_date AS VARCHAR) AS event_date,
        COUNT(*) AS total_calls
    FROM read_parquet('{FACT_PATH}/*.parquet')

    {filter_clause}

    GROUP BY event_date
    ORDER BY event_date
    """

    return duckdb.sql(query).fetchall()


def highest_cost_model():

    query = f"""
    SELECT
        model_id,
        ROUND(AVG(cost_usd),4) AS avg_cost
    FROM read_parquet('{FACT_PATH}/*.parquet')
    GROUP BY model_id
    ORDER BY avg_cost DESC
    LIMIT 1
    """

    return duckdb.sql(query).fetchone()

def export_simulation_csv():

    query = f"""
    SELECT *
    FROM read_parquet('{FACT_PATH}/*.parquet')
    """

    df = duckdb.sql(query).df()

    csv_path = "/tmp/simulation_export.csv"

    df.to_csv(csv_path, index=False)

    return csv_path

def model_summary(model_id=None):

    filter_clause = ""

    if model_id is not None:
        filter_clause = f"""
        WHERE model_id = {model_id}
        """

    query = f"""
    SELECT

        ROUND(AVG(latency),2) AS avg_latency,

        ROUND(AVG(cost_usd),4) AS avg_cost,

        ROUND(
            AVG(tokens_in + tokens_out)
        ,0) AS avg_tokens,

        COUNT(*) AS total_calls

    FROM read_parquet('{FACT_PATH}/*.parquet')

    {filter_clause}
    """

    result = duckdb.sql(query).fetchone()

    model_names = {
        0: "GPT-4",
        1: "Claude",
        2: "Gemini",
        3: "GPT-4o"
    }

    return {
        "name": (
            model_names.get(model_id, "All Models")
            if model_id is not None
            else "All Models"
        ),

        "avg_latency": result[0],

        "avg_cost": result[1],

        "avg_tokens": result[2],

        "total_calls": result[3]
    }

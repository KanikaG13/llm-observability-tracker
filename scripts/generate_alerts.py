from pyspark.sql import SparkSession
from pyspark.sql.functions import *
from pathlib import Path

# -----------------------------
# Paths
# -----------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

FACT_PATH = str(
    BASE_DIR
    / "data"
    / "gold"
    / "warehouse"
    / "fact_llm_calls"
)

ALERT_PATH = str(
    BASE_DIR
    / "data"
    / "alerts"
    / "alert_events"
)

# -----------------------------
# Spark
# -----------------------------

spark = (
    SparkSession.builder
    .appName("AlertEngine")
    .getOrCreate()
)

# -----------------------------
# Read Fact Table
# -----------------------------

df = spark.read.parquet(FACT_PATH)

alerts = []

# =============================
# Rule 1
# High Daily Cost
# =============================

daily_cost = (
    df.groupBy("event_date")
      .agg(
          round(sum("cost_usd"), 2)
          .alias("total_cost")
      )
)

for row in daily_cost.collect():

    if row["total_cost"] > 160:

        alerts.append(
            (
                "HIGH_COST",
                row["event_date"],
                float(row["total_cost"]),
                "Daily spend exceeded threshold"
            )
        )

# =============================
# Rule 2
# High Latency
# =============================

avg_latency = (
    df.agg(
        round(avg("latency"), 2)
        .alias("avg_latency")
    )
    .first()["avg_latency"]
)

if avg_latency > 4.5:

    alerts.append(
        (
            "HIGH_LATENCY",
            None,
            float(avg_latency),
            "Average latency exceeded SLA"
        )
    )

# =============================
# Rule 3
# Token Spike
# =============================

total_tokens = (
    df.withColumn(
        "total_tokens",
        col("tokens_in") + col("tokens_out")
    )
    .agg(sum("total_tokens"))
    .first()[0]
)

if total_tokens > 3000000:

    alerts.append(
        (
            "TOKEN_SPIKE",
            None,
            float(total_tokens),
            "Token usage spike detected"
        )
    )

# -----------------------------
# Create Alert DataFrame
# -----------------------------

alert_df = spark.createDataFrame(
    alerts,
    [
        "alert_type",
        "event_date",
        "value",
        "message"
    ]
)

# -----------------------------
# Save Alerts
# -----------------------------

alert_df.write \
    .mode("overwrite") \
    .parquet(ALERT_PATH)

print("\nALERTS GENERATED\n")

alert_df.show(truncate=False)

spark.stop()
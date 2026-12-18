from pyspark.sql import SparkSession
from pyspark.sql.functions import *
from pathlib import Path

# ----------------------------------
# Project Paths
# ----------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

SILVER_PATH = str(
    BASE_DIR / "data" / "silver" / "llm_calls"
)

GOLD_PATH = BASE_DIR / "data" / "gold"

# ----------------------------------
# Spark Session
# ----------------------------------

spark = (
    SparkSession.builder
    .appName("SilverToGold")
    .getOrCreate()
)

# ----------------------------------
# Read Silver Layer
# ----------------------------------

df = spark.read.parquet(SILVER_PATH)

print("\nSilver Layer Loaded")
print(f"Total Records: {df.count()}")

# ----------------------------------
# Convert Timestamp
# ----------------------------------

df = df.withColumn(
    "event_date",
    to_date(
        from_unixtime(
            col("timestamp") / 1000
        )
    )
)

# ==================================
# GOLD DATASET 1
# DAILY COSTS
# ==================================

daily_costs = (
    df.groupBy("event_date")
      .agg(
          round(
              sum("cost_usd"),
              2
          ).alias("total_cost")
      )
      .orderBy("event_date")
)

daily_costs.write \
    .mode("overwrite") \
    .parquet(
        str(GOLD_PATH / "daily_costs")
    )

# ==================================
# GOLD DATASET 2
# FEATURE USAGE
# ==================================

feature_usage = (
    df.groupBy("feature")
      .agg(
          count("*")
          .alias("total_calls"),

          round(
              sum("cost_usd"),
              2
          )
          .alias("total_cost")
      )
      .orderBy(
          desc("total_cost")
      )
)

feature_usage.write \
    .mode("overwrite") \
    .parquet(
        str(GOLD_PATH / "feature_usage")
    )

# ==================================
# GOLD DATASET 3
# MODEL USAGE
# ==================================

model_usage = (
    df.groupBy("model")
      .agg(
          count("*")
          .alias("total_calls"),

          round(
              avg("latency"),
              2
          )
          .alias("avg_latency"),

          round(
              sum("cost_usd"),
              2
          )
          .alias("total_cost")
      )
      .orderBy(
          desc("total_cost")
      )
)

model_usage.write \
    .mode("overwrite") \
    .parquet(
        str(GOLD_PATH / "model_usage")
    )

# ==================================
# GOLD DATASET 4
# TOP USERS
# ==================================

top_users = (
    df.groupBy("user_id")
      .agg(
          round(
              sum("cost_usd"),
              2
          )
          .alias("total_cost")
      )
      .orderBy(
          desc("total_cost")
      )
      .limit(20)
)

top_users.write \
    .mode("overwrite") \
    .parquet(
        str(GOLD_PATH / "top_users")
    )

# ==================================
# DISPLAY OUTPUT
# ==================================

print("\n========== DAILY COSTS ==========")
daily_costs.show(truncate=False)

print("\n========== FEATURE USAGE ==========")
feature_usage.show(truncate=False)

print("\n========== MODEL USAGE ==========")
model_usage.show(truncate=False)

print("\n========== TOP USERS ==========")
top_users.show(truncate=False)

print("\nGold Layer Created Successfully")

spark.stop()
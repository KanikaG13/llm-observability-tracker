from pyspark.sql import SparkSession
from pyspark.sql.functions import col, when, round
from pathlib import Path
import os
os.environ["PYSPARK_PYTHON"] = "python"

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

BRONZE_PATH = str(
    BASE_DIR / "data" / "bronze" / "llm_logs.jsonl"
)

SILVER_PATH = str(
    BASE_DIR / "data" / "silver" / "llm_calls"
)

# Spark Session
spark = (
    SparkSession.builder
    .appName("BronzeToSilver")
    .getOrCreate()
)

# Read Bronze Layer
df = spark.read.json(BRONZE_PATH)

# Remove duplicates
df = df.dropDuplicates(["call_id"])

# Remove nulls
df = (
    df.filter(col("tokens_in").isNotNull())
      .filter(col("tokens_out").isNotNull())
      .filter(col("latency").isNotNull())
)

# Pricing Logic
pricing_expr = (
    when(col("model") == "gpt-4", 0.00003)
    .when(col("model") == "gpt-4o", 0.00002)
    .when(col("model") == "claude-3", 0.000025)
    .otherwise(0.000015)
)

# Cost Column
df = df.withColumn(
    "cost_usd",
    round(
        (col("tokens_in") + col("tokens_out"))
        * pricing_expr,
        4
    )
)

# Write Silver Layer
df.write.mode("overwrite").parquet(
    SILVER_PATH
)

print("✅ Silver Layer Created Successfully")
print(f"Records Processed: {df.count()}")

df.show(5, truncate=False)

spark.stop()
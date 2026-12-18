from pyspark.sql import SparkSession
from pyspark.sql.functions import *
from pathlib import Path

# ----------------------------------
# Paths
# ----------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

SILVER_PATH = str(
    BASE_DIR / "data" / "silver" / "llm_calls"
)

WAREHOUSE_PATH = (
    BASE_DIR
    / "data"
    / "gold"
    / "warehouse"
)

# ----------------------------------
# Spark
# ----------------------------------

spark = (
    SparkSession.builder
    .appName("BuildFactTable")
    .getOrCreate()
)

# ----------------------------------
# Read Silver
# ----------------------------------

silver_df = spark.read.parquet(
    SILVER_PATH
)

# ----------------------------------
# Read Dimensions
# ----------------------------------

dim_models = spark.read.parquet(
    str(
        WAREHOUSE_PATH
        / "dim_models"
    )
)

dim_features = spark.read.parquet(
    str(
        WAREHOUSE_PATH
        / "dim_features"
    )
)

# ----------------------------------
# Convert Timestamp
# ----------------------------------

silver_df = silver_df.withColumn(
    "event_date",
    to_date(
        from_unixtime(
            col("timestamp") / 1000
        )
    )
)

# ----------------------------------
# Join Model Dimension
# ----------------------------------

fact_df = silver_df.join(
    dim_models,
    silver_df.model
    == dim_models.model_name,
    "left"
)

# ----------------------------------
# Join Feature Dimension
# ----------------------------------

fact_df = fact_df.join(
    dim_features,
    fact_df.feature
    == dim_features.feature_name,
    "left"
)

# ----------------------------------
# Select Fact Columns
# ----------------------------------

fact_llm_calls = fact_df.select(
    "call_id",
    "user_id",
    "feature_id",
    "model_id",
    "tokens_in",
    "tokens_out",
    "latency",
    "cost_usd",
    "event_date"
)

# ----------------------------------
# Save Fact Table
# ----------------------------------

fact_llm_calls.write \
    .mode("overwrite") \
    .parquet(
        str(
            WAREHOUSE_PATH
            / "fact_llm_calls"
        )
    )

# ----------------------------------
# Display
# ----------------------------------

print("\n===== FACT TABLE =====")

fact_llm_calls.show(
    10,
    truncate=False
)

print(
    f"\nTotal Fact Records: {fact_llm_calls.count()}"
)

print(
    "\nFact Table Created Successfully"
)

spark.stop()
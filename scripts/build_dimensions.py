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
# Spark Session
# ----------------------------------

spark = (
    SparkSession.builder
    .appName("BuildDimensions")
    .getOrCreate()
)

# ----------------------------------
# Read Silver Layer
# ----------------------------------

df = spark.read.parquet(SILVER_PATH)

print("Silver Layer Loaded")
print(f"Records: {df.count()}")

# ==================================
# DIM MODELS
# ==================================

dim_models = (
    df.select("model")
      .distinct()
      .withColumn(
          "model_id",
          monotonically_increasing_id()
      )
)

dim_models = (
    dim_models
    .withColumn(
        "provider",
        when(
            col("model") == "gpt-4",
            "OpenAI"
        )
        .when(
            col("model") == "gpt-4o",
            "OpenAI"
        )
        .when(
            col("model") == "claude-3",
            "Anthropic"
        )
        .otherwise(
            "Google"
        )
    )
)

dim_models = (
    dim_models
    .withColumn(
        "price_per_token",
        when(
            col("model") == "gpt-4",
            0.00003
        )
        .when(
            col("model") == "gpt-4o",
            0.00002
        )
        .when(
            col("model") == "claude-3",
            0.000025
        )
        .otherwise(
            0.000015
        )
    )
)

dim_models = dim_models.select(
    "model_id",
    col("model").alias("model_name"),
    "provider",
    "price_per_token"
)

# ==================================
# DIM FEATURES
# ==================================

dim_features = (
    df.select("feature")
      .distinct()
      .withColumn(
          "feature_id",
          monotonically_increasing_id()
      )
)

dim_features = dim_features.select(
    "feature_id",
    col("feature").alias("feature_name")
)

# ==================================
# DIM USERS
# ==================================

dim_users = (
    df.select("user_id")
      .distinct()
)

dim_users = (
    dim_users
    .withColumn(
        "user_type",
        when(
            col("user_id") % 2 == 0,
            "Premium"
        )
        .otherwise(
            "Free"
        )
    )
)

dim_users = (
    dim_users
    .withColumn(
        "tenant",
        concat(
            lit("Tenant_"),
            (col("user_id") % 5)
        )
    )
)

dim_users = (
    dim_users
    .withColumn(
        "country",
        when(
            col("user_id") % 4 == 0,
            "India"
        )
        .when(
            col("user_id") % 4 == 1,
            "USA"
        )
        .when(
            col("user_id") % 4 == 2,
            "UK"
        )
        .otherwise(
            "Canada"
        )
    )
)

# ==================================
# SAVE DIMENSIONS
# ==================================

dim_models.write \
    .mode("overwrite") \
    .parquet(
        str(
            WAREHOUSE_PATH
            / "dim_models"
        )
    )

dim_features.write \
    .mode("overwrite") \
    .parquet(
        str(
            WAREHOUSE_PATH
            / "dim_features"
        )
    )

dim_users.write \
    .mode("overwrite") \
    .parquet(
        str(
            WAREHOUSE_PATH
            / "dim_users"
        )
    )

# ==================================
# DISPLAY
# ==================================

print("\n===== DIM MODELS =====")
dim_models.show()

print("\n===== DIM FEATURES =====")
dim_features.show()

print("\n===== DIM USERS =====")
dim_users.show(10)

print("\nDimensions Created Successfully")

spark.stop()
from pyspark.sql import SparkSession
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

WAREHOUSE_PATH = (
    BASE_DIR / "data" / "gold" / "warehouse"
)

EXPORT_PATH = (
    BASE_DIR / "dashboard" / "csv"
)

spark = (
    SparkSession.builder
    .appName("DashboardExport")
    .getOrCreate()
)

tables = [
    "fact_llm_calls",
    "dim_users",
    "dim_models",
    "dim_features"
]

for table in tables:

    df = spark.read.parquet(
        str(WAREHOUSE_PATH / table)
    )

    df.coalesce(1).write \
        .mode("overwrite") \
        .option("header", True) \
        .csv(
            str(EXPORT_PATH / table)
        )

    print(f"Exported {table}")

spark.stop()
from pyspark.sql import SparkSession
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

ALERT_PATH = (
    BASE_DIR
    / "data"
    / "alerts"
    / "alert_events"
)

OUTPUT_PATH = (
    BASE_DIR
    / "dashboard"
    / "alerts.csv"
)

spark = (
    SparkSession.builder
    .appName("ExportAlerts")
    .getOrCreate()
)

df = spark.read.parquet(str(ALERT_PATH))

df.toPandas().to_csv(
    OUTPUT_PATH,
    index=False
)

print("Alerts Exported")

spark.stop()
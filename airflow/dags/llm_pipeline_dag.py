import sys
from pathlib import Path
from datetime import datetime

from airflow import DAG
from airflow.providers.standard.operators.bash import BashOperator


PROJECT_ROOT = Path(__file__).resolve().parents[2]
PYTHON = sys.executable


default_args = {
    "owner": "kanika",
    "start_date": datetime(2025, 1, 1),
}


with DAG(
    dag_id="llm_observability_pipeline",
    default_args=default_args,
    schedule="@daily",
    catchup=False,
) as dag:

    generate_logs = BashOperator(
        task_id="generate_logs",
        bash_command=f'cd "{PROJECT_ROOT}" && "{PYTHON}" scripts/generate_logs.py',
    )

    bronze_to_silver = BashOperator(
        task_id="bronze_to_silver",
        bash_command=f'cd "{PROJECT_ROOT}" && "{PYTHON}" scripts/bronze_to_silver.py',
    )

    silver_to_gold = BashOperator(
        task_id="silver_to_gold",
        bash_command=f'cd "{PROJECT_ROOT}" && "{PYTHON}" scripts/silver_to_gold.py',
    )

    build_dimensions = BashOperator(
        task_id="build_dimensions",
        bash_command=f'cd "{PROJECT_ROOT}" && "{PYTHON}" scripts/build_dimensions.py',
    )

    build_fact_table = BashOperator(
        task_id="build_fact_table",
        bash_command=f'cd "{PROJECT_ROOT}" && "{PYTHON}" scripts/build_fact_table.py',
    )

    generate_alerts = BashOperator(
        task_id="generate_alerts",
        bash_command=f'cd "{PROJECT_ROOT}" && "{PYTHON}" scripts/generate_alerts.py',
    )

    (
        generate_logs
        >> bronze_to_silver
        >> silver_to_gold
        >> build_dimensions
        >> build_fact_table
        >> generate_alerts
    )

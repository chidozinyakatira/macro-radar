from datetime import datetime, timedelta

from airflow.providers.standard.operators.bash import BashOperator
from airflow.sdk import dag, task

DBT_CMD = (
    "set -e; "
    "if [ ! -x /tmp/dbt_venv/bin/dbt ]; then "
    "python -m venv /tmp/dbt_venv && /tmp/dbt_venv/bin/pip install --quiet dbt-bigquery; fi; "
    "cd /opt/airflow/project/macro_radar && "
    "/tmp/dbt_venv/bin/dbt build --profiles-dir /opt/airflow/project/airflow/dbt_profiles"
)


@dag(
    dag_id="macro_radar_pipeline",
    start_date=datetime(2026, 1, 1),
    schedule=None,
    catchup=False,
)
def macro_radar_pipeline():
    @task
    def load_raw_indicators():
        import sys

        sys.path.insert(0, "/opt/airflow/project")
        import load_worldbank

        load_worldbank.main()

    dbt_build = BashOperator(
        task_id="dbt_build",
        bash_command=DBT_CMD,
        execution_timeout=timedelta(minutes=20),
    )

    load_raw_indicators() >> dbt_build


macro_radar_pipeline()

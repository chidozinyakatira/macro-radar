FROM apache/airflow:3.3.1
RUN pip install --no-cache-dir google-cloud-bigquery pandas pyarrow requests
RUN python -m venv /home/airflow/dbt_venv && /home/airflow/dbt_venv/bin/pip install --no-cache-dir dbt-core==1.13.0b1 dbt-bigquery==1.12.5 dbt-adapters==1.25.0 dbt-common==1.39.0

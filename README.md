# Macro Radar: Zimbabwe's Inflation versus the World

A small end-to-end data pipeline that loads public macroeconomic data, models it with dbt, and shows it in a dashboard. It asks one question:

> How did Zimbabwe's inflation compare with other countries, and how often did each country lose control of it?

**Live dashboard:** https://datastudio.google.com/reporting/596fb75f-a118-4dbb-8e6e-1c7a63d4b64c

![Dashboard screenshot](Pictures/dashboard1.png)
![Dashboard screenshot](Pictures/dashboard2.png)

## What it does

1. **Ingest.** A Python script pulls four World Bank indicators (inflation, GDP growth, unemployment, real interest rate) for seven countries, 1990 to 2025, and loads them into BigQuery.
2. **Orchestrate.** An Airflow DAG runs the load, then runs `dbt build`, so one trigger refreshes the data and rebuilds and tests every model.
3. **Model.** dbt turns the raw long-format table into a clean, analysis-ready mart.
4. **Visualise.** A Looker Studio dashboard reads the mart directly.

## Architecture

```
World Bank API
      |
      v
load_worldbank.py  --->  BigQuery  raw.worldbank_indicators
      ^                        |
      |                        v
   Airflow DAG            dbt (analytics_dev)
 macro_radar_pipeline      stg_worldbank_indicators   (view)
 1. load_raw_indicators    int_country_year           (view)
 2. dbt_build              mart_inflation_comparison  (table)
                                |
                                v
                         Looker Studio dashboard
```

## Countries

Zimbabwe (the main subject), Nigeria, South Africa, United States, United Kingdom, Japan, China. The set covers high-inflation cases, a regional neighbour, advanced economies and a managed Asian economy.

## dbt models and tests

| Layer | Model | What it does |
|---|---|---|
| Staging | `stg_worldbank_indicators` | Renames indicator codes to readable names, one row per country, indicator and year |
| Intermediate | `int_country_year` | Pivots to one row per country and year, with a count of how many indicators were reported |
| Mart | `mart_inflation_comparison` | Adds inflation bands, year-on-year change, the gap versus the US, and a flag for years with missing indicators |

Six data tests run on the staging model: `not_null` on country, indicator, year and value, and `accepted_values` on country code and indicator name. `dbt build` runs models and tests together, so a failed test stops the pipeline.

Inflation bands used in the mart (my own thresholds, not an official definition): low (<5%), moderate (5-20%), high (20-100%), extreme (100%+).

## How to run it

Requirements: Python 3.11+, Docker Desktop, a Google Cloud project with BigQuery (the free sandbox is enough), and the Google Cloud CLI.

1. **Authenticate:** `gcloud auth application-default login`
2. **Set the project:** edit `PROJECT_ID` in `load_worldbank.py`, and the `project` in `macro_radar/models/staging/sources.yml` and `airflow/dbt_profiles/profiles.yml`.
3. **Run the load once by hand (optional):**
   ```
   python -m venv .venv
   .venv\Scripts\activate
   pip install requests pandas google-cloud-bigquery pyarrow
   python load_worldbank.py
   ```
4. **Run dbt locally (optional):**
   ```
   pip install dbt-bigquery
   cd macro_radar
   dbt build
   ```
5. **Run it in Airflow:**
   ```
   cd airflow
   docker build -t macro-radar-airflow .
   docker compose up airflow-init
   docker compose up -d
   ```
   Open http://localhost:8080 (login `airflow` / `airflow`), then trigger `macro_radar_pipeline`.

The Airflow setup shares your Google login with the worker container through `docker-compose.override.yml`. That path is specific to a Windows machine and is for local use only.

## Limitations

- **Zimbabwe's series is incomplete.** The World Bank does not publish its inflation before 2010, so the 2000s hyperinflation is not in this data, and the series appears to end before the latest years. The dashboard shows these as "no data" and does not fill them in.
- **Only seven countries and annual data.** This describes these countries, not a general rule. Inflation and weak growth moving together does not show one caused the other.
- **Runs only while Docker is running.** Airflow lives on a laptop here, so "scheduled" means "when it is switched on".
- **Pre-release dbt.** The environment uses dbt-core 1.13.0b1 (a beta), pinned in the `Dockerfile` because an unpinned install hung during the image build.
- **Local credentials.** The setup uses your own Google login and is not meant for shared or production use.

## Stack

Python, Apache Airflow 3.3.1 (Docker), Google BigQuery, dbt Core with the BigQuery adapter, Looker Studio.

## Project layout

```
load_worldbank.py          ingestion script
airflow/
  Dockerfile               custom image with dbt and the Python packages
  docker-compose.yaml      official Airflow compose file
  docker-compose.override.yml   shares the project and Google login with the worker
  dags/macro_radar_pipeline.py  the DAG
  dbt_profiles/profiles.yml     dbt connection used inside the container
macro_radar/               dbt project (models, tests)
```

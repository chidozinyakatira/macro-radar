# Macro Radar: Zimbabwe's inflation versus the world

How did Zimbabwe's inflation compare with six other countries from 1990 to 2025?

[Project page](https://chidozinyakatira.github.io/macro-radar/) · [Live dashboard](https://datastudio.google.com/reporting/596fb75f-a118-4dbb-8e6e-1c7a63d4b64c)

![Dashboard](Pictures/dashboard1.png)

## Key findings
- Zimbabwe's inflation peaked at 557% in 2020, the highest of the seven.
- Nigeria never had a year under 5%.
- Japan stayed under 5% every year.

## Pipeline
World Bank API → Python → BigQuery → dbt → Looker Studio,
orchestrated monthly by Airflow in Docker.

## Limitations
- The World Bank publishes no Zimbabwe inflation data before 2010,
  so the 2000s hyperinflation is not covered.
- Airflow runs on a laptop, so scheduled runs need it switched on.

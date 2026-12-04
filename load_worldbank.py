from datetime import datetime, timezone
import pandas as pd
import requests
from google.cloud import bigquery

PROJECT_ID = "durable-torus-516607-g1"
DATASET ="raw"
LOCATION ="us"
TABLE = "worldbank_indicators"
COUNTRIES = ["ZWE", "NGA", "ZAF", "USA", "GBR", "JPN", "CHN"]
INDICATORS = {"FP.CPI.TOTL.ZG": "inflation_cpi_pct",
              "NY.GDP.MKTP.KD.ZG": "gdp_growth_pct",
              "SL.UEM.TOTL.ZS": "unemployment_pct",
              "FR.INR.RINR": "real_interest_rate_pct",
              }
DATE_RANGE = "1990:2025"
BASE_URL = "https://api.worldbank.org/v2/country/{countries}/indicator/{indicator}"

def fetch_indicator(indicator_code: str) -> list[dict]:
    """Fetch every page of results for one indicator across all countries."""
    url = BASE_URL.format(countries=";".join(COUNTRIES), indicator=indicator_code)
    rows, page = [], 1
    while True:
        params = {"format": "json", "per_page": 1000, "date": DATE_RANGE, "page": page}
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        payload = response.json()

        # The API returns [metadata, data]. On a bad request the first item holds an error message.
        if len(payload) < 2 or payload[1] is None:
            raise RuntimeError(f"Unexpected response for {indicator_code}: {payload[0]}")

        metadata, data = payload
        for item in data:
            rows.append(
                {
                    "country_code": item["countryiso3code"],
                    "country_name": item["country"]["value"],
                    "indicator_code": item["indicator"]["id"],
                    "indicator_name": item["indicator"]["value"],
                    "year": int(item["date"]),
                    "value": item["value"],
                }
            )
        if page >= metadata["pages"]:
            break
        page += 1
    return rows


def main() -> None:
    all_rows = []
    for code in INDICATORS:
        print(f"Fetching {code} ...")
        all_rows.extend(fetch_indicator(code))

    df = pd.DataFrame(all_rows)
    df = df.dropna(subset=["value"])          # drop years with no published value
    df["value"] = df["value"].astype(float)
    df["loaded_at"] = datetime.now(timezone.utc)
    print(f"Fetched {len(df)} rows across {df['country_code'].nunique()} countries.")

    client = bigquery.Client(project=PROJECT_ID)

    dataset = bigquery.Dataset(f"{PROJECT_ID}.{DATASET}")
    dataset.location = LOCATION
    client.create_dataset(dataset, exists_ok=True)

    table_id = f"{PROJECT_ID}.{DATASET}.{TABLE}"
    job_config = bigquery.LoadJobConfig(write_disposition="WRITE_TRUNCATE")
    client.load_table_from_dataframe(df, table_id, job_config=job_config).result()
    print(f"Loaded {len(df)} rows into {table_id}")


if __name__ == "__main__":
    main()
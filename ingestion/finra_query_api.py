# ingestion/finra_query_api.py
import os
import time
import json
import requests
import pandas as pd
from pathlib import Path
from typing import Dict, List, Optional, Any
from utils import load_config, ensure_dirs, write_parquet
from dotenv import load_dotenv

BASE_URL = "https://api.finra.org"

# Load .env from the ingestion folder to ensure FINRA_ACCESS_TOKEN is available
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"), override=True)

# ---- Helper: one request with retries/paging --------------------------------
def _request_dataset(
    group: str,
    dataset: str,
    access_token: str,
    limit: int = 5000,
    offset: int = 0,
    fields: Optional[List[str]] = None,
    sort: Optional[str] = None,
    filters: Optional[Dict[str, Any]] = None,
    version: Optional[str] = None,
) -> List[dict]:
    """
    GET /data/group/{group}/name/{dataset}
    Query params supported by FINRA Query API: limit, offset, fields, sort, filter (JSON)
    Docs show this structure and base URL https://api.finra.org. 
    """
    url = f"{BASE_URL}/data/group/{group}/name/{dataset}"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Accept": "application/json",
    }
    params: Dict[str, Any] = {"limit": limit, "offset": offset}
    if fields:
        params["fields"] = ",".join(fields)
    if sort:
        params["sort"] = sort
    if filters:
        # FINRA expects filter as JSON string
        params["filter"] = json.dumps(filters)
    if version:
        headers["Data-API-Version"] = version

    r = requests.get(url, headers=headers, params=params, timeout=60)
    if r.status_code == 401:
        raise RuntimeError("401 Unauthorized. Is your FINRA access token valid?")
    r.raise_for_status()
    data = r.json()
    # Some datasets return a list; others may return an object. Normalize to list.
    if isinstance(data, dict) and "data" in data:
        return data["data"]
    return data if isinstance(data, list) else []

def fetch_all(
    group: str,
    dataset: str,
    access_token: str,
    fields: Optional[List[str]] = None,
    sort: Optional[str] = None,
    filters: Optional[Dict[str, Any]] = None,
    version: Optional[str] = None,
    page_limit: int = 5000,
    max_pages: int = 200,
    sleep_sec: float = 0.4,
) -> pd.DataFrame:
    """
    Paginates with limit/offset. Respects platform usage guidance.
    """
    frames = []
    offset = 0
    for _ in range(max_pages):
        chunk = _request_dataset(
            group=group, dataset=dataset, access_token=access_token,
            limit=page_limit, offset=offset, fields=fields, sort=sort,
            filters=filters, version=version
        )
        if not chunk:
            break
        frames.append(pd.json_normalize(chunk))
        if len(chunk) < page_limit:
            break
        offset += page_limit
        time.sleep(sleep_sec)
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()

def query_finra(endpoint: str, params: dict = None):
    token = get_finra_access_token()
    headers = {"Authorization": f"Bearer {token}"}
    url = f"https://api.finra.org/{endpoint}"

    response = requests.get(url, headers=headers, params=params)
    if response.status_code != 200:
        raise RuntimeError(f"Failed to get FINRA access token: {response.text}\n"
                           f"Check your token, base URL, endpoint, and request parameters.")
    return response.json()

# ---- Predefined pulls you can enable/disable --------------------------------
FIXED_INCOME_PULLS = [
    # Corporate & Agency aggregates (capped volume)
    {
        "group": "fixedIncomeMarket",
        "dataset": "corporatesAndAgenciesCappedVolume",  # market-level aggregates
        "name": "finra_corp_agency_capped_volume",
        "fields": None,          # select all
        "sort": "-tradeDate",    # latest first (minus = desc)
        "filters": None,         # e.g., {"tradeDate": {"$gte": "2025-01-01"}}
        "version": None
    },
    # Corporate market breadth
    {
        "group": "fixedIncomeMarket",
        "dataset": "corporateMarketBreadth",
        "name": "finra_corporate_market_breadth",
        "fields": None,
        "sort": "-tradeDate",
        "filters": None,
        "version": None
    },
    # Corporate market sentiment
    {
        "group": "fixedIncomeMarket",
        "dataset": "corporateMarketSentiment",
        "name": "finra_corporate_market_sentiment",
        "fields": None,
        "sort": "-tradeDate",
        "filters": None,
        "version": None
    },
    # Treasury aggregates (FINRA also publishes these via Query API)
    {
        "group": "fixedIncomeMarket",
        "dataset": "treasuryDailyAggregates",
        "name": "finra_treasury_daily_aggregates",
        "fields": None,
        "sort": "-asOfDate",
        "filters": None,
        "version": None
    },
]

def run():
    cfg = load_config()
    out_dir = cfg["paths"]["out_dir"]
    ensure_dirs(out_dir)

    # Expect your runtime to export this token (Bearer)
    access_token = os.environ.get("FINRA_ACCESS_TOKEN")
    if not access_token:
        raise RuntimeError("Set FINRA_ACCESS_TOKEN env var to a valid Bearer access token.")

    for job in FIXED_INCOME_PULLS:
        print(f"> Pulling {job['group']}/{job['dataset']}")
        df = fetch_all(
            group=job["group"],
            dataset=job["dataset"],
            access_token=access_token,
            fields=job["fields"],
            sort=job["sort"],
            
            filters=job["filters"],
            version=job["version"],
        )
        if df.empty:
            print(f"[WARN] No rows for {job['dataset']}")
            continue
        path = write_parquet(df, out_dir, job["name"])
        print(f"Wrote {path} rows={len(df)}")

if __name__ == "__main__":
    run()

import os, requests, pandas as pd
from utils import load_config, ensure_dirs, write_parquet

FRED_BASE = "https://api.stlouisfed.org/fred/series/observations"

def fetch_series(series_id: str, api_key: str) -> pd.DataFrame:
    params = {"series_id": series_id, "api_key": api_key, "file_type": "json", "observation_start": "1990-01-01"}
    r = requests.get(FRED_BASE, params=params, timeout=30)
    r.raise_for_status()
    obs = r.json().get("observations", [])
    df = pd.DataFrame(obs)
    if df.empty:
        return df
    df = df.rename(columns={"date":"date", "value":"value"})
    df["date"] = pd.to_datetime(df["date"])
    # some series have "." for missing values
    df = df[df["value"] != "."].copy()
    df["value"] = df["value"].astype(float)
    return df[["date","value"]]

def run():
    cfg = load_config()
    api_key_env = cfg["fred"]["api_key_env"]
    api_key = os.getenv(api_key_env, "")
    if not api_key:
        raise RuntimeError(f"Missing FRED API key in env var {api_key_env}")

    out_dir = cfg["paths"]["out_dir"]
    ensure_dirs(out_dir)
    frames = []
    for item in cfg["fred"]["series"]:
        sid, name = item["id"], item["name"]
        df = fetch_series(sid, api_key)
        if df.empty:
            print(f"[WARN] No data for {sid}")
            continue
        df["series_id"] = sid
        df["series_name"] = name
        frames.append(df)

    if not frames:
        print("No FRED data fetched.")
        return
    all_df = pd.concat(frames, ignore_index=True)
    path = write_parquet(all_df, out_dir, "fred_timeseries")
    print(f"Wrote {path} rows={len(all_df)}")

if __name__ == "__main__":
    run()

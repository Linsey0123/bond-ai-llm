import io, requests, pandas as pd, numpy as np
from datetime import datetime
from utils import load_config, ensure_dirs, write_parquet, standardize_columns

def run():
    cfg = load_config()
    url = cfg["treasury"]["url"]
    raw_dir = cfg["paths"]["raw_dir"]
    out_dir = cfg["paths"]["out_dir"]

    ensure_dirs(raw_dir, out_dir)
    r = requests.get(url, timeout=30)
    r.raise_for_status()

    df = pd.read_csv(io.StringIO(r.text))
    df = standardize_columns(df)

    # Expected columns like: date, 1_yr, 2_yr, ... or 1_yr=1 mo depending on Treasury’s header.
    # Normalize typical Treasury headers (e.g., '1 Mo', '2 Yr', '10 Yr', …)
    # Identify tenor columns (everything except 'date')
    tenor_cols = [c for c in df.columns if c != "date"]
    # Clean dates
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date"])

    # Melt wide → long
    long = df.melt(id_vars=["date"], value_vars=tenor_cols, var_name="tenor_raw", value_name="yield_pct")
    # Normalize tenor labels to e.g. 1MO, 2Y, 10Y
    map_clean = {
        "1 mo":"1MO","2 mo":"2MO","3 mo":"3MO","4 mo":"4MO","6 mo":"6MO","1 yr":"1Y",
        "2 yr":"2Y","3 yr":"3Y","5 yr":"5Y","7 yr":"7Y","10 yr":"10Y","20 yr":"20Y","30 yr":"30Y"
    }
    long["tenor"] = (
        long["tenor_raw"]
        .str.replace("_"," ")
        .str.replace("yr","yr", regex=False)
        .str.strip()
        .str.lower()
        .map(map_clean)
        .fillna(long["tenor_raw"].str.upper().str.replace(" ",""))
    )
    long = long.dropna(subset=["yield_pct"])
    long["yield_pct"] = long["yield_pct"].astype(float)

    path = write_parquet(long, out_dir, "treasury_yield_curve_daily")
    print(f"Wrote {path} rows={len(long)}")

if __name__ == "__main__":
    run()

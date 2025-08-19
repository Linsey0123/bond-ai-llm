import pandas as pd
from pathlib import Path
from utils import load_config, ensure_dirs, write_parquet, standardize_columns

def run():
    cfg = load_config()
    raw_dir = Path(cfg["sifma"]["manual_drop_dir"])
    out_dir = cfg["paths"]["out_dir"]
    ensure_dirs(raw_dir, out_dir)

    frames = []
    for p in raw_dir.glob("**/*"):
        if not p.is_file(): 
            continue
        try:
            if p.suffix.lower() in [".xlsx", ".xls"]:
                df = pd.read_excel(p, sheet_name=0)
            elif p.suffix.lower() in [".csv", ".txt"]:
                df = pd.read_csv(p)
            else:
                continue
            df = standardize_columns(df)
            df["source_file"] = p.name
            frames.append(df)
            print(f"Loaded SIFMA {p.name} rows={len(df)}")
        except Exception as e:
            print(f"[WARN] SIFMA {p.name}: {e}")

    if not frames:
        print("No SIFMA files found. Drop XLSX/CSV into data_raw/sifma.")
        return

    all_df = pd.concat(frames, ignore_index=True).drop_duplicates()
    # try common date col names and standardize
    for cand in ["date","month","period","asof","as_of","year_month"]:
        if cand in all_df.columns:
            all_df["period"] = pd.to_datetime(all_df[cand], errors="coerce")
            break
    path = write_parquet(all_df, out_dir, "sifma_aggregates")
    print(f"Wrote {path} rows={len(all_df)}")

if __name__ == "__main__":
    run()

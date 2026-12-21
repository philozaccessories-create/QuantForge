from pathlib import Path
import json
import pandas as pd

ROOT = Path.home() / "QuantForge"
RUN = "20261221_101430"

folder = ROOT / "data/features/structure_hierarchy_v02" / RUN
report_path = ROOT / "reports/market_behaviour" / f"structure_hierarchy_v02_{RUN}.json"

print("\nSTRUCTURE HIERARCHY V0.2 AUDIT")
print("=" * 55)

files = list(folder.glob("*.parquet"))

if not files:
    raise SystemExit(f"No Parquet files found in {folder}")

for path in files:
    df = pd.read_parquet(path)

    print(f"\n{path.name}")
    print("Rows:", len(df))
    print("Columns:", len(df.columns))

    for col in df.columns:
        if "intermediate_term" in col or "short_term" in col:
            print(f"  {col}: {int(df[col].fillna(False).astype(bool).sum())}")

    # Check duplicate timestamps.
    if "timestamp_utc" in df.columns:
        duplicates = int(df["timestamp_utc"].duplicated().sum())
        print("Duplicate timestamps:", duplicates)

    # Check availability timestamps.
    for col in ["available_at_utc", "timestamp_utc"]:
        if col in df.columns:
            print(f"{col} dtype:", df[col].dtype)

if report_path.exists():
    print("\nBUILD REPORT")
    print(json.dumps(json.loads(report_path.read_text()), indent=2)[:10000])
else:
    print("\nBuild report not found:", report_path)

print("\nAUDIT INSPECTION COMPLETE")

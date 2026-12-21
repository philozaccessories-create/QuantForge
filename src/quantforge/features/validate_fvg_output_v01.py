from pathlib import Path
import pandas as pd

ROOT = Path.home() / "QuantForge"
RUN = ROOT / "data/features/fvg_poi_v01/20261221_112736"

files = list(RUN.rglob("*.parquet"))

if not files:
    raise SystemExit(f"No Parquet files found under {RUN}")

frames = []
failed = []

for path in files:
    try:
        df = pd.read_parquet(path)
        if not df.empty:
            frames.append(df)
    except Exception as exc:
        failed.append((str(path), str(exc)))

if not frames:
    raise SystemExit("No readable FVG records found.")

df = pd.concat(frames, ignore_index=True)

print("\n========== FVG OUTPUT VALIDATION ==========")
print(f"Parquet files: {len(files)}")
print(f"Readable files: {len(frames)}")
print(f"Unreadable files: {len(failed)}")
print(f"Total records: {len(df):,}")

required = [
    "fvg_id", "symbol", "timeframe", "direction",
    "formation_candle_time_utc", "available_at_utc",
    "lower_price", "upper_price", "gap_size"
]

missing = [c for c in required if c not in df.columns]
if missing:
    raise SystemExit(f"Missing required columns: {missing}")

print("\n--- Counts by direction ---")
print(df["direction"].value_counts(dropna=False).to_string())

print("\n--- Counts by timeframe ---")
print(df.groupby("timeframe").size().sort_index().to_string())

print("\n--- Counts by instrument ---")
print(df.groupby("symbol").size().sort_index().to_string())

print("\n--- Instrument / timeframe / direction ---")
print(
    df.groupby(["symbol", "timeframe", "direction"])
      .size()
      .to_string()
)

print("\n--- Integrity checks ---")

gap = pd.to_numeric(df["gap_size"], errors="coerce")
lower = pd.to_numeric(df["lower_price"], errors="coerce")
upper = pd.to_numeric(df["upper_price"], errors="coerce")

formation = pd.to_datetime(
    df["formation_candle_time_utc"], utc=True, errors="coerce"
)
available = pd.to_datetime(
    df["available_at_utc"], utc=True, errors="coerce"
)

checks = {
    "Non-positive gap sizes": int((gap <= 0).sum()),
    "Invalid gap sizes": int(gap.isna().sum()),
    "Upper price not above lower price": int((upper <= lower).sum()),
    "Missing formation timestamps": int(formation.isna().sum()),
    "Missing availability timestamps": int(available.isna().sum()),
    "Availability not after formation timestamp": int(
        (available <= formation).sum()
    ),
    "Duplicate FVG IDs": int(df["fvg_id"].duplicated().sum()),
    "Missing source files": int(df["source_file"].isna().sum())
    if "source_file" in df.columns else -1,
}

for name, count in checks.items():
    print(f"{name}: {count:,}")

print("\n--- Gap-size distribution ---")
print(gap.describe(percentiles=[0.01, 0.25, 0.50, 0.75, 0.99]).to_string())

print("\n--- Failures ---")
for item in failed[:10]:
    print(item)

print("\nValidation complete.")

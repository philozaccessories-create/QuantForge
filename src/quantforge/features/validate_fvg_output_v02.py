from pathlib import Path
import json
import pandas as pd
import numpy as np
from datetime import datetime, timezone

ROOT = Path.home() / "QuantForge"
OUTPUT = ROOT / "data/features/fvg_poi_v02/20261221_114810"
REPORT_DIR = ROOT / "reports/market_behaviour"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

REQUIRED = {
    "fvg_id", "symbol", "timeframe", "direction", "fvg_type",
    "first_candle_time_utc", "middle_candle_time_utc",
    "formation_candle_time_utc", "available_at_utc",
    "lower_price", "upper_price", "consequent_encroachment",
    "gap_size", "source_file", "poi_class",
    "lifecycle_status", "ce_status",
    "invalidation_status", "inversion_status"
}

report = {
    "engine": "FVG_POI_ENGINE",
    "version": "v0.2",
    "output_directory": str(OUTPUT),
    "validation_time_utc": datetime.now(timezone.utc).isoformat(),
    "expected_files": 144,
    "actual_files": 0,
    "readable_files": 0,
    "total_records": 0,
    "direction_counts": {},
    "fvg_type_counts": {},
    "checks": {},
    "errors": [],
    "warnings": []
}

def fail(message):
    report["errors"].append(message)

files = sorted(OUTPUT.rglob("*.parquet"))
report["actual_files"] = len(files)

if len(files) != report["expected_files"]:
    fail(f"Expected 144 parquet files; found {len(files)}")

all_ids = set()
direction_counts = {}
type_counts = {}

totals = {
    "invalid_bounds": 0,
    "invalid_midpoints": 0,
    "invalid_gap_sizes": 0,
    "invalid_timestamps": 0,
    "invalid_classifications": 0,
    "missing_source_files": 0,
    "invalid_lifecycle_defaults": 0,
}

for file in files:
    try:
        df = pd.read_parquet(file)
        report["readable_files"] += 1
    except Exception as exc:
        fail(f"Cannot read {file}: {exc}")
        continue

    missing = REQUIRED - set(df.columns)
    if missing:
        fail(f"{file}: missing columns {sorted(missing)}")
        continue

    report["total_records"] += len(df)

    for column in ("direction", "fvg_type"):
        counts = df[column].value_counts(dropna=False).to_dict()
        target = direction_counts if column == "direction" else type_counts
        for key, value in counts.items():
            key = str(key)
            target[key] = target.get(key, 0) + int(value)

    # IDs must be unique across the entire output collection.
    if df["fvg_id"].duplicated().any():
        fail(f"{file}: duplicate FVG IDs within file")

    for value in df["fvg_id"].dropna():
        if value in all_ids:
            fail(f"Duplicate FVG ID across files: {value}")
        all_ids.add(value)

    # Price boundaries and gap size.
    lower = pd.to_numeric(df["lower_price"], errors="coerce")
    upper = pd.to_numeric(df["upper_price"], errors="coerce")
    ce = pd.to_numeric(df["consequent_encroachment"], errors="coerce")
    gap = pd.to_numeric(df["gap_size"], errors="coerce")

    bad_bounds = (
        lower.isna() | upper.isna() | (lower >= upper)
    )
    totals["invalid_bounds"] += int(bad_bounds.sum())

    expected_ce = (lower + upper) / 2
    bad_ce = (
        ce.isna()
        | ~np.isclose(ce, expected_ce, rtol=1e-9, atol=1e-10)
    )
    totals["invalid_midpoints"] += int(bad_ce.sum())

    bad_gap = (
        gap.isna()
        | ~np.isclose(gap, upper - lower, rtol=1e-9, atol=1e-10)
        | (gap <= 0)
    )
    totals["invalid_gap_sizes"] += int(bad_gap.sum())

    # Direction must agree with BISI/SIBI classification.
    expected_types = {
        "bullish": "BISI",
        "bearish": "SIBI"
    }
    bad_class = (
        ~df["direction"].isin(expected_types)
        | (df["fvg_type"] != df["direction"].map(expected_types))
    )
    totals["invalid_classifications"] += int(bad_class.sum())

    # Formation and availability timestamps.
    first = pd.to_datetime(df["first_candle_time_utc"], utc=True, errors="coerce")
    middle = pd.to_datetime(df["middle_candle_time_utc"], utc=True, errors="coerce")
    formation = pd.to_datetime(df["formation_candle_time_utc"], utc=True, errors="coerce")
    available = pd.to_datetime(df["available_at_utc"], utc=True, errors="coerce")

    bad_time = (
        first.isna() | middle.isna() | formation.isna() | available.isna()
        | (first >= middle)
        | (middle >= formation)
        | (available != formation)
    )
    totals["invalid_timestamps"] += int(bad_time.sum())

    # Source provenance must point to an existing file.
    for source in df["source_file"].dropna().unique():
        if not Path(str(source)).is_file():
            totals["missing_source_files"] += 1
            report["warnings"].append(
                f"Source file not found: {source}"
            )

    # v0.2 is formation-only; lifecycle must remain unevaluated.
    expected_defaults = {
        "lifecycle_status": "formation_detected",
        "ce_status": "not_evaluated",
        "invalidation_status": "not_evaluated",
        "inversion_status": "not_evaluated"
    }
    for column, expected in expected_defaults.items():
        totals["invalid_lifecycle_defaults"] += int(
            (df[column] != expected).sum()
        )

report["direction_counts"] = direction_counts
report["fvg_type_counts"] = type_counts
report["checks"] = totals

for name, count in totals.items():
    if count:
        fail(f"{name}: {count} failed records/references")

report["checks"]["unique_fvg_ids"] = len(all_ids)

report["status"] = "PASSED" if not report["errors"] else "FAILED"

stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
report_path = REPORT_DIR / f"fvg_validation_v02_{stamp}.json"

with open(report_path, "w") as f:
    json.dump(report, f, indent=2, default=str)

print("\n=== FVG VALIDATION v0.2 ===")
print("Expected files:", report["expected_files"])
print("Actual files:", report["actual_files"])
print("Readable files:", report["readable_files"])
print("Total FVG records:", report["total_records"])
print("Directions:", direction_counts)
print("FVG types:", type_counts)
print("\nCHECKS:")
for name, count in totals.items():
    print(f"{name}: {count}")

print("\nSTATUS:", report["status"])
print("Report:", report_path)

if report["errors"]:
    print("\nERRORS:")
    for error in report["errors"][:30]:
        print("-", error)
    raise SystemExit(1)

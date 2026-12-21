from pathlib import Path
import pandas as pd

ROOT = Path.home() / "QuantForge"
INPUT = ROOT / "data/features/multi_timeframe_structure_v03/20261221_105144"

EXPECTED = {
    "M1": 60,
    "M5": 300,
    "M15": 900,
    "H1": 3600,
    "H4": 14400,
    "D1": 86400,
    "W1": 604800,
    "MN1": None,
}

results = []

for path in sorted(INPUT.glob("*/timeframes/*_structure_v02.parquet")):
    parts = path.stem.split("_")
    symbol, timeframe = parts[0], parts[1]

    df = pd.read_parquet(path)

    if "available_at_utc" not in df.columns:
        continue

    times = pd.to_datetime(
        df["available_at_utc"], utc=True, errors="coerce"
    ).dropna()

    diffs = times.diff().dt.total_seconds().dropna()

    if diffs.empty:
        continue

    expected = EXPECTED[timeframe]

    if expected:
        # Exact consecutive intervals.
        consecutive = int((diffs == expected).sum())
        larger = int((diffs > expected).sum())
        smaller = int((diffs < expected).sum())

        # Gaps exceeding 3 normal candle intervals.
        severe = int((diffs > expected * 3).sum())

        largest = float(diffs.max())
    else:
        consecutive = larger = smaller = severe = None
        largest = float(diffs.max())

    results.append({
        "symbol": symbol,
        "timeframe": timeframe,
        "rows": len(times),
        "consecutive_intervals": consecutive,
        "longer_intervals": larger,
        "shorter_intervals": smaller,
        "severe_gaps": severe,
        "largest_gap_seconds": largest,
    })

out = pd.DataFrame(results)

print("\n========== CANDLE CONTINUITY AUDIT ==========")
print(out.to_string(index=False))

print("\n========== SEVERE GAP SUMMARY ==========")
if "severe_gaps" in out.columns:
    print(
        out.groupby("timeframe")["severe_gaps"]
        .sum(min_count=1)
        .to_string()
    )

report = ROOT / "reports/market_behaviour/fvg_candle_continuity_v01.csv"
report.parent.mkdir(parents=True, exist_ok=True)
out.to_csv(report, index=False)

print(f"\nReport saved: {report}")

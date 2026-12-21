from pathlib import Path
import pandas as pd

ROOT = Path.home() / "QuantForge"
DATA = ROOT / "data/features/multi_timeframe_structure_v03/20261221_105144"
REPORT = ROOT / "reports/market_behaviour"
REPORT.mkdir(parents=True, exist_ok=True)

TARGET_SYMBOLS = {"GBPUSD", "USDCHF", "USDJPY"}
GAP_THRESHOLD = pd.Timedelta(days=7)

records = []

print("\n========== MAJOR CANDLE GAP INVESTIGATION ==========")

files = sorted(DATA.rglob("*_structure_v02.parquet"))

for path in files:
    parts = path.stem.split("_")
    if len(parts) < 3:
        continue

    symbol, timeframe = parts[0], parts[1]

    if symbol not in TARGET_SYMBOLS:
        continue

    df = pd.read_parquet(path)

    if "available_at_utc" not in df.columns:
        print(f"\nMISSING TIMESTAMP: {path}")
        continue

    times = pd.to_datetime(
        df["available_at_utc"], utc=True, errors="coerce"
    )

    if times.isna().any():
        print(f"\nINVALID TIMESTAMPS: {symbol} {timeframe}: "
              f"{times.isna().sum()}")
        continue

    gaps = times.diff()

    major_indices = gaps[gaps > GAP_THRESHOLD].index

    for idx in major_indices:
        pos = df.index.get_loc(idx)

        if not isinstance(pos, int) or pos == 0:
            continue

        previous = df.iloc[pos - 1]
        current = df.iloc[pos]
        gap = gaps.loc[idx]

        record = {
            "symbol": symbol,
            "timeframe": timeframe,
            "previous_row": pos - 1,
            "current_row": pos,
            "previous_timestamp": times.iloc[pos - 1],
            "current_timestamp": times.iloc[pos],
            "gap_days": gap.total_seconds() / 86400,
            "previous_close": previous.get("close"),
            "current_open": current.get("open"),
            "current_high": current.get("high"),
            "current_low": current.get("low"),
            "file": str(path),
        }
        records.append(record)

        print(f"\n{symbol} {timeframe}")
        print(f"  Previous row: {pos - 1}")
        print(f"  Previous time: {times.iloc[pos - 1]}")
        print(f"  Current row:  {pos}")
        print(f"  Current time: {times.iloc[pos]}")
        print(f"  Gap: {gap}")
        print(f"  Previous close: {record['previous_close']}")
        print(f"  Current OHLC: "
              f"{record['current_open']} / "
              f"{record['current_high']} / "
              f"{record['current_low']}")

        if pos >= 2:
            print("  Earlier timestamps:",
                  list(times.iloc[max(0, pos-3):pos]))

        print("  Following timestamps:",
              list(times.iloc[pos:min(len(times), pos+3)]))

if records:
    output = REPORT / "major_candle_gaps_v01.csv"
    pd.DataFrame(records).to_csv(output, index=False)
    print(f"\nDetailed report saved: {output}")
else:
    print("\nNo gaps exceeding seven days found.")

print("\n========== INVESTIGATION COMPLETE ==========")

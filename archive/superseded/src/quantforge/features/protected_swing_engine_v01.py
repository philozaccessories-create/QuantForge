from pathlib import Path
from datetime import datetime, timezone
import json
import numpy as np
import pandas as pd

ROOT = Path.home() / "QuantForge"
INPUT = ROOT / "data/features/structure_primitives_v01"
OUTPUT = ROOT / "data/features/protected_swings_v01"
REPORTS = ROOT / "reports/market_behaviour"

VERSION = "protected_swing_v0.1"

SOURCE_IDS = [
    "id:D-mBjrbN8HoAAAAAAAAARQ",  # Protected Swings
    "id:D-mBjrbN8HoAAAAAAAAAPA",  # Stop Loss Mastery
    "id:D-mBjrbN8HoAAAAAAAAAVA",  # CISD Confirms Swing Points
]

OUTPUT.mkdir(parents=True, exist_ok=True)
REPORTS.mkdir(parents=True, exist_ok=True)

def process(df):
    df = df.copy()

    required = [
        "timestamp_utc", "open", "high", "low", "close",
        "swing_low_confirmed", "swing_high_confirmed",
        "swing_low_price", "swing_high_price",
        "bearish_cisd", "bullish_cisd",
        "bearish_cisd_sequence_length",
        "bullish_cisd_sequence_length",
        "bearish_cisd_reference_open",
        "bullish_cisd_reference_open",
    ]

    missing = set(required) - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")

    if not df["timestamp_utc"].is_monotonic_increasing:
        raise ValueError("Input is not chronological.")

    if df["timestamp_utc"].duplicated().any():
        raise ValueError("Duplicate timestamps detected.")

    n = len(df)

    # Event-level outputs
    df["protected_low_candidate"] = False
    df["protected_high_candidate"] = False
    df["protected_low_price"] = np.nan
    df["protected_high_price"] = np.nan
    df["protected_low_pivot_timestamp"] = pd.Series(pd.NaT, index=df.index, dtype="datetime64[ns, UTC]")
    df["protected_high_pivot_timestamp"] = pd.Series(pd.NaT, index=df.index, dtype="datetime64[ns, UTC]")
    df["protected_low_sweep_reference"] = np.nan
    df["protected_high_sweep_reference"] = np.nan
    df["protected_low_confirmation_timestamp"] = pd.Series(pd.NaT, index=df.index, dtype="datetime64[ns, UTC]")
    df["protected_high_confirmation_timestamp"] = pd.Series(pd.NaT, index=df.index, dtype="datetime64[ns, UTC]")

    lows = df["low"].to_numpy(dtype=float)
    highs = df["high"].to_numpy(dtype=float)
    times = df["timestamp_utc"].to_numpy()

    bull_cisd = df["bullish_cisd"].fillna(False).to_numpy()
    bear_cisd = df["bearish_cisd"].fillna(False).to_numpy()

    bull_len = df["bullish_cisd_sequence_length"].fillna(0).to_numpy(dtype=int)
    bear_len = df["bearish_cisd_sequence_length"].fillna(0).to_numpy(dtype=int)

    swing_lows = df["swing_low_price"].to_numpy(dtype=float)
    swing_highs = df["swing_high_price"].to_numpy(dtype=float)

    # Track the latest confirmed structural swing available
    # BEFORE each candle. No future pivot information is used.
    previous_low = np.full(n, np.nan)
    previous_high = np.full(n, np.nan)

    last_low = np.nan
    last_high = np.nan

    for i in range(n):
        previous_low[i] = last_low
        previous_high[i] = last_high

        if not np.isnan(swing_lows[i]):
            last_low = swing_lows[i]

        if not np.isnan(swing_highs[i]):
            last_high = swing_highs[i]

    # Identify sweep + CISD combinations.
    for i in range(n):
        # BULLISH PROTECTED LOW
        if bull_cisd[i] and bull_len[i] > 0:
            start = i - bull_len[i]

            if start >= 0 and not np.isnan(previous_low[start]):
                sequence_low = np.min(lows[start:i])

                # Price must sweep below the previous confirmed low.
                if sequence_low < previous_low[start]:
                    pivot_index = start + int(
                        np.argmin(lows[start:i])
                    )

                    df.at[i, "protected_low_candidate"] = True
                    df.at[i, "protected_low_price"] = sequence_low
                    df.at[i, "protected_low_pivot_timestamp"] = times[pivot_index]
                    df.at[i, "protected_low_sweep_reference"] = previous_low[start]
                    df.at[i, "protected_low_confirmation_timestamp"] = times[i]

        # BEARISH PROTECTED HIGH
        if bear_cisd[i] and bear_len[i] > 0:
            start = i - bear_len[i]

            if start >= 0 and not np.isnan(previous_high[start]):
                sequence_high = np.max(highs[start:i])

                # Price must sweep above the previous confirmed high.
                if sequence_high > previous_high[start]:
                    pivot_index = start + int(
                        np.argmax(highs[start:i])
                    )

                    df.at[i, "protected_high_candidate"] = True
                    df.at[i, "protected_high_price"] = sequence_high
                    df.at[i, "protected_high_pivot_timestamp"] = times[pivot_index]
                    df.at[i, "protected_high_sweep_reference"] = previous_high[start]
                    df.at[i, "protected_high_confirmation_timestamp"] = times[i]

    # Track active protected levels and subsequent invalidations.
    df["active_protected_low"] = np.nan
    df["active_protected_high"] = np.nan
    df["protected_low_invalidated"] = False
    df["protected_high_invalidated"] = False

    active_low = np.nan
    active_high = np.nan

    low_active = False
    high_active = False

    for i in range(n):
        if df.at[i, "protected_low_candidate"]:
            active_low = df.at[i, "protected_low_price"]
            low_active = True

        if df.at[i, "protected_high_candidate"]:
            active_high = df.at[i, "protected_high_price"]
            high_active = True

        # A later price breach invalidates the active level.
        if low_active and lows[i] < active_low:
            if not df.at[i, "protected_low_candidate"]:
                df.at[i, "protected_low_invalidated"] = True
            low_active = False

        if high_active and highs[i] > active_high:
            if not df.at[i, "protected_high_candidate"]:
                df.at[i, "protected_high_invalidated"] = True
            high_active = False

        if low_active:
            df.at[i, "active_protected_low"] = active_low

        if high_active:
            df.at[i, "active_protected_high"] = active_high

    df["protected_swing_version"] = VERSION
    df["protected_swing_source_ids"] = json.dumps(SOURCE_IDS)

    return df


def main():
    files = sorted(INPUT.rglob("*_structure_v01.parquet"))

    if not files:
        raise FileNotFoundError(f"No structure files found in {INPUT}")

    run_id = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    run_output = OUTPUT / run_id
    run_output.mkdir(parents=True, exist_ok=True)

    report = {
        "version": VERSION,
        "run_id": run_id,
        "source_documents": SOURCE_IDS,
        "datasets": []
    }

    for file in files:
        try:
            df = pd.read_parquet(file)
            result = process(df)

            symbol = str(result["symbol"].iloc[0])
            destination = run_output / f"{symbol}_protected_swings_v01.parquet"

            result.to_parquet(destination, index=False)

            stats = {
                "symbol": symbol,
                "rows": len(result),
                "bullish_protected_swing_candidates": int(
                    result["protected_low_candidate"].sum()
                ),
                "bearish_protected_swing_candidates": int(
                    result["protected_high_candidate"].sum()
                ),
                "bullish_invalidations": int(
                    result["protected_low_invalidated"].sum()
                ),
                "bearish_invalidations": int(
                    result["protected_high_invalidated"].sum()
                ),
                "output": str(destination),
                "status": "success"
            }

            report["datasets"].append(stats)

            print(
                f"{symbol}: "
                f"Bullish {stats['bullish_protected_swing_candidates']:,} | "
                f"Bearish {stats['bearish_protected_swing_candidates']:,} | "
                f"Invalidations "
                f"{stats['bullish_invalidations'] + stats['bearish_invalidations']:,}"
            )

        except Exception as e:
            report["datasets"].append({
                "file": str(file),
                "status": "failed",
                "error": str(e)
            })
            print(f"FAILED: {file.name}: {e}")

    report_path = REPORTS / f"protected_swings_v01_{run_id}.json"
    report_path.write_text(json.dumps(report, indent=2, default=str))

    print("\nPROTECTED SWING ENGINE COMPLETE")
    print("Report:", report_path)
    print("Output:", run_output)
    print("Original datasets were not modified.")


if __name__ == "__main__":
    main()

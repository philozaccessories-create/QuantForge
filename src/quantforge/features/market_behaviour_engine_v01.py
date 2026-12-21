from pathlib import Path
from datetime import datetime
import json
import pandas as pd
import numpy as np

ROOT = Path.home() / "QuantForge"
DATA = ROOT / "data" / "canonical"
OUTPUT = ROOT / "data" / "features" / "market_behaviour_v01"
REPORTS = ROOT / "reports" / "market_behaviour"

OUTPUT.mkdir(parents=True, exist_ok=True)
REPORTS.mkdir(parents=True, exist_ok=True)

# Initial research parameters. These are tunable hypotheses,
# not proven market laws.
WINDOW = 20
ATR_WINDOW = 14
BASELINE_WINDOW = 100
COMPRESSION_THRESHOLD = 6.0
EXPANSION_THRESHOLD = 1.5

SOURCES = [
    DATA / "AUDJPY" / "PARQUET_AUDJPY_054_20261221_041519.parquet",
    DATA / "EURAUD" / "PARQUET_EURAUD_056_20261221_041519.parquet",
    DATA / "EURCAD" / "PARQUET_EURCAD_057_20261221_041519.parquet",
]

def calculate_behaviour(df):
    df = df.copy()

    df["timestamp_utc"] = pd.to_datetime(
        df["timestamp_utc"], utc=True, errors="coerce"
    )
    df = df.dropna(subset=["timestamp_utc"])
    df = df.sort_values("timestamp_utc").reset_index(drop=True)

    for col in ["open", "high", "low", "close"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Basic candle measurements
    previous_close = df["close"].shift(1)

    df["true_range"] = pd.concat([
        df["high"] - df["low"],
        (df["high"] - previous_close).abs(),
        (df["low"] - previous_close).abs()
    ], axis=1).max(axis=1)

    df["atr"] = df["true_range"].rolling(
        ATR_WINDOW, min_periods=ATR_WINDOW
    ).mean()

    df["atr_baseline"] = df["atr"].rolling(
        BASELINE_WINDOW, min_periods=BASELINE_WINDOW
    ).median()

    df["volatility_ratio"] = (
        df["atr"] / df["atr_baseline"].replace(0, np.nan)
    )

    # Rolling market structure
    df["rolling_high"] = df["high"].rolling(
        WINDOW, min_periods=WINDOW
    ).max()

    df["rolling_low"] = df["low"].rolling(
        WINDOW, min_periods=WINDOW
    ).min()

    df["rolling_range_atr"] = (
        (df["rolling_high"] - df["rolling_low"]) /
        df["atr"].replace(0, np.nan)
    )

    # Exclude current candle when testing breakouts
    previous_high = df["high"].shift(1).rolling(WINDOW).max()
    previous_low = df["low"].shift(1).rolling(WINDOW).min()

    df["breakout_up"] = df["close"] > previous_high
    df["breakout_down"] = df["close"] < previous_low

    # Trend context
    df["ema_fast"] = df["close"].ewm(
        span=20, adjust=False, min_periods=20
    ).mean()

    df["ema_slow"] = df["close"].ewm(
        span=50, adjust=False, min_periods=50
    ).mean()

    df["trend_direction"] = np.select(
        [
            df["ema_fast"] > df["ema_slow"],
            df["ema_fast"] < df["ema_slow"]
        ],
        ["bullish", "bearish"],
        default="neutral"
    )

    # Candle behaviour
    candle_range = (df["high"] - df["low"]).replace(0, np.nan)

    df["body_ratio"] = (
        (df["close"] - df["open"]).abs() / candle_range
    )

    df["close_location"] = (
        (df["close"] - df["low"]) / candle_range
    )

    # Directional efficiency: net movement / total movement
    net_movement = (df["close"] - df["close"].shift(WINDOW)).abs()
    total_movement = df["close"].diff().abs().rolling(WINDOW).sum()

    df["directional_efficiency"] = (
        net_movement / total_movement.replace(0, np.nan)
    )

    # Candidate behavioural conditions
    df["is_expansion"] = (
        (df["true_range"] > df["atr"] * EXPANSION_THRESHOLD)
        | df["breakout_up"]
        | df["breakout_down"]
    )

    df["is_consolidation"] = (
        df["rolling_range_atr"] <= COMPRESSION_THRESHOLD
    )

    bullish = df["trend_direction"] == "bullish"
    bearish = df["trend_direction"] == "bearish"

    df["is_retracement"] = (
        (bullish & (df["close"] < df["ema_fast"])
         & (df["close"] > df["ema_slow"]))
        |
        (bearish & (df["close"] > df["ema_fast"])
         & (df["close"] < df["ema_slow"]))
    )

    df["is_continuation"] = (
        (bullish & (df["close"] > df["ema_fast"])
         & (df["close"] > previous_close))
        |
        (bearish & (df["close"] < df["ema_fast"])
         & (df["close"] < previous_close))
    )

    # One provisional state per candle.
    # Priority prevents overlapping conditions from creating ambiguity.
    conditions = [
        df["is_expansion"],
        df["is_consolidation"],
        df["is_retracement"],
        df["is_continuation"]
    ]

    states = [
        "expansion",
        "consolidation",
        "retracement",
        "continuation"
    ]

    df["behaviour_state"] = np.select(
        conditions,
        states,
        default="transition"
    )

    df["behaviour_version"] = "0.1"
    df["label_type"] = "rule_based_candidate"

    return df


def main():
    print("\nQUANTFORGE — MARKET BEHAVIOUR ENGINE v0.1")
    print("=" * 65)

    summaries = []
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    for source in SOURCES:
        if not source.exists():
            print(f"DEFERRED — source not found: {source}")
            continue

        print(f"\nProcessing: {source.name}")

        raw = pd.read_parquet(source)

        required = ["timestamp_utc", "open", "high", "low", "close"]
        missing = [c for c in required if c not in raw.columns]

        if missing:
            print("DEFERRED — missing columns:", missing)
            continue

        df = calculate_behaviour(raw)

        symbol = source.parent.name
        destination = OUTPUT / symbol
        destination.mkdir(parents=True, exist_ok=True)

        output_file = destination / (
            f"{symbol}_market_behaviour_v01_{stamp}.parquet"
        )

        df.to_parquet(output_file, index=False)

        counts = df["behaviour_state"].value_counts().to_dict()

        summary = {
            "symbol": symbol,
            "source": str(source),
            "output": str(output_file),
            "rows": len(df),
            "behaviour_counts": counts,
            "version": "0.1"
        }

        summaries.append(summary)

        print("Rows:", f"{len(df):,}")
        for state in [
            "consolidation", "expansion",
            "retracement", "continuation", "transition"
        ]:
            print(f"  {state}: {counts.get(state, 0):,}")

        print("Saved:", output_file)

    report_file = REPORTS / f"market_behaviour_v01_{stamp}.json"
    report_file.write_text(json.dumps(summaries, indent=2))

    print("\n" + "=" * 65)
    print("ENGINE RUN COMPLETE")
    print("Datasets processed:", len(summaries))
    print("Report:", report_file)
    print("Original canonical data was not modified.")
    print("These are provisional rule-based labels, not validated signals.")


if __name__ == "__main__":
    main()

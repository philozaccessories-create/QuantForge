"""
QuantForge PO3 / AMD Engine v0.1

Detects candidate sequences:
Accumulation -> Manipulation -> Distribution

Causal processing only. No future candles are used.

IMPORTANT:
This is a provisional operational model. Thresholds must be
validated against the TTrades source material before approval.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd


def detect_po3(
    df: pd.DataFrame,
    accumulation_bars: int = 12,
    history_bars: int = 48,
    range_multiplier: float = 0.75,
    distribution_wait: int = 24,
) -> pd.DataFrame:

    data = df.copy()
    data.columns = [str(c).lower() for c in data.columns]

    required = {"open", "high", "low", "close"}
    missing = required - set(data.columns)

    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")

    if "timestamp_utc" in data.columns:
        data["timestamp_utc"] = pd.to_datetime(
            data["timestamp_utc"], utc=True
        )
        data = data.set_index("timestamp_utc")

    if not isinstance(data.index, pd.DatetimeIndex):
        raise ValueError("Requires timestamp_utc or DatetimeIndex")

    if data.index.tz is None:
        raise ValueError("Timestamps must be timezone-aware")

    data = data.sort_index()

    if data.index.has_duplicates:
        raise ValueError("Duplicate timestamps found")

    for col in required:
        data[col] = pd.to_numeric(data[col], errors="coerce")

    if data[list(required)].isna().any().any():
        raise ValueError("Missing or invalid OHLC values")

    if (data["high"] < data["low"]).any():
        raise ValueError("Invalid candle high/low")

    if accumulation_bars < 3 or history_bars <= accumulation_bars:
        raise ValueError("Invalid accumulation/history window")

    if range_multiplier <= 0 or distribution_wait < 1:
        raise ValueError("Invalid threshold configuration")

    out = data.copy()

    # Candidate accumulation range, using completed prior candles.
    out["accumulation_high"] = (
        out["high"].shift(1).rolling(accumulation_bars).max()
    )
    out["accumulation_low"] = (
        out["low"].shift(1).rolling(accumulation_bars).min()
    )
    out["accumulation_width"] = (
        out["accumulation_high"] - out["accumulation_low"]
    )

    # Compare range width with historical median range width.
    out["historical_median_width"] = (
        out["accumulation_width"]
        .shift(1)
        .rolling(history_bars)
        .median()
    )

    out["accumulation_candidate"] = (
        out["accumulation_width"].notna()
        & out["historical_median_width"].notna()
        & (
            out["accumulation_width"]
            <= out["historical_median_width"] * range_multiplier
        )
    )

    # Manipulation: wick outside the range, close back inside.
    out["manipulation_high"] = (
        out["accumulation_candidate"]
        & (out["high"] > out["accumulation_high"])
        & (out["close"] < out["accumulation_high"])
    )

    out["manipulation_low"] = (
        out["accumulation_candidate"]
        & (out["low"] < out["accumulation_low"])
        & (out["close"] > out["accumulation_low"])
    )

    out["po3_direction"] = np.select(
        [
            out["manipulation_high"],
            out["manipulation_low"],
        ],
        [
            "bearish",
            "bullish",
        ],
        default="",
    )

    # Sequential state machine.
    states = []
    event_ids = []
    distribution_confirmed = []
    active_direction = ""
    active_id = 0
    manipulation_position = None
    active_high = np.nan
    active_low = np.nan

    for i in range(len(out)):
        row = out.iloc[i]
        state = "unclassified"
        confirmed = False

        if active_direction:
            age = i - manipulation_position

            if age > distribution_wait:
                active_direction = ""
                manipulation_position = None
                state = "expired"

            elif active_direction == "bearish":
                # Distribution follows an upper-side manipulation.
                if row["close"] < active_low:
                    state = "distribution_bearish"
                    confirmed = True
                    active_direction = ""
                    manipulation_position = None
                else:
                    state = "awaiting_distribution_bearish"

            elif active_direction == "bullish":
                # Distribution follows a lower-side manipulation.
                if row["close"] > active_high:
                    state = "distribution_bullish"
                    confirmed = True
                    active_direction = ""
                    manipulation_position = None
                else:
                    state = "awaiting_distribution_bullish"

        if not active_direction and not confirmed:
            if row["manipulation_high"]:
                active_direction = "bearish"
                active_id += 1
                manipulation_position = i
                active_high = row["accumulation_high"]
                active_low = row["accumulation_low"]
                state = "manipulation_bearish"

            elif row["manipulation_low"]:
                active_direction = "bullish"
                active_id += 1
                manipulation_position = i
                active_high = row["accumulation_high"]
                active_low = row["accumulation_low"]
                state = "manipulation_bullish"

            elif row["accumulation_candidate"]:
                state = "accumulation_candidate"

        states.append(state)
        event_ids.append(active_id if active_direction or confirmed else np.nan)
        distribution_confirmed.append(confirmed)

    out["po3_state"] = states
    out["po3_event_id"] = event_ids
    out["po3_distribution_confirmed"] = distribution_confirmed
    out["po3_engine_version"] = "0.1.0"

    return out


def self_test():
    index = pd.date_range(
        "2025-01-01", periods=300, freq="5min", tz="UTC"
    )

    rng = np.random.default_rng(7)
    close = 1.1000 + np.cumsum(rng.normal(0, 0.00005, 300))
    open_ = np.r_[close[0], close[:-1]]
    high = np.maximum(open_, close) + 0.00005
    low = np.minimum(open_, close) - 0.00005

    sample = pd.DataFrame(
        {
            "open": open_,
            "high": high,
            "low": low,
            "close": close,
        },
        index=index,
    )

    result = detect_po3(sample)

    assert len(result) == len(sample)
    assert "po3_state" in result.columns
    assert "po3_event_id" in result.columns
    assert result["po3_state"].notna().all()

    print("PO3 Engine v0.1 self-test: PASSED")
    print("States:")
    print(result["po3_state"].value_counts().to_string())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()

    if args.self_test:
        self_test()
        return

    if args.input is None or args.output is None:
        parser.error("Provide --input and --output, or --self-test")

    if args.input.suffix.lower() == ".parquet":
        frame = pd.read_parquet(args.input)
    else:
        frame = pd.read_csv(args.input)

    result = detect_po3(frame)
    args.output.parent.mkdir(parents=True, exist_ok=True)

    if args.output.suffix.lower() == ".parquet":
        result.to_parquet(args.output, index=True)
    else:
        result.to_csv(args.output, index=True)

    print(f"Processed {len(result):,} candles")
    print(f"Saved: {args.output}")
    print(result["po3_state"].value_counts().to_string())


if __name__ == "__main__":
    main()

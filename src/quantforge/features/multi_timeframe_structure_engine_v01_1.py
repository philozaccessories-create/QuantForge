from pathlib import Path
from datetime import datetime, timezone
import json

import numpy as np
import pandas as pd

ROOT = Path.home() / "QuantForge"

SYMBOLS = ["AUDJPY", "EURAUD", "EURCAD"]
TIMEZONE = "America/New_York"

RUN_ID = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")

OUTPUT_ROOT = (
    ROOT / "data/features/multi_timeframe_structure_v01" / RUN_ID
)

REPORT_ROOT = ROOT / "reports/market_behaviour"
REPORT_ROOT.mkdir(parents=True, exist_ok=True)
OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)


def locate_input(symbol):
    # Explicitly use the previously validated Parquet datasets.
    files = {
        "AUDJPY": "PARQUET_AUDJPY_054_20261221_041519.parquet",
        "EURAUD": "PARQUET_EURAUD_056_20261221_041519.parquet",
        "EURCAD": "PARQUET_EURCAD_057_20261221_041519.parquet",
    }

    if symbol not in files:
        raise ValueError(f"No approved input registered for {symbol}")

    path = ROOT / "data/canonical" / symbol / files[symbol]

    if not path.exists():
        raise FileNotFoundError(f"Approved input not found: {path}")

    return path


def load_m1(path, symbol):
    df = pd.read_parquet(path)

    required = ["timestamp_utc", "open", "high", "low", "close"]
    missing = [c for c in required if c not in df.columns]

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    df = df.copy()
    df["timestamp_utc"] = pd.to_datetime(
        df["timestamp_utc"], utc=True
    )

    if df["timestamp_utc"].isna().any():
        raise ValueError("Invalid timestamps detected.")

    if df["timestamp_utc"].duplicated().any():
        raise ValueError("Duplicate timestamps detected. Input rejected.")

    if not df["timestamp_utc"].is_monotonic_increasing:
        raise ValueError(
            "Input timestamps are not chronological. "
            "Original data has not been reordered."
        )

    for col in ["open", "high", "low", "close"]:
        if not np.isfinite(df[col].to_numpy(dtype=float)).all():
            raise ValueError(f"Invalid OHLC values in {col}.")

    invalid = (
        (df["high"] < df["low"])
        | (df["high"] < df[["open", "close"]].max(axis=1))
        | (df["low"] > df[["open", "close"]].min(axis=1))
    )

    if invalid.any():
        raise ValueError(f"{int(invalid.sum())} invalid OHLC rows.")

    df = df.set_index("timestamp_utc")

    # Convert only the working copy to New York time.
    df.index = df.index.tz_convert(TIMEZONE)

    return df


def resample_ohlc(df, timeframe):
    rule = {
        "D1": "1D",
        "H1": "1h",
        "M5": "5min",
    }[timeframe]

    aggregation = {
        "open": "first",
        "high": "max",
        "low": "min",
        "close": "last",
    }

    if "tick_volume" in df.columns:
        aggregation["tick_volume"] = "sum"

    if "real_volume" in df.columns:
        aggregation["real_volume"] = "sum"

    if "spread" in df.columns:
        aggregation["spread"] = "last"

    bars = df.resample(
        rule,
        label="right",
        closed="left",
    ).agg(aggregation)

    counts = df["close"].resample(
        rule,
        label="right",
        closed="left",
    ).count()

    bars["source_m1_count"] = counts

    bars = bars.dropna(subset=["open", "high", "low", "close"])

    bars.index = bars.index.tz_convert("UTC")
    bars.index.name = "timestamp_utc"

    return bars


def detect_structure(bars):
    df = bars.copy()
    n = len(df)

    df["swing_low_confirmed"] = False
    df["swing_high_confirmed"] = False

    # Preserve the UTC-aware timestamp dtype of the source index.
    df["swing_low_pivot_timestamp"] = pd.Series(
        pd.NaT, index=df.index, dtype=df.index.dtype
    )
    df["swing_high_pivot_timestamp"] = pd.Series(
        pd.NaT, index=df.index, dtype=df.index.dtype
    )

    df["swing_low_price"] = np.nan
    df["swing_high_price"] = np.nan

    df["cisd_direction"] = None
    df["cisd_sequence_length"] = 0
    df["cisd_reference_open"] = np.nan

    lows = df["low"].to_numpy()
    highs = df["high"].to_numpy()
    opens = df["open"].to_numpy()
    closes = df["close"].to_numpy()

    timestamps = df.index

    # A pivot is confirmed only after the right-hand candle closes.
    for i in range(1, n - 1):
        confirmation = i + 1

        if lows[i] < lows[i - 1] and lows[i] < lows[i + 1]:
            df.iloc[
                confirmation,
                df.columns.get_loc("swing_low_confirmed")
            ] = True

            df.iloc[
                confirmation,
                df.columns.get_loc("swing_low_pivot_timestamp")
            ] = timestamps[i]

            df.iloc[
                confirmation,
                df.columns.get_loc("swing_low_price")
            ] = lows[i]

        if highs[i] > highs[i - 1] and highs[i] > highs[i + 1]:
            df.iloc[
                confirmation,
                df.columns.get_loc("swing_high_confirmed")
            ] = True

            df.iloc[
                confirmation,
                df.columns.get_loc("swing_high_pivot_timestamp")
            ] = timestamps[i]

            df.iloc[
                confirmation,
                df.columns.get_loc("swing_high_price")
            ] = highs[i]

    # Detect CISD from the immediately preceding opposing candle sequence.
    for i in range(1, n):
        # Bullish CISD: preceding bearish sequence, then close above
        # the opening price of the first candle in that sequence.
        if closes[i - 1] < opens[i - 1]:
            j = i - 1

            while j > 0 and closes[j - 1] < opens[j - 1]:
                j -= 1

            reference = opens[j]

            if closes[i] > reference:
                df.iloc[
                    i, df.columns.get_loc("cisd_direction")
                ] = "bullish"

                df.iloc[
                    i, df.columns.get_loc("cisd_sequence_length")
                ] = i - j

                df.iloc[
                    i, df.columns.get_loc("cisd_reference_open")
                ] = reference

        # Bearish CISD: preceding bullish sequence, then close below
        # the opening price of the first candle in that sequence.
        elif closes[i - 1] > opens[i - 1]:
            j = i - 1

            while j > 0 and closes[j - 1] > opens[j - 1]:
                j -= 1

            reference = opens[j]

            if closes[i] < reference:
                df.iloc[
                    i, df.columns.get_loc("cisd_direction")
                ] = "bearish"

                df.iloc[
                    i, df.columns.get_loc("cisd_sequence_length")
                ] = i - j

                df.iloc[
                    i, df.columns.get_loc("cisd_reference_open")
                ] = reference

    # Build confirmed swing relationships without using future pivots.
    last_high = None
    previous_high = None
    last_low = None
    previous_low = None

    high_relation = None
    low_relation = None

    high_state = []
    low_state = []
    structure_direction = []

    for i in range(n):
        if df["swing_high_confirmed"].iloc[i]:
            price = df["swing_high_price"].iloc[i]
            previous_high = last_high
            last_high = price

            if previous_high is not None:
                high_relation = (
                    "HH" if price > previous_high else
                    "LH" if price < previous_high else "EQ"
                )

        if df["swing_low_confirmed"].iloc[i]:
            price = df["swing_low_price"].iloc[i]
            previous_low = last_low
            last_low = price

            if previous_low is not None:
                low_relation = (
                    "HL" if price > previous_low else
                    "LL" if price < previous_low else "EQ"
                )

        high_state.append(high_relation)
        low_state.append(low_relation)

        if high_relation == "HH" and low_relation == "HL":
            structure_direction.append("bullish")
        elif high_relation == "LH" and low_relation == "LL":
            structure_direction.append("bearish")
        elif high_relation is None or low_relation is None:
            structure_direction.append("undetermined")
        else:
            structure_direction.append("mixed")

    df["high_structure"] = high_state
    df["low_structure"] = low_state
    df["structure_direction"] = structure_direction

    # Carry forward only information already confirmed.
    df["latest_cisd_direction"] = (
        df["cisd_direction"].ffill()
    )

    df["latest_cisd_available_at_utc"] = pd.Series(
        df.index.where(df["cisd_direction"].notna()),
        index=df.index,
    ).ffill()

    df["available_at_utc"] = df.index

    return df


def build_alignment(daily, hourly, entry):
    # Keep only information available at or before each M5 close.
    daily_view = daily[
        [
            "available_at_utc",
            "structure_direction",
            "latest_cisd_direction",
        ]
    ].rename(columns={
        "structure_direction": "daily_structure_direction",
        "latest_cisd_direction": "daily_latest_cisd_direction",
    })

    hourly_view = hourly[
        [
            "available_at_utc",
            "structure_direction",
            "latest_cisd_direction",
        ]
    ].rename(columns={
        "structure_direction": "hourly_structure_direction",
        "latest_cisd_direction": "hourly_latest_cisd_direction",
    })

    result = entry.reset_index()

    result = pd.merge_asof(
        result.sort_values("timestamp_utc"),
        daily_view.sort_values("available_at_utc"),
        left_on="timestamp_utc",
        right_on="available_at_utc",
        direction="backward",
    )

    result = result.drop(columns=["available_at_utc_y"])
    result = result.rename(
        columns={"available_at_utc_x": "available_at_utc"}
    )

    result = pd.merge_asof(
        result.sort_values("timestamp_utc"),
        hourly_view.sort_values("available_at_utc"),
        left_on="timestamp_utc",
        right_on="available_at_utc",
        direction="backward",
    )

    result = result.drop(columns=["available_at_utc_y"])
    result = result.rename(
        columns={"available_at_utc_x": "available_at_utc"}
    )

    result["higher_context_direction"] = (
        result["daily_structure_direction"]
    )

    result["intermediate_cisd_direction"] = (
        result["hourly_latest_cisd_direction"]
    )

    result["entry_cisd_direction"] = (
        result["latest_cisd_direction"]
    )

    def alignment(row):
        values = [
            row["higher_context_direction"],
            row["intermediate_cisd_direction"],
            row["entry_cisd_direction"],
        ]

        if any(pd.isna(x) for x in values):
            return "incomplete"

        if any(x in ["mixed", "undetermined"] for x in values):
            return "not_aligned"

        if values[0] == values[1] == values[2]:
            return values[0] + "_aligned"

        return "not_aligned"

    result["alignment_status"] = result.apply(alignment, axis=1)

    return result.set_index("timestamp_utc")


def main():
    report = {
        "version": "multi_timeframe_structure_v01",
        "run_id": RUN_ID,
        "timezone": TIMEZONE,
        "timeframes": ["D1", "H1", "M5"],
        "results": [],
        "errors": [],
        "limitations": [
            "Daily structure direction is a structural proxy, not complete daily bias.",
            "CISD detection is a mechanical first implementation.",
            "POI validation and Candle 2/Candle 3 rules are not yet included.",
            "No trade entries, stops, targets or profitability are inferred.",
            "Resampled candles use New York calendar boundaries.",
            "M1 source gaps are preserved as reduced source_m1_count values.",
        ],
    }

    for symbol in SYMBOLS:
        print(f"\nProcessing {symbol}...")

        try:
            source = locate_input(symbol)
            m1 = load_m1(source, symbol)

            symbol_dir = OUTPUT_ROOT / symbol
            symbol_dir.mkdir(parents=True, exist_ok=True)

            structures = {}

            for timeframe in ["D1", "H1", "M5"]:
                bars = resample_ohlc(m1, timeframe)
                structure = detect_structure(bars)

                output = (
                    symbol_dir /
                    f"{symbol}_{timeframe}_structure_v01.parquet"
                )

                structure.to_parquet(output)
                structures[timeframe] = structure

                print(
                    f"  {timeframe}: {len(structure):,} bars | "
                    f"swings low="
                    f"{int(structure['swing_low_confirmed'].sum()):,} | "
                    f"swings high="
                    f"{int(structure['swing_high_confirmed'].sum()):,} | "
                    f"CISD="
                    f"{int(structure['cisd_direction'].notna().sum()):,}"
                )

            alignment = build_alignment(
                structures["D1"],
                structures["H1"],
                structures["M5"],
            )

            alignment_path = (
                symbol_dir /
                f"{symbol}_M5_alignment_v01.parquet"
            )

            alignment.to_parquet(alignment_path)

            counts = alignment["alignment_status"].value_counts(
                dropna=False
            ).to_dict()

            report["results"].append({
                "symbol": symbol,
                "source_file": str(source),
                "m1_rows": len(m1),
                "timeframe_rows": {
                    tf: len(structures[tf])
                    for tf in ["D1", "H1", "M5"]
                },
                "alignment_counts": counts,
                "alignment_file": str(alignment_path),
            })

            print("  Alignment:", counts)

        except Exception as exc:
            report["errors"].append({
                "symbol": symbol,
                "error": str(exc),
            })
            print("  ERROR:", exc)

    report_path = (
        REPORT_ROOT /
        f"multi_timeframe_structure_v01_{RUN_ID}.json"
    )

    report_path.write_text(json.dumps(report, indent=2, default=str))

    print("\n" + "=" * 60)
    print("MULTI-TIMEFRAME STRUCTURE ENGINE v0.1 COMPLETE")
    print("Successful:", len(report["results"]))
    print("Failures:", len(report["errors"]))
    print("Output:", OUTPUT_ROOT)
    print("Report:", report_path)


if __name__ == "__main__":
    main()

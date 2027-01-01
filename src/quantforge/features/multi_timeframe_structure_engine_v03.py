"""DEPRECATED STRUCTURE DETECTOR: use swing_hierarchy_engine_v03 for all swing tiers.\nResampling/alignment utilities remain temporarily for migration; detect_structure() is non-canonical.\n"""\nfrom pathlib import Path
from datetime import datetime, timezone
import json

import numpy as np
import pandas as pd

ROOT = Path.home() / "QuantForge"
TIMEZONE = "America/New_York"
RUN_ID = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")

OUTPUT_ROOT = ROOT / "data/features/multi_timeframe_structure_v03" / RUN_ID
REPORT_ROOT = ROOT / "reports/market_behaviour"
OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
REPORT_ROOT.mkdir(parents=True, exist_ok=True)

# These are approved source selections from the earlier validated datasets.
# New instruments with exactly one canonical Parquet file are discovered
# automatically. Ambiguous instruments are deliberately not guessed.
APPROVED_INPUTS = {
    "AUDJPY": "PARQUET_AUDJPY_054_20261221_041519.parquet",
    "EURAUD": "PARQUET_EURAUD_056_20261221_041519.parquet",
    "EURCAD": "PARQUET_EURCAD_057_20261221_041519.parquet",
}

HIERARCHIES = {
    "monthly_daily_hourly": {
        "higher": "MN1",
        "intermediate": "D1",
        "entry": "H1",
    },
    "weekly_4h_15m": {
        "higher": "W1",
        "intermediate": "H4",
        "entry": "M15",
    },
    "daily_hourly_5m": {
        "higher": "D1",
        "intermediate": "H1",
        "entry": "M5",
    },
    "4h_15m_1m": {
        "higher": "H4",
        "intermediate": "M15",
        "entry": "M1",
    },
}

TIMEFRAME_RULES = {
    "H1": "1h",
    "H4": "4h",
    "M15": "15min",
    "M5": "5min",
}


def discover_inputs():
    """Load the latest resolved datasets and the approved clean EURCAD dataset."""
    discovered = {}
    errors = {}

    resolved_root = ROOT / "data/canonical_resolved_v01"

    if not resolved_root.exists():
        raise RuntimeError("Resolved data directory not found.")

    runs = sorted(
        p for p in resolved_root.iterdir() if p.is_dir()
    )

    if not runs:
        raise RuntimeError("No duplicate-resolution runs found.")

    selected_run = runs[-1]

    for symbol_dir in sorted(selected_run.iterdir()):
        if not symbol_dir.is_dir():
            continue

        symbol = symbol_dir.name
        candidates = list(symbol_dir.glob("*_resolved_v01.parquet"))

        if len(candidates) != 1:
            errors[symbol] = {
                "error": "Expected exactly one resolved dataset.",
                "candidates": [p.name for p in candidates],
            }
            continue

        discovered[symbol] = candidates[0]

    eurcad = (
        ROOT / "data/canonical/EURCAD/"
        "PARQUET_EURCAD_057_20261221_041519.parquet"
    )

    if not eurcad.exists():
        errors["EURCAD"] = {"error": "Approved clean EURCAD file missing."}
    else:
        discovered["EURCAD"] = eurcad

    return discovered, [
        {"symbol": symbol, **detail}
        for symbol, detail in errors.items()
    ]


def load_m1(path):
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
        raise ValueError("Duplicate timestamps detected.")

    if not df["timestamp_utc"].is_monotonic_increasing:
        raise ValueError("Timestamps are not chronological. No reordering performed.")

    for col in ["open", "high", "low", "close"]:
        if not np.isfinite(df[col].to_numpy(dtype=float)).all():
            raise ValueError(f"Invalid values in {col}.")

    invalid = (
        (df["high"] < df["low"])
        | (df["high"] < df[["open", "close"]].max(axis=1))
        | (df["low"] > df[["open", "close"]].min(axis=1))
    )

    if invalid.any():
        raise ValueError(f"{int(invalid.sum())} invalid OHLC rows.")

    return df.set_index("timestamp_utc")


def aggregate_ohlc(df, labels):
    aggregation = {
        "open": "first",
        "high": "max",
        "low": "min",
        "close": "last",
    }

    for col in ["tick_volume", "real_volume"]:
        if col in df.columns:
            aggregation[col] = "sum"

    if "spread" in df.columns:
        aggregation["spread"] = "last"

    grouped = df.groupby(labels).agg(aggregation)
    grouped["source_m1_count"] = df["close"].groupby(labels).count()

    grouped = grouped.dropna(subset=["open", "high", "low", "close"])
    grouped.index = grouped.index.tz_localize(TIMEZONE).tz_convert("UTC")
    grouped.index.name = "timestamp_utc"

    return grouped


def resample_bars(df, timeframe):
    """Build bars using New York session boundaries."""

    if timeframe == "M1":
        bars = df.copy()
        bars["source_m1_count"] = 1
        return bars

    local_index = df.index.tz_convert(TIMEZONE)

    # Daily FX candle: previous 5 PM NY to current 5 PM NY.
    if timeframe == "D1":
        local_naive = local_index.tz_localize(None)
        session_day = (
            local_naive - pd.Timedelta(hours=17)
        ).normalize()

        labels = session_day + pd.Timedelta(days=1, hours=17)
        return aggregate_ohlc(df, labels)

    # Weekly FX candle: Sunday 5 PM NY to the following Sunday 5 PM.
    if timeframe == "W1":
        local_naive = local_index.tz_localize(None)
        shifted = local_naive - pd.Timedelta(hours=17)
        periods = shifted.to_period("W-SAT")

        labels = (
            periods.end_time.normalize()
            + pd.Timedelta(days=1, hours=17)
        )

        return aggregate_ohlc(df, labels)

    # Monthly session: first calendar day at 5 PM NY to the next
    # month's first calendar day at 5 PM NY.
    if timeframe == "MN1":
        local_naive = local_index.tz_localize(None)
        shifted = local_naive - pd.Timedelta(hours=17)
        periods = shifted.to_period("M")

        labels = (
            (periods + 1).to_timestamp()
            + pd.Timedelta(hours=17)
        )

        return aggregate_ohlc(df, labels)

    if timeframe not in TIMEFRAME_RULES:
        raise ValueError(f"Unsupported timeframe: {timeframe}")

    rule = TIMEFRAME_RULES[timeframe]

    aggregation = {
        "open": "first",
        "high": "max",
        "low": "min",
        "close": "last",
    }

    for col in ["tick_volume", "real_volume"]:
        if col in df.columns:
            aggregation[col] = "sum"

    if "spread" in df.columns:
        aggregation["spread"] = "last"

    bars = df.resample(
        rule,
        origin="start_day",
        offset="17h",
        label="right",
        closed="left",
    ).agg(aggregation)

    counts = df["close"].resample(
        rule,
        origin="start_day",
        offset="17h",
        label="right",
        closed="left",
    ).count()

    bars["source_m1_count"] = counts
    bars = bars.dropna(subset=["open", "high", "low", "close"])
    bars.index = bars.index.tz_convert("UTC")
    bars.index.name = "timestamp_utc"

    return bars


def detect_structure(bars):
    """Initial mechanical swing/CISD structure calculation."""
    df = bars.copy()
    n = len(df)

    df["swing_low_confirmed"] = False
    df["swing_high_confirmed"] = False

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

    # A pivot is available only after the right-hand candle closes.
    for i in range(1, n - 1):
        confirmation = i + 1

        if lows[i] < lows[i - 1] and lows[i] < lows[i + 1]:
            df.iloc[confirmation, df.columns.get_loc(
                "swing_low_confirmed"
            )] = True

            df.iloc[confirmation, df.columns.get_loc(
                "swing_low_pivot_timestamp"
            )] = timestamps[i]

            df.iloc[confirmation, df.columns.get_loc(
                "swing_low_price"
            )] = lows[i]

        if highs[i] > highs[i - 1] and highs[i] > highs[i + 1]:
            df.iloc[confirmation, df.columns.get_loc(
                "swing_high_confirmed"
            )] = True

            df.iloc[confirmation, df.columns.get_loc(
                "swing_high_pivot_timestamp"
            )] = timestamps[i]

            df.iloc[confirmation, df.columns.get_loc(
                "swing_high_price"
            )] = highs[i]

    # Mechanical CISD. This remains provisional pending full source rules.
    for i in range(1, n):
        if closes[i - 1] < opens[i - 1]:
            j = i - 1

            while j > 0 and closes[j - 1] < opens[j - 1]:
                j -= 1

            reference = opens[j]

            if closes[i] > reference:
                df.iloc[i, df.columns.get_loc(
                    "cisd_direction"
                )] = "bullish"

                df.iloc[i, df.columns.get_loc(
                    "cisd_sequence_length"
                )] = i - j

                df.iloc[i, df.columns.get_loc(
                    "cisd_reference_open"
                )] = reference

        elif closes[i - 1] > opens[i - 1]:
            j = i - 1

            while j > 0 and closes[j - 1] > opens[j - 1]:
                j -= 1

            reference = opens[j]

            if closes[i] < reference:
                df.iloc[i, df.columns.get_loc(
                    "cisd_direction"
                )] = "bearish"

                df.iloc[i, df.columns.get_loc(
                    "cisd_sequence_length"
                )] = i - j

                df.iloc[i, df.columns.get_loc(
                    "cisd_reference_open"
                )] = reference

    last_high = previous_high = None
    last_low = previous_low = None
    high_relation = low_relation = None

    high_state = []
    low_state = []
    directions = []

    for i in range(n):
        if df["swing_high_confirmed"].iloc[i]:
            price = df["swing_high_price"].iloc[i]
            previous_high = last_high
            last_high = price

            if previous_high is not None:
                high_relation = (
                    "HH" if price > previous_high
                    else "LH" if price < previous_high
                    else "EQ"
                )

        if df["swing_low_confirmed"].iloc[i]:
            price = df["swing_low_price"].iloc[i]
            previous_low = last_low
            last_low = price

            if previous_low is not None:
                low_relation = (
                    "HL" if price > previous_low
                    else "LL" if price < previous_low
                    else "EQ"
                )

        high_state.append(high_relation)
        low_state.append(low_relation)

        if high_relation == "HH" and low_relation == "HL":
            directions.append("bullish")
        elif high_relation == "LH" and low_relation == "LL":
            directions.append("bearish")
        elif high_relation is None or low_relation is None:
            directions.append("undetermined")
        else:
            directions.append("mixed")

    df["high_structure"] = high_state
    df["low_structure"] = low_state
    df["structure_direction"] = directions

    df["latest_cisd_direction"] = df["cisd_direction"].ffill()

    df["latest_cisd_available_at_utc"] = pd.Series(
        df.index.where(df["cisd_direction"].notna()),
        index=df.index,
    ).ffill()

    df["available_at_utc"] = df.index

    return df


def build_alignment(higher, intermediate, entry):
    result = entry.reset_index()

    higher_view = higher[
        ["available_at_utc", "structure_direction"]
    ].rename(columns={
        "available_at_utc": "higher_available_at_utc",
        "structure_direction": "higher_structure_direction",
    })

    intermediate_view = intermediate[
        ["available_at_utc", "latest_cisd_direction"]
    ].rename(columns={
        "available_at_utc": "intermediate_available_at_utc",
        "latest_cisd_direction": "intermediate_cisd_direction",
    })

    result = pd.merge_asof(
        result.sort_values("timestamp_utc"),
        higher_view.sort_values("higher_available_at_utc"),
        left_on="timestamp_utc",
        right_on="higher_available_at_utc",
        direction="backward",
    )

    result = pd.merge_asof(
        result.sort_values("timestamp_utc"),
        intermediate_view.sort_values("intermediate_available_at_utc"),
        left_on="timestamp_utc",
        right_on="intermediate_available_at_utc",
        direction="backward",
    )

    result["entry_cisd_direction"] = result["latest_cisd_direction"]

    def classify(row):
        values = [
            row["higher_structure_direction"],
            row["intermediate_cisd_direction"],
            row["entry_cisd_direction"],
        ]

        if any(pd.isna(value) for value in values):
            return "incomplete"

        if any(value in ["mixed", "undetermined"] for value in values):
            return "not_aligned"

        if values[0] == values[1] == values[2]:
            return values[0] + "_aligned"

        return "not_aligned"

    result["alignment_status"] = result.apply(classify, axis=1)

    return result.set_index("timestamp_utc")


def main():
    report = {
        "version": "multi_timeframe_structure_v03",
        "run_id": RUN_ID,
        "timezone": TIMEZONE,
        "session_convention": {
            "daily": "5 PM New York to 5 PM next day",
            "weekly": "Sunday 5 PM to following Sunday 5 PM",
            "monthly": "First calendar day 5 PM to next month's first day 5 PM",
        },
        "hierarchies": HIERARCHIES,
        "results": [],
        "errors": [],
        "discovery_errors": [],
        "limitations": [
            "Structure direction is a mechanical structural proxy, not full source-defined bias.",
            "CISD remains a provisional mechanical implementation.",
            "POI, Candle 2/Candle 3, protected swing and liquidity rules are not yet integrated.",
            "No trade entries, stops, targets or profitability are inferred.",
            "New York session boundaries are used for daily, weekly and monthly bars.",
            "Intraday resampling uses New York timezone-aware boundaries.",
            "Partial bars at the start/end of datasets are retained and identified by source_m1_count.",
            "Automatic discovery skips symbols with multiple unapproved canonical files.",
            "M1 structure processing can take longer because it evaluates every source candle.",
        ],
    }

    inputs, discovery_errors = discover_inputs()
    report["discovery_errors"] = discovery_errors

    # Build each unique timeframe only once per instrument.
    required_timeframes = sorted({
        timeframe
        for hierarchy in HIERARCHIES.values()
        for timeframe in hierarchy.values()
    }, key=lambda tf: [
        "MN1", "W1", "D1", "H4", "H1", "M15", "M5", "M1"
    ].index(tf))

    for symbol, source in inputs.items():
        print(f"\nProcessing {symbol}...")
        try:
            m1 = load_m1(source)
            symbol_results = {}

            for timeframe in required_timeframes:
                bars = resample_bars(m1, timeframe)
                structure = detect_structure(bars)

                symbol_results[timeframe] = structure

                tf_dir = OUTPUT_ROOT / symbol / "timeframes"
                tf_dir.mkdir(parents=True, exist_ok=True)

                structure.to_parquet(
                    tf_dir / f"{symbol}_{timeframe}_structure_v02.parquet"
                )

                print(
                    f"  {timeframe}: {len(structure):,} bars | "
                    f"low swings={int(structure['swing_low_confirmed'].sum()):,} | "
                    f"high swings={int(structure['swing_high_confirmed'].sum()):,} | "
                    f"CISD={int(structure['cisd_direction'].notna().sum()):,}"
                )

            hierarchy_results = {}

            for name, config in HIERARCHIES.items():
                alignment = build_alignment(
                    symbol_results[config["higher"]],
                    symbol_results[config["intermediate"]],
                    symbol_results[config["entry"]],
                )

                hierarchy_dir = OUTPUT_ROOT / symbol / name
                hierarchy_dir.mkdir(parents=True, exist_ok=True)

                output = hierarchy_dir / (
                    f"{symbol}_{name}_alignment_v02.parquet"
                )

                alignment.to_parquet(output)

                counts = alignment["alignment_status"].value_counts(
                    dropna=False
                ).to_dict()

                hierarchy_results[name] = {
                    "higher_timeframe": config["higher"],
                    "intermediate_timeframe": config["intermediate"],
                    "entry_timeframe": config["entry"],
                    "entry_bars": len(alignment),
                    "alignment_counts": counts,
                    "output_file": str(output),
                }

                print(f"  {name}: {counts}")

            report["results"].append({
                "symbol": symbol,
                "source_file": str(source),
                "m1_rows": len(m1),
                "timeframe_rows": {
                    tf: len(symbol_results[tf])
                    for tf in required_timeframes
                },
                "hierarchies": hierarchy_results,
            })

        except Exception as exc:
            report["errors"].append({
                "symbol": symbol,
                "error": str(exc),
            })
            print("  ERROR:", exc)

    report_path = (
        REPORT_ROOT /
        f"multi_timeframe_structure_v03_{RUN_ID}.json"
    )

    report_path.write_text(json.dumps(report, indent=2, default=str))

    print("\n" + "=" * 60)
    print("MULTI-TIMEFRAME STRUCTURE ENGINE v0.2 COMPLETE")
    print("Instruments processed:", len(report["results"]))
    print("Instrument failures:", len(report["errors"]))
    print("Discovery warnings:", len(report["discovery_errors"]))
    print("Output:", OUTPUT_ROOT)
    print("Report:", report_path)


if __name__ == "__main__":
    main()

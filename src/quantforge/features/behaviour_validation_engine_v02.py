from pathlib import Path
from datetime import datetime, timezone

import numpy as np
import pandas as pd


# ---------------------------------------------------------
# QUANTFORGE — BEHAVIOUR VALIDATION ENGINE v0.2
# ---------------------------------------------------------

PROJECT = Path.home() / "QuantForge"

INPUT_ROOT = (
    PROJECT / "data/features/market_behaviour_v01"
)

OUTPUT_ROOT = (
    PROJECT / "data/features/behaviour_validation_v02"
)

REPORT_ROOT = (
    PROJECT / "reports/market_behaviour"
)

SYMBOLS = ["AUDJPY", "EURAUD", "EURCAD"]
HORIZONS = [5, 15, 30, 60]

REQUIRED_COLUMNS = [
    "timestamp_utc",
    "open",
    "high",
    "low",
    "close",
    "atr",
    "trend_direction",
    "behaviour_state",
]


def latest_parquet(folder):
    files = sorted(folder.glob("*.parquet"))

    if not files:
        raise FileNotFoundError(
            f"No Parquet dataset found in {folder}"
        )

    return files[-1]


def load_dataset(symbol):
    folder = INPUT_ROOT / symbol
    path = latest_parquet(folder)

    df = pd.read_parquet(path)

    missing = [
        col for col in REQUIRED_COLUMNS
        if col not in df.columns
    ]

    if missing:
        raise ValueError(
            f"{symbol}: missing columns {missing}"
        )

    df = df.copy()

    df["timestamp_utc"] = pd.to_datetime(
        df["timestamp_utc"], utc=True
    )

    df = df.sort_values(
        "timestamp_utc"
    ).reset_index(drop=True)

    # Fail closed rather than silently dropping or
    # rearranging invalid/duplicate market observations.
    if df["timestamp_utc"].duplicated().any():
        raise ValueError(
            f"{symbol}: duplicate timestamps detected. "
            "Resolve before validation."
        )

    if "timestamp_valid" in df.columns:
        if not df["timestamp_valid"].fillna(False).all():
            raise ValueError(
                f"{symbol}: invalid timestamps detected."
            )

    if "ohlc_valid" in df.columns:
        if not df["ohlc_valid"].fillna(False).all():
            raise ValueError(
                f"{symbol}: invalid OHLC observations detected."
            )

    if not (
        (df["high"] >= df["low"])
        & (df["high"] >= df["open"])
        & (df["high"] >= df["close"])
        & (df["low"] <= df["open"])
        & (df["low"] <= df["close"])
    ).all():
        raise ValueError(
            f"{symbol}: OHLC integrity check failed."
        )

    return df, path


def classify_direction(value):
    if value == "bullish":
        return 1

    if value == "bearish":
        return -1

    return 0


def build_event_results(symbol, df):
    results = []

    # A state entry occurs when behaviour_state differs
    # from the preceding observation.
    state_entry = (
        df["behaviour_state"]
        .ne(df["behaviour_state"].shift(1))
    )

    # The first row has no preceding state to compare.
    state_entry.iloc[0] = False

    event_positions = np.flatnonzero(
        state_entry.to_numpy()
    )

    highs = df["high"].to_numpy(dtype=float)
    lows = df["low"].to_numpy(dtype=float)
    closes = df["close"].to_numpy(dtype=float)
    atrs = df["atr"].to_numpy(dtype=float)

    for position in event_positions:

        entry_price = closes[position]
        event_atr = atrs[position]

        state = df.at[position, "behaviour_state"]
        trend = df.at[position, "trend_direction"]

        direction = classify_direction(trend)

        timestamp = df.at[position, "timestamp_utc"]

        for horizon in HORIZONS:

            start = position + 1
            end = position + horizon + 1

            # Only evaluate complete future windows.
            if end > len(df):
                continue

            future_highs = highs[start:end]
            future_lows = lows[start:end]
            future_closes = closes[start:end]

            if (
                not np.isfinite(entry_price)
                or not np.isfinite(future_highs).all()
                or not np.isfinite(future_lows).all()
                or not np.isfinite(future_closes).all()
            ):
                continue

            final_close = future_closes[-1]

            signed_return = np.nan
            mfe_price = np.nan
            mae_price = np.nan
            mfe_atr = np.nan
            mae_atr = np.nan
            directional_accuracy = np.nan
            signed_return_atr = np.nan

            if direction != 0:

                if direction == 1:
                    favourable = (
                        np.max(future_highs) - entry_price
                    )

                    adverse = (
                        entry_price - np.min(future_lows)
                    )

                else:
                    favourable = (
                        entry_price - np.min(future_lows)
                    )

                    adverse = (
                        np.max(future_highs) - entry_price
                    )

                # Excursions cannot be negative.
                mfe_price = max(0.0, favourable)
                mae_price = max(0.0, adverse)

                signed_return = (
                    (final_close - entry_price) * direction
                )

                directional_accuracy = int(
                    signed_return > 0
                )

                if (
                    np.isfinite(event_atr)
                    and event_atr > 0
                ):
                    mfe_atr = mfe_price / event_atr
                    mae_atr = mae_price / event_atr
                    signed_return_atr = (
                        signed_return / event_atr
                    )

            results.append({
                "symbol": symbol,
                "event_timestamp_utc": timestamp,
                "event_index": position,
                "behaviour_state": state,
                "trend_direction": trend,
                "direction": direction,
                "entry_close": entry_price,
                "entry_atr": event_atr,
                "horizon_bars": horizon,
                "future_end_timestamp_utc":
                    df.at[end - 1, "timestamp_utc"],
                "future_close": final_close,
                "mfe_price": mfe_price,
                "mae_price": mae_price,
                "mfe_atr": mfe_atr,
                "mae_atr": mae_atr,
                "signed_close_return": signed_return,
                "signed_close_return_atr":
                    signed_return_atr,
                "directional_accuracy":
                    directional_accuracy,
            })

    return results


def mark_non_overlapping(events):
    events = events.copy()

    events["non_overlapping"] = False

    group_columns = [
        "symbol",
        "behaviour_state",
        "trend_direction",
        "horizon_bars",
    ]

    for _, group in events.groupby(
        group_columns, sort=False
    ):

        ordered = group.sort_values("event_index")

        last_selected = None
        horizon = int(
            ordered["horizon_bars"].iloc[0]
        )

        selected_indices = []

        for idx, row in ordered.iterrows():

            current = int(row["event_index"])

            if (
                last_selected is None
                or current - last_selected > horizon
            ):
                selected_indices.append(idx)
                last_selected = current

        events.loc[
            selected_indices, "non_overlapping"
        ] = True

    return events


def create_summary(events):
    summaries = []

    group_columns = [
        "symbol",
        "behaviour_state",
        "trend_direction",
        "horizon_bars",
    ]

    for sample_type in [
        "all_events",
        "non_overlapping",
    ]:

        if sample_type == "all_events":
            subset = events
        else:
            subset = events[
                events["non_overlapping"]
            ]

        grouped = subset.groupby(
            group_columns,
            dropna=False
        )

        for keys, group in grouped:

            symbol, state, trend, horizon = keys

            directional = group.dropna(
                subset=["directional_accuracy"]
            )

            summaries.append({
                "sample_type": sample_type,
                "symbol": symbol,
                "behaviour_state": state,
                "trend_direction": trend,
                "horizon_bars": horizon,
                "event_count": len(group),
                "directional_sample_count":
                    len(directional),
                "directional_accuracy":
                    directional[
                        "directional_accuracy"
                    ].mean(),
                "mean_mfe_atr":
                    directional["mfe_atr"].mean(),
                "median_mfe_atr":
                    directional["mfe_atr"].median(),
                "mean_mae_atr":
                    directional["mae_atr"].mean(),
                "median_mae_atr":
                    directional["mae_atr"].median(),
                "mean_signed_return_atr":
                    directional[
                        "signed_close_return_atr"
                    ].mean(),
            })

    return pd.DataFrame(summaries)


def main():
    run_id = datetime.now(
        timezone.utc
    ).strftime("%Y%m%d_%H%M%S")

    output_dir = OUTPUT_ROOT / run_id
    output_dir.mkdir(parents=True, exist_ok=True)

    REPORT_ROOT.mkdir(
        parents=True, exist_ok=True
    )

    all_results = []
    source_files = []

    print("=" * 65)
    print("QUANTFORGE — BEHAVIOUR VALIDATION ENGINE v0.2")
    print("=" * 65)

    for symbol in SYMBOLS:

        print(f"\nProcessing {symbol}...")

        df, source_path = load_dataset(symbol)

        source_files.append({
            "symbol": symbol,
            "source_file": str(source_path),
            "rows": len(df),
        })

        results = build_event_results(
            symbol, df
        )

        all_results.extend(results)

        print(f"Rows inspected: {len(df):,}")
        print(f"Events evaluated: {len(results):,}")

    if not all_results:
        raise RuntimeError(
            "No event outcomes generated."
        )

    events = pd.DataFrame(all_results)

    events = mark_non_overlapping(events)

    summary = create_summary(events)

    events_path = (
        output_dir / "event_outcomes_v02.csv"
    )

    summary_path = (
        output_dir / "validation_summary_v02.csv"
    )

    events.to_csv(events_path, index=False)
    summary.to_csv(summary_path, index=False)

    report = {
        "engine": "Behaviour Validation Engine",
        "version": "0.2",
        "run_id": run_id,
        "created_utc": datetime.now(
            timezone.utc
        ).isoformat(),
        "symbols": SYMBOLS,
        "horizons_bars": HORIZONS,
        "source_files": source_files,
        "total_event_horizon_observations": len(events),
        "non_overlapping_observations": int(
            events["non_overlapping"].sum()
        ),
        "outputs": {
            "event_outcomes": str(events_path),
            "validation_summary": str(summary_path),
        },
        "methodology": {
            "entry_reference": "Event candle close",
            "measurement_start": "Next candle",
            "excursions": "Future high/low",
            "direction_source": "Event-time trend_direction",
            "non_overlapping_rule":
                "Greedy chronological selection; "
                "same symbol, state, direction and horizon",
            "costs_included": False,
            "future_data_used_as_features": False,
        },
        "limitations": [
            "Results are descriptive, not proof of a trading edge.",
            "Bars represent observations, not guaranteed elapsed minutes.",
            "Neutral trend events have no directional MFE/MAE.",
            "Transaction costs are not included.",
            "The current behaviour labels remain provisional.",
        ],
    }

    report_path = (
        REPORT_ROOT
        / f"behaviour_validation_v02_{run_id}.json"
    )

    import json

    with open(report_path, "w") as f:
        json.dump(report, f, indent=2, default=str)

    print("\n" + "=" * 65)
    print("VALIDATION COMPLETE")
    print("=" * 65)

    print(f"\nTotal event-horizon observations: {len(events):,}")
    print(
        "Non-overlapping observations: "
        f"{events['non_overlapping'].sum():,}"
    )

    print("\nSummary preview:")
    print(
        summary[
            summary["sample_type"] == "non_overlapping"
        ].head(15).to_string(index=False)
    )

    print("\nOUTPUT FILES")
    print(events_path)
    print(summary_path)
    print(report_path)

    print("\nOriginal v0.1 datasets were not modified.")
    print("VALIDATION ENGINE v0.2 FINISHED")


if __name__ == "__main__":
    main()

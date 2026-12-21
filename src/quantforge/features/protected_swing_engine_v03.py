from pathlib import Path
from datetime import datetime, timezone
import json

import numpy as np
import pandas as pd


# ============================================================
# QUANTFORGE — PROTECTED SWING ENGINE v0.3
# Source-guided research implementation
# ============================================================

ROOT = Path.home() / "QuantForge"

INPUT_ROOT = ROOT / "data/features/protected_swings_v01"
OUTPUT_ROOT = ROOT / "data/features/protected_swings_v03"
REPORT_ROOT = ROOT / "reports/market_behaviour"

HTF_RULE = "1h"
HTF_MINUTES = 60
VERSION = "0.3"

# This engine deliberately does not modify source data.
# It reads M1 structure files and writes separate v0.3 outputs.


def latest_run():
    folders = sorted(p for p in INPUT_ROOT.iterdir() if p.is_dir())
    if not folders:
        raise FileNotFoundError(f"No v0.1 folders found: {INPUT_ROOT}")
    return folders[-1]


def load_and_validate(path):
    df = pd.read_parquet(path)

    required = {
        "timestamp_utc", "open", "high", "low", "close",
        "bullish_cisd", "bearish_cisd",
        "bullish_cisd_sequence_length",
        "bearish_cisd_sequence_length",
    }

    missing = required.difference(df.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")

    df["timestamp_utc"] = pd.to_datetime(
        df["timestamp_utc"], utc=True
    )

    if df["timestamp_utc"].duplicated().any():
        raise ValueError("Duplicate timestamps. No automatic deduplication.")

    if not df["timestamp_utc"].is_monotonic_increasing:
        raise ValueError("Timestamps are not chronological. No auto-sorting.")

    df = df.set_index("timestamp_utc", drop=False)

    for col in ["open", "high", "low", "close"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    if df[["open", "high", "low", "close"]].isna().any().any():
        raise ValueError("Missing or invalid OHLC values.")

    if (df["high"] < df[["open", "close", "low"]].max(axis=1)).any():
        raise ValueError("Invalid OHLC: high below another OHLC value.")

    if (df["low"] > df[["open", "close", "high"]].min(axis=1)).any():
        raise ValueError("Invalid OHLC: low above another OHLC value.")

    return df


def build_htf(df):
    """
    M1 timestamps represent candle opening times.
    H1 bars are labelled by their opening timestamp.
    """

    htf = df[["open", "high", "low", "close"]].resample(
        HTF_RULE,
        label="left",
        closed="left"
    ).agg({
        "open": "first",
        "high": "max",
        "low": "min",
        "close": "last"
    }).dropna()

    htf["hour_close_utc"] = (
        htf.index + pd.Timedelta(minutes=HTF_MINUTES)
    )

    return htf


def detect_htf_closures(htf):
    """
    Mechanical source-guided interpretations.

    C2:
      Sweep previous candle extreme and close back inside
      the previous candle's full range.

    C3:
      Previous candle failed to produce the directional C2
      closure; current candle closes beyond the previous
      candle's full range.

    C3 remains a mechanical interpretation and requires
    visual/source validation before being treated as final.
    """

    htf = htf.copy()

    ph = htf["high"].shift(1)
    pl = htf["low"].shift(1)

    # Candle 2: sweep and close back inside previous range.
    htf["c2_bullish"] = (
        (htf["low"] < pl) &
        (htf["close"] > pl) &
        (htf["close"] < ph)
    )

    htf["c2_bearish"] = (
        (htf["high"] > ph) &
        (htf["close"] < ph) &
        (htf["close"] > pl)
    )

    # Candle 3: the immediately preceding candle must have
    # failed to produce the corresponding C2 closure.
    previous_c2_bull = htf["c2_bullish"].shift(1).fillna(False)
    previous_c2_bear = htf["c2_bearish"].shift(1).fillna(False)

    htf["c3_bullish"] = (
        (~previous_c2_bull) &
        (htf["close"] > ph)
    )

    htf["c3_bearish"] = (
        (~previous_c2_bear) &
        (htf["close"] < pl)
    )

    htf["closure_bullish"] = (
        htf["c2_bullish"] | htf["c3_bullish"]
    )

    htf["closure_bearish"] = (
        htf["c2_bearish"] | htf["c3_bearish"]
    )

    htf["closure_type_bullish"] = np.select(
        [htf["c2_bullish"], htf["c3_bullish"]],
        ["C2", "C3"],
        default=None
    )

    htf["closure_type_bearish"] = np.select(
        [htf["c2_bearish"], htf["c3_bearish"]],
        ["C2", "C3"],
        default=None
    )

    return htf


def build_prior_htf_pois(htf):
    """
    Maintain a persistent history of previously confirmed H1 POIs.
    A POI is eligible only after its formation/confirmation.
    """

    pois_by_bar = {}
    records = []

    highs = htf["high"].to_numpy(float)
    lows = htf["low"].to_numpy(float)
    opens = htf["open"].to_numpy(float)
    closes = htf["close"].to_numpy(float)

    for i in range(len(htf)):

        # A swing at p becomes confirmed after p+1 closes.
        if i >= 3:
            p = i - 2

            if lows[p] < lows[p - 1] and lows[p] < lows[p + 1]:
                records.append({
                    "type": "htf_swing_low",
                    "low": lows[p],
                    "high": lows[p],
                    "formed_index": p + 1
                })

            if highs[p] > highs[p - 1] and highs[p] > highs[p + 1]:
                records.append({
                    "type": "htf_swing_high",
                    "low": highs[p],
                    "high": highs[p],
                    "formed_index": p + 1
                })

        # The previous H1 candle's FVG is known at current bar open.
        if i >= 3:
            k = i - 1

            bull_low = highs[k - 2]
            bull_high = lows[k]

            if bull_high > bull_low:
                records.append({
                    "type": "htf_bullish_fvg",
                    "low": bull_low,
                    "high": bull_high,
                    "formed_index": k
                })

            bear_low = highs[k]
            bear_high = lows[k - 2]

            if bear_high > bear_low:
                records.append({
                    "type": "htf_bearish_fvg",
                    "low": bear_low,
                    "high": bear_high,
                    "formed_index": k
                })

        # Only zones formed before the current H1 candle are eligible.
        pois_by_bar[i] = [
            p for p in records if p["formed_index"] < i
        ]

        # Current candle becomes an opposing-candle POI for later bars.
        if closes[i] < opens[i]:
            records.append({
                "type": "opposing_bearish_candle",
                "low": lows[i],
                "high": highs[i],
                "formed_index": i
            })
        elif closes[i] > opens[i]:
            records.append({
                "type": "opposing_bullish_candle",
                "low": lows[i],
                "high": highs[i],
                "formed_index": i
            })

    return pois_by_bar


def find_poi_touch(htf_row, eligible_pois, direction):
    """
    Require price to trade into a previously available POI.

    Prefer swing/FVG POIs. Use an opposing candle only when
    no swing/FVG POI is available for the relevant direction.
    """

    if direction == "bullish":
        relevant = [
            p for p in eligible_pois
            if p["type"] in {
                "htf_swing_low",
                "htf_bullish_fvg",
                "htf_bearish_fvg"
            }
        ]

        if not relevant:
            relevant = [
                p for p in eligible_pois
                if p["type"] == "opposing_bearish_candle"
            ]

    else:
        relevant = [
            p for p in eligible_pois
            if p["type"] in {
                "htf_swing_high",
                "htf_bullish_fvg",
                "htf_bearish_fvg"
            }
        ]

        if not relevant:
            relevant = [
                p for p in eligible_pois
                if p["type"] == "opposing_bullish_candle"
            ]

    touched = []

    for p in relevant:
        overlaps = (
            htf_row["low"] <= p["high"] and
            htf_row["high"] >= p["low"]
        )

        if overlaps:
            touched.append(p)

    if not touched:
        return None

    # Prefer the most recently formed eligible POI.
    touched.sort(key=lambda x: x["formed_index"], reverse=True)
    return touched[0]


def find_ltf_cisd(df, hour_start, hour_close, direction):
    """
    Find LTF CISD events inside the relevant H1 candle.

    Returns the actual sequence extreme and event timestamp.
    """

    window = df.loc[
        (df.index >= hour_start) &
        (df.index < hour_close)
    ]

    if window.empty:
        return None

    if direction == "bullish":
        events = window[
            window["bullish_cisd"].fillna(False).astype(bool)
        ]
        length_col = "bullish_cisd_sequence_length"
        extreme_col = "low"
        reducer = np.min
    else:
        events = window[
            window["bearish_cisd"].fillna(False).astype(bool)
        ]
        length_col = "bearish_cisd_sequence_length"
        extreme_col = "high"
        reducer = np.max

    for event_time, event in events.iterrows():
        length = int(event[length_col])

        if length <= 0:
            continue

        sequence_start = event_time - pd.Timedelta(minutes=length)

        sequence = df.loc[
            (df.index >= sequence_start) &
            (df.index < event_time)
        ]

        if len(sequence) != length:
            continue

        level = float(reducer(sequence[extreme_col].to_numpy(float)))

        return {
            "event_time": event_time,
            "sequence_start": sequence.index[0],
            "sequence_length": length,
            "level": level
        }

    return None


def process_file(path, output_dir):
    df = load_and_validate(path)
    htf = detect_htf_closures(build_htf(df))
    pois_by_bar = build_prior_htf_pois(htf)

    # Output event log: one row per accepted protected swing.
    events = []

    htf_times = list(htf.index)

    for htf_i, hour_start in enumerate(htf_times):
        row = htf.iloc[htf_i]
        hour_close = row["hour_close_utc"]

        for direction in ["bullish", "bearish"]:

            if direction == "bullish":
                closure_valid = bool(row["closure_bullish"])
                closure_type = row["closure_type_bullish"]
            else:
                closure_valid = bool(row["closure_bearish"])
                closure_type = row["closure_type_bearish"]

            if not closure_valid:
                continue

            # The POI must have existed before this H1 candle.
            poi = find_poi_touch(
                row,
                pois_by_bar.get(htf_i, []),
                direction
            )

            if poi is None:
                continue

            # LTF CISD must occur inside this same H1 candle.
            cisd = find_ltf_cisd(
                df,
                hour_start,
                hour_close,
                direction
            )

            if cisd is None:
                continue

            # Confirmation becomes available only at H1 close.
            available_index = df.index.searchsorted(
                hour_close, side="left"
            )

            if available_index >= len(df):
                continue

            available_time = df.index[available_index]

            # Reject if the candidate level was already breached
            # after CISD but before H1 confirmation became available.
            between = df.loc[
                (df.index > cisd["event_time"]) &
                (df.index < available_time)
            ]

            if direction == "bullish":
                breached_before_confirmation = (
                    len(between) > 0 and
                    (between["low"] < cisd["level"]).any()
                )
            else:
                breached_before_confirmation = (
                    len(between) > 0 and
                    (between["high"] > cisd["level"]).any()
                )

            if breached_before_confirmation:
                continue

            events.append({
                "symbol": path.name.split("_")[0],
                "direction": direction,
                "htf_open_utc": hour_start,
                "htf_close_utc": hour_close,
                "ltf_cisd_event_utc": cisd["event_time"],
                "ltf_sequence_start_utc": cisd["sequence_start"],
                "ltf_sequence_length": cisd["sequence_length"],
                "protected_level": cisd["level"],
                "htf_closure_type": closure_type,
                "poi_type": poi["type"],
                "poi_low": poi["low"],
                "poi_high": poi["high"],
                "poi_formed_index": poi["formed_index"],
                "available_at_utc": available_time,
                "status": "confirmed",
                "invalidation_time_utc": pd.NaT,
                "invalidation_reason": None
            })

    event_df = pd.DataFrame(events)

    # Enforce timezone-aware UTC datetime columns.
    # This prevents pandas from inferring datetime64[s] from pd.NaT.
    for column in [
        "htf_open_utc",
        "htf_close_utc",
        "ltf_cisd_event_utc",
        "ltf_sequence_start_utc",
        "available_at_utc",
        "invalidation_time_utc",
    ]:
        if column in event_df.columns:
            event_df[column] = pd.to_datetime(
                event_df[column], utc=True
            )

    if not event_df.empty:
        event_df = event_df.sort_values(
            ["available_at_utc", "direction"]
        ).reset_index(drop=True)

        # Track every confirmed level independently.
        # Do not discard older levels when a new one appears.
        for event_i, event in event_df.iterrows():
            start_time = event["available_at_utc"]
            future = df.loc[df.index > start_time]

            if event["direction"] == "bullish":
                hits = future[future["low"] < event["protected_level"]]
            else:
                hits = future[future["high"] > event["protected_level"]]

            if not hits.empty:
                breach_time = hits.index[0]
                event_df.at[event_i, "status"] = "invalidated"
                event_df.at[event_i, "invalidation_time_utc"] = breach_time
                event_df.at[event_i, "invalidation_reason"] = (
                    "Structural level breached"
                )

    symbol = path.name.split("_")[0]
    output_path = (
        output_dir / f"{symbol}_protected_swings_v03.parquet"
    )

    event_df.to_parquet(output_path, index=False)

    summary = {
        "symbol": symbol,
        "confirmed_events": len(event_df),
        "bullish_confirmed": (
            int((event_df["direction"] == "bullish").sum())
            if not event_df.empty else 0
        ),
        "bearish_confirmed": (
            int((event_df["direction"] == "bearish").sum())
            if not event_df.empty else 0
        ),
        "invalidated_events": (
            int((event_df["status"] == "invalidated").sum())
            if not event_df.empty else 0
        ),
        "poi_types": (
            event_df["poi_type"].value_counts().to_dict()
            if not event_df.empty else {}
        ),
        "closure_types": (
            event_df["htf_closure_type"].value_counts().to_dict()
            if not event_df.empty else {}
        ),
        "output": str(output_path)
    }

    return summary


def main():
    run_id = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")

    input_dir = latest_run()
    output_dir = OUTPUT_ROOT / run_id

    output_dir.mkdir(parents=True, exist_ok=True)
    REPORT_ROOT.mkdir(parents=True, exist_ok=True)

    files = sorted(
        input_dir.glob("*_protected_swings_v01.parquet")
    )

    if not files:
        raise FileNotFoundError(
            f"No input Parquet files found in {input_dir}"
        )

    results = []

    for path in files:
        try:
            result = process_file(path, output_dir)
            results.append(result)

            print(
                f"{result['symbol']}: "
                f"Confirmed {result['confirmed_events']} | "
                f"Bullish {result['bullish_confirmed']} | "
                f"Bearish {result['bearish_confirmed']} | "
                f"Invalidated {result['invalidated_events']}"
            )

        except Exception as exc:
            print(f"FAILED: {path.name}: {exc}")
            results.append({
                "file": path.name,
                "error": str(exc)
            })

    report = {
        "engine": "QuantForge Protected Swing Engine",
        "version": VERSION,
        "run_id": run_id,
        "input": str(input_dir),
        "higher_timeframe": HTF_RULE,
        "lower_timeframe": "M1",
        "results": results,
        "source_documents": [
            "Protected Swings in Trading - Identify and Confirm",
            "Stop Loss Mastery - Using Protected Swings for Invalidation",
            "How Change in the State of Delivery (CISD) Confirms Swing Points",
            "Understanding CISD",
            "Candle 3 Closure Guide",
            "How to Trade Candle 2 in the Fractal Model",
            "Understanding Fair Value Gaps"
        ],
        "limitations": [
            "C2/C3 logic remains a mechanical interpretation requiring chart validation.",
            "The POI engine uses H1 swing, FVG and opposing-candle approximations.",
            "POI selection and mitigation rules need further source-level refinement.",
            "Only the first qualifying LTF CISD in each H1 candle is selected.",
            "The input structure engine's CISD definitions are inherited.",
            "This engine detects research events, not profitable trades.",
            "No entries, targets, position sizing or trade management are inferred.",
            "No ML training should use these events until validation is complete."
        ]
    }

    report_path = (
        REPORT_ROOT / f"protected_swings_v03_{run_id}.json"
    )

    report_path.write_text(
        json.dumps(report, indent=2, default=str)
    )

    print("\nPROTECTED SWING ENGINE v0.3 COMPLETE")
    print(f"Report: {report_path}")
    print(f"Output: {output_dir}")
    print("Original datasets and earlier engine outputs were not modified.")


if __name__ == "__main__":
    main()

from pathlib import Path
from datetime import datetime, timezone
import json

import numpy as np
import pandas as pd


# ============================================================
# QUANTFORGE — PROTECTED SWING ENGINE v0.2
# ============================================================

ROOT = Path.home() / "QuantForge"

INPUT_ROOT = ROOT / "data/features/protected_swings_v01"
OUTPUT_ROOT = ROOT / "data/features/protected_swings_v02"
REPORT_ROOT = ROOT / "reports/market_behaviour"

HTF_RULE = "1h"
LTF_MINUTES = 1

# Maximum number of preceding candles examined for an FVG
FVG_LOOKBACK = 50

VERSION = "0.2"


def latest_run():
    folders = sorted(p for p in INPUT_ROOT.iterdir() if p.is_dir())
    if not folders:
        raise FileNotFoundError(f"No v0.1 output folders found: {INPUT_ROOT}")
    return folders[-1]


def detect_htf_closures(df):
    """
    Calculate higher-timeframe Candle 2 and Candle 3 closures.

    Candle 2:
      Bullish: sweeps previous low and closes back above it.
      Bearish: sweeps previous high and closes back below it.

    Candle 3:
      Bullish: does not sweep Candle 2 range and closes above
               Candle 2 body.
      Bearish: does not sweep Candle 2 range and closes below
               Candle 2 body.

    These are mechanical interpretations of the indexed TTrades
    source rules, not a claim to reproduce every contextual filter.
    """

    htf = df[["open", "high", "low", "close"]].resample(
        HTF_RULE,
        label="right",
        closed="left"
    ).agg({
        "open": "first",
        "high": "max",
        "low": "min",
        "close": "last"
    }).dropna()

    prev_high = htf["high"].shift(1)
    prev_low = htf["low"].shift(1)

    # Candle 2 reversal closures
    htf["c2_bullish"] = (
        (htf["low"] < prev_low) &
        (htf["close"] > prev_low)
    )

    htf["c2_bearish"] = (
        (htf["high"] > prev_high) &
        (htf["close"] < prev_high)
    )

    # Candle 3 closures
    prev_body_high = htf[["open", "close"]].shift(1).max(axis=1)
    prev_body_low = htf[["open", "close"]].shift(1).min(axis=1)

    no_sweep_previous = (
        (htf["high"] <= prev_high) &
        (htf["low"] >= prev_low)
    )

    htf["c3_bullish"] = (
        no_sweep_previous &
        (htf["close"] > prev_body_high)
    )

    htf["c3_bearish"] = (
        no_sweep_previous &
        (htf["close"] < prev_body_low)
    )

    htf["bullish_htf_confirmation"] = (
        htf["c2_bullish"] | htf["c3_bullish"]
    )

    htf["bearish_htf_confirmation"] = (
        htf["c2_bearish"] | htf["c3_bearish"]
    )

    return htf


def detect_fvg_touch(highs, lows, start, end, direction):
    """
    Detect whether the CISD candle sequence interacted with a
    same-timeframe FVG formed before or during that sequence.

    Bullish FVG: low of third candle > high of first candle.
    Bearish FVG: high of third candle < low of first candle.
    """

    first = max(2, start - FVG_LOOKBACK)

    for k in range(first, end):
        if direction == "bullish":
            zone_low = highs[k - 2]
            zone_high = lows[k]

            if zone_high <= zone_low:
                continue

        else:
            zone_low = highs[k]
            zone_high = lows[k - 2]

            if zone_high <= zone_low:
                continue

        # Check whether any candle in the CISD sequence
        # traded into the relevant FVG.
        for j in range(start, end):
            if lows[j] <= zone_high and highs[j] >= zone_low:
                return True

    return False


def first_breach(values, start, level, direction):
    """Return first future breach index, or -1."""

    if start >= len(values):
        return -1

    future = values[start:]

    if direction == "bullish":
        hits = np.flatnonzero(future < level)
    else:
        hits = np.flatnonzero(future > level)

    if len(hits) == 0:
        return -1

    return start + int(hits[0])


def process_file(path, output_dir):
    df = pd.read_parquet(path)

    required = {
        "timestamp_utc", "open", "high", "low", "close",
        "bullish_cisd", "bearish_cisd",
        "bullish_cisd_sequence_length",
        "bearish_cisd_sequence_length",
        "swing_low_price", "swing_high_price"
    }

    missing = required.difference(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    df["timestamp_utc"] = pd.to_datetime(
        df["timestamp_utc"], utc=True
    )

    if df["timestamp_utc"].duplicated().any():
        raise ValueError("Duplicate timestamps: refusing to reorder or deduplicate.")

    if not df["timestamp_utc"].is_monotonic_increasing:
        raise ValueError("Timestamps are not chronological: refusing to reorder.")

    df = df.set_index("timestamp_utc", drop=False)

    # Use only confirmed swing levels available before each row.
    previous_swing_low = df["swing_low_price"].ffill().shift(1)
    previous_swing_high = df["swing_high_price"].ffill().shift(1)

    highs = df["high"].to_numpy(dtype=float)
    lows = df["low"].to_numpy(dtype=float)
    opens = df["open"].to_numpy(dtype=float)
    closes = df["close"].to_numpy(dtype=float)

    bullish_cisd = df["bullish_cisd"].fillna(False).to_numpy(dtype=bool)
    bearish_cisd = df["bearish_cisd"].fillna(False).to_numpy(dtype=bool)

    bullish_length = (
        df["bullish_cisd_sequence_length"].fillna(0).to_numpy(dtype=int)
    )
    bearish_length = (
        df["bearish_cisd_sequence_length"].fillna(0).to_numpy(dtype=int)
    )

    prev_low = previous_swing_low.to_numpy(dtype=float)
    prev_high = previous_swing_high.to_numpy(dtype=float)

    n = len(df)

    # Candidate and confirmation outputs
    df["protected_low_candidate_v02"] = False
    df["protected_high_candidate_v02"] = False

    df["protected_low_confirmed_v02"] = False
    df["protected_high_confirmed_v02"] = False

    df["protected_low_sweep_route"] = False
    df["protected_high_sweep_route"] = False

    df["protected_low_fvg_route"] = False
    df["protected_high_fvg_route"] = False

    df["protected_low_htf_type"] = None
    df["protected_high_htf_type"] = None

    df["protected_low_level_v02"] = np.nan
    df["protected_high_level_v02"] = np.nan

    df["protected_low_available_at_utc"] = pd.Series(
        pd.NaT, index=df.index, dtype="datetime64[ns, UTC]"
    )

    df["protected_high_available_at_utc"] = pd.Series(
        pd.NaT, index=df.index, dtype="datetime64[ns, UTC]"
    )

    df["protected_low_invalidated_v02"] = False
    df["protected_high_invalidated_v02"] = False

    htf = detect_htf_closures(df)

    # The timestamp index represents candle opening time.
    # HTF confirmation is only available at the HTF candle close.
    htf_lookup = htf.to_dict("index")

    candidates = []

    for i in range(n):

        event_direction = None
        sequence_length = 0

        if bullish_cisd[i]:
            event_direction = "bullish"
            sequence_length = bullish_length[i]

        elif bearish_cisd[i]:
            event_direction = "bearish"
            sequence_length = bearish_length[i]

        if event_direction is None or sequence_length <= 0:
            continue

        start = i - sequence_length

        if start < 0 or start >= i:
            continue

        if event_direction == "bullish":
            level = float(np.min(lows[start:i]))

            reference = prev_low[start]
            sweep = (
                np.isfinite(reference) and
                level < reference
            )

            fvg = detect_fvg_touch(
                highs, lows, start, i, "bullish"
            )

            if not (sweep or fvg):
                continue

            df.iloc[
                i, df.columns.get_loc("protected_low_candidate_v02")
            ] = True

            df.iloc[
                i, df.columns.get_loc("protected_low_sweep_route")
            ] = bool(sweep)

            df.iloc[
                i, df.columns.get_loc("protected_low_fvg_route")
            ] = bool(fvg)

        else:
            level = float(np.max(highs[start:i]))

            reference = prev_high[start]
            sweep = (
                np.isfinite(reference) and
                level > reference
            )

            fvg = detect_fvg_touch(
                highs, lows, start, i, "bearish"
            )

            if not (sweep or fvg):
                continue

            df.iloc[
                i, df.columns.get_loc("protected_high_candidate_v02")
            ] = True

            df.iloc[
                i, df.columns.get_loc("protected_high_sweep_route")
            ] = bool(sweep)

            df.iloc[
                i, df.columns.get_loc("protected_high_fvg_route")
            ] = bool(fvg)

        event_time = df.index[i]
        htf_close_time = event_time.floor(HTF_RULE) + pd.Timedelta(HTF_RULE)

        htf_row = htf_lookup.get(htf_close_time)

        if htf_row is None:
            continue

        if event_direction == "bullish":
            htf_confirmed = bool(htf_row["bullish_htf_confirmation"])
            htf_type = (
                "C2" if bool(htf_row["c2_bullish"])
                else "C3" if bool(htf_row["c3_bullish"])
                else None
            )
        else:
            htf_confirmed = bool(htf_row["bearish_htf_confirmation"])
            htf_type = (
                "C2" if bool(htf_row["c2_bearish"])
                else "C3" if bool(htf_row["c3_bearish"])
                else None
            )

        if not htf_confirmed:
            continue

        # A confirmation is not available until the HTF candle closes.
        available_index = df.index.searchsorted(
            htf_close_time, side="left"
        )

        if available_index >= n:
            continue

        available_time = df.index[available_index]

        candidates.append({
            "direction": event_direction,
            "event_index": i,
            "available_index": int(available_index),
            "available_time": available_time,
            "level": level,
            "htf_type": htf_type
        })

    # Record confirmed levels at the time they become knowable.
    for c in candidates:
        j = c["available_index"]

        if c["direction"] == "bullish":
            df.iloc[
                j, df.columns.get_loc("protected_low_confirmed_v02")
            ] = True

            df.iloc[
                j, df.columns.get_loc("protected_low_level_v02")
            ] = c["level"]

            df.iloc[
                j, df.columns.get_loc("protected_low_available_at_utc")
            ] = c["available_time"]

            df.iloc[
                j, df.columns.get_loc("protected_low_htf_type")
            ] = c["htf_type"]

        else:
            df.iloc[
                j, df.columns.get_loc("protected_high_confirmed_v02")
            ] = True

            df.iloc[
                j, df.columns.get_loc("protected_high_level_v02")
            ] = c["level"]

            df.iloc[
                j, df.columns.get_loc("protected_high_available_at_utc")
            ] = c["available_time"]

            df.iloc[
                j, df.columns.get_loc("protected_high_htf_type")
            ] = c["htf_type"]

    # Track the latest confirmed protected level.
    # This is a provisional latest-level tracker, not a full
    # multi-level trade-management engine.
    active_low = np.nan
    active_high = np.nan

    for i in range(n):

        if df["protected_low_confirmed_v02"].iloc[i]:
            active_low = df["protected_low_level_v02"].iloc[i]

        if df["protected_high_confirmed_v02"].iloc[i]:
            active_high = df["protected_high_level_v02"].iloc[i]

        if np.isfinite(active_low) and lows[i] < active_low:
            df.iloc[
                i, df.columns.get_loc("protected_low_invalidated_v02")
            ] = True
            active_low = np.nan

        if np.isfinite(active_high) and highs[i] > active_high:
            df.iloc[
                i, df.columns.get_loc("protected_high_invalidated_v02")
            ] = True
            active_high = np.nan

    df = df.reset_index(drop=True)

    df["protected_swing_version"] = VERSION
    df["protected_swing_source"] = "TTrades source rules; mechanical implementation"
    df["protected_swing_source_ids"] = (
        "Protected Swings; Stop Loss Mastery; CISD Confirms Swing Points; "
        "Candle 2; Candle 3; Understanding FVG"
    )

    output_path = output_dir / f"{path.stem.replace('_protected_swings_v01', '')}_protected_swings_v02.parquet"
    df.to_parquet(output_path, index=False)

    result = {
        "symbol": path.name.split("_")[0],
        "rows": len(df),
        "bullish_candidates": int(df["protected_low_candidate_v02"].sum()),
        "bearish_candidates": int(df["protected_high_candidate_v02"].sum()),
        "bullish_confirmed": int(df["protected_low_confirmed_v02"].sum()),
        "bearish_confirmed": int(df["protected_high_confirmed_v02"].sum()),
        "bullish_sweep_route": int(df["protected_low_sweep_route"].sum()),
        "bearish_sweep_route": int(df["protected_high_sweep_route"].sum()),
        "bullish_fvg_route": int(df["protected_low_fvg_route"].sum()),
        "bearish_fvg_route": int(df["protected_high_fvg_route"].sum()),
        "bullish_invalidations": int(df["protected_low_invalidated_v02"].sum()),
        "bearish_invalidations": int(df["protected_high_invalidated_v02"].sum()),
        "output": str(output_path)
    }

    return result


def main():
    run_id = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")

    input_dir = latest_run()
    output_dir = OUTPUT_ROOT / run_id
    output_dir.mkdir(parents=True, exist_ok=True)

    REPORT_ROOT.mkdir(parents=True, exist_ok=True)

    files = sorted(input_dir.glob("*_protected_swings_v01.parquet"))

    if not files:
        raise FileNotFoundError(f"No protected swing Parquet files in {input_dir}")

    results = []

    for path in files:
        try:
            result = process_file(path, output_dir)
            results.append(result)

            print(
                f"{result['symbol']}: "
                f"Candidates {result['bullish_candidates']}/{result['bearish_candidates']} | "
                f"Confirmed {result['bullish_confirmed']}/{result['bearish_confirmed']}"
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
        "results": results,
        "limitations": [
            "Candle 2 and Candle 3 rules are mechanical interpretations.",
            "FVG interaction is detected on the input timeframe.",
            "The engine does not yet enforce the complete higher-timeframe point-of-interest and bias workflow.",
            "The latest-level invalidation tracker is provisional.",
            "No trade entries, stops, targets, or profitability are inferred."
        ]
    }

    report_path = REPORT_ROOT / f"protected_swings_v02_{run_id}.json"
    report_path.write_text(json.dumps(report, indent=2, default=str))

    print("\nPROTECTED SWING ENGINE v0.2 COMPLETE")
    print(f"Report: {report_path}")
    print(f"Output: {output_dir}")
    print("Original datasets were not modified.")


if __name__ == "__main__":
    main()

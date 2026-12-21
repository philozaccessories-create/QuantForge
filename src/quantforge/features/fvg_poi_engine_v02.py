from pathlib import Path
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
import json

import numpy as np
import pandas as pd

ROOT = Path.home() / "QuantForge"

INPUT = ROOT / "data/features/multi_timeframe_structure_v03/20261221_105144"
OUTPUT = ROOT / "data/features/fvg_poi_v02"
REPORTS = ROOT / "reports/market_behaviour"

NY = ZoneInfo("America/New_York")

TIMEFRAME_MINUTES = {
    "M1": 1,
    "M5": 5,
    "M15": 15,
    "H1": 60,
    "H4": 240,
}

CALENDAR_TIMEFRAMES = {"D1", "W1", "MN1"}
VALID_TIMEFRAMES = set(TIMEFRAME_MINUTES) | CALENDAR_TIMEFRAMES

RUN_ID = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
RUN_DIR = OUTPUT / RUN_ID
RUN_DIR.mkdir(parents=True, exist_ok=True)
REPORTS.mkdir(parents=True, exist_ok=True)


def expected_next_timestamp(timestamp, timeframe):
    """Expected next candle boundary, respecting NY calendar boundaries."""
    if timeframe in TIMEFRAME_MINUTES:
        return timestamp + pd.Timedelta(
            minutes=TIMEFRAME_MINUTES[timeframe]
        )

    local_time = timestamp.tz_convert(NY)

    if timeframe == "D1":
        next_local = local_time + pd.DateOffset(days=1)
    elif timeframe == "W1":
        next_local = local_time + pd.DateOffset(weeks=1)
    elif timeframe == "MN1":
        next_local = local_time + pd.DateOffset(months=1)
    else:
        raise ValueError(f"Unsupported timeframe: {timeframe}")

    return next_local.tz_convert("UTC")


def validate_input(df, timeframe):
    required = {
        "open", "high", "low", "close", "available_at_utc"
    }
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")

    if timeframe not in VALID_TIMEFRAMES:
        raise ValueError(f"Unsupported timeframe: {timeframe}")

    times = pd.to_datetime(df["available_at_utc"], utc=True)

    if times.isna().any():
        raise ValueError("Invalid availability timestamps")

    if not times.is_monotonic_increasing:
        raise ValueError(
            "Input chronology is not increasing. No sorting performed."
        )

    if times.duplicated().any():
        raise ValueError(
            "Duplicate timestamps detected. No deduplication performed."
        )

    values = {}
    for col in ("open", "high", "low", "close"):
        values[col] = pd.to_numeric(
            df[col], errors="coerce"
        ).to_numpy(dtype=float)

    o, h, l, c = (
        values["open"], values["high"],
        values["low"], values["close"]
    )

    valid = (
        np.isfinite(o)
        & np.isfinite(h)
        & np.isfinite(l)
        & np.isfinite(c)
        & (h >= l)
        & (h >= np.maximum(o, c))
        & (l <= np.minimum(o, c))
    )

    return times, o, h, l, c, valid


def continuity_diagnostics(times, timeframe):
    """
    A transition is consecutive only when its next timestamp matches
    the expected timeframe boundary exactly.

    This deliberately rejects sequences spanning unclassified session
    closures or missing intervals. It does not modify source candles.
    """
    n = len(times)
    consecutive = np.zeros(n, dtype=bool)
    reasons = ["NO_PREVIOUS_CANDLE"] * n

    for i in range(1, n):
        previous = times.iloc[i - 1]
        current = times.iloc[i]

        if current == previous:
            reasons[i] = "DUPLICATE_TIMESTAMP"
            continue

        if current < previous:
            reasons[i] = "NON_CHRONOLOGICAL"
            continue

        expected = expected_next_timestamp(previous, timeframe)

        if current == expected:
            consecutive[i] = True
            reasons[i] = "CONSECUTIVE"
        else:
            reasons[i] = "TIME_GAP"

    return consecutive, reasons


def detect_fvgs(df, symbol, timeframe, source_path):
    times, o, h, l, c, valid = validate_input(df, timeframe)

    consecutive, continuity_reasons = continuity_diagnostics(
        times, timeframe
    )

    events = []

    diagnostics = {
        "input_rows": len(df),
        "valid_ohlc_rows": int(valid.sum()),
        "invalid_ohlc_rows": int((~valid).sum()),
        "candidate_three_candle_sequences": max(0, len(df) - 2),
        "rejected_nonconsecutive_sequences": 0,
        "rejected_invalid_ohlc_sequences": 0,
        "consecutive_three_candle_sequences": 0,
        "bullish_count": 0,
        "bearish_count": 0,
        "continuity_reason_counts": {},
    }

    for reason in continuity_reasons:
        diagnostics["continuity_reason_counts"][reason] = (
            diagnostics["continuity_reason_counts"].get(reason, 0) + 1
        )

    for i in range(2, len(df)):
        first = i - 2
        middle = i - 1
        third = i

        # Both transitions must be consecutive.
        if not (consecutive[middle] and consecutive[third]):
            diagnostics["rejected_nonconsecutive_sequences"] += 1
            continue

        if not (valid[first] and valid[middle] and valid[third]):
            diagnostics["rejected_invalid_ohlc_sequences"] += 1
            continue

        diagnostics["consecutive_three_candle_sequences"] += 1

        direction = None
        lower = None
        upper = None

        # TTrades bullish FVG / BISI.
        if l[third] > h[first]:
            direction = "bullish"
            lower = h[first]
            upper = l[third]

        # TTrades bearish FVG / SIBI.
        elif h[third] < l[first]:
            direction = "bearish"
            lower = h[third]
            upper = l[first]

        if direction is None:
            continue

        midpoint = (lower + upper) / 2.0

        source_id = None
        if "source_id" in df.columns:
            value = df["source_id"].iloc[third]
            if pd.notna(value):
                source_id = str(value)

        event = {
            "fvg_id": (
                f"{symbol}_{timeframe}_"
                f"{times.iloc[third].strftime('%Y%m%dT%H%M%S')}_"
                f"{direction}"
            ),
            "symbol": symbol,
            "timeframe": timeframe,
            "direction": direction,
            "fvg_type": "BISI" if direction == "bullish" else "SIBI",

            "first_candle_time_utc": times.iloc[first],
            "middle_candle_time_utc": times.iloc[middle],
            "formation_candle_time_utc": times.iloc[third],

            # MTF v0.3 uses right-labelled candles.
            # The index is the candle closing boundary and availability time.
            "available_at_utc": times.iloc[third],

            "lower_price": float(lower),
            "upper_price": float(upper),
            "consequent_encroachment": float(midpoint),
            "gap_size": float(upper - lower),

            "formation_candle_open": float(o[third]),
            "formation_candle_close": float(c[third]),
            "formation_candle_high": float(h[third]),
            "formation_candle_low": float(l[third]),

            "source_file": str(source_path),
            "source_id": source_id,

            "poi_class": "FVG",
            "poi_priority": 1,
            "entry_signal": False,

            "lifecycle_status": "formation_detected",
            "ce_status": "not_evaluated",
            "invalidation_status": "not_evaluated",
            "inversion_status": "not_evaluated",

            "lifecycle_note": (
                "Formation only. Mitigation, CE interaction, "
                "invalidation and inversion are not evaluated."
            ),
        }

        events.append(event)

        if direction == "bullish":
            diagnostics["bullish_count"] += 1
        else:
            diagnostics["bearish_count"] += 1

    diagnostics["fvg_count"] = len(events)
    return events, diagnostics


def main():
    if not INPUT.exists():
        raise FileNotFoundError(f"Input directory not found: {INPUT}")

    files = sorted(
        INPUT.glob("*/timeframes/*_structure_v02.parquet")
    )

    if not files:
        raise RuntimeError("No timeframe structure Parquet files found")

    report = {
        "engine": "FVG_POI_ENGINE_V0.2",
        "run_id": RUN_ID,
        "input_directory": str(INPUT),
        "output_directory": str(RUN_DIR),
        "timestamp_convention": (
            "Input available_at_utc is the right-labelled candle "
            "closing boundary from MTF engine v0.3. FVG availability "
            "equals the third candle's closing boundary."
        ),
        "continuity_policy": (
            "Both adjacent transitions in the three-candle sequence "
            "must match the expected timeframe boundary exactly."
        ),
        "source_rule": (
            "TTrades three-candle non-overlap definition: "
            "bullish BISI and bearish SIBI."
        ),
        "files_found": len(files),
        "files_processed": 0,
        "files_failed": 0,
        "instruments": {},
        "failures": [],
        "limitations": [
            "This version detects FVG formation only.",
            "Mitigation, CE breach, invalidation and inversion "
            "lifecycle are not evaluated.",
            "No minimum gap-size or displacement threshold is imposed.",
            "An FVG is a POI, not an entry signal.",
            "Continuity policy is deliberately conservative. "
            "Legitimate market closures and holidays can cause "
            "sequences to be rejected.",
            "Calendar boundary handling uses America/New_York time. "
            "Session-calendar exceptions are not yet modelled.",
            "D1, W1 and MN1 require further session-calendar validation.",
            "No source candles are sorted, deduplicated or modified.",
            "The output is a research feature, not a live execution signal."
        ],
    }

    for path in files:
        try:
            symbol = path.parent.parent.name
            parts = path.stem.split("_")

            if (
                len(parts) < 4
                or parts[0] != symbol
                or parts[2] != "structure"
            ):
                raise ValueError(
                    f"Unexpected structure filename: {path.name}"
                )

            timeframe = parts[1]
            if timeframe not in VALID_TIMEFRAMES:
                raise ValueError(
                    f"Invalid timeframe in filename: {path.name}"
                )

            df = pd.read_parquet(path)

            if "timeframe" in df.columns:
                observed = {
                    str(value).strip().upper()
                    for value in df["timeframe"].dropna().unique()
                }
                if observed and observed != {timeframe}:
                    raise ValueError(
                        f"Timeframe mismatch: filename={timeframe}, "
                        f"dataset={sorted(observed)}"
                    )

            events, diagnostics = detect_fvgs(
                df, symbol, timeframe, path
            )

            out_dir = RUN_DIR / symbol
            out_dir.mkdir(parents=True, exist_ok=True)

            out_file = (
                out_dir / f"{symbol}_{timeframe}_fvgs_v02.parquet"
            )

            event_df = pd.DataFrame(events)

            if event_df.empty:
                event_df = pd.DataFrame(columns=[
                    "fvg_id", "symbol", "timeframe", "direction",
                    "fvg_type", "first_candle_time_utc",
                    "middle_candle_time_utc",
                    "formation_candle_time_utc", "available_at_utc",
                    "lower_price", "upper_price",
                    "consequent_encroachment", "gap_size",
                    "formation_candle_open", "formation_candle_close",
                    "formation_candle_high", "formation_candle_low",
                    "source_file", "source_id", "poi_class",
                    "poi_priority", "entry_signal", "lifecycle_status",
                    "ce_status", "invalidation_status", "inversion_status",
                    "lifecycle_note",
                ])

            event_df.to_parquet(out_file, index=False)

            key = f"{symbol}_{timeframe}"
            diagnostics["output"] = str(out_file)
            report["instruments"][key] = diagnostics
            report["files_processed"] += 1

        except Exception as exc:
            report["files_failed"] += 1
            report["failures"].append({
                "file": str(path),
                "error": repr(exc),
            })

    report["total_fvgs"] = sum(
        x["fvg_count"] for x in report["instruments"].values()
    )
    report["total_bullish"] = sum(
        x["bullish_count"] for x in report["instruments"].values()
    )
    report["total_bearish"] = sum(
        x["bearish_count"] for x in report["instruments"].values()
    )
    report["total_rejected_nonconsecutive_sequences"] = sum(
        x["rejected_nonconsecutive_sequences"]
        for x in report["instruments"].values()
    )
    report["total_rejected_invalid_ohlc_sequences"] = sum(
        x["rejected_invalid_ohlc_sequences"]
        for x in report["instruments"].values()
    )

    report_path = (
        REPORTS / f"fvg_poi_v02_{RUN_ID}.json"
    )
    report_path.write_text(
        json.dumps(report, indent=2, default=str)
    )

    print("\nFVG / POI ENGINE v0.2 COMPLETE")
    print("=" * 55)
    print("Files found:", report["files_found"])
    print("Files processed:", report["files_processed"])
    print("Files failed:", report["files_failed"])
    print("Total FVGs:", report["total_fvgs"])
    print("Bullish BISI:", report["total_bullish"])
    print("Bearish SIBI:", report["total_bearish"])
    print(
        "Rejected nonconsecutive sequences:",
        report["total_rejected_nonconsecutive_sequences"]
    )
    print(
        "Rejected invalid OHLC sequences:",
        report["total_rejected_invalid_ohlc_sequences"]
    )
    print("Output:", RUN_DIR)
    print("Report:", report_path)

    if report["failures"]:
        print("\nFAILURES:")
        for failure in report["failures"]:
            print(failure["file"], failure["error"])


if __name__ == "__main__":
    main()

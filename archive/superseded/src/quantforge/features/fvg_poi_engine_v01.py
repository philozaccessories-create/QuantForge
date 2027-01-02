from pathlib import Path
from datetime import datetime, timezone
import json
import numpy as np
import pandas as pd

ROOT = Path.home() / "QuantForge"
INPUT = ROOT / "data/features/multi_timeframe_structure_v03/20261221_105144"
OUTPUT = ROOT / "data/features/fvg_poi_v01"
REPORTS = ROOT / "reports/market_behaviour"

TIMEFRAME_MINUTES = {
    "M1": 1, "M5": 5, "M15": 15,
    "H1": 60, "H4": 240, "D1": 1440,
    "W1": 10080,
}

RUN_ID = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
RUN_DIR = OUTPUT / RUN_ID
RUN_DIR.mkdir(parents=True, exist_ok=True)
REPORTS.mkdir(parents=True, exist_ok=True)


def bar_close_times(open_times, timeframe):
    """Calculate when each source candle becomes fully available."""
    if timeframe == "MN1":
        return open_times + pd.DateOffset(months=1)

    if timeframe in TIMEFRAME_MINUTES:
        return open_times + pd.to_timedelta(
            TIMEFRAME_MINUTES[timeframe], unit="min"
        )

    raise ValueError(f"Unsupported timeframe: {timeframe}")


def detect_fvgs(df, symbol, timeframe, source_path):
    required = {"open", "high", "low", "close", "available_at_utc"}
    missing = required - set(df.columns)

    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")

    if len(df) < 3:
        return []

    times = pd.to_datetime(df["available_at_utc"], utc=True)

    if times.isna().any():
        raise ValueError("Invalid candle availability timestamps")

    if not times.is_monotonic_increasing:
        raise ValueError("Input chronology is not increasing; refusing to sort")

    if times.duplicated().any():
        raise ValueError("Duplicate candle timestamps; refusing to deduplicate")

    o = pd.to_numeric(df["open"], errors="coerce").to_numpy()
    h = pd.to_numeric(df["high"], errors="coerce").to_numpy()
    l = pd.to_numeric(df["low"], errors="coerce").to_numpy()
    c = pd.to_numeric(df["close"], errors="coerce").to_numpy()

    valid = (
        np.isfinite(o) & np.isfinite(h) &
        np.isfinite(l) & np.isfinite(c) &
        (h >= l)
    )

    close_times = bar_close_times(times, timeframe)
    events = []

    for i in range(2, len(df)):
        first = i - 2
        third = i

        if not (valid[first] and valid[i]):
            continue

        direction = None
        lower = None
        upper = None

        # Bullish FVG: third candle low is above first candle high.
        if l[third] > h[first]:
            direction = "bullish"
            lower = h[first]
            upper = l[third]

        # Bearish FVG: third candle high is below first candle low.
        elif h[third] < l[first]:
            direction = "bearish"
            lower = h[third]
            upper = l[first]

        if direction is None:
            continue

        midpoint = (lower + upper) / 2.0

        event = {
            "fvg_id": (
                f"{symbol}_{timeframe}_{times.iloc[third].strftime('%Y%m%dT%H%M%S')}"
                f"_{direction}"
            ),
            "symbol": symbol,
            "timeframe": timeframe,
            "direction": direction,
            "fvg_type": "BISI" if direction == "bullish" else "SIBI",
            "first_candle_time_utc": times.iloc[first],
            "middle_candle_time_utc": times.iloc[first + 1],
            "formation_candle_time_utc": times.iloc[third],
            "available_at_utc": close_times.iloc[third],
            "lower_price": float(lower),
            "upper_price": float(upper),
            "consequent_encroachment": float(midpoint),
            "gap_size": float(upper - lower),
            "formation_candle_open": float(o[third]),
            "formation_candle_close": float(c[third]),
            "formation_candle_high": float(h[third]),
            "formation_candle_low": float(l[third]),
            "source_file": str(source_path),
            "source_id": (
                str(df["source_id"].iloc[third])
                if "source_id" in df.columns else None
            ),
            "poi_class": "FVG",
            "poi_priority": 1,
            "entry_signal": False,
            "lifecycle_status": "formation_detected",
            "lifecycle_note": (
                "Subsequent mitigation and invalidation are not evaluated "
                "in this formation-only version."
            ),
        }

        events.append(event)

    return events


def main():
    if not INPUT.exists():
        raise FileNotFoundError(f"Input directory not found: {INPUT}")

    files = sorted(INPUT.glob("*/timeframes/*_structure_v02.parquet"))

    if not files:
        raise RuntimeError("No timeframe structure Parquet files found")

    report = {
        "engine": "FVG_POI_ENGINE_V0.1",
        "run_id": RUN_ID,
        "input_directory": str(INPUT),
        "output_directory": str(RUN_DIR),
        "source_rule": "TTrades FVG three-candle non-overlap definition",
        "files_found": len(files),
        "files_processed": 0,
        "files_failed": 0,
        "instruments": {},
        "failures": [],
        "limitations": [
            "This version detects FVG formation only.",
            "Mitigation, CE breach and full inversion are not yet evaluated.",
            "POI priority is recorded, but protected-swing-to-current-range "
            "selection is not yet implemented.",
            "An FVG is not an entry signal.",
            "No minimum gap-size or displacement threshold has been invented.",
            "Input candles are not sorted, deduplicated or modified.",
        ],
    }

    for path in files:
        try:
            symbol = path.parent.parent.name

            # Expected filename: SYMBOL_TIMEFRAME_structure_v02.parquet
            parts = path.stem.split("_")
            valid_timeframes = {
                "M1", "M5", "M15", "H1", "H4", "D1", "W1", "MN1"
            }

            if len(parts) < 4 or parts[0] != symbol or parts[2] != "structure":
                raise ValueError(f"Unexpected structure filename: {path.name}")

            timeframe = parts[1]

            if timeframe not in valid_timeframes:
                raise ValueError(f"Invalid timeframe in filename: {path.name}")

            df = pd.read_parquet(path)

            # Cross-check the filename against dataset metadata when available.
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

            events = detect_fvgs(df, symbol, timeframe, path)

            out_dir = RUN_DIR / symbol
            out_dir.mkdir(parents=True, exist_ok=True)

            out_file = out_dir / f"{symbol}_{timeframe}_fvgs_v01.parquet"
            event_df = pd.DataFrame(events)

            if event_df.empty:
                event_df = pd.DataFrame(columns=[
                    "fvg_id", "symbol", "timeframe", "direction",
                    "fvg_type", "first_candle_time_utc",
                    "middle_candle_time_utc", "formation_candle_time_utc",
                    "available_at_utc", "lower_price", "upper_price",
                    "consequent_encroachment", "gap_size",
                    "formation_candle_open", "formation_candle_close",
                    "formation_candle_high", "formation_candle_low",
                    "source_file", "source_id", "poi_class",
                    "poi_priority", "entry_signal", "lifecycle_status",
                    "lifecycle_note"
                ])

            event_df.to_parquet(out_file, index=False)

            key = f"{symbol}_{timeframe}"
            report["instruments"][key] = {
                "input_rows": len(df),
                "fvg_count": len(events),
                "bullish_count": sum(
                    e["direction"] == "bullish" for e in events
                ),
                "bearish_count": sum(
                    e["direction"] == "bearish" for e in events
                ),
                "output": str(out_file),
            }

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

    report_path = (
        REPORTS / f"fvg_poi_v01_{RUN_ID}.json"
    )
    report_path.write_text(json.dumps(report, indent=2, default=str))

    print("\nFVG / POI ENGINE v0.1 COMPLETE")
    print("=" * 55)
    print("Files found:", report["files_found"])
    print("Files processed:", report["files_processed"])
    print("Files failed:", report["files_failed"])
    print("Total FVGs:", report["total_fvgs"])
    print("Bullish:", report["total_bullish"])
    print("Bearish:", report["total_bearish"])
    print("Output:", RUN_DIR)
    print("Report:", report_path)

    if report["failures"]:
        print("\nFAILURES:")
        for failure in report["failures"]:
            print(failure["file"], failure["error"])


if __name__ == "__main__":
    main()

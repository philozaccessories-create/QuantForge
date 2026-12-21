from pathlib import Path
from datetime import datetime, timezone
import json
import pandas as pd
import numpy as np

ROOT = Path.home() / "QuantForge"
INPUT = ROOT / "data/features/fvg_poi_v02/20261221_114810"
REPORT_DIR = ROOT / "reports/market_behaviour"

STAMP = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
OUTPUT = ROOT / f"data/features/fvg_lifecycle_v01/{STAMP}"
REPORT_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT.mkdir(parents=True, exist_ok=True)

def utc_series(values):
    return pd.to_datetime(values, utc=True, errors="coerce")

def load_candles(path):
    df = pd.read_parquet(path)

    if "timestamp_utc" in df.columns:
        ts = utc_series(df["timestamp_utc"])
    elif isinstance(df.index, pd.DatetimeIndex):
        ts = utc_series(df.index)
    else:
        raise ValueError("No timestamp_utc column or DatetimeIndex")

    lookup = {str(c).lower(): c for c in df.columns}
    required = ["open", "high", "low", "close"]
    missing = [c for c in required if c not in lookup]
    if missing:
        raise ValueError(f"Missing OHLC columns: {missing}")

    candles = pd.DataFrame({
        "timestamp": ts,
        "open": pd.to_numeric(df[lookup["open"]], errors="coerce").to_numpy(),
        "high": pd.to_numeric(df[lookup["high"]], errors="coerce").to_numpy(),
        "low": pd.to_numeric(df[lookup["low"]], errors="coerce").to_numpy(),
        "close": pd.to_numeric(df[lookup["close"]], errors="coerce").to_numpy(),
    }).dropna()

    candles = candles.sort_values("timestamp", kind="stable")
    candles = candles.drop_duplicates("timestamp", keep="last")

    return candles.reset_index(drop=True)


def evaluate_fvg(fvg, candles):
    direction = str(fvg["direction"]).lower()
    lower = float(fvg["lower_price"])
    upper = float(fvg["upper_price"])
    ce = float(fvg["consequent_encroachment"])
    formation_time = pd.Timestamp(fvg["available_at_utc"])

    result = {
        "first_revisit_utc": None,
        "first_ce_touch_utc": None,
        "first_ce_close_breach_utc": None,
        "invalidation_utc": None,
        "inversion_utc": None,
        "inversion_retest_utc": None,
        "bars_after_formation": 0,
        "lifecycle_status": "active_unvisited",
        "ce_status": "not_revisited",
        "invalidation_status": "not_invalidated",
        "inversion_status": "not_inverted",
        "lifecycle_note": "",
    }

    # Only candles after the FVG became available may affect its lifecycle.
    future = candles.loc[candles["timestamp"] > formation_time]
    result["bars_after_formation"] = len(future)

    if future.empty:
        result["lifecycle_note"] = "No later source candles available."
        return result

    for row in future.itertuples(index=False):
        ts = row.timestamp
        high, low, close = row.high, row.low, row.close

        # A revisit means the candle range overlaps the FVG zone.
        overlaps = low <= upper and high >= lower

        if overlaps and result["first_revisit_utc"] is None:
            result["first_revisit_utc"] = ts.isoformat()
            result["lifecycle_status"] = "revisited"

        # CE interaction is a separate event.
        if low <= ce <= high and result["first_ce_touch_utc"] is None:
            result["first_ce_touch_utc"] = ts.isoformat()
            result["ce_status"] = "touched"

        # Directional close beyond CE.
        if direction == "bullish":
            ce_breach = close < ce
            full_breach = close < lower
        elif direction == "bearish":
            ce_breach = close > ce
            full_breach = close > upper
        else:
            result["lifecycle_status"] = "data_error"
            result["lifecycle_note"] = f"Unknown direction: {direction}"
            return result

        if ce_breach and result["first_ce_close_breach_utc"] is None:
            result["first_ce_close_breach_utc"] = ts.isoformat()
            result["ce_status"] = "close_breached"

        # TTrades describes invalidation at CE breach or a close
        # fully through the FVG. Track the first invalidation separately.
        if (ce_breach or full_breach) and result["invalidation_utc"] is None:
            result["invalidation_utc"] = ts.isoformat()
            result["invalidation_status"] = (
                "full_gap_close" if full_breach else "ce_close_breach"
            )
            result["lifecycle_status"] = "invalidated"

        # Inversion requires a close through the entire FVG.
        if full_breach and result["inversion_utc"] is None:
            result["inversion_utc"] = ts.isoformat()
            result["inversion_status"] = (
                "bearish_fvg_inverted_to_support"
                if direction == "bearish"
                else "bullish_fvg_inverted_to_resistance"
            )
            result["lifecycle_status"] = "inverted"
            inversion_time = ts

            # Retest must occur on a later candle, not the inversion candle.
            later = future.loc[future["timestamp"] > inversion_time]
            retest = later.loc[
                (later["low"] <= upper) & (later["high"] >= lower)
            ]

            if not retest.empty:
                result["inversion_retest_utc"] = (
                    retest.iloc[0]["timestamp"].isoformat()
                )
                result["lifecycle_status"] = "inversion_retested"

            break

    if result["lifecycle_status"] == "active_unvisited":
        result["lifecycle_note"] = "No revisit detected in available source history."
    elif result["lifecycle_status"] == "revisited":
        result["lifecycle_note"] = "FVG revisited; no invalidation detected."
    elif result["lifecycle_status"] == "invalidated":
        result["lifecycle_note"] = "Invalidation detected; full-gap inversion not confirmed."
    elif result["lifecycle_status"] in ("inverted", "inversion_retested"):
        result["lifecycle_note"] = "Full-gap close-through confirmed inversion."

    return result


def main():
    files = sorted(INPUT.rglob("*.parquet"))
    if not files:
        raise RuntimeError(f"No FVG parquet files found in {INPUT}")

    candle_cache = {}
    output_frames = []
    errors = []
    total = 0

    for file in files:
        try:
            fvgs = pd.read_parquet(file)
        except Exception as exc:
            errors.append(f"FVG file read failed: {file}: {exc}")
            continue

        required = {
            "fvg_id", "symbol", "timeframe", "direction",
            "available_at_utc", "lower_price", "upper_price",
            "consequent_encroachment", "source_file"
        }
        missing = required - set(fvgs.columns)
        if missing:
            errors.append(f"{file}: missing columns {sorted(missing)}")
            continue

        results = []

        for fvg in fvgs.to_dict("records"):
            source = str(fvg["source_file"])

            try:
                if source not in candle_cache:
                    candle_cache[source] = load_candles(Path(source))

                lifecycle = evaluate_fvg(fvg, candle_cache[source])
                results.append(lifecycle)

            except Exception as exc:
                errors.append(f"{fvg.get('fvg_id')}: {exc}")
                results.append({
                    "lifecycle_status": "processing_error",
                    "lifecycle_note": str(exc)
                })

        result_df = pd.DataFrame(results, index=fvgs.index)
        output_df = pd.concat([fvgs, result_df], axis=1)

        relative = file.relative_to(INPUT)
        destination = OUTPUT / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        # Remove duplicate columns, keeping the newly calculated lifecycle values.
        output_df = output_df.loc[:, ~output_df.columns.duplicated(keep="last")]

        output_df.to_parquet(destination, index=False)

        output_frames.append(output_df)
        total += len(output_df)

        print(f"Processed {relative}: {len(output_df):,} FVGs")

    if not output_frames:
        raise RuntimeError("No FVG datasets were successfully processed.")

    combined = pd.concat(output_frames, ignore_index=True)

    # Separate event ledger: one row per detected lifecycle event.
    event_columns = [
        "first_revisit_utc", "first_ce_touch_utc",
        "first_ce_close_breach_utc", "invalidation_utc",
        "inversion_utc", "inversion_retest_utc"
    ]
    identity = ["fvg_id", "symbol", "timeframe", "direction"]

    events = []
    for row in combined[identity + event_columns].to_dict("records"):
        for column in event_columns:
            if pd.notna(row[column]):
                events.append({
                    **{k: row[k] for k in identity},
                    "event_type": column,
                    "event_time_utc": row[column]
                })

    event_df = pd.DataFrame(events)
    event_df.to_parquet(OUTPUT / "fvg_lifecycle_events.parquet", index=False)

    status_counts = combined["lifecycle_status"].value_counts(
        dropna=False
    ).to_dict()
    ce_counts = combined["ce_status"].value_counts(
        dropna=False
    ).to_dict()
    inversion_counts = combined["inversion_status"].value_counts(
        dropna=False
    ).to_dict()

    report = {
        "engine": "FVG_LIFECYCLE_ENGINE",
        "version": "v0.1",
        "input": str(INPUT),
        "output": str(OUTPUT),
        "fvg_records_processed": total,
        "source_candle_files_loaded": len(candle_cache),
        "lifecycle_status_counts": {
            str(k): int(v) for k, v in status_counts.items()
        },
        "ce_status_counts": {
            str(k): int(v) for k, v in ce_counts.items()
        },
        "inversion_status_counts": {
            str(k): int(v) for k, v in inversion_counts.items()
        },
        "event_records": len(event_df),
        "processing_errors": len(errors),
        "errors": errors[:100],
        "limitations": [
            "No grouped-zone merging of nearby FVGs yet.",
            "Revisit is defined as candle-range overlap with the FVG.",
            "CE touch and CE close breach are separate events.",
            "Inversion requires a close beyond the far FVG boundary.",
            "Inversion retest is recorded, not treated as an entry signal.",
            "Only candles in each FVG's original source timeframe are evaluated.",
            "No trade profitability or probability is inferred."
        ]
    }

    report["status"] = (
        "PROCESSED_WITHOUT_ERRORS" if not errors
        else "PROCESSED_WITH_ERRORS"
    )

    report_path = REPORT_DIR / f"fvg_lifecycle_v01_{STAMP}.json"
    with open(report_path, "w") as f:
        json.dump(report, f, indent=2, default=str)

    print("\n=== FVG LIFECYCLE ENGINE v0.1 ===")
    print("FVG records:", f"{total:,}")
    print("Source candle files:", len(candle_cache))
    print("Lifecycle states:", report["lifecycle_status_counts"])
    print("CE states:", report["ce_status_counts"])
    print("Inversion states:", report["inversion_status_counts"])
    print("Event records:", len(event_df))
    print("Processing errors:", len(errors))
    print("STATUS:", report["status"])
    print("OUTPUT:", OUTPUT)
    print("REPORT:", report_path)

    if errors:
        print("\nFIRST ERRORS:")
        for error in errors[:20]:
            print("-", error)


if __name__ == "__main__":
    main()

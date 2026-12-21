from pathlib import Path
from datetime import datetime, timezone
import json

import pandas as pd


ROOT = Path.home() / "QuantForge"
INPUT_ROOT = ROOT / "data/features/structure_primitives_v01"
OUTPUT_ROOT = ROOT / "data/features/structure_hierarchy_v02"
REPORT_ROOT = ROOT / "reports/market_behaviour"

VERSION = "structure_hierarchy_v02"

SOURCE = (
    "TTrades - Advanced Market Structure Simplified "
    "(short-term and intermediate-term definitions)"
)


def utc_string(value):
    if pd.isna(value):
        return None
    return pd.Timestamp(value).isoformat()


def get_pivots(df, direction):
    if direction == "low":
        flag = "swing_low_confirmed"
        timestamp_col = "swing_low_pivot_timestamp"
        price_col = "swing_low_price"
    else:
        flag = "swing_high_confirmed"
        timestamp_col = "swing_high_pivot_timestamp"
        price_col = "swing_high_price"

    required = [flag, timestamp_col, price_col]
    missing = [c for c in required if c not in df.columns]

    if missing:
        raise ValueError(f"Missing {direction} columns: {missing}")

    events = []

    for pos in range(len(df)):
        if not bool(df.iloc[pos][flag]):
            continue

        pivot_time = df.iloc[pos][timestamp_col]
        price = df.iloc[pos][price_col]

        if pd.isna(pivot_time) or pd.isna(price):
            continue

        events.append({
            "confirmation_pos": pos,
            "confirmation_time": df.iloc[pos]["timestamp_utc"],
            "pivot_time": pd.Timestamp(pivot_time),
            "price": float(price),
        })

    return events


def mark_event(output, pos, prefix, event):
    output.at[pos, f"{prefix}_confirmed"] = True
    output.at[pos, f"{prefix}_pivot_timestamp"] = event["pivot_time"]
    output.at[pos, f"{prefix}_price"] = event["price"]
    output.at[pos, f"{prefix}_available_at_utc"] = (
        output.iloc[pos]["timestamp_utc"]
    )


def classify_short_term(pivots, direction, output):
    """
    A short-term low is a swing low with a higher swing low
    on each side.

    A short-term high is a swing high with a lower swing high
    on each side.

    The classification becomes available only when the
    right-hand neighbouring swing has been confirmed.
    """
    results = []

    for i in range(1, len(pivots) - 1):
        left = pivots[i - 1]
        centre = pivots[i]
        right = pivots[i + 1]

        if direction == "low":
            valid = (
                centre["price"] < left["price"]
                and centre["price"] < right["price"]
            )
            prefix = "short_term_low"
        else:
            valid = (
                centre["price"] > left["price"]
                and centre["price"] > right["price"]
            )
            prefix = "short_term_high"

        if not valid:
            continue

        event = {
            **centre,
            "available_pos": right["confirmation_pos"],
            "available_time": right["confirmation_time"],
            "left_neighbour_price": left["price"],
            "right_neighbour_price": right["price"],
        }

        mark_event(output, event["available_pos"], prefix, event)
        results.append(event)

    return results


def classify_intermediate_term(short_events, direction, output):
    """
    Intermediate-term low: centre short-term low is lower than
    both neighbouring short-term lows.

    Intermediate-term high: centre short-term high is higher than
    both neighbouring short-term highs.

    Availability is delayed until the right-hand structure confirms.
    """
    results = []

    for i in range(1, len(short_events) - 1):
        left = short_events[i - 1]
        centre = short_events[i]
        right = short_events[i + 1]

        if direction == "low":
            valid = (
                centre["price"] < left["price"]
                and centre["price"] < right["price"]
            )
            prefix = "intermediate_term_low"
        else:
            valid = (
                centre["price"] > left["price"]
                and centre["price"] > right["price"]
            )
            prefix = "intermediate_term_high"

        if not valid:
            continue

        event = {
            **centre,
            "available_pos": right["available_pos"],
            "available_time": right["available_time"],
            "left_neighbour_price": left["price"],
            "right_neighbour_price": right["price"],
        }

        mark_event(output, event["available_pos"], prefix, event)
        results.append(event)

    return results


def initialise_columns(df):
    boolean_columns = [
        "short_term_low_confirmed",
        "short_term_high_confirmed",
        "intermediate_term_low_confirmed",
        "intermediate_term_high_confirmed",
    ]

    for col in boolean_columns:
        df[col] = False

    for prefix in [
        "short_term_low",
        "short_term_high",
        "intermediate_term_low",
        "intermediate_term_high",
    ]:
        df[f"{prefix}_pivot_timestamp"] = pd.Series(
            pd.NaT, index=df.index, dtype="datetime64[ns, UTC]"
        )
        df[f"{prefix}_price"] = float("nan")
        df[f"{prefix}_available_at_utc"] = pd.Series(
            pd.NaT, index=df.index, dtype="datetime64[ns, UTC]"
        )

    return df


def process_file(path, output_dir):
    df = pd.read_parquet(path)

    if "timestamp_utc" not in df.columns:
        raise ValueError("timestamp_utc column missing")

    df["timestamp_utc"] = pd.to_datetime(
        df["timestamp_utc"], utc=True
    )

    if df["timestamp_utc"].duplicated().any():
        raise ValueError("Duplicate timestamps detected; refusing to process")

    if not df["timestamp_utc"].is_monotonic_increasing:
        raise ValueError("Input is not chronological; refusing to reorder")

    output = initialise_columns(df.copy())

    low_pivots = get_pivots(df, "low")
    high_pivots = get_pivots(df, "high")

    short_lows = classify_short_term(
        low_pivots, "low", output
    )
    short_highs = classify_short_term(
        high_pivots, "high", output
    )

    intermediate_lows = classify_intermediate_term(
        short_lows, "low", output
    )
    intermediate_highs = classify_intermediate_term(
        short_highs, "high", output
    )

    output["hierarchy_version"] = VERSION
    output["hierarchy_source"] = SOURCE

    # Every event must become available no earlier than
    # the timestamp on the row where it is recorded.
    availability_columns = [
        "short_term_low_available_at_utc",
        "short_term_high_available_at_utc",
        "intermediate_term_low_available_at_utc",
        "intermediate_term_high_available_at_utc",
    ]

    for col in availability_columns:
        if (output[col].notna()).any():
            if (
                output.loc[output[col].notna(), col]
                < output.loc[output[col].notna(), "timestamp_utc"]
            ).any():
                raise ValueError(
                    f"Look-ahead availability error in {col}"
                )

    output_dir.mkdir(parents=True, exist_ok=True)

    symbol = (
        str(df["symbol"].iloc[0])
        if "symbol" in df.columns and len(df)
        else path.stem.split("_")[0]
    )

    output_path = output_dir / (
        f"{symbol}_structure_hierarchy_v02.parquet"
    )

    output.to_parquet(output_path, index=False)

    return {
        "symbol": symbol,
        "input_file": str(path),
        "output_file": str(output_path),
        "rows": len(output),
        "swing_lows": len(low_pivots),
        "swing_highs": len(high_pivots),
        "short_term_lows": len(short_lows),
        "short_term_highs": len(short_highs),
        "intermediate_term_lows": len(intermediate_lows),
        "intermediate_term_highs": len(intermediate_highs),
    }


def main():
    run_id = datetime.now(timezone.utc).strftime(
        "%Y%m%d_%H%M%S"
    )

    output_dir = OUTPUT_ROOT / run_id
    report_dir = REPORT_ROOT
    report_dir.mkdir(parents=True, exist_ok=True)

    files = sorted(
        INPUT_ROOT.rglob("*_structure_v01.parquet")
    )

    if not files:
        raise FileNotFoundError(
            f"No structure primitive Parquet files found in {INPUT_ROOT}"
        )

    results = []
    errors = []

    print("\nSTRUCTURE HIERARCHY ENGINE v0.2")
    print("=" * 48)

    for path in files:
        try:
            result = process_file(path, output_dir)
            results.append(result)

            print(
                f"{result['symbol']}: "
                f"ST lows={result['short_term_lows']} | "
                f"ST highs={result['short_term_highs']} | "
                f"IT lows={result['intermediate_term_lows']} | "
                f"IT highs={result['intermediate_term_highs']}"
            )

        except Exception as exc:
            errors.append({
                "file": str(path),
                "error": str(exc),
            })
            print(f"FAILED: {path.name}: {exc}")

    report = {
        "version": VERSION,
        "run_id": run_id,
        "source": SOURCE,
        "method": {
            "short_term": (
                "Swing low with higher swing lows on both sides; "
                "swing high with lower swing highs on both sides."
            ),
            "intermediate_term": (
                "Short-term structure with another short-term "
                "structure on each side."
            ),
            "long_term": (
                "Not implemented: requires verified higher-timeframe "
                "reaction context."
            ),
            "availability": (
                "Classification recorded only when the right-hand "
                "confirming structure is available."
            ),
        },
        "results": results,
        "errors": errors,
        "limitations": [
            "Intermediate-term price ordering is not imposed because "
            "the reviewed source describes neighbouring short-term "
            "structures but does not specify a separate price threshold.",
            "Long-term structure is not implemented.",
            "These are structural classifications, not trade signals.",
            "No profitability or predictive edge is implied.",
        ],
    }

    report_path = report_dir / (
        f"structure_hierarchy_v02_{run_id}.json"
    )

    with open(report_path, "w") as f:
        json.dump(report, f, indent=2, default=str)

    print("\n" + "=" * 48)
    print("STRUCTURE HIERARCHY ENGINE v0.2 COMPLETE")
    print(f"Files processed: {len(results)}")
    print(f"Failures: {len(errors)}")
    print(f"Output: {output_dir}")
    print(f"Report: {report_path}")


if __name__ == "__main__":
    main()

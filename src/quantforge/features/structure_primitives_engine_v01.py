from pathlib import Path
from datetime import datetime, timezone
import json
import pandas as pd

ROOT = Path.home() / "QuantForge"
INPUT = ROOT / "data" / "canonical"
OUTPUT = ROOT / "data" / "features" / "structure_primitives_v01"
REPORTS = ROOT / "reports" / "market_behaviour"

VERSION = "structure_primitives_v0.1"

SOURCES = {
    "relevant_swings": {
        "title": "Relevant Swings: Which Swing Highs and Lows Matter in Trading?",
        "dropbox_id": "id:D-mBjrbN8HoAAAAAAAAAfA",
        "pages": "3-7",
    },
    "cisd": {
        "title": "Understanding Change in State of Delivery (CISD)",
        "dropbox_id": "id:D-mBjrbN8HoAAAAAAAAASw",
        "pages": "3-5",
    },
    "market_structure": {
        "title": "Understanding Basic Market Structure in Trading",
        "dropbox_id": "id:D-mBjrbN8HoAAAAAAAAAdQ",
        "pages": "3-6",
    },
}

REQUIRED = [
    "timestamp_utc", "open", "high", "low", "close"
]


def detect_structures(df):
    df = df.copy()

    # Do not silently reorder or deduplicate source data.
    if not df["timestamp_utc"].is_monotonic_increasing:
        raise ValueError("Input timestamps are not chronological.")

    if df["timestamp_utc"].duplicated().any():
        raise ValueError(
            "Duplicate timestamps detected. Resolve upstream before "
            "structural calculations; original data was not modified."
        )

    # ---------------------------------------------------------
    # 1. LOCAL SWING CANDIDATES
    # Source: Relevant Swings, pages 3-4.
    #
    # Bullish swing low:
    # The candle's low is below the lows on either side.
    #
    # Bearish swing high:
    # The candle's high is above the highs on either side.
    #
    # A pivot is only confirmed when the right-hand candle closes.
    # Therefore, its availability timestamp is one bar later.
    # ---------------------------------------------------------

    previous_low = df["low"].shift(1)
    next_low = df["low"].shift(-1)

    previous_high = df["high"].shift(1)
    next_high = df["high"].shift(-1)

    df["swing_low_candidate"] = (
        (df["low"] < previous_low) &
        (df["low"] < next_low)
    ).fillna(False)

    df["swing_high_candidate"] = (
        (df["high"] > previous_high) &
        (df["high"] > next_high)
    ).fillna(False)

    df["swing_low_confirmed"] = (
        df["swing_low_candidate"].shift(1).fillna(False)
    ).astype(bool)

    df["swing_high_confirmed"] = (
        df["swing_high_candidate"].shift(1).fillna(False)
    ).astype(bool)

    # Record the original pivot time separately from confirmation time.
    df["swing_low_pivot_timestamp"] = (
        df["timestamp_utc"].where(df["swing_low_candidate"]).shift(1)
    )

    df["swing_high_pivot_timestamp"] = (
        df["timestamp_utc"].where(df["swing_high_candidate"]).shift(1)
    )

    df["swing_low_price"] = (
        df["low"].where(df["swing_low_candidate"]).shift(1)
    )

    df["swing_high_price"] = (
        df["high"].where(df["swing_high_candidate"]).shift(1)
    )

    # ---------------------------------------------------------
    # 2. CISD EVENTS
    # Source: Understanding CISD, pages 3-5.
    #
    # Bearish:
    # A sequence of up-close candles followed by a close below
    # the opening price of the FIRST candle in that sequence.
    #
    # Bullish:
    # A sequence of down-close candles followed by a close above
    # the opening price of the FIRST candle in that sequence.
    #
    # The source does not specify a universal numerical minimum
    # sequence length. We preserve the sequence length as data.
    # ---------------------------------------------------------

    bullish_candle = df["close"] > df["open"]
    bearish_candle = df["close"] < df["open"]

    bearish_cisd = [False] * len(df)
    bullish_cisd = [False] * len(df)

    bearish_sequence_length = [0] * len(df)
    bullish_sequence_length = [0] * len(df)

    bearish_reference_open = [float("nan")] * len(df)
    bullish_reference_open = [float("nan")] * len(df)

    for i in range(1, len(df)):
        # Previous bullish candle sequence -> bearish CISD.
        if bullish_candle.iloc[i - 1]:
            j = i - 1
            while j > 0 and bullish_candle.iloc[j - 1]:
                j -= 1

            first_open = float(df["open"].iloc[j])
            sequence_length = i - j

            bearish_sequence_length[i] = sequence_length
            bearish_reference_open[i] = first_open

            if float(df["close"].iloc[i]) < first_open:
                bearish_cisd[i] = True

        # Previous bearish candle sequence -> bullish CISD.
        if bearish_candle.iloc[i - 1]:
            j = i - 1
            while j > 0 and bearish_candle.iloc[j - 1]:
                j -= 1

            first_open = float(df["open"].iloc[j])
            sequence_length = i - j

            bullish_sequence_length[i] = sequence_length
            bullish_reference_open[i] = first_open

            if float(df["close"].iloc[i]) > first_open:
                bullish_cisd[i] = True

    df["bearish_cisd"] = bearish_cisd
    df["bullish_cisd"] = bullish_cisd

    df["bearish_cisd_sequence_length"] = bearish_sequence_length
    df["bullish_cisd_sequence_length"] = bullish_sequence_length

    df["bearish_cisd_reference_open"] = bearish_reference_open
    df["bullish_cisd_reference_open"] = bullish_reference_open

    # ---------------------------------------------------------
    # 3. BASIC STRUCTURAL RELATIONSHIPS
    # Source: Basic Market Structure, pages 3-6.
    #
    # Compare confirmed pivot prices with the previous confirmed
    # pivot of the same type.
    # ---------------------------------------------------------

    low_prices = df["swing_low_price"].where(df["swing_low_confirmed"])
    high_prices = df["swing_high_price"].where(df["swing_high_confirmed"])

    previous_confirmed_low = low_prices.ffill().shift(1)
    previous_confirmed_high = high_prices.ffill().shift(1)

    df["higher_swing_low"] = (
        df["swing_low_confirmed"] &
        (low_prices > previous_confirmed_low)
    ).fillna(False)

    df["lower_swing_low"] = (
        df["swing_low_confirmed"] &
        (low_prices < previous_confirmed_low)
    ).fillna(False)

    df["higher_swing_high"] = (
        df["swing_high_confirmed"] &
        (high_prices > previous_confirmed_high)
    ).fillna(False)

    df["lower_swing_high"] = (
        df["swing_high_confirmed"] &
        (high_prices < previous_confirmed_high)
    ).fillna(False)

    # Provenance and version fields.
    df["structure_version"] = VERSION
    df["structure_source"] = "TTrades source model"
    df["structure_source_ids"] = json.dumps(
        [v["dropbox_id"] for v in SOURCES.values()]
    )

    return df


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    REPORTS.mkdir(parents=True, exist_ok=True)

    run_id = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    run_output = OUTPUT / run_id
    run_output.mkdir(parents=True, exist_ok=True)

    results = []
    errors = []

    files = sorted(INPUT.glob("*/*.parquet"))

    print(f"Found {len(files)} canonical Parquet files.")

    for path in files:
        symbol = path.parent.name

        try:
            df = pd.read_parquet(path)

            missing = [c for c in REQUIRED if c not in df.columns]
            if missing:
                raise ValueError(f"Missing required columns: {missing}")

            df["timestamp_utc"] = pd.to_datetime(
                df["timestamp_utc"], utc=True
            )

            result = detect_structures(df)

            destination = run_output / f"{symbol}_structure_v01.parquet"
            result.to_parquet(destination, index=False)

            stats = {
                "symbol": symbol,
                "input_rows": len(df),
                "swing_highs_confirmed": int(
                    result["swing_high_confirmed"].sum()
                ),
                "swing_lows_confirmed": int(
                    result["swing_low_confirmed"].sum()
                ),
                "bearish_cisd_events": int(
                    result["bearish_cisd"].sum()
                ),
                "bullish_cisd_events": int(
                    result["bullish_cisd"].sum()
                ),
                "higher_swing_highs": int(
                    result["higher_swing_high"].sum()
                ),
                "higher_swing_lows": int(
                    result["higher_swing_low"].sum()
                ),
                "output": str(destination),
            }

            results.append(stats)

            print(
                f"{symbol}: {len(df):,} rows | "
                f"SH {stats['swing_highs_confirmed']:,} | "
                f"SL {stats['swing_lows_confirmed']:,} | "
                f"Bear CISD {stats['bearish_cisd_events']:,} | "
                f"Bull CISD {stats['bullish_cisd_events']:,}"
            )

        except Exception as exc:
            errors.append({
                "file": str(path),
                "error": str(exc),
            })
            print(f"FAILED: {symbol}: {exc}")

    report = {
        "engine": VERSION,
        "run_id": run_id,
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "source_documents": SOURCES,
        "methodology": {
            "swing_confirmation": (
                "One candle on either side; pivot becomes available "
                "only after the right-hand candle closes."
            ),
            "cisd": (
                "Close through the first candle's open in the "
                "preceding consecutive opposing candle sequence."
            ),
            "relevant_swing_classification": (
                "Not yet implemented. Requires higher-timeframe "
                "three-candle relevance window and separation assessment."
            ),
            "protected_swing_classification": (
                "Not yet implemented. Requires source-specific "
                "CISD/structure confirmation."
            ),
        },
        "results": results,
        "errors": errors,
        "raw_data_modified": False,
        "limitations": [
            "CISD minimum sequence length is not numerically specified by the source.",
            "Swing candidates are not automatically relevant or protected swings.",
            "Higher-timeframe relevance filtering is not yet implemented.",
            "No trade entries, stops or targets are generated by this engine.",
            "Pivot prices are backdated for reference; confirmation timestamps must be used for live availability.",
        ],
    }

    report_path = REPORTS / f"structure_primitives_v01_{run_id}.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n")

    print("\nSTRUCTURE PRIMITIVES ENGINE v0.1")
    print("--------------------------------")
    print(f"Successful datasets: {len(results)}")
    print(f"Failed datasets: {len(errors)}")
    print(f"Report: {report_path}")
    print(f"Outputs: {run_output}")
    print("Original canonical datasets were not modified.")


if __name__ == "__main__":
    main()

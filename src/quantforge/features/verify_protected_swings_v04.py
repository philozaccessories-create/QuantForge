from pathlib import Path
import json
import numpy as np
import pandas as pd

HOME = Path.home()

EVENT_ROOT = (
    HOME / "QuantForge/data/features/protected_swings_v04/20261221_054136"
)

M1_ROOT = (
    HOME / "QuantForge/data/features/structure_primitives_v01/20261221_044955"
)

REPORT_ROOT = HOME / "QuantForge/reports/market_behaviour"
REPORT_ROOT.mkdir(parents=True, exist_ok=True)

all_results = []
summary = {}

for event_path in sorted(EVENT_ROOT.glob("*.parquet")):

    symbol = event_path.name.split("_")[0]

    candidates = list(M1_ROOT.rglob(f"{symbol}_structure_v01.parquet"))

    if not candidates:
        print(f"{symbol}: M1 structure file not found")
        continue

    events = pd.read_parquet(event_path)
    df = pd.read_parquet(candidates[0])

    df["timestamp_utc"] = pd.to_datetime(
        df["timestamp_utc"], utc=True
    )
    df = df.set_index("timestamp_utc")

    if not df.index.is_monotonic_increasing:
        raise ValueError(f"{symbol}: M1 timestamps are not chronological")

    if df.index.has_duplicates:
        raise ValueError(f"{symbol}: M1 data has duplicate timestamps")

    for col in [
        "ltf_cisd_event_utc",
        "ltf_sequence_start_utc",
        "htf_open_utc",
        "htf_close_utc",
        "available_at_utc",
        "poi_touch_time_utc",
    ]:
        events[col] = pd.to_datetime(events[col], utc=True)

    checks = []

    for _, event in events.iterrows():

        direction = event["direction"]
        event_time = event["ltf_cisd_event_utc"]
        start_time = event["ltf_sequence_start_utc"]
        length = int(event["ltf_sequence_length"])
        level = float(event["protected_level"])

        result = {
            "symbol": symbol,
            "direction": direction,
            "event_time": event_time,
            "poi_type": event["poi_type"],
            "sequence_length": length,
        }

        try:
            pos = df.index.get_loc(event_time)

            if not isinstance(pos, (int, np.integer)):
                raise ValueError("Event timestamp is not unique")

            if length <= 0 or pos < length:
                raise ValueError("Invalid sequence length")

            sequence = df.iloc[pos-length:pos]
            event_bar = df.iloc[pos]

            if len(sequence) != length:
                raise ValueError("Incorrect sequence row count")

            result["sequence_start_matches"] = (
                sequence.index[0] == start_time
            )

            if direction == "bullish":

                correct_candle_direction = bool(
                    (sequence["close"] < sequence["open"]).all()
                )

                correct_cisd_close = bool(
                    event_bar["close"] > sequence["open"].iloc[0]
                )

                correct_level = bool(
                    np.isclose(
                        level,
                        sequence["low"].min(),
                        rtol=0,
                        atol=1e-10
                    )
                )

                cisd_flag = bool(event_bar["bullish_cisd"])

            else:

                correct_candle_direction = bool(
                    (sequence["close"] > sequence["open"]).all()
                )

                correct_cisd_close = bool(
                    event_bar["close"] < sequence["open"].iloc[0]
                )

                correct_level = bool(
                    np.isclose(
                        level,
                        sequence["high"].max(),
                        rtol=0,
                        atol=1e-10
                    )
                )

                cisd_flag = bool(event_bar["bearish_cisd"])

            result.update({
                "correct_candle_direction": correct_candle_direction,
                "correct_cisd_close": correct_cisd_close,
                "correct_protected_level": correct_level,
                "source_cisd_flag": cisd_flag,
                "poi_before_cisd": (
                    event["poi_touch_time_utc"] < event_time
                ),
                "cisd_inside_htf_candle": (
                    event["htf_open_utc"] <= event_time
                    < event["htf_close_utc"]
                ),
                "available_after_cisd": (
                    event["available_at_utc"] >= event_time
                ),
                "error": None
            })

        except Exception as exc:
            result["error"] = str(exc)

        checks.append(result)
        all_results.append(result)

    check_df = pd.DataFrame(checks)

    fields = [
        "sequence_start_matches",
        "correct_candle_direction",
        "correct_cisd_close",
        "correct_protected_level",
        "source_cisd_flag",
        "poi_before_cisd",
        "cisd_inside_htf_candle",
        "available_after_cisd",
    ]

    summary[symbol] = {
        "events": len(check_df),
        "checks": {
            field: {
                "passed": int(check_df[field].eq(True).sum()),
                "failed": int(check_df[field].eq(False).sum()),
            }
            for field in fields
        },
        "errors": int(check_df["error"].notna().sum())
    }

    print(f"\n{symbol}")
    print("=" * 45)
    print("Events:", len(check_df))

    for field in fields:
        print(
            f"{field}: "
            f"{check_df[field].eq(True).sum()} passed / "
            f"{check_df[field].eq(False).sum()} failed"
        )

    print("Errors:", summary[symbol]["errors"])


results_df = pd.DataFrame(all_results)

csv_path = REPORT_ROOT / "protected_swings_v04_cisd_verification.csv"
json_path = REPORT_ROOT / "protected_swings_v04_cisd_verification.json"

results_df.to_csv(csv_path, index=False)

json_path.write_text(
    json.dumps(summary, indent=2, default=str)
)

print("\n" + "=" * 55)
print("V0.4 CISD VERIFICATION COMPLETE")
print("=" * 55)
print("Total events:", len(results_df))
print("CSV:", csv_path)
print("JSON:", json_path)

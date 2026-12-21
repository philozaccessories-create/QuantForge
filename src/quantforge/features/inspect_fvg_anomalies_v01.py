from pathlib import Path
import pandas as pd

ROOT = Path.home() / "QuantForge"
RUN = ROOT / "data/features/fvg_poi_v01/20261221_112736"

files = sorted(RUN.rglob("*.parquet"))
frames = []

print("\n========== EMPTY OUTPUT FILES ==========")

for path in files:
    df = pd.read_parquet(path)

    if df.empty:
        print(path)
    else:
        frames.append(df)

all_fvg = pd.concat(frames, ignore_index=True)

print("\n========== LARGEST FVGs ==========")

largest = all_fvg.nlargest(15, "gap_size")

columns = [
    "symbol", "timeframe", "direction",
    "formation_candle_time_utc",
    "lower_price", "upper_price",
    "gap_size", "source_file"
]

print(largest[columns].to_string(index=False))

print("\n========== SOURCE CANDLES ==========")

for _, event in largest.head(5).iterrows():
    source = Path(event["source_file"])
    candles = pd.read_parquet(source)

    t = pd.to_datetime(
        event["formation_candle_time_utc"], utc=True
    )

    candles["available_at_utc"] = pd.to_datetime(
        candles["available_at_utc"], utc=True
    )

    idx = candles.index[
        candles["available_at_utc"] == t
    ]

    print(f"\n{event['symbol']} {event['timeframe']} | {t}")

    if len(idx):
        pos = candles.index.get_loc(idx[0])
        print(
            candles.iloc[max(0, pos-2):pos+2][
                ["available_at_utc", "open", "high", "low", "close"]
            ].to_string(index=False)
        )
    else:
        print("Formation candle not found in source file.")

print("\nInspection complete.")
